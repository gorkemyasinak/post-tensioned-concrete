"""Input parsing, geometry and pipeline smoke tests."""

from pathlib import Path

import numpy as np
import pytest

from ptconcrete import SpanProfile, analyse, build_profile, examples, load_model, tomlio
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


def test_aci_values_checked_against_the_code_text_are_flagged():
    """ACI 318-19 was compared with the code text; only the SI minimum precompression is open."""
    from ptconcrete.codes import aci318_19, ec2_2004

    values = {**aci318_19.stressing_limits(1860.0, 1674.0),
              **aci318_19.concrete_stress_limits(35.0, 25.0, "two-way slab"),
              "beam_tension": aci318_19.concrete_stress_limits(35.0, 25.0, "beam")["service_tension"]}
    assert all(v.verified for v in values.values())
    assert not aci318_19.min_precompression().verified          # 125 psi in the checked text, 0.9 MPa used
    # EN 1992-1-1:2004 was compared with its text as well; the tension value at transfer is the exception
    ec2 = {**ec2_2004.stressing_limits(1860.0, 1640.0), **ec2_2004.concrete_stress_limits(40.0, 30.0, 3.5, 2.9)}
    assert [k for k, v in ec2.items() if not v.verified] == ["transfer_tension"]
    assert ec2_2004.unbonded_stress_increase().verified and not ec2_2004.min_precompression().verified


def _simple_span(end_zone=None, code="ACI318-19"):
    d = {"project": {"title": "ss", "code": code, "member": "beam"},
         "section": {"type": "rectangle", "b": 400, "h": 700}, "concrete": {"fc": 40, "fci": 28},
         "strand": {"type": "Y1860S7-15.7", "count": 14},
         "stressing": {"end": "left", "sigma_jack": 0.75, "anchor_set": 6},
         "friction": {"convention": "ACI", "mu": 0.2, "wobble": 0.002},
         "long_term": {"method": "lump_sum", "loss": 150}, "loads": {"live": 5, "load_unit": "kN/m"},
         "spans": [{"length": 12, "cgs_left": 500, "cgs_low": 90, "cgs_right": 500, "infl_left": 0, "infl_right": 0}]}
    if end_zone is not None:
        d["stressing"]["end_zone"] = end_zone
    return d


def test_end_zone_uses_the_limits_for_ends_of_simply_supported_members():
    """ACI 318-19 Tables 24.5.3.1 / 24.5.3.2: 0.70 f'ci and 0.50 sqrt(f'ci) within the end zone only."""
    import math

    from ptconcrete import analyse
    from ptconcrete.model import model_from_dict

    plain = analyse(model_from_dict(_simple_span()))
    assert not any("simply supported end" in c.name for c in plain.checks)
    assert any("end zone length is 0" in n for n in plain.notes)

    res = analyse(model_from_dict(_simple_span(1.0)))
    ends = [c for c in res.checks if c.name.endswith("simply supported end")]
    inner = [c for c in res.checks if c.name.endswith("away from the ends")]
    assert ends and inner
    for c in ends:
        assert all(x <= 1.0 + 1e-6 or x >= 11.0 - 1e-6 for x in [float(c.location.split()[2])])
        assert c.limit == (0.70 * 28 if "compression" in c.name else 0.50 * math.sqrt(28))
    for c in inner:
        assert 1.0 < float(c.location.split()[2]) < 11.0
        assert c.limit == (0.60 * 28 if "compression" in c.name else 0.25 * math.sqrt(28))
    # the worst transfer compression of the whole member is covered by one of the two groups
    worst = max(abs(c.demand) for c in plain.checks if c.name.startswith("Transfer compression"))
    assert math.isclose(worst, max(abs(c.demand) for c in ends + inner if "compression" in c.name))


def test_end_zone_is_ignored_for_continuous_members_and_validated():
    import pytest

    from ptconcrete import analyse, examples, tomlio
    from ptconcrete.model import model_from_dict

    d = tomlio.loads(examples.text("flat_slab_strip_aci"))
    d["stressing"]["end_zone"] = 1.0
    res = analyse(model_from_dict(d))
    assert not any("simply supported end" in c.name for c in res.checks)
    assert any("end zone length is ignored" in n for n in res.notes)
    with pytest.raises(ValueError, match="end_zone"):
        model_from_dict(_simple_span(6.0))


