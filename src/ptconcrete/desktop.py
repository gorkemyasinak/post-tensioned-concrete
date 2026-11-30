"""ptconcrete desktop application.

Opens the ptconcrete user interface in its own native window (pywebview: Edge WebView2 on
Windows, WebKit on macOS). The window talks to the same local engine as ``ptconcrete gui``,
which runs in a background thread on a free port of 127.0.0.1 and stops with the window.

What the desktop application adds to the browser interface:

* a native menu bar and native Open / Save dialogs, with the model file shown in the title bar
* recent files, the last session, theme, pane width and window size are remembered
  (``settings.json`` in the user's application-data folder)
* a model file can be passed on the command line (``ptconcrete.exe model.toml``), so .toml
  files can be opened with "Open with"
* closing with unsaved changes asks first

On Windows the program first removes the "downloaded from the internet" mark from its own
libraries (see unblock_bundle). If the native window cannot start (no WebView2 runtime, .NET
problem), the interface opens in the default browser with a small control window instead of
a crash dialog. Problems are written to LOG_PATH.

Packaged as a stand-alone program (no Python installation needed) with PyInstaller - see
packaging/build_desktop.py and .github/workflows/desktop.yml.
"""

from __future__ import annotations

import argparse
import copy
import json
import logging
import os
import sys
import tempfile
import threading
import time
import webbrowser
from pathlib import Path

from . import __version__
from .gui.server import make_server, serve

LOG_PATH = os.path.join(tempfile.gettempdir(), "ptconcrete_desktop.log")
MAX_MODEL_BYTES = 2_000_000
MODEL_TYPES = ("ptconcrete model (*.toml)", "All files (*.*)")
REPORT_TYPES = ("HTML report (*.html)", "All files (*.*)")


def _log(text: str) -> None:
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as fh:
            fh.write(text.rstrip() + "\n")
    except OSError:
        pass


# ----------------------------------------------------------------------------- settings
def data_dir() -> Path:
    """Folder of the per-user settings file (override with PTCONCRETE_DATA_DIR)."""
    override = os.environ.get("PTCONCRETE_DATA_DIR")
    if override:
        return Path(override)
    if sys.platform == "win32":
        base = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
    elif sys.platform == "darwin":
        base = str(Path.home() / "Library" / "Application Support")
    else:
        base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "ptconcrete"


class Settings:
    """Small JSON settings store. Unknown keys and wrong types in the file are ignored, so a
    damaged or outdated file can never stop the program from starting."""

    DEFAULTS = {
        "recent": [],            # model files, newest first
        "last_dir": "",          # folder of the last Open / Save dialog
        "theme": None,           # "light", "dark" or None = follow the system
        "pane_width": 440,       # width of the input pane, px
        "window": {"width": 1440, "height": 920, "maximized": False},
        "session": None,         # last model being edited: {"ui": ..., "path": ..., "dirty": ...}
    }
    MAX_RECENT = 8

    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = threading.Lock()
        self.data = copy.deepcopy(self.DEFAULTS)
        try:
            stored = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            stored = {}
        if isinstance(stored, dict):
            self._merge(stored)

    def _merge(self, patch: dict) -> None:
        for key, default in self.DEFAULTS.items():
            if key not in patch:
                continue
            value = patch[key]
            if key == "recent":
                if isinstance(value, list):
                    self.data[key] = [str(p) for p in value if isinstance(p, str)][: self.MAX_RECENT]
            elif key == "window":
                if isinstance(value, dict):
                    win = dict(self.data["window"])
                    for k in ("width", "height"):
                        if isinstance(value.get(k), (int, float)) and 600 <= value[k] <= 10000:
                            win[k] = int(value[k])
                    if isinstance(value.get("maximized"), bool):
                        win["maximized"] = value["maximized"]
                    self.data[key] = win
            elif key == "pane_width":
                if isinstance(value, (int, float)) and 200 <= value <= 2000:
                    self.data[key] = int(value)
            elif key == "theme":
                self.data[key] = value if value in ("light", "dark") else None
            elif key == "session":
                self.data[key] = value if isinstance(value, dict) else None
            elif isinstance(value, type(default)):
                self.data[key] = value

    def update(self, patch: dict) -> None:
        with self._lock:
            self._merge(patch)
            self._write()

    def remember(self, path: str) -> None:
        """Put a model file at the top of the recent list and remember its folder."""
        path = os.path.abspath(path)
        with self._lock:
            rest = [p for p in self.data["recent"] if os.path.normcase(p) != os.path.normcase(path)]
            self.data["recent"] = ([path] + rest)[: self.MAX_RECENT]
            self.data["last_dir"] = os.path.dirname(path)
            self._write()

    def recent(self) -> list[str]:
        return [p for p in self.data["recent"] if os.path.isfile(p)]

    def _write(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.data, indent=1), encoding="utf-8")
            os.replace(tmp, self.path)
        except OSError as exc:
            _log(f"settings not saved: {exc}")


