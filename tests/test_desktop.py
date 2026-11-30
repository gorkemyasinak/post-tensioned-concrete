"""Desktop application: everything that can be checked without opening a native window.

The window itself is checked by ``ptconcrete-desktop --window-test`` (see desktop.py), which
needs a display and is run against the packaged program.
"""

import inspect
import json
import sys
import types
from pathlib import Path

import pytest

from ptconcrete import desktop, examples


class FakeEvent:
    def __init__(self):
        self.handlers = []

    def __iadd__(self, handler):
        self.handlers.append(handler)
        return self


class FakeWindow:
    width, height = 1200, 800

    def __init__(self):
        self.events = types.SimpleNamespace(closing=FakeEvent(), maximized=FakeEvent(), restored=FakeEvent())
        self.scripts, self.title, self.destroyed = [], None, False

    def evaluate_js(self, script):
        self.scripts.append(script)

    def set_title(self, title):
        self.title = title

    def destroy(self):
        self.destroyed = True


@pytest.fixture
def api(tmp_path):
    a = desktop.DesktopApi(desktop.Settings(tmp_path / "settings.json"))
    a._attach(FakeWindow())
    return a


def test_bridge_exposes_functions_only():
    """Regression test for the window that stopped responding.

    pywebview builds the JavaScript bridge by walking through every public attribute of the
    api object and recursing into anything that is not a function. A public attribute holding
    the window made it crawl the whole native window object tree and block the program.
    """
    a = desktop.DesktopApi()
    a._attach(FakeWindow())
    public = [n for n in dir(a) if not n.startswith("_")]
    assert public, "the bridge must expose functions"
    for name in public:
        assert inspect.ismethod(getattr(a, name)), f"DesktopApi.{name} is public but not a function"


def test_settings_round_trip_and_damaged_file(tmp_path):
    path = tmp_path / "sub" / "settings.json"
    s = desktop.Settings(path)
    s.update({"theme": "dark", "pane_width": 500, "window": {"width": 1000, "height": 700, "maximized": True},
              "session": {"ui": {"spans": []}, "path": None}, "unknown": 1})
    again = desktop.Settings(path)
    assert again.data["theme"] == "dark" and again.data["pane_width"] == 500
    assert again.data["window"] == {"width": 1000, "height": 700, "maximized": True}
    assert again.data["session"]["ui"] == {"spans": []} and "unknown" not in again.data

    again.update({"theme": "pink", "pane_width": "wide", "window": {"width": 5}, "recent": "x"})
    assert again.data["theme"] is None and again.data["pane_width"] == 500
    assert again.data["window"]["width"] == 1000 and again.data["recent"] == []

    path.write_text("{ not json", encoding="utf-8")
    assert desktop.Settings(path).data == desktop.Settings.DEFAULTS


def test_recent_files_newest_first_without_duplicates_or_missing(tmp_path):
    s = desktop.Settings(tmp_path / "settings.json")
    files = [tmp_path / f"m{i}.toml" for i in range(3)]
    for f in files:
        f.write_text("x", encoding="utf-8")
        s.remember(str(f))
    s.remember(str(files[0]))
    assert s.recent() == [str(files[0]), str(files[2]), str(files[1])]
    assert s.data["last_dir"] == str(tmp_path)
    files[2].unlink()
    assert s.recent() == [str(files[0]), str(files[1])]


def test_write_and_read_model(api, tmp_path):
    text = examples.text(examples.names()[0])
    path = str(tmp_path / "model.toml")
    saved = api.write_model(path, text)
    assert saved["path"] == path and saved["name"] == "model.toml" and saved["recent"] == [path]
    opened = api.read_model(path)
    assert opened["text"] == text and opened["recent"] == [path]


def test_file_errors_are_returned_not_raised(api, tmp_path):
    res = api.read_model(str(tmp_path / "missing.toml"))
    assert set(res) == {"error"} and "missing.toml" in res["error"]
    assert "error" in api.write_model(str(tmp_path / "no_such_folder" / "m.toml"), "x")


def test_startup_file_is_handed_over_once(tmp_path):
    model = tmp_path / "start.toml"
    model.write_text("title = 1\n", encoding="utf-8")
    a = desktop.DesktopApi(desktop.Settings(tmp_path / "settings.json"), startup_file=str(model))
    state = a.get_state()
    assert state["startup"]["text"] == "title = 1\n" and state["settings"]["recent"] == [str(model)]
    assert a.get_state()["startup"] is None
    missing = desktop.DesktopApi(desktop.Settings(tmp_path / "s2.json"), startup_file=str(tmp_path / "nope.toml"))
    assert "Cannot open" in missing.get_state()["startup"]["error"]