def test_beam_with_stiffness_per_element_matches_closed_form():
    """Propped two-span beam, span 2 eight times stiffer: support moment from the three-moment equation."""
    import numpy as np

    from ptconcrete.analysis.beam import ContinuousBeam

    L, q, EI1, EI2, n = 6.0, 10.0, 1.0e5, 8.0e5, 60
    x = np.linspace(0, 2 * L, 2 * n + 1)
    EI = np.where(0.5 * (x[1:] + x[:-1]) < L, EI1, EI2)
    res = ContinuousBeam(x, [0.0, L, 2 * L], EI).solve(q=np.full(2 * n, q))
    # three-moment equation with M = 0 at the ends: 2 M (L/EI1 + L/EI2) = -q L^3/4 (1/EI1 + 1/EI2)
    expected = -q * L**2 / 8.0
    assert res.M[np.argmin(np.abs(res.x - L))] == pytest.approx(expected, rel=1e-9)
    prismatic = ContinuousBeam(x, [0.0, L, 2 * L], EI1).solve(q=np.full(2 * n, q))
    assert prismatic.M[np.argmin(np.abs(prismatic.x - L))] == pytest.approx(expected, rel=1e-9)
    # an unsymmetric load shows the effect of the stiffness ratio: load on span 1 only
    q1 = np.where(0.5 * (x[1:] + x[:-1]) < L, q, 0.0)
    m_var = ContinuousBeam(x, [0.0, L, 2 * L], EI).solve(q=q1).M[2 * n - 1]
    assert m_var == pytest.approx(-(q * L**3 / 4 / EI1) / (2 * (L / EI1 + L / EI2)), rel=1e-9)
    with pytest.raises(ValueError):
        ContinuousBeam(x, [0.0, L, 2 * L], EI[:-1])


def test_verification_suite_has_a_published_case_and_passes():
    from ptconcrete.verification import run_all

    results = run_all()
    assert all(r.passed for r in results) and len(results) == 25
    assert [r.id for r in results if r.reference_type == "published"] == ["V16", "V18"]


def _stepped(**span2):
    d = {"project": {"title": "stepped", "code": "ACI318-19", "member": "beam"},
         "section": {"type": "rectangle", "b": 500, "h": 600}, "concrete": {"fc": 40, "fci": 30},
         "strand": {"type": "Y1860S7-15.7", "count": 8},
         "stressing": {"end": "left", "sigma_jack": 0.75, "anchor_set": 6},
         "friction": {"convention": "ACI", "mu": 0.19, "wobble": 0.0015},
         "long_term": {"method": "lump_sum", "loss": 150}, "loads": {"live": 10, "load_unit": "kN/m"},
         "spans": [{"length": 10, "cgs_left": 300, "cgs_low": 100, "cgs_right": 150, "cgs_right_from": "top"},
                   {"length": 8, "h": 900, "cgs_left": 150, "cgs_left_from": "top", "cgs_low": 120, "cgs_right": 450}]}
    d["spans"][1].update(span2)
    return d


def test_section_per_span_layout_and_references():
    from ptconcrete.model import geometry_from_dict, model_from_dict

    layout, spans, refs = geometry_from_dict(_stepped())
    assert layout.soffit == (0.3, 0.0) and layout.top == pytest.approx((0.9, 0.9))      # tops flush
    assert spans[0].cgs_left == 600 and spans[0].cgs_low == 400                         # 300 mm soffit offset
    assert spans[0].cgs_right == spans[1].cgs_left == 750                               # 150 below the common top
    assert refs[0]["right"] == "top" and refs[1]["low"] == "bottom"
    assert layout.steps() == [(1, pytest.approx(-0.15))]
    # soffits flush: the same file needs the support height from the bottom
    d = _stepped()
    d["section"]["align"] = "bottom"
    with pytest.raises(ValueError, match="CGS mismatch at support 2.*measure both values from the bottom"):
        model_from_dict(d)
    d["spans"][0].update(cgs_right=450, cgs_right_from="bottom")
    d["spans"][1].update(cgs_left=450, cgs_left_from="bottom")
    assert model_from_dict(d).lay.soffit == (0.0, 0.0)
    # "above its own soffit" from both sides cannot describe one point where the depth changes
    bad = _stepped(cgs_left=450, cgs_left_from="bottom")
    bad["spans"][0].update(cgs_right=450, cgs_right_from="bottom")
    with pytest.raises(ValueError, match="measure both values from the top"):
        model_from_dict(bad)
    # everything from the top gives the same geometry as the mixed input
    top = _stepped(cgs_low=780, cgs_right=450, cgs_from="top")
    top["spans"][0].update(cgs_left=300, cgs_low=500, cgs_from="top")
    same = geometry_from_dict(top)[1]
    assert [(s.cgs_left, s.cgs_low, s.cgs_right) for s in same] == [(s.cgs_left, s.cgs_low, s.cgs_right) for s in spans]


