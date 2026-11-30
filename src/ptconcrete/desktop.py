"""ptconcrete desktop application.

Opens the ptconcrete user interface in its own native window (pywebview: Edge WebView2 on
Windows, WebKit on macOS) instead of a browser tab. The window shows exactly the same
interface as ``ptconcrete gui`` and talks to the same local engine, which runs in a
background thread on a free port of 127.0.0.1 and stops when the window is closed.

If pywebview is not installed, the interface opens in the default browser instead.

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


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="ptconcrete-desktop", description="ptconcrete desktop application")
    p.add_argument("--browser", action="store_true", help="use the system browser instead of a native window")
    p.add_argument("--port", type=int, default=0, help="port of the local engine (default: any free port)")
    args = p.parse_args(argv)

    webview = None
    if not args.browser:
        try:
            import webview  # noqa: F811
        except ImportError:
            print("pywebview is not installed - opening the interface in the browser instead.\n"
                  "Install it with:  pip install pywebview")
    if webview is None:
        serve(args.port or 8765, open_browser=True)
        return 0

    httpd = make_server(args.port)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{httpd.server_address[1]}/"
    api = DesktopApi()
    api.window = webview.create_window(f"ptconcrete {__version__}", url, js_api=api,
                                       width=1440, height=920, min_size=(900, 600))
    try:
        webview.start()
    finally:
        httpd.shutdown()
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