def read_model_file(path: str) -> dict:
    """Read a model file for the interface: {"path", "name", "text"}."""
    path = os.path.abspath(path)
    if os.path.getsize(path) > MAX_MODEL_BYTES:
        raise ValueError("the file is too large to be a ptconcrete model")
    with open(path, encoding="utf-8-sig") as fh:
        return {"path": path, "name": os.path.basename(path), "text": fh.read()}


# ----------------------------------------------------------------------------- JavaScript bridge
def _guarded(func):
    """Bridge functions never raise into JavaScript: errors come back as {"error": message}."""
    def wrapper(self, *args):
        try:
            return func(self, *args)
        except Exception as exc:  # noqa: BLE001
            import traceback

            _log(f"{func.__name__} failed:\n{traceback.format_exc()}")
            return {"error": f"{type(exc).__name__}: {exc}" if not isinstance(exc, OSError) else str(exc)}
    wrapper.__name__ = func.__name__
    wrapper.__doc__ = func.__doc__
    return wrapper


class DesktopApi:
    """Functions callable from JavaScript as ``window.pywebview.api.<name>(...)``.

    IMPORTANT: pywebview walks through every public attribute of this object to build the
    JavaScript bridge. A public attribute that holds the window (or any other large object)
    makes it crawl the whole native window object tree; that blocks the program for minutes
    and the window stops responding. Everything that is not a bridge function must therefore
    start with an underscore (tests/test_desktop.py checks this).
    """

    def __init__(self, settings: Settings | None = None, startup_file: str | None = None):
        self._window = None
        self._settings = settings or Settings(Path(tempfile.gettempdir()) / "ptconcrete_settings.json")
        self._startup_file = startup_file
        self._dirty = False
        self._close_pending = False
        self._force_close = False
        self._maximized = bool(self._settings.data["window"]["maximized"])

    # ------------------------------------------------------------------ not visible from JavaScript
    def _attach(self, window) -> None:
        self._window = window
        ev = window.events
        ev.closing += self._on_closing
        ev.maximized += self._on_maximized
        ev.restored += self._on_restored

    def _on_maximized(self, *_args) -> None:
        self._maximized = True

    def _on_restored(self, *_args) -> None:
        self._maximized = False

    def _command(self, name: str) -> None:
        """Run an interface command (menu bar -> page)."""
        try:
            self._window.evaluate_js(f"void (window.ptApp && window.ptApp.cmd({json.dumps(name)}))")
        except Exception as exc:  # noqa: BLE001
            _log(f"menu command {name!r} failed: {exc}")

    def _on_closing(self, *_args):
        """Window close button. Runs on the user-interface thread: it must return quickly and
        must not call into the page (that would dead-lock), so the question is asked by the
        page itself and the close is cancelled for now. A second close always succeeds, so a
        page that does not answer can never keep the window open."""
        if self._dirty and not self._force_close and not self._close_pending:
            self._close_pending = True
            threading.Thread(target=self._command, args=("confirm-close",), daemon=True).start()
            return False
        self._remember_window()
        return None

    def _remember_window(self) -> None:
        try:
            win = {"maximized": self._maximized}
            if not self._maximized:
                win.update(width=int(self._window.width), height=int(self._window.height))
            self._settings.update({"window": win})
        except Exception as exc:  # noqa: BLE001
            _log(f"window size not saved: {exc}")

    def _dialog(self, kind: str, **kwargs):
        import webview

        enum = getattr(webview, "FileDialog", None)          # pywebview >= 6
        dialog_type = getattr(enum, kind) if enum else getattr(webview, f"{kind}_DIALOG")
        res = self._window.create_file_dialog(dialog_type, directory=self._settings.data["last_dir"], **kwargs)
        if not res:
            return None
        return res if isinstance(res, str) else res[0]

    def _saved(self, path: str) -> dict:
        self._settings.remember(path)
        return {"path": path, "name": os.path.basename(path), "recent": self._settings.recent()}

    # ------------------------------------------------------------------ bridge: state
    @_guarded
    def get_state(self):
        """Settings, recent files and the model file given on the command line (once)."""
        startup, self._startup_file = self._startup_file, None
        opened = None
        if startup:
            try:
                opened = read_model_file(startup)
                self._settings.remember(opened["path"])
            except (OSError, ValueError) as exc:
                opened = {"error": f"Cannot open {startup}: {exc}"}
        return {"version": __version__, "log": LOG_PATH, "startup": opened,
                "settings": dict(self._settings.data, recent=self._settings.recent())}

    @_guarded
    def save_state(self, patch):
        self._settings.update(patch if isinstance(patch, dict) else {})
        return True

    # ------------------------------------------------------------------ bridge: files
    @_guarded
    def open_model(self):
        path = self._dialog("OPEN", file_types=MODEL_TYPES)
        return self.read_model(path) if path else None

    @_guarded
    def read_model(self, path):
        data = read_model_file(str(path))
        self._settings.remember(data["path"])
        data["recent"] = self._settings.recent()
        return data

    @_guarded
    def write_model(self, path, text):
        path = os.path.abspath(str(path))
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        return self._saved(path)

    @_guarded
    def save_model_as(self, name, text):
        path = self._dialog("SAVE", save_filename=str(name), file_types=MODEL_TYPES)
        if not path:
            return None
        if not os.path.splitext(path)[1]:
            path += ".toml"
        return self.write_model(path, text)

    @_guarded
    def export_report(self, name, html):
        path = self._dialog("SAVE", save_filename=str(name), file_types=REPORT_TYPES)
        if not path:
            return None
        if not os.path.splitext(path)[1]:
            path += ".html"
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(html)
        self._settings.update({"last_dir": os.path.dirname(path)})
        return {"path": path, "name": os.path.basename(path)}

    @_guarded
    def open_in_browser(self, html):
        """Write the report to a temporary file and open it in the default browser."""
        fd, path = tempfile.mkstemp(prefix="ptconcrete_report_", suffix=".html")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(html)
        webbrowser.open(Path(path).as_uri())
        return {"path": path}

    # ------------------------------------------------------------------ bridge: window
    @_guarded
    def set_document(self, title, dirty):
        """Title bar text and the unsaved-changes flag used when the window is closed."""
        self._dirty = bool(dirty)
        if self._window is not None:
            self._window.set_title(str(title))
        return True

    @_guarded
    def close_cancelled(self):
        self._close_pending = False
        return True

    @_guarded
    def close_window(self):
        self._force_close = True
        if self._window is not None:
            threading.Thread(target=self._window.destroy, daemon=True).start()
        return True