def test_section_per_span_analysis_uses_the_local_section():
    import numpy as np

    from ptconcrete import analyse
    from ptconcrete.model import model_from_dict

    r = analyse(model_from_dict(_stepped()))
    i = int(np.argmin(np.abs(r.xs - 10.0)))
    P = float(np.interp(10.0, r.x, r.sigma_eff)) * r.model.Aps / 1000.0
    assert r.M1_eff[i + 1] - r.M1_eff[i] == pytest.approx(P * 0.15, rel=1e-9)      # jump P x shift of centroid
    assert r.steps[0]["moment"] == pytest.approx(P * 0.15, rel=1e-9) and r.steps[0]["support"] == 2
    assert [b["sw"] for b in r.span_balance] == pytest.approx([0.5 * 0.6 * 25, 0.5 * 0.9 * 25])
    # same moment from loads on both sides of the step, different stresses because the sections differ
    assert r.M_sw[i] == pytest.approx(r.M_sw[i + 1])
    st = r.stresses[1]
    assert abs(st.top_max[i] - st.top_max[i + 1]) > 0.5
    # a prismatic member given span by span is identical to the plain input
    plain = _stepped(h=600)
    plain["spans"][0].update(cgs_right=450, cgs_right_from="bottom")
    plain["spans"][1].update(cgs_left=450, cgs_left_from="bottom")
    a = analyse(model_from_dict(plain))
    del plain["spans"][1]["h"]
    b = analyse(model_from_dict(plain))
    assert a.model.lay.prismatic and np.array_equal(a.M2_eff, b.M2_eff) and not a.steps


def test_preview_of_a_stepped_member():
    from ptconcrete.gui.server import api_preview, api_run

    p = api_preview(_stepped())
    assert p["info"]["prismatic"] is False and p["info"]["depths_mm"] == [600.0, 900.0]
    assert p["info"]["steps_mm"] == [[2, pytest.approx(-150.0)]] and "<polygon" in p["svg"] and "150 (top)" in p["svg"]
    assert not p["info"]["warnings"]
    html = api_run(_stepped())["html"]
    assert "Changes of section" in html and "tops flush" in html


# ----------------------------------------------------------------------------- strength (ULS)
def _strength_model(**over):
    d = tomlio.loads(examples.text("flat_slab_strip_aci"))
    for key, val in over.items():
        d.setdefault(key, {}).update(val)
    return d


def test_examples_pass_every_code_check_with_their_reinforcement():
    for name in examples.names():
        r = analyse(model_from_dict(tomlio.loads(examples.text(name))))
        assert not [c.name for c in r.checks if c.status == "fail"], name
        kinds = {c.name.split(",")[0] for c in r.checks}
        assert {"Flexural strength", "One-way shear"} <= kinds, name


def test_reinforcement_input_is_validated_and_defaults_to_none():
    d = _strength_model()
    del d["reinforcement"]
    m = model_from_dict(d)
    assert m.reinforcement.bottom == [0.0] * 3 and m.reinforcement.top == [0.0] * 4 and not m.bonded
    assert m.reinforcement.fy == 420.0
    ec2 = tomlio.loads(examples.text("two_span_beam_ec2"))
    del ec2["reinforcement"]
    assert model_from_dict(ec2).reinforcement.fy == 500.0 and model_from_dict(ec2).bonded
    assert model_from_dict(_strength_model(reinforcement={"bottom": 800})).reinforcement.bottom == [800.0] * 3
    for bad in ({"bottom": [1, 2]}, {"top": [1, 2, 3]}, {"links": [-1, 0, 0]}, {"axis_top": 400}, {"cover": 30}):
        with pytest.raises(ValueError, match="reinforcement"):
            model_from_dict(_strength_model(reinforcement=bad))


