"""GUI API functions (no HTTP server needed) and TOML round trip."""

import pytest

from ptconcrete import examples, tomlio
from ptconcrete.gui.server import api_parse_toml, api_preview, api_run, api_to_toml, doc_page


@pytest.mark.parametrize("name", examples.names())
def test_toml_round_trip(name):
    d = tomlio.loads(examples.text(name))
    assert tomlio.loads(api_to_toml(d)["text"]) == d


def test_preview_and_run():
    d = tomlio.loads(examples.text("flat_slab_strip_aci"))
    p = api_preview(d)
    assert "<svg" in p["svg"] and p["info"]["faces"] == 4
    r = api_run(d)
    assert "<html" in r["html"] and r["summary"]["n"] > 0


def test_preview_reports_geometry_errors():
    d = tomlio.loads(examples.text("flat_slab_strip_aci"))
    d["supports"]["width"] = [400, 9000, 600, 400]
    with pytest.raises(ValueError, match="reaches the low point"):
        api_preview(d)


def test_parse_toml_validates():
    with pytest.raises(Exception):
        api_parse_toml("[project]\ntitle = 'x'\n")


def test_doc_pages():
    for ch in ("user", "theory", "verification"):
        assert "<html" in doc_page(ch)