def build_menu(api: DesktopApi) -> list:
    """Native menu bar. Every item runs the same command as the toolbar button / shortcut."""
    from webview.menu import Menu, MenuAction, MenuSeparator

    from . import examples

    def item(title: str, command: str):
        return MenuAction(title, lambda: api._command(command))

    return [
        Menu("File", [
            item("New model", "new"), item("Open…", "open"),
            Menu("Open example", [item(n.replace("_", " "), f"example:{n}") for n in examples.names()]),
            MenuSeparator(),
            item("Save", "save"), item("Save as…", "save-as"),
            MenuSeparator(),
            item("Export report…", "export-report"), item("Print report / save as PDF…", "print-report"),
            item("Open report in browser", "open-report"),
            MenuSeparator(),
            item("Exit", "exit"),
        ]),
        Menu("Analysis", [item("Run analysis", "run")]),
        Menu("View", [
            item("Model", "view:model"), item("Report", "view:report"),
            MenuSeparator(),
            item("Light / dark theme", "theme"),
        ]),
        Menu("Help", [
            item("User manual", "view:user"), item("Theory manual", "view:theory"),
            item("Verification", "view:verification"),
            MenuSeparator(),
            item("Keyboard shortcuts", "shortcuts"), item("About ptconcrete", "about"),
        ]),
    ]


