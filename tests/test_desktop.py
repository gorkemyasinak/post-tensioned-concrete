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
