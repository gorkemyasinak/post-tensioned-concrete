"""Desktop wrapper: the parts that do not need a native window."""

from ptconcrete import desktop


def test_open_in_browser_writes_report(monkeypatch, tmp_path):
    opened = []
    monkeypatch.setattr(desktop.webbrowser, "open", lambda url: opened.append(url))
    monkeypatch.setattr(desktop.tempfile, "tempdir", str(tmp_path))
    path = desktop.DesktopApi().open_in_browser("<html>report</html>")
    assert opened == ["file://" + path]
    assert path.startswith(str(tmp_path))
    with open(path, encoding="utf-8") as fh:
        assert fh.read() == "<html>report</html>"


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


def test_native_window_failure_falls_back_to_browser(monkeypatch):
    """A failing native window must not crash: the browser fallback is used instead."""
    import sys
    import types

    calls = []
    fake = types.SimpleNamespace(create_window=lambda *a, **k: object(),
                                 start=lambda: (_ for _ in ()).throw(RuntimeError("Failed to resolve Python.Runtime")))
    monkeypatch.setitem(sys.modules, "webview", fake)
    monkeypatch.setattr(desktop, "_control_window", lambda url, reason: calls.append((url, reason)))
    assert desktop.main([]) == 0
    assert len(calls) == 1 and calls[0][0].startswith("http://127.0.0.1:")
