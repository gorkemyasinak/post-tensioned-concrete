"""ptconcrete desktop application.

Opens the ptconcrete user interface in its own native window (pywebview: Edge WebView2 on
Windows, WebKit on macOS) instead of a browser tab. The window shows exactly the same
interface as ``ptconcrete gui`` and talks to the same local engine, which runs in a
background thread on a free port of 127.0.0.1 and stops when the window is closed.

On Windows the program first removes the "downloaded from the internet" mark from its own
libraries (see unblock_bundle). If the native window still cannot start, the interface opens
in the default browser and a small control window is shown instead of a crash dialog.

Packaged as a stand-alone program (no Python installation needed) with PyInstaller - see
packaging/build_desktop.py and .github/workflows/desktop.yml.
"""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
import threading
import webbrowser

from . import __version__
from .gui.server import make_server, serve


class DesktopApi:
    """Functions callable from JavaScript as window.pywebview.api.<name>(...)."""

    def __init__(self):
        self.window = None

    def save_file(self, name: str, text: str):
        import webview

        ext = os.path.splitext(name)[1].lower()
        types = ("TOML model (*.toml)",) if ext == ".toml" else ("HTML report (*.html)",)
        res = self.window.create_file_dialog(webview.SAVE_DIALOG, save_filename=name,
                                             file_types=types + ("All files (*.*)",))
        if not res:
            return None
        path = res if isinstance(res, str) else res[0]
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def open_in_browser(self, html: str) -> str:
        fd, path = tempfile.mkstemp(prefix="ptconcrete_report_", suffix=".html")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(html)
        webbrowser.open("file://" + path)
        return path


LOG_PATH = os.path.join(tempfile.gettempdir(), "ptconcrete_desktop.log")


def _log(text: str) -> None:
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as fh:
            fh.write(text.rstrip() + "\n")
    except OSError:
        pass


def unblock_bundle() -> int:
    """Remove the Windows "downloaded from the internet" mark from the program's own libraries.

    Files extracted from a downloaded zip carry a Zone.Identifier stream. The .NET runtime that
    hosts the native window refuses to load DLLs marked this way, and the program then fails
    with "Failed to resolve Python.Runtime.Loader.Initialize". This does what
    "Properties -> Unblock" does, only for the .dll/.pyd files inside the program folder.
    Returns the number of files unblocked. No effect outside a packaged Windows build.
    """
    if sys.platform != "win32" or not getattr(sys, "frozen", False):
        return 0
    root = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    n = 0
    for dirpath, _dirs, files in os.walk(root):
        for name in files:
            if name.lower().endswith((".dll", ".pyd", ".exe")):
                try:
                    os.remove(os.path.join(dirpath, name) + ":Zone.Identifier")
                    n += 1
                except OSError:
                    pass          # not marked, or the folder is read-only
    return n


def _control_window(url: str, reason: str) -> None:
    """Fallback when the native window cannot start: browser + a small window to quit."""
    webbrowser.open(url)
    try:
        import tkinter as tk
    except ImportError:
        print(f"ptconcrete is running at {url} (Ctrl+C to stop)")
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
        return
    root = tk.Tk()
    root.title(f"ptconcrete {__version__}")
    root.resizable(False, False)
    tk.Label(root, justify="left", padx=18, pady=12, text=(
        "ptconcrete is running in your web browser.\n\n"
        "The built-in window could not be opened on this computer, so the\n"
        "program opened in the browser instead. Everything works the same.\n\n"
        f"Address: {url}\n"
        "Keep this window open while you work; close it to stop ptconcrete.\n\n"
        f"Technical details: {LOG_PATH}")).pack()
    bar = tk.Frame(root, padx=18, pady=10)
    bar.pack(fill="x")
    tk.Button(bar, text="Open ptconcrete in the browser", command=lambda: webbrowser.open(url)).pack(side="left")
    tk.Button(bar, text="Quit", command=root.destroy).pack(side="right")
    _log(f"fallback to browser: {reason}")
    root.mainloop()


def self_test(unblock: bool = True) -> int:
    """Check a packaged build without opening a window (used by the CI smoke test).

    Verifies that the .NET bridge of the native window loads (Windows), that the bundled
    interface files are served and that an example model runs. Results go to LOG_PATH.
    """
    import traceback
    import urllib.request

    try:
        os.remove(LOG_PATH)
    except OSError:
        pass
    ok = True
    _log(f"ptconcrete {__version__} self-test, frozen={getattr(sys, 'frozen', False)}, platform={sys.platform}")
    if unblock:
        _log(f"unblocked files: {unblock_bundle()}")
    if sys.platform == "win32":
        try:
            import clr  # noqa: F401 - pythonnet: this is the import that fails on blocked DLLs
            _log("PASS .NET bridge (pythonnet) loaded")
        except Exception:  # noqa: BLE001
            ok = False
            _log("FAIL .NET bridge (pythonnet):\n" + traceback.format_exc())
    try:
        from . import examples, tomlio
        from .gui.server import api_run

        httpd = make_server(0)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        base = f"http://127.0.0.1:{httpd.server_address[1]}"
        for path in ("/", "/static/app.js", "/static/app.css", "/api/examples", "/docs/user"):
            with opener.open(base + path, timeout=20) as r:
                assert r.status == 200 and r.read(), path
        httpd.shutdown()
        httpd.server_close()
        _log("PASS interface files served")
        res = api_run(tomlio.loads(examples.text(examples.names()[0])))
        assert res["summary"]["n"] > 0 and "<html" in res["html"]
        _log(f"PASS example analysis ({res['summary']['pass']}/{res['summary']['n']} checks pass)")
    except Exception:  # noqa: BLE001
        ok = False
        _log("FAIL engine:\n" + traceback.format_exc())
    _log("SELF-TEST " + ("PASSED" if ok else "FAILED"))
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="ptconcrete-desktop", description="ptconcrete desktop application")
    p.add_argument("--browser", action="store_true", help="use the system browser instead of a native window")
    p.add_argument("--port", type=int, default=0, help="port of the local engine (default: any free port)")
    p.add_argument("--self-test", action="store_true", help="check the installation without opening a window")
    p.add_argument("--no-unblock", action="store_true", help=argparse.SUPPRESS)
    args = p.parse_args(argv)
    if args.self_test:
        return self_test(unblock=not args.no_unblock)

    if not args.no_unblock:
        unblock_bundle()
    webview = None
    if not args.browser:
        try:
            import webview  # noqa: F811
        except ImportError:
            print("pywebview is not installed - opening the interface in the browser instead.\n"
                  "Install it with:  pip install pywebview")
    if webview is None and not getattr(sys, "frozen", False):
        serve(args.port or 8765, open_browser=True)
        return 0

    httpd = make_server(args.port)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{httpd.server_address[1]}/"
    try:
        if webview is None:
            _control_window(url, "native window disabled or pywebview missing")
            return 0
        api = DesktopApi()
        try:
            api.window = webview.create_window(f"ptconcrete {__version__}", url, js_api=api,
                                               width=1440, height=920, min_size=(900, 600))
            webview.start()
        except Exception:  # noqa: BLE001 - never leave the user with a crash dialog
            import traceback

            _log(traceback.format_exc())
            _control_window(url, "the native window failed to start")
    finally:
        httpd.shutdown()
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
