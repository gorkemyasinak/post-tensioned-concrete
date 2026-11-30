"""Input parsing, geometry and pipeline smoke tests."""

from pathlib import Path

import numpy as np
import pytest

from ptconcrete import SpanProfile, analyse, build_profile, load_model
from ptconcrete.model import model_from_dict

EX = Path(__file__).resolve().parents[1] / "src" / "ptconcrete" / "examples"


@pytest.mark.parametrize("name", ["flat_slab_strip_aci.toml", "two_span_beam_ec2.toml"])
def test_examples_run(name):
    res = analyse(load_model(EX / name))
    assert np.all(np.isfinite(res.sigma_eff))
    assert res.checks
    # secondary moment is zero at the end supports (pinned, no springs)
    assert abs(np.interp(0.0, res.xs, res.M2_eff)) < 1e-6


def test_profile_continuity_and_tangents():
    prof = build_profile([SpanProfile(9.0, 215, 35, 215, 0.5, 0.1, 0.1)])
    for a, b in zip(prof.segments[:-1], prof.segments[1:]):
        assert a.y(a.x1) == pytest.approx(b.y0, abs=1e-12)
        assert a.slope_end == pytest.approx(b.s0, abs=1e-12)
    assert prof.slope(0.0)[0] == pytest.approx(0.0)
    assert prof.slope(4.5)[0] == pytest.approx(0.0, abs=1e-12)
    # inflection point on the chord: x = 0.9 m, lambda = 0.9/4.5 = 0.2
    assert prof.y(0.9)[0] * 1000 == pytest.approx(215 - 0.2 * 180)


def test_cgs_mismatch_rejected():
    with pytest.raises(ValueError, match="CGS mismatch"):
        build_profile([SpanProfile(8, 125, 35, 215), SpanProfile(8, 200, 35, 125)])


def test_both_end_stressing_symmetric():
    d = load_model(EX / "two_span_beam_ec2.toml")
    res = analyse(d)
    assert res.sigma_eff[0] == pytest.approx(res.sigma_eff[-1], rel=1e-9)


def test_friction_requires_convention():
    with pytest.raises(ValueError):
        model_from_dict({"strand": {"type": "Y1860S7-15.7", "count": 1},
                         "friction": {"mu": 0.19, "wobble": 0.005, "convention": "XYZ"},
                         "concrete": {"fc": 30}, "section": {"b": 1000, "h": 250},
                         "spans": [{"length": 8, "cgs_left": 125, "cgs_low": 40, "cgs_right": 125}]})