# ----------------------------------------------------------------------------- start-up helpers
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


def _setup_logging() -> None:
    """Send pywebview messages and uncaught errors to LOG_PATH (a windowed program has no console)."""
    import traceback

    try:
        if os.path.getsize(LOG_PATH) > 500_000:
            os.remove(LOG_PATH)
    except OSError:
        pass
    _log(f"--- ptconcrete {__version__} started {time.strftime('%Y-%m-%d %H:%M:%S')}, "
         f"frozen={getattr(sys, 'frozen', False)}, platform={sys.platform}")
    try:
        handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
        handler.setFormatter(logging.Formatter("[pywebview] %(levelname)s %(message).2000s"))
        handler.setLevel(logging.WARNING)
        logging.getLogger("pywebview").addHandler(handler)
    except OSError:
        pass

    def hook(exc_type, exc, tb):
        _log("uncaught error:\n" + "".join(traceback.format_exception(exc_type, exc, tb)))

    sys.excepthook = hook
    threading.excepthook = lambda a: hook(a.exc_type, a.exc_value, a.exc_traceback)


def _native_window_problem() -> str | None:
    """Reason why the native window would not work on this computer, or None."""
    if sys.platform != "win32":
        return None
    from webview.platforms import winforms     # loads .NET; raises if the bridge is broken

    if winforms.renderer != "edgechromium":
        return ("the Microsoft Edge WebView2 runtime is not installed "
                "(https://developer.microsoft.com/microsoft-edge/webview2/)")
    return None


def _fit_to_screen(width: int, height: int) -> tuple[int, int]:
    """Limit the window size to the primary screen (a remembered size may come from a larger one)."""
    if sys.platform != "win32":
        return width, height
    try:
        import ctypes

        sw, sh = ctypes.windll.user32.GetSystemMetrics(0), ctypes.windll.user32.GetSystemMetrics(1)
        if sw > 0 and sh > 0:
            return min(width, max(960, sw - 40)), min(height, max(620, sh - 90))
    except Exception:  # noqa: BLE001
        pass
    return width, height


def _control_window(url: str, reason: str) -> None:
    """Fallback when the native window cannot start: browser + a small window to quit."""
    _log(f"fallback to browser: {reason}")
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
        f"Reason: {reason}\n"
        f"Address: {url}\n"
        "Keep this window open while you work; close it to stop ptconcrete.\n\n"
        f"Technical details: {LOG_PATH}"), wraplength=520).pack()
    bar = tk.Frame(root, padx=18, pady=10)
    bar.pack(fill="x")
    tk.Button(bar, text="Open ptconcrete in the browser", command=lambda: webbrowser.open(url)).pack(side="left")
    tk.Button(bar, text="Quit", command=root.destroy).pack(side="right")
    root.mainloop()


# ----------------------------------------------------------------------------- self tests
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


WINDOW_TEST_JS = "window.ptApp && window.ptApp.selfCheck ? (window.ptApp.selfCheck(), 'started') : 'not ready'"


def _window_test(api: DesktopApi, result: dict) -> None:
    """Drive the real window: wait for the page, let it exercise bridge + engine, close.

    This is the test that catches a window that opens but does not respond."""
    window = api._window
    try:
        deadline = time.monotonic() + 60
        started = False
        while time.monotonic() < deadline:
            time.sleep(0.5)
            if not started:
                started = window.evaluate_js(WINDOW_TEST_JS) == "started"
                continue
            report = window.evaluate_js("window.__ptSelfCheck || null")
            if report:
                result.update(json.loads(report))
                break
        else:
            result["error"] = "the window did not answer within 60 s" if started else "the page did not start within 60 s"
        if result.get("ok") and sys.platform == "win32":
            # the native menu bar: click Help > Theory manual and see the page switch to that view
            _click_menu(window, ("Help", "Theory manual"))
            for _ in range(20):
                time.sleep(0.25)
                if window.evaluate_js("!document.querySelector('#view-theory').hidden"):
                    result["steps"].append("menu bar")
                    break
            else:
                result.update(ok=False, error="a menu bar command did not reach the page")
    except Exception as exc:  # noqa: BLE001
        result.update(ok=False, error=f"{type(exc).__name__}: {exc}")
    finally:
        api._force_close = True
        window.destroy()