def test_bars_raise_the_strength_and_missing_bars_fail_the_minimum():
    def checks(d):
        return {c.name: c for c in analyse(model_from_dict(d)).checks}
    with_bars = checks(_strength_model())
    none = _strength_model()
    del none["reinforcement"]
    without = checks(none)
    name = "Flexural strength, hogging, support S2"
    assert with_bars[name].ok and not without[name].ok
    assert with_bars[name].demand == pytest.approx(without[name].demand)        # same factored moment
    assert with_bars[name].limit > without[name].limit
    assert "bars for strength" in without[name].note
    low = without["Minimum bonded reinforcement, top, support S2"]
    assert low.kind == "min" and not low.ok and low.limit == pytest.approx(0.00075 * 8000 * 250)
    assert low.clause == "ACI 318-19 Table 8.6.2.3" and low.verified


def test_bonded_and_unbonded_tendons_use_different_rules():
    def names(d):
        return [c.name for c in analyse(model_from_dict(d)).checks]
    beam = tomlio.loads(examples.text("stepped_two_span_beam_aci"))
    assert any(n.startswith("Minimum bonded reinforcement") for n in names(beam))
    assert not any(n.startswith("Strength above cracking") for n in names(beam))
    beam["strand"]["bonded"] = True
    assert any(n.startswith("Strength above cracking (1.2 Mcr)") for n in names(beam))
    assert not any(n.startswith("Minimum bonded reinforcement") for n in names(beam))
    ec2 = tomlio.loads(examples.text("two_span_beam_ec2"))
    ec2["strand"]["bonded"] = False
    assert any(n.startswith("Strength above cracking (1.15 Mcr)") for n in names(ec2))


def test_shear_follows_from_the_moments_and_the_report_has_a_strength_tab():
    from ptconcrete.gui.server import api_run
    d = tomlio.loads(examples.text("two_span_beam_ec2"))
    r = analyse(model_from_dict(d))
    w = 1.35 * (r.span_balance[0]["sw"] + 15.0) + 1.5 * 20.0
    assert np.all(r.Vu_max >= r.Vu_min - 1e-9) and np.all(np.isfinite(r.Vu_max))
    # the largest shear lies between the simple-span value and the fixed-end value of a propped span
    assert 0.5 * w * 18.0 < np.abs(r.Vu_min).max() < 0.7 * w * 18.0
    assert np.all(r.strength["MRd_pos"] > 0) and np.all(r.strength["VRd"] > 0)
    out = api_run(d)
    assert 'id="tab-strength"' in out["html"] and "One-way shear" in out["html"]
    assert "≥ " in out["html"] and "≤ " in out["html"]                    # direction of every limit


def _bare(name):
    """Example without bars and links, to let the program say what it needs."""
    d = tomlio.loads(examples.text(name))
    n = len(d["spans"])
    d["reinforcement"].update(bottom=[0.0] * n, top=[0.0] * (n + 1), links=[0.0] * n)
    return d


def _with_required_bars(d):
    for q in analyse(model_from_dict(d)).strength["reinforcement"]:
        d["reinforcement"][q["face"]][int(q["region"].split()[-1].lstrip("S")) - 1] = q["required"]
    return d


def test_the_required_reinforcement_is_enough_and_less_is_not():
    ours = ("Flexural strength", "Minimum bonded reinforcement", "One-way shear", "Minimum shear reinforcement")
    for name in examples.names():
        d = _with_required_bars(_bare(name))
        r = analyse(model_from_dict(d))                       # the bars change d for shear: links come second
        for q in r.strength["shear"]:
            d["reinforcement"]["links"][q["span"] - 1] = q["links_total"]
        r = analyse(model_from_dict(d))
        assert not [c.name for c in r.checks if c.name.startswith(ours) and c.status != "pass"], name
        assert all(q["ok"] for q in r.strength["reinforcement"]), name
        # the curve along the member never asks for more than the table of its region
        u = r.strength
        assert np.nanmax(u["As_req_bot"]) <= max(d["reinforcement"]["bottom"]) + 1e-6
        assert np.nanmax(u["As_req_top"]) <= max(d["reinforcement"]["top"]) + 1e-6
        assert np.nanmax(u["links_req"]) <= max(d["reinforcement"]["links"]) + 1e-6
    d = _with_required_bars(_bare("two_span_beam_ec2"))
    strength = [q for q in analyse(model_from_dict(d)).strength["reinforcement"] if q["strength"] > 0]
    assert strength
    d["reinforcement"]["bottom"] = [0.97 * v for v in d["reinforcement"]["bottom"]]
    short = {c.name: c for c in analyse(model_from_dict(d)).checks}
    assert not short["Flexural strength, sagging, span 1"].ok
    assert "bars for strength" in short["Flexural strength, sagging, span 1"].note
    assert "links for strength" in short["One-way shear, span 1"].note


