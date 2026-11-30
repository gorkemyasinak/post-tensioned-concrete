"""Local web GUI for ptconcrete (standard library only).

``ptconcrete gui`` starts an HTTP server on 127.0.0.1 and opens the browser. The page
(static/index.html + app.js + app.css) sends the model as JSON to the API below; all
calculations run in the same Python engine that the command line and the verification
suite use.

API (all POST bodies and responses are JSON):

    GET  /                       the application
    GET  /static/<file>          app.js, app.css
    GET  /api/examples           {"examples": [names]}
    GET  /api/example?name=N     {"model": {...}}
    GET  /docs/<user|theory|verification>   manual chapter rendered as an HTML page
    POST /api/preview  {"model"} -> {"svg", "info"}      tendon profile only (fast)
    POST /api/run      {"model"} -> {"html", "summary"}  full analysis + HTML report
    POST /api/parse_toml {"text"} -> {"model"}
    POST /api/to_toml  {"model"} -> {"text"}

Errors are returned as {"error": message} with HTTP status 400.
"""

from __future__ import annotations

import html
import json
import threading
import webbrowser
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib import resources
from urllib.parse import parse_qs, urlparse

from .. import __version__, examples, tomlio
from ..analysis.run import analyse
from ..geometry import SpanProfile, build_profile
from ..model import _section, model_from_dict
from ..report.html import CSS as REPORT_CSS
from ..report.html import _md_html, build_report, elevation_svg

MAX_BODY = 2_000_000
STATIC = {"app.js": "text/javascript; charset=utf-8", "app.css": "text/css; charset=utf-8",
          "index.html": "text/html; charset=utf-8"}


@lru_cache(maxsize=1)
def _verification():
    from ..verification import run_all
    return run_all()


# ----------------------------------------------------------------------------- API functions
def api_preview(model: dict) -> dict:
    """Tendon profile drawing and geometry data, without running the analysis."""
    sec = _section(model["section"])
    props = sec.props()
    spans = [SpanProfile(length=float(s["length"]), cgs_left=float(s["cgs_left"]),
                         cgs_low=float(s["cgs_low"]), cgs_right=float(s["cgs_right"]),
                         low_at=float(s.get("low_at", 0.5)), infl_left=float(s.get("infl_left", 0.1)),
                         infl_right=float(s.get("infl_right", 0.1))) for s in model["spans"]]
    widths = model.get("supports", {}).get("width")
    prof = build_profile(spans, widths)
    warnings = []
    for i, s in enumerate(spans):
        for name, v in (("left", s.cgs_left), ("low", s.cgs_low), ("right", s.cgs_right)):
            if not 0 < v < props.h * 1000:
                warnings.append(f"Span {i + 1}: CGS {name} = {v:.0f} mm lies outside the section depth "
                                f"(0-{props.h * 1000:.0f} mm).")
    info = {"length": prof.length, "total_angle": prof.total_angle, "yb_mm": props.yb * 1000,
            "h_mm": props.h * 1000, "segments": len(prof.segments), "faces": len(prof.faces),
            "warnings": warnings}
    return {"svg": elevation_svg(prof, props, sec, "preview"), "info": info}


def api_run(model: dict) -> dict:
    res = analyse(model_from_dict(model))
    status = [c.status for c in res.checks]
    summary = {"title": res.model.title, "precompression": res.precompression, "loss_lt": res.loss_lt,
               "loss_es": res.loss_es, "pass": status.count("pass"), "fail": status.count("fail"),
               "warn": status.count("warn"), "n": len(status),
               "failing": [f"{c.name} ({c.location}): {c.demand:.2f} vs {c.limit:.2f} {c.unit}"
                           for c in res.checks if c.status != "pass"],
               "balance": [{"span": b["span"], "w_bal": b["w_bal"], "pct_dead": b["pct_dead"]}
                           for b in res.span_balance]}
    return {"html": build_report(res, _verification()), "summary": summary}


def api_parse_toml(text: str) -> dict:
    d = tomlio.loads(text)
    model_from_dict(d)            # validate
    return {"model": d}


def api_to_toml(model: dict) -> dict:
    return {"text": tomlio.dumps(model, header=f"ptconcrete {__version__} model file")}


def doc_page(chapter: str) -> str:
    name = {"user": "user_manual.md", "theory": "theory.md", "verification": "verification.md"}[chapter]
    body = _md_html(resources.files("ptconcrete").joinpath("docs", name).read_text(encoding="utf-8"))
    if chapter == "verification":
        from ..verification import PLANNED, to_markdown
        body += "<hr/>" + _md_html(to_markdown(_verification(), PLANNED))
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'/><meta name='viewport' "
            f"content='width=device-width, initial-scale=1'/><title>ptconcrete - {html.escape(chapter)}</title>"
            f"<style>{REPORT_CSS}</style></head><body><div class='page'><section class='tab'>{body}"
            f"</section></div></body></html>")


# ----------------------------------------------------------------------------- HTTP layer
class Handler(BaseHTTPRequestHandler):
    server_version = f"ptconcrete/{__version__}"

    def log_message(self, fmt, *args):   # quiet console
        pass

    def _send(self, status: int, body: bytes, ctype: str):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, obj: dict):
        self._send(status, json.dumps(obj).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):
        url = urlparse(self.path)
        path = url.path
        try:
            if path in ("/", "/index.html"):
                return self._static("index.html")
            if path.startswith("/static/"):
                return self._static(path.split("/", 2)[2])
            if path == "/api/examples":
                return self._json(200, {"examples": examples.names(), "version": __version__})
            if path == "/api/example":
                name = parse_qs(url.query).get("name", [""])[0]
                return self._json(200, {"model": tomlio.loads(examples.text(name))})
            if path.startswith("/docs/"):
                return self._send(200, doc_page(path.split("/")[2]).encode("utf-8"), "text/html; charset=utf-8")
        except (KeyError, ValueError) as exc:
            return self._json(404, {"error": str(exc)})
        self._json(404, {"error": "not found"})

    def _static(self, name: str):
        if name not in STATIC:
            return self._json(404, {"error": "not found"})
        data = resources.files("ptconcrete").joinpath("gui", "static", name).read_bytes()
        self._send(200, data, STATIC[name])

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        if n > MAX_BODY:
            return self._json(413, {"error": "request too large"})
        try:
            payload = json.loads(self.rfile.read(n) or b"{}")
            path = urlparse(self.path).path
            if path == "/api/preview":
                return self._json(200, api_preview(payload["model"]))
            if path == "/api/run":
                return self._json(200, api_run(payload["model"]))
            if path == "/api/parse_toml":
                return self._json(200, api_parse_toml(payload["text"]))
            if path == "/api/to_toml":
                return self._json(200, api_to_toml(payload["model"]))
            return self._json(404, {"error": "not found"})
        except KeyError as exc:
            return self._json(400, {"error": f"missing input: {exc}"})
        except Exception as exc:  # noqa: BLE001 - every engine error is reported to the user
            return self._json(400, {"error": f"{type(exc).__name__}: {exc}"})


def make_server(port: int = 8765) -> ThreadingHTTPServer:
    """Create the HTTP server bound to 127.0.0.1 (port 0 = any free port)."""
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def serve(port: int = 8765, open_browser: bool = True) -> None:
    httpd = make_server(port)
    url = f"http://127.0.0.1:{httpd.server_address[1]}/"
    print(f"ptconcrete GUI running at {url}  (Ctrl+C to stop)")
    if open_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        httpd.server_close()