def test_open_in_browser_writes_report(api, monkeypatch, tmp_path):
    opened = []
    monkeypatch.setattr(desktop.webbrowser, "open", lambda url: opened.append(url))
    monkeypatch.setattr(desktop.tempfile, "tempdir", str(tmp_path))
    path = api.open_in_browser("<html>report</html>")["path"]
    assert opened == [Path(path).as_uri()]
    assert path.startswith(str(tmp_path))
    assert Path(path).read_text(encoding="utf-8") == "<html>report</html>"


def test_closing_asks_once_when_there_are_unsaved_changes(api):
    window = api._window
    assert api._on_closing() is None                       # nothing to save: closes at once
    assert api._settings.data["window"] == {"width": 1200, "height": 800, "maximized": False}

    api.set_document("model*", True)
    assert window.title == "model*"
    assert api._on_closing() is False                      # cancelled, the page asks the user
    assert api._on_closing() is None                       # a second close always succeeds
    api.close_cancelled()
    assert api._on_closing() is False                      # user chose Cancel: ask again next time
    api.close_window()                                     # "Don't save" / after saving
    assert api._on_closing() is None


def test_maximized_window_keeps_its_normal_size(api):
    api._on_maximized()
    api._on_closing()
    assert api._settings.data["window"] == {"width": 1440, "height": 920, "maximized": True}


def test_menu_commands_reach_the_page(api):
    api._command("example:two_span_beam_ec2")
    assert api._window.scripts == ['void (window.ptApp && window.ptApp.cmd("example:two_span_beam_ec2"))']


def test_make_server_picks_free_port():
    from ptconcrete.gui.server import make_server

    httpd = make_server(0)
    try:
        assert httpd.server_address[0] == "127.0.0.1" and httpd.server_address[1] > 0
    finally:
        httpd.server_close()


def test_self_test_passes_from_source():
    assert desktop.self_test() == 0
    with open(desktop.LOG_PATH, encoding="utf-8") as fh:
        assert "SELF-TEST PASSED" in fh.read()


def test_unblock_is_a_no_op_outside_a_packaged_windows_build():
    assert desktop.unblock_bundle() == 0


def _fake_webview(monkeypatch, tmp_path, start):
    created = []

    def create_window(title, url, **kwargs):
        created.append((title, url, kwargs))
        return FakeWindow()

    fake = types.SimpleNamespace(create_window=create_window, start=start)
    menu = types.SimpleNamespace(Menu=lambda title, items: (title, items), MenuAction=lambda title, f: (title, f),
                                 MenuSeparator=lambda: None)
    monkeypatch.setitem(sys.modules, "webview", fake)
    monkeypatch.setitem(sys.modules, "webview.menu", menu)
    monkeypatch.setattr(desktop, "_native_window_problem", lambda: None)
    monkeypatch.setattr(desktop, "_setup_logging", lambda: None)
    monkeypatch.setenv("PTCONCRETE_DATA_DIR", str(tmp_path))
    return created


def test_window_is_created_with_bridge_menu_and_model_file(monkeypatch, tmp_path):
    created = _fake_webview(monkeypatch, tmp_path, start=lambda *a: None)
    assert desktop.main(["some model.toml"]) == 0
    (title, url, kw), = created
    assert url.startswith("http://127.0.0.1:") and url.endswith("/?desktop=1")
    assert [m[0] for m in kw["menu"]] == ["File", "Analysis", "View", "Help"]
    assert isinstance(kw["js_api"], desktop.DesktopApi) and kw["js_api"]._startup_file == "some model.toml"
    assert kw["width"] <= 1440 and kw["height"] <= 920


def test_native_window_failure_falls_back_to_browser(monkeypatch, tmp_path):
    """A failing native window must not crash: the browser fallback is used instead."""
    def start(*_a):
        raise RuntimeError("Failed to resolve Python.Runtime")

    _fake_webview(monkeypatch, tmp_path, start)
    calls = []
    monkeypatch.setattr(desktop, "_control_window", lambda url, reason: calls.append((url, reason)))
    assert desktop.main([]) == 0
    assert len(calls) == 1 and calls[0][0].startswith("http://127.0.0.1:")


def test_missing_webview2_runtime_falls_back_to_browser(monkeypatch, tmp_path):
    created = _fake_webview(monkeypatch, tmp_path, start=lambda *a: None)
    monkeypatch.setattr(desktop, "_native_window_problem", lambda: "the WebView2 runtime is not installed")
    calls = []
    monkeypatch.setattr(desktop, "_control_window", lambda url, reason: calls.append(reason))
    assert desktop.main([]) == 0
    assert calls == ["the WebView2 runtime is not installed"] and not created


def test_settings_file_is_valid_json(tmp_path):
    s = desktop.Settings(tmp_path / "settings.json")
    s.update({"theme": "light"})
    assert json.loads((tmp_path / "settings.json").read_text(encoding="utf-8"))["theme"] == "light"