def test_the_support_zone_keeps_the_links_of_its_critical_section():
    r = analyse(model_from_dict(tomlio.loads(examples.text("two_span_beam_ec2"))))
    u = r.strength
    inside = ~u["outside"]
    assert inside.any() and np.all(np.isfinite(u["links_req"]))
    first = int(np.argmax(u["outside"]))                      # critical section next to the first support
    assert np.all(u["links_req"][:first] == u["links_req"][first])
    assert u["shear"][0]["links_req"] == pytest.approx(np.max(u["links_req"][r.xs <= 18.0]))
    assert np.all(u["links_min"] == pytest.approx(u["shear"][0]["links_min"]))    # beams: everywhere (EC2)


def test_a_section_that_is_too_small_is_reported_and_the_report_still_renders():
    from ptconcrete.gui.server import api_run
    d = tomlio.loads(examples.text("two_span_beam_ec2"))
    d["loads"]["live"] = 400.0
    n = len(d["spans"])
    d["reinforcement"].update(bottom=[0.0] * n, top=[0.0] * (n + 1), links=[0.0] * n)
    r = analyse(model_from_dict(d))
    u = r.strength
    assert np.isnan(u["As_req_top"]).any() and np.isnan(u["links_req"]).any()
    row = next(q for q in u["reinforcement"] if q["region"] == "support S2")
    assert row["required"] != row["required"] and not row["ok"]
    notes = {c.name: c.note for c in r.checks}
    assert "cannot be reached with bars alone" in notes["Flexural strength, hogging, support S2"]
    assert "too small for this shear" in notes["One-way shear, span 1"]
    html = api_run(d)["html"]
    assert "NaN" not in html and 'id="c-bars"' in html and 'id="c-links"' in html
    assert "Required longitudinal reinforcement" in html and "Required shear reinforcement" in html


def test_the_resultant_reinforcement_names_what_governs():
    from ptconcrete.gui.server import api_run
    d = tomlio.loads(examples.text("two_span_beam_ec2"))
    u = analyse(model_from_dict(d)).strength
    rows = {q["region"]: q for q in u["reinforcement"]}
    assert rows["span 1"]["governs"] == "strength" and rows["support S2"]["governs"] == "minimum"
    assert rows["support S2"]["min_text"] == "0.182 % bt·d"
    assert rows["support S2"]["rho"] == pytest.approx(100 * rows["support S2"]["required"] / (500 * 850))
    for face in ("bot", "top"):
        res, gov = u["As_res_" + face], u["governs_" + face]
        parts = np.maximum(u["As_req_" + face], u["As_min_" + face])
        assert res == pytest.approx(parts)                    # no cracking rule here: bonded tendons, EC2
        assert set(np.unique(gov)) <= {0, 1, 3}
        assert np.all((gov == 1) == ((u["As_req_" + face] >= u["As_min_" + face]) & (res > 0)))
        assert np.all((gov == 0) == (res == 0))
    # the largest resultant of a region is the required area of the table
    assert np.max(u["As_res_top"]) == pytest.approx(rows["support S2"]["required"])
    assert np.max(u["As_res_bot"]) == pytest.approx(rows["span 1"]["required"])
    html = api_run(d)["html"]
    assert 'id="c-rebar"' in html and "governed by strength" in html and "min. 0.182 % bt·d" in html
    slab = analyse(model_from_dict(tomlio.loads(examples.text("flat_slab_strip_aci")))).strength
    ends = {q["region"]: q for q in slab["reinforcement"]}
    assert ends["support S1"]["min_text"] == "0.075 % Acf" and not ends["support S1"]["drawn"]
    assert ends["span 2"]["min_text"] == "not required" and ends["span 2"]["governs"] == "-"
    bonded = tomlio.loads(examples.text("stepped_two_span_beam_aci"))
    bonded["strand"]["bonded"] = True
    u = analyse(model_from_dict(bonded)).strength
    assert any(q["crack"] is not None for q in u["reinforcement"])
    assert {q["governs"] for q in u["reinforcement"]} <= {"strength", "cracking rule", "-"}
    assert "c-rebar" in api_run(bonded)["html"]