def _click_menu(window, path: tuple[str, ...]) -> None:
    """Click an item of the native menu bar as the user does (Windows / WinForms only)."""
    from System import Action  # pythonnet

    form = window.native

    def click():
        strip = next(c for c in form.Controls if c.GetType().Name == "MenuStrip")
        items, item = strip.Items, None
        for title in path:
            item = next(i for i in items if i.Text == title)
            items = item.DropDownItems
        item.PerformClick()

    form.Invoke(Action(click))


# ----------------------------------------------------------------------------- main
def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="ptconcrete-desktop", description="ptconcrete desktop application")
    p.add_argument("model", nargs="?", help="model file (.toml) to open")
    p.add_argument("--browser", action="store_true", help="use the system browser instead of a native window")
    p.add_argument("--port", type=int, default=0, help="port of the local engine (default: any free port)")
    p.add_argument("--self-test", action="store_true", help="check the installation without opening a window")
    p.add_argument("--window-test", action="store_true",
                   help="open the window, check that it responds, close it (result in the log file)")
    p.add_argument("--no-unblock", action="store_true", help=argparse.SUPPRESS)
    args = p.parse_args(argv)
    if args.self_test:
        return self_test(unblock=not args.no_unblock)

    _setup_logging()
    if not args.no_unblock:
        unblock_bundle()
    screen_fit = _fit_to_screen       # measured before the window toolkit changes DPI awareness
    max_w, max_h = screen_fit(100000, 100000)
    webview = None
    problem = "the system browser was requested (--browser)" if args.browser else None
    if not args.browser:
        try:
            import webview  # noqa: F811

            problem = _native_window_problem()
        except ImportError:
            problem = "pywebview is not installed (pip install pywebview)"
            print("pywebview is not installed - opening the interface in the browser instead.\n"
                  "Install it with:  pip install pywebview")
        except Exception as exc:  # noqa: BLE001 - e.g. .NET cannot be loaded
            import traceback

            _log(traceback.format_exc())
            problem = f"the native window component could not be loaded ({type(exc).__name__})"
    if webview is None and not getattr(sys, "frozen", False) and not args.window_test:
        serve(args.port or 8765, open_browser=True)
        return 0

    httpd = make_server(args.port)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}/"
    try:
        if problem:
            if args.window_test:
                _log(f"WINDOW-TEST FAILED: {problem}")
                return 1
            _control_window(base, problem)
            return 0
        if args.window_test:       # never touch the user's settings in a test
            os.environ["PTCONCRETE_DATA_DIR"] = tempfile.mkdtemp(prefix="ptconcrete_test_")
        settings = Settings(data_dir() / "settings.json")
        api = DesktopApi(settings, startup_file=args.model)
        win = settings.data["window"]
        result: dict = {}
        try:
            window = webview.create_window(
                f"ptconcrete {__version__}", base + "?desktop=1", js_api=api, menu=build_menu(api),
                width=min(win["width"], max_w), height=min(win["height"], max_h), min_size=(960, 620),
                maximized=win["maximized"] and not args.window_test,
                text_select=True, zoomable=True)
            api._attach(window)
            if args.window_test:
                webview.start(_window_test, (api, result))
            else:
                webview.start()
        except Exception:  # noqa: BLE001 - never leave the user with a crash dialog
            import traceback

            _log(traceback.format_exc())
            if args.window_test:
                result["error"] = "the native window failed to start"
            else:
                _control_window(base, "the native window failed to start")
        if args.window_test:
            ok = bool(result.get("ok")) and not result.get("error")
            _log("window test: " + json.dumps(result))
            _log("WINDOW-TEST " + ("PASSED" if ok else "FAILED"))
            return 0 if ok else 1
    finally:
        httpd.shutdown()
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
