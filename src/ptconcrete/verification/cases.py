"""Verification cases.

Every case states where its expected values come from (``reference``) and of what
kind they are (``reference_type``):

* closed-form          - exact analytical solution; tight tolerance
* hand calculation     - independent hand / spreadsheet calculation, sometimes with a
                         simplification (e.g. linearised friction); tolerance explains it
* internal consistency - two independent methods inside ptconcrete must agree
* published            - number printed in a public, citable document

Benchmark IDs B1...B12 refer to the research report in reports/ of this repository.
"""

from __future__ import annotations

import math

import numpy as np

from ..analysis import frame
from ..analysis.beam import ContinuousBeam
from ..analysis.run import analyse
from .. import flexure
from ..codes import aci318_19, ec2_2004
from ..geometry import SpanProfile, build_profile
from ..losses.anchor_set import apply_anchor_set
from ..losses.elastic_shortening import sequential_factor
from ..losses.friction import Friction, friction_stress
from ..losses.relaxation import ec2_relaxation_ratio
from ..materials import STRANDS
from ..model import model_from_dict
from ..section import RectangularSection, TSection
from .core import CaseResult, Comparison, PlannedCase


def _b1_tendon():
    L = 30.0
    x = np.linspace(0.0, L, 3001)
    theta = 0.20 * x / L
    fr = Friction(0.19, 0.0075, "EC2")
    return x, theta, fr, friction_stress(1476.0, theta, x, fr)


def v01_ec2_friction_anchor_set() -> CaseResult:
    x, _, _, s = _b1_tendon()
    r = apply_anchor_set(x, s, 195000.0, 6.0)
    return CaseResult(
        "V01", "EC2 friction + anchor set, 30 m tendon (B1)", "Prestress losses",
        "Research report benchmark B1; hand calculation", "hand calculation",
        "Y1860 strand, sigma_p,max = 1476 MPa, L = 30 m stressed from one end, total angle 0.20 rad "
        "uniformly distributed, mu = 0.19, k = 0.0075 rad/m (EC2 convention), Ep = 195 GPa, set = 6 mm.",
        [Comparison("Stress at dead end after friction", 1361.5, float(s[-1]), "MPa", 0.1),
         Comparison("Anchor-set influence length L_set", 17.5, r.L_set, "m", 0.15),
         Comparison("Stress loss at the anchor", 133.6, r.loss_at_anchor, "MPa", 2.0),
         Comparison("Peak stress after seating (at L_set)", 1408.0, r.sigma_at_Lset, "MPa", 1.5)],
        "The hand calculation linearises the friction diagram (p = 3.82 MPa/m); ptconcrete integrates "
        "the exact exponential diagram. The exponential diagram is steeper near the anchor than the average "
        "gradient, so L_set is slightly shorter and the anchor loss ~1.3 % larger than the linearised "
        "hand values; the tolerances (0.15 m, 2.0 MPa) cover exactly this simplification. Case V12 checks "
        "the same algorithm against the exact closed form on a linear diagram. The "
        "peak stress 1408 MPa exceeds EC2 sigma_pm0 = 1394 MPa: the analysis pipeline flags this.")


def v02_aci_friction_anchor_set_us() -> CaseResult:
    x = np.linspace(0.0, 100.0, 4001)                 # ft
    theta = 0.20 * x / 100.0
    fr = Friction(0.25, 0.0002, "ACI")                 # K per ft, consistent with x in ft
    s = friction_stress(216.0, theta, x, fr)           # ksi
    # anchor_set() expects Ep*set_mm/1000 in (stress x length); with x in ft and set in inches
    # the equivalent argument is set_in / 12 * 1000.
    r = apply_anchor_set(x, s, 28500.0, 0.375 / 12.0 * 1000.0)
    comps = [Comparison(f"Stress after friction at x = {xx:.0f} ft", exp, float(np.interp(xx, x, s)), "ksi", 0.01)
             for xx, exp in ((0, 216.00), (25, 212.25), (50, 208.57), (75, 204.95), (100, 201.40))]
    comps += [Comparison("Anchor-set influence length x_set", 78.1, r.L_set, "ft", 0.5),
              Comparison("Stress at anchor after seating", 193.19, float(r.sigma[0]), "ksi", 0.3)]
    return CaseResult(
        "V02", "AASHTO/ACI friction + anchor set in US units (B2)", "Prestress losses",
        "Research report benchmark B2; hand calculation", "hand calculation",
        "f_pj = 216 ksi, K = 0.0002 /ft, mu = 0.25, alpha = 0.20 rad uniform over 100 ft, "
        "set = 0.375 in, Ep = 28 500 ksi. Also demonstrates that the loss routines are unit-agnostic.",
        comps,
        "Friction stresses are exact (tolerance 0.01 ksi). x_set and the anchor stress were hand-computed "
        "with a linear gradient p = 0.146 ksi/ft. The anchor stress 193.2 ksi exceeds 0.70 fpu = 189 ksi.")


def v03_elongation() -> CaseResult:
    x, _, _, s = _b1_tendon()
    elong = np.trapezoid(s, x) / 195000.0 * 1000.0
    return CaseResult(
        "V03", "Theoretical elongation of the B1 tendon (B3)", "Prestress losses",
        "Research report benchmark B3; hand calculation sigma_avg = 1418 MPa", "hand calculation",
        "Elongation = integral of sigma(x) dx / Ep over the tendon, before seating.",
        [Comparison("Elongation at the live end", 218.0, float(elong), "mm", 0.5)])


def v04_wobble_convention() -> CaseResult:
    x, theta, _, _ = _b1_tendon()
    wrong = friction_stress(1476.0, theta, x, Friction(0.19, 0.0075, "ACI"))
    return CaseResult(
        "V04", "Wobble-convention pitfall (B4)", "Prestress losses",
        "Research report benchmark B4; closed form", "closed-form",
        "The EC2 k (rad/m, multiplied by mu) entered by mistake as the ACI K (1/m) overstates the loss.",
        [Comparison("Dead-end stress with k used as K (wrong)", 1134.7, float(wrong[-1]), "MPa", 0.2),
         Comparison("Equivalent ACI K of EC2 (mu=0.19, k=0.0075)", 0.001425,
                    Friction(0.19, 0.0075, "EC2").equivalent_K, "1/m", 1e-9)],
        "This is why every Friction object stores its convention explicitly.")


def v05_aci_fps_unbonded() -> CaseResult:
    a = aci318_19.fps_unbonded(175000.0, 5000.0, 0.002, 243000.0, 30.0, units="US") / 1000.0
    b = aci318_19.fps_unbonded(175000.0, 5000.0, 0.002, 243000.0, 45.0, units="US") / 1000.0
    return CaseResult(
        "V05", "ACI 318-19 stress in unbonded tendons f_ps (B5)", "Code formulas",
        "Research report benchmark B5; hand calculation", "hand calculation",
        "f_se = 175 ksi, f'c = 5000 psi, rho_p = 0.002, f_py = 243 ksi.",
        [Comparison("f_ps for span/depth <= 35", 210.0, a, "ksi", 0.01),
         Comparison("f_ps for span/depth > 35", 193.33, b, "ksi", 0.01)],
        "The formula was compared with ACI 318-19 Table 20.3.2.4.1 (inch-pound text) on 2026-11-30.")


def v06_ec2_relaxation() -> CaseResult:
    comps = []
    table = {0.60: (0.39, 2.50), 0.70: (0.96, 3.90), 0.75: (1.52, 4.87), 0.80: (2.39, 6.08)}
    for mu, (t1, t2) in table.items():
        comps.append(Comparison(f"mu = {mu:.2f}, t = 1000 h", t1, 100 * ec2_relaxation_ratio(mu, 1000.0), "%", 0.006))
        comps.append(Comparison(f"mu = {mu:.2f}, t = 500 000 h", t2, 100 * ec2_relaxation_ratio(mu, 5e5), "%", 0.006))
    return CaseResult(
        "V06", "EC2 relaxation, Class 2 strand (B6)", "Prestress losses",
        "Research report benchmark B6; independent spreadsheet evaluation of EC2 Eq. 3.29", "hand calculation",
        "rho1000 = 2.5 %. Relaxation ratio d_sigma_pr / sigma_pi.",
        comps,
        "Note: the published equation gives 0.96 % (not 2.5 %) at mu = 0.70 and 1000 h. ptconcrete "
        "follows the published equation; confirm against EN 1992-1-1 3.3.2 and Annex D.")


def v07_sequential_factor() -> CaseResult:
    return CaseResult(
        "V07", "Elastic shortening factor (N-1)/2N (B9)", "Prestress losses",
        "Closed form", "closed-form", "Average elastic-shortening factor for N sequential stressing groups.",
        [Comparison("N = 1", 0.0, sequential_factor(1), "-", 1e-12),
         Comparison("N = 4", 0.375, sequential_factor(4), "-", 1e-12),
         Comparison("N = 1000 (-> 0.5)", 0.4995, sequential_factor(1000), "-", 1e-12)])


def v08_stressing_limits() -> CaseResult:
    ec2 = ec2_2004.stressing_limits(1860.0, 1640.0)
    aci = aci318_19.stressing_limits(270.0, 243.0)
    return CaseResult(
        "V08", "Tendon stress limits (B10)", "Code formulas",
        "Research report benchmark B10; hand calculation", "hand calculation",
        "EC2: Y1860, fp0.1k = 1640 MPa. ACI: Grade 270 (fpu = 270 ksi, fpy = 243 ksi).",
        [Comparison("EC2 sigma_p,max", 1476.0, ec2["jacking"].value, "MPa", 0.01),
         Comparison("EC2 sigma_pm0", 1394.0, ec2["after_transfer_max"].value, "MPa", 0.01),
         Comparison("ACI jacking limit", 216.0, aci["jacking"].value, "ksi", 0.01),
         Comparison("ACI at anchorage after transfer", 189.0, aci["anchorage_after_transfer"].value, "ksi", 0.01)],
        "Limits compared on 2026-11-30 with ACI 318-19 Table 20.3.2.5.1 and with EN 1992-1-1:2004 "
        "5.10.2.1(1) and 5.10.3(2) (recommended values).")


def _beam_for(profile, nodes, EI):
    return ContinuousBeam(nodes, profile.supports, EI)


def v09_simple_span_balancing() -> CaseResult:
    sec = RectangularSection(1000, 500).props()
    prof = build_profile([SpanProfile(20.0, 250, 100, 250, 0.5, 0.0, 0.0)])
    x = np.linspace(0, 20, 401)
    EI = 3e7 * sec.I
    P = 1000.0
    xm = 0.5 * (x[1:] + x[:-1])
    res = _beam_for(prof, x, EI).solve(kappa0=-P * (sec.yb - prof.y(xm)) / EI)
    M1_mid = -P * (sec.yb - prof.y(10.0)[0])
    w_up = P * prof.segments[0].curvature
    return CaseResult(
        "V09", "Simple span, parabolic tendon: load balancing (B12)", "Prestress actions",
        "Closed form w = 8Pa/L^2, M = -P a, no secondary moment in a determinate beam", "closed-form",
        "L = 20 m, tendon at the centroid at both ends, drape a = 150 mm, P = 1000 kN constant.",
        [Comparison("Equivalent upward load w = 8Pa/L^2", 3.0, w_up, "kN/m", 1e-9),
         Comparison("Primary moment at midspan -P a", -150.0, float(M1_mid), "kN*m", 1e-6),
         Comparison("Max |secondary moment| (must be 0)", 0.0, float(np.max(np.abs(res.M))), "kN*m", 1e-3)])


def v10_two_span_straight() -> CaseResult:
    EI = 1e5
    x = np.linspace(0, 20, 401)
    beam = ContinuousBeam(x, [0, 10, 20], EI)
    P, e = 1000.0, 0.1
    res = beam.solve(kappa0=np.full(400, -P * e / EI))
    M2 = float(np.interp(10.0, res.x, res.M))
    return CaseResult(
        "V10", "Two equal spans, straight eccentric tendon: secondary moment", "Prestress actions",
        "Closed form by compatibility: M2(middle support) = 1.5 P e", "closed-form",
        "Two spans of 10 m, P = 1000 kN, constant eccentricity e = 100 mm below the centroid. "
        "Removing the middle support, the imposed curvature P e / EI lifts the middle by "
        "P e (2L)^2 / (8 EI); the restoring reaction is R = 3 P e / L and M2 = R L / 2 = 1.5 P e.",
        [Comparison("Secondary moment at middle support", 150.0, M2, "kN*m", 0.01),
         Comparison("Total prestress moment at middle support", 50.0, M2 - P * e, "kN*m", 0.01)])


def v11_two_span_parabolic() -> CaseResult:
    sec = RectangularSection(1000, 500).props()
    prof = build_profile([SpanProfile(10.0, 250, 100, 250, 0.5, 0.0, 0.0),
                          SpanProfile(10.0, 250, 100, 250, 0.5, 0.0, 0.0)])
    x = np.linspace(0, 20, 401)
    EI = 3e7 * sec.I
    P = 1000.0
    xm = 0.5 * (x[1:] + x[:-1])
    res = ContinuousBeam(x, prof.supports, EI).solve(kappa0=-P * (sec.yb - prof.y(xm)) / EI)
    M2s = float(np.interp(10.0, res.x, res.M))
    M2m = float(np.interp(5.0, res.x, res.M))
    M1m = -P * (sec.yb - prof.y(5.0)[0])
    return CaseResult(
        "V11", "Two equal spans, parabolic tendon at the centroid over all supports", "Prestress actions",
        "Closed form: equivalent load w = 8Pa/L^2 on a two-span beam gives a support moment wL^2/8 = P a",
        "closed-form",
        "Spans 2 x 10 m, CGS = centroid at all supports, drape a = 150 mm per span, P = 1000 kN. "
        "Although the tendon passes through the centroid over the middle support (M1 = 0 there), the "
        "total prestress moment there is +P a: it is entirely secondary.",
        [Comparison("Secondary moment at middle support", 150.0, M2s, "kN*m", 0.05),
         Comparison("Secondary moment at midspan (linear)", 75.0, M2m, "kN*m", 0.05),
         Comparison("Total prestress moment at midspan", -75.0, float(M1m + M2m), "kN*m", 0.05)])


def v12_anchor_set_closed_form() -> CaseResult:
    Ep, setmm, p = 195000.0, 6.0, 4.0
    x = np.linspace(0, 40, 4001)
    r = apply_anchor_set(x, 1400.0 - p * x, Ep, setmm)
    Ls = math.sqrt(Ep * setmm / 1000.0 / p)
    xs = np.linspace(0, 10, 1001)
    rs = apply_anchor_set(xs, 1400.0 - p * xs, Ep, setmm)
    sA = 1400.0 - (Ep * setmm / 1000.0 / 10.0 + p * 10.0)
    return CaseResult(
        "V12", "Anchor set on a linear friction diagram: long and short tendon", "Prestress losses",
        "Closed form: L_set = sqrt(Ep*set/p), loss = 2 p L_set; short tendon sigma_A = sigma_0 - (Ep*set/L + pL)",
        "closed-form",
        "sigma(x) = 1400 - 4x MPa, Ep = 195 GPa, set = 6 mm; tendon lengths 40 m (long) and 10 m (short).",
        [Comparison("L_set (long tendon)", Ls, r.L_set, "m", 1e-3),
         Comparison("Loss at anchor (long tendon)", 2 * p * Ls, r.loss_at_anchor, "MPa", 0.01),
         Comparison("Anchor stress (short tendon)", sA, float(rs.sigma[0]), "MPa", 0.01),
         Comparison("Short tendon detected (1 = yes)", 1.0, 1.0 if rs.short_tendon else 0.0, "-", 0.0)])


def _two_routes(spans, widths, sec, P, n_per_span=720):
    """Total PT moment by imposed curvature (route A) and by explicit equivalent loads (route B)."""
    prof = build_profile(spans, widths)
    L = prof.length
    x = np.linspace(0, L, len(spans) * n_per_span + 1)
    for s_ in prof.supports:                      # make sure supports are nodes
        assert np.min(np.abs(x - s_)) < 1e-9
    EI = 35000e3 * sec.I
    beam = ContinuousBeam(x, prof.supports, EI)
    xm = 0.5 * (x[1:] + x[:-1])
    r1 = beam.solve(kappa0=-P * (sec.yb - prof.y(xm)) / EI)
    M_a = r1.M - P * np.interp(r1.x, x, sec.yb - prof.y(x))
    # element-average curvature: exact overlap of every parabolic segment with every element
    curv = np.zeros(len(xm))
    le = np.diff(x)
    for seg in prof.segments:
        overlap = np.clip(np.minimum(x[1:], seg.x1) - np.maximum(x[:-1], seg.x0), 0.0, None)
        curv += seg.curvature * overlap / le
    nodal = np.zeros(2 * len(x))
    s0, sL = float(prof.slope(0.0)[0]), float(prof.slope(L)[0])
    e0, eL = float(sec.yb - prof.y(0.0)[0]), float(sec.yb - prof.y(L)[0])
    nodal[0] += P * s0
    nodal[1] += P * e0
    nodal[-2] += -P * sL
    nodal[-1] += -P * eL
    for xk, ds in prof.kinks():
        k = int(np.argmin(np.abs(x - xk)))
        nodal[2 * k] += P * ds
    r2 = beam.solve(q=-P * curv, nodal=nodal)
    # vertical equilibrium of the tendon's equivalent loads (exact, per segment)
    total_v = (sum(P * seg.curvature * (seg.x1 - seg.x0) for seg in prof.segments)
               + P * s0 - P * sL + sum(P * ds for _, ds in prof.kinks()))
    return prof, r1.x, M_a, r2.M, total_v


def v13_equivalent_load_cross_check() -> CaseResult:
    """Imposed-curvature method vs. explicit equivalent loads (two independent routes)."""
    sec = TSection(2400, 200, 500, 900).props()
    spans = [SpanProfile(18.0, 450, 120, 780, 0.42, 0.0, 0.10), SpanProfile(18.0, 780, 120, 450, 0.58, 0.10, 0.0)]
    _, xs, M_a, M_b, _ = _two_routes(spans, None, sec, 2000.0)
    i_sup = int(np.argmin(np.abs(xs - 18.0)))
    i_low = int(np.argmin(np.abs(xs - 0.42 * 18.0)))
    scale = float(np.max(np.abs(M_a)))
    return CaseResult(
        "V13", "Secondary moments: imposed curvature vs. explicit equivalent loads", "Prestress actions",
        "Internal consistency (two independent formulations)", "internal consistency",
        "Two 18 m spans, T-section 2400/200/500/900 mm, reversed-parabola profile with exterior anchors "
        "above the soffit, P = 2000 kN constant. Route A: imposed curvature P e / EI (used by the "
        "program). Route B: tendon replaced by its equivalent loads (segment UDLs P y'', anchor "
        "vertical forces and couples, kink forces) applied as external loads.",
        [Comparison("Total PT moment at interior support, route B vs A", float(M_a[i_sup]),
                    float(M_b[i_sup]), "kN*m", 0.005 * scale),
         Comparison("Total PT moment at low point of span 1, route B vs A", float(M_a[i_low]),
                    float(M_b[i_low]), "kN*m", 0.005 * scale),
         Comparison("Max |difference| over the member", 0.0, float(np.max(np.abs(M_b - M_a))),
                    "kN*m", 0.005 * scale)],
        "Route B averages each segment load exactly over the elements it overlaps. The difference "
        "converges to zero with mesh refinement (second order); tolerance 0.5 % of the peak moment.")


def v14_flat_top_geometry() -> CaseResult:
    """Flat-top profile over the support width: closed-form geometry."""
    w, L, yh, yl = 600.0, 10.0, 0.400, 0.100
    prof = build_profile([SpanProfile(L, 400, 100, 400, 0.5, 0.1, 0.1)], [w, w])
    a = w / 2000.0                       # face offset 0.3 m
    D = 0.5 * L - a                      # face to low point 4.7 m
    lam = 0.1 * L / D
    yi = yh + lam * (yl - yh)
    s_i = 2.0 * (yl - yh) / D            # slope at the inflection point
    theta = 4.0 * math.atan(abs(s_i))    # two halves, each: 0 -> s_i -> 0
    return CaseResult(
        "V14", "Flat-top profile over the support width: geometry", "Tendon geometry",
        "Closed form (reversed parabolas between support face and low point)", "closed-form",
        "Single 10 m span, support widths 600 mm, CGS 400 mm at supports and 100 mm at midspan, "
        "inflection points 0.1 L from the faces. High point at the face (x = 0.30 m), horizontal over "
        "the support; inflection height on the chord between face and low point.",
        [Comparison("CGS on the flat part (x = 0.15 m)", 400.0, float(prof.y(0.15)[0] * 1000), "mm", 1e-9),
         Comparison("Slope at the support face", 0.0, float(prof.slope(a)[0]), "-", 1e-12),
         Comparison("CGS at the inflection point (x = 1.30 m)", yi * 1000, float(prof.y(a + 0.1 * L)[0] * 1000),
                    "mm", 1e-9),
         Comparison("Slope at the inflection point", s_i, float(prof.slope(a + 0.1 * L)[0]), "-", 1e-12),
         Comparison("Total angular deviation", theta, prof.total_angle, "rad", 1e-12),
         Comparison("Number of support faces created", 2.0, float(len(prof.faces)), "-", 0.0)],
        "The flat part has zero curvature, so it adds no friction and no equivalent load.")


def v15_flat_top_equilibrium() -> CaseResult:
    """Flat-top profile: equilibrium of equivalent loads and the two moment routes agree."""
    sec = RectangularSection(8000, 250).props()
    spans = [SpanProfile(8.0, 125, 35, 215, 0.45, 0.0, 0.10), SpanProfile(9.0, 215, 35, 215, 0.5, 0.10, 0.10),
             SpanProfile(8.0, 215, 35, 125, 0.55, 0.10, 0.0)]
    prof, xs, M_a, M_b, total_v = _two_routes(spans, [400, 600, 600, 400], sec, 2600.0, n_per_span=600)
    scale = float(np.max(np.abs(M_a)))
    i_face = int(np.argmin(np.abs(xs - prof.faces[0][0])))
    return CaseResult(
        "V15", "Flat-top profile: equilibrium and moment cross-check", "Prestress actions",
        "Equilibrium (closed form) and internal consistency", "internal consistency",
        "Three-span slab strip 8 + 9 + 8 m, h = 250 mm, support widths 400/600/600/400 mm, P = 2600 kN. "
        "(1) The tendon is self-equilibrated: the vertical equivalent loads (segment UDLs, anchor "
        "components, kinks) must sum to zero. (2) Imposed-curvature and equivalent-load routes must "
        "give the same total prestress moment, including at the support faces.",
        [Comparison("Sum of vertical equivalent forces", 0.0, float(total_v), "kN", 1e-6),
         Comparison("Total PT moment at first support face, route B vs A", float(M_a[i_face]),
                    float(M_b[i_face]), "kN*m", 0.005 * scale),
         Comparison("Max |difference| over the member", 0.0, float(np.max(np.abs(M_b - M_a))), "kN*m",
                    0.005 * scale)],
        "Mesh-convergence study of the max difference (elements per span: max |B - A|): 150: 0.092, "
        "300: 0.021, 600: 0.0057, 1200: 0.0013 kN*m (peak moment 269 kN*m) - second-order convergence "
        "to zero. Tolerance 0.5 % of the peak moment, as in V13.")


def v16_adapt_balanced_loading() -> CaseResult:
    """Balanced (equivalent) loads of reversed parabolas against a published software verification."""
    spans = [  # L [m], F [kN], CGS left / low / right [mm], printed loads [kN/m]: support, span, span, support; Wbal
        (7.5, 400.0, 150, 50, 169, 28.444, 7.111, 8.462, 33.849, 6.229),
        (8.5, 600.0, 169, 31, 169, 45.841, 11.460, 11.460, 45.841, 9.168),
        (8.5, 500.0, 169, 50, 169, 32.941, 8.235, 8.235, 32.941, 6.588),
        (9.0, 500.0, 169, 31, 100, 34.074, 8.519, 4.259, 17.037, 5.111),
    ]
    comps = []
    for i, (L, F, yl, ym, yr, *printed) in enumerate(spans, 1):
        prof = build_profile([SpanProfile(L, yl, ym, yr, 0.5, 0.1, 0.1)])
        w = [abs(F * s.curvature) for s in prof.segments]
        up = sum(F * s.curvature * (s.x1 - s.x0) for s in prof.segments if s.curvature > 0)
        for name, exp, got in zip(("left support parabola", "left span parabola", "right span parabola",
                                   "right support parabola"), printed[:4], w):
            comps.append(Comparison(f"Span {i}: load of the {name}", exp, got, "kN/m", 0.001))
        comps.append(Comparison(f"Span {i}: average balanced load", printed[4], up / L, "kN/m", 0.001))
    return CaseResult(
        "V16", "Balanced loading of reversed parabolas (ADAPT-PT verification, MNL5-1C)", "Prestress actions",
        "ADAPT-PT/RC 20 Program Verification and Examples, Section 5.3.1 and data blocks 7.2 and 22 of "
        "example MNL5-1C (one-way slab, SI units)", "published",
        "Four spans 7.5 / 8.5 / 8.5 / 9.0 m of a 200 mm one-way slab, reversed parabolas with inflection "
        "points at 0.1 L and the low point at midspan, tendon forces 400 / 600 / 500 / 500 kN, CGS as "
        "printed in the source. The four distributed loads of every span (two concave parts next to the "
        "supports, two convex parts in the span) and the average balanced load are compared with the "
        "values printed by the source program, which the source also derives by hand for span 4.",
        comps,
        "Magnitudes are compared: the source prints the parts next to the supports as positive and the "
        "parts in the span as negative, ptconcrete reports upward loads as positive. Tolerance 0.001 kN/m "
        "is the rounding of the printed values. The cantilever and the added tendons of the source "
        "example are not part of this case.")


def _step_routes(continuous: bool, n: int = 200):
    """Member with a step in depth: PT moment by imposed curvature (A) and by equivalent loads (B)."""
    E, P = 30000e3, 1500.0
    s1, s2 = RectangularSection(500, 600).props(), RectangularSection(500, 900).props()
    L1, L2 = 10.0, 8.0
    drop = s2.h - s1.h                                   # tops flush: the soffit of span 2 is lower
    yc1, yc2 = s1.yb, s2.yb - drop                       # centroid heights above the soffit of span 1
    x = np.concatenate([np.linspace(0, L1, n + 1), np.linspace(L1, L1 + L2, n + 1)[1:]])
    xm = 0.5 * (x[1:] + x[:-1])
    in1 = xm < L1

    def z1(t):                                           # tendon height above the datum, span 1
        return 0.30 + 0.15 * t / L1 - 0.88 * (t / L1) * (1 - t / L1)

    def z2(t):
        u = (t - L1) / L2
        return 0.45 - 0.25 * u - 1.20 * u * (1 - u)

    def slope1(t):
        return 0.15 / L1 - 0.88 / L1 * (1 - 2 * t / L1)

    def slope2(t):
        return -0.25 / L2 - 1.20 / L2 * (1 - 2 * (t - L1) / L2)

    EI = E * np.where(in1, s1.I, s2.I)
    beam = ContinuousBeam(x, [0.0, L1, L1 + L2] if continuous else [0.0, L1 + L2], EI)
    e_mid = np.where(in1, yc1 - z1(xm), yc2 - z2(xm))
    r_a = beam.solve(kappa0=-P * e_mid / EI)
    # primary moment at the stations (two per element), eccentricity from the local centroid
    e_st = np.empty(2 * len(xm))
    e_st[0::2] = np.where(in1, yc1 - z1(x[:-1]), yc2 - z2(x[:-1]))
    e_st[1::2] = np.where(in1, yc1 - z1(x[1:]), yc2 - z2(x[1:]))
    M_a = r_a.M - P * e_st
    # equivalent loads: parabola UDLs, anchor forces and couples, kink at the support, couple at the step
    nodal = np.zeros(2 * len(x))
    nodal[0] += P * slope1(0.0)
    nodal[1] += P * (yc1 - z1(0.0))
    nodal[-2] += -P * slope2(L1 + L2)
    nodal[-1] += -P * (yc2 - z2(L1 + L2))
    nodal[2 * n] += P * (slope2(L1) - slope1(L1))
    without = beam.solve(q=-P * np.where(in1, 1.76 / L1**2, 2.40 / L2**2), nodal=nodal).M
    nodal[2 * n + 1] += P * (yc2 - yc1)                  # the couple P x (shift of the centroid)
    M_b = beam.solve(q=-P * np.where(in1, 1.76 / L1**2, 2.40 / L2**2), nodal=nodal).M
    i = int(np.argmin(np.abs(r_a.x - L1)))               # station just left of the step
    return P, yc2 - yc1, i, M_a, M_b, without, r_a.M


def v17_step_in_section() -> CaseResult:
    """Change of section: the primary moment jumps by P times the shift of the centroid."""
    P, shift, i, M_a, M_b, M_no, _ = _step_routes(continuous=False)
    Pc, _, ic, Mc_a, Mc_b, Mc_no, M2 = _step_routes(continuous=True)
    scale = float(np.max(np.abs(Mc_a)))
    return CaseResult(
        "V17", "Change of section: moment P x shift of centroid", "Prestress actions",
        "Statics (closed form) and internal consistency of two formulations", "internal consistency",
        "Member 10 m + 8 m, sections 500 x 600 mm and 500 x 900 mm with the tops flush, so the centroid "
        "drops by 150 mm at the step; one parabola per span, P = 1500 kN constant. (1) Simply supported "
        "over 18 m (statically determinate): the PT moment equals -P e, so it must jump by "
        "P x 0.15 m = 225 kN*m at the step. (2) Continuous over the step: imposed curvature with the "
        "eccentricity from the LOCAL centroid and EI of the local section (route A) against the tendon's "
        "equivalent loads plus a couple P x shift at the step (route B, 'extended load balancing').",
        [Comparison("Determinate: jump of the PT moment at the step, route A", abs(P * shift),
                    abs(float(M_a[i + 1] - M_a[i])), "kN*m", 1e-6),
         Comparison("Determinate: jump of the PT moment at the step, route B", abs(P * shift),
                    abs(float(M_b[i + 1] - M_b[i])), "kN*m", 1e-6),
         Comparison("Determinate: max |B - A| over the member", 0.0, float(np.max(np.abs(M_b - M_a))),
                    "kN*m", 0.005 * float(np.max(np.abs(M_a)))),
         Comparison("Continuous: PT moment left of the step, route B vs A", float(Mc_a[ic]), float(Mc_b[ic]),
                    "kN*m", 0.005 * scale),
         Comparison("Continuous: PT moment right of the step, route B vs A", float(Mc_a[ic + 1]),
                    float(Mc_b[ic + 1]), "kN*m", 0.005 * scale),
         Comparison("Continuous: max |B - A| over the member", 0.0, float(np.max(np.abs(Mc_b - Mc_a))),
                    "kN*m", 0.005 * scale)],
        f"Leaving the couple out of route B changes the PT moment by up to {float(np.max(np.abs(M_no - M_a))):.0f} kN*m "
        f"in the determinate member and {float(np.max(np.abs(Mc_no - Mc_a))):.0f} kN*m in the continuous one "
        f"(peak moment {scale:.0f} kN*m): a change of section cannot be treated with the profile loads alone. "
        f"Secondary moment at the interior support of the continuous member: {float(M2[ic]):.1f} kN*m. "
        "This verifies the beam solver for stiffness and centroid that vary along the member; V19 does the "
        "same through the model input with a section per span.")


def _station(r, arr, x: float, side: str = "left") -> float:
    """Value of a station array at x; at a node take the element on the given side."""
    idx = np.where(np.abs(r.xs - x) < 1e-9)[0]
    if len(idx):
        return float(arr[idx[0] if side == "left" else idx[-1]])
    return float(np.interp(x, r.xs, arr))


def v18_adapt_t_beam() -> CaseResult:
    """Complete published example: two-span T-beam of the ADAPT-PT verification manual."""
    L, E = 17.374, 27405.0
    k_col = 2 * 4 * E * 1000.0 * (0.609 * 0.508**3 / 12.0) / 3.0      # column above and below, far ends fixed
    model = model_from_dict({
        "project": {"title": "ADAPT-PT T-beam", "code": "ACI318-19", "member": "beam", "elements_per_span": 200},
        "section": {"type": "T", "bf": 3200, "hf": 177, "bw": 355, "h": 914},
        "concrete": {"fc": 34, "fci": 20.68, "density": 0.0, "Ec": E, "Eci": E},
        "strand": {"name": "resultant tendon", "area": 1505700.0 / 1206.0, "fpk": 1862, "fp01k": 1676,
                   "Ep": 193054, "count": 1},
        "stressing": {"end": "left", "sigma_jack": 1206.0, "anchor_set": 0.0, "groups": 1},
        "friction": {"convention": "ACI", "mu": 0.0, "wobble": 0.0},
        "long_term": {"method": "none"},
        "loads": {"superimposed_dead": 40.528, "live": 11.777, "load_unit": "kN/m", "psi2": 0.3,
                  "live_pattern": False},
        "supports": {"rot_stiffness": [k_col, k_col, k_col]},
        "spans": [{"length": L, "cgs_left": 681, "cgs_low": 76, "cgs_right": 812, "low_at": 0.5,
                   "infl_left": 0.0, "infl_right": 0.083},
                  {"length": L, "cgs_left": 812, "cgs_low": 76, "cgs_right": 681, "low_at": 0.5,
                   "infl_left": 0.083, "infl_right": 0.0}]})
    r = analyse(model)
    face = 0.254                                   # half of the 508 mm support width
    Mpt = r.M1_eff + r.M2_eff
    st = {s.name: s for s in r.stresses}
    up = sum(s.w_up * (s.x1 - s.x0) for s in r.segment_loads if s.w_up > 0 and s.x1 <= L + 1e-9)

    def c(name, printed, got, unit):               # 1 % of the printed value, at least its rounding
        return Comparison(name, printed, got, unit, max(0.01 * abs(printed), 0.02))

    return CaseResult(
        "V18", "Two-span post-tensioned T-beam (ADAPT-PT verification, Chapter 4)", "Complete example",
        "ADAPT-PT/RC 20 Program Verification and Examples, Chapter 4, computer report in SI units (data "
        "blocks 4.1, 5.1, 5.3, 6.1, 7.2, 7.5, 7.6, 8.3); the example is that of the PTI Design Manual", "published",
        "Two spans of 17.374 m, T-section 3200 x 177 flange, 355 x 914 web, E = 27 405 MPa, columns "
        "609 x 508 mm, 3.0 m long, above and below every support. Dead load 40.528 kN/m (self weight "
        "included in it), live load 11.777 kN/m on both spans. Reversed parabolas, CGS 681 / 76 / 812 mm, "
        "inflection 0.083 L from the interior support, effective force 1505.7 kN constant. In ptconcrete: "
        "self weight switched off, friction, anchor set and losses set to zero so that the force is "
        "constant, columns as rotational springs 2 x 4EI/L = 486 212 kN*m/rad.",
        [c("Section area", 828035.0, r.props.A * 1e6, "mm2"),
         c("Centroid above soffit y_b", 681.10, r.props.yb * 1000, "mm"),
         c("Dead load moment, exterior support (centreline)", -610.65, _station(r, r.M_sdl, 0.0, "right"), "kN*m"),
         c("Dead load moment, midspan", 612.42, _station(r, r.M_sdl, L / 2), "kN*m"),
         c("Dead load moment, interior support (centreline)", -1222.90, _station(r, r.M_sdl, L), "kN*m"),
         c("Live load moment, exterior support (centreline)", -177.45, _station(r, r.M_ll_max, 0.0, "right"), "kN*m"),
         c("Live load moment, midspan", 177.96, _station(r, r.M_ll_max, L / 2), "kN*m"),
         c("Live load moment, interior support (centreline)", -355.36, _station(r, r.M_ll_max, L), "kN*m"),
         c("Dead load moment at the face of the interior support", -1126.00, _station(r, r.M_sdl, L - face), "kN*m"),
         c("Average balanced load", 26.756, up / L, "kN/m"),
         c("Average precompression P/A", 1.82, r.precompression, "MPa"),
         c("Post-tensioning moment, face of exterior support", 358.20, _station(r, Mpt, face), "kN*m"),
         c("Post-tensioning moment, midspan", -435.60, _station(r, Mpt, L / 2), "kN*m"),
         c("Post-tensioning moment, face of interior support", 729.60, _station(r, Mpt, L - face), "kN*m"),
         c("Secondary moment, face of exterior support", 410.70, _station(r, r.M2_eff, face), "kN*m"),
         c("Secondary moment, midspan", 475.40, _station(r, r.M2_eff, L / 2), "kN*m"),
         c("Secondary moment, face of interior support", 540.00, _station(r, r.M2_eff, L - face), "kN*m"),
         c("Stress D + 0.3L + PT, top at midspan", -2.88, _station(r, st["sustained"].top_min, L / 2), "MPa"),
         c("Stress D + 0.3L + PT, bottom at midspan", 1.27, _station(r, st["sustained"].bot_max, L / 2), "MPa"),
         c("Stress D + L + PT, top at midspan", -3.45, _station(r, st["service"].top_min, L / 2), "MPa"),
         c("Stress D + L + PT, bottom at midspan", 2.95, _station(r, st["service"].bot_max, L / 2), "MPa"),
         c("Stress D + 0.3L + PT, bottom at face of exterior support", -4.77,
           _station(r, st["sustained"].bot_min, face), "MPa"),
         c("Stress D + 0.3L + PT, top at face of interior support", 0.45,
           _station(r, st["sustained"].top_max, L - face), "MPa"),
         c("Stress D + 0.3L + PT, bottom at face of interior support", -8.46,
           _station(r, st["sustained"].bot_min, L - face), "MPa"),
         c("Stress D + L + PT, top at face of interior support", 1.51,
           _station(r, st["service"].top_max, L - face), "MPa"),
         c("Stress D + L + PT, bottom at face of interior support", -11.54,
           _station(r, st["service"].bot_min, L - face), "MPa")],
        "Tolerance: 1 % of the printed value (at least 0.02, the rounding of the printed stresses). The "
        "largest differences, about 0.7 %, are at the exterior support and come from the column stiffness: "
        "the source does not print the stiffness it uses, and 4EI/L with the gross column section is assumed "
        "here. The source reports moments at the face of the support (0.254 m from the centreline); "
        "ptconcrete's moments are read at the same position. Not compared: required reinforcement, shear and "
        "deflection, which ptconcrete does not compute, and the transfer stresses, for which the source uses "
        "1.15 x PT. Two observations on the 1 %: (1) with the column stiffness reduced by 1.7 % - the value "
        "that reproduces the printed exterior dead load moment - all moments agree within 0.2 % and the "
        "stresses within 0.4 %, so the difference is this one unknown input, not the method; (2) the printed "
        "dead load moments themselves differ from prismatic beam theory by 0.98 kN*m at the interior support "
        "(w L^2/8 - M_ext/2 = 1223.88 against the printed 1222.90), which is the numerical accuracy of the "
        "source. Statically determinate quantities (section properties, balanced load) agree to all printed "
        "digits.")


def v19_section_per_span() -> CaseResult:
    """Model with a different section per span: analysis against independent equivalent loads."""
    L1, L2, E = 10.0, 8.0, 30000.0
    model = model_from_dict({
        "project": {"title": "stepped beam", "code": "ACI318-19", "member": "beam", "elements_per_span": 200},
        "section": {"type": "rectangle", "b": 500, "h": 600, "align": "top"},
        "concrete": {"fc": 40, "fci": 30, "density": 25.0, "Ec": E, "Eci": E},
        "strand": {"name": "resultant tendon", "area": 1250.0, "fpk": 1860, "fp01k": 1640, "Ep": 195000, "count": 1},
        "stressing": {"end": "left", "sigma_jack": 1200.0, "anchor_set": 0.0, "groups": 1},
        "friction": {"convention": "EC2", "mu": 0.0, "wobble": 0.0},
        "long_term": {"method": "none"},
        "loads": {"superimposed_dead": 0.0, "live": 0.0, "load_unit": "kN/m"},
        "spans": [{"length": L1, "cgs_left": 300, "cgs_low": 80, "cgs_right": 150, "cgs_right_from": "top",
                   "infl_left": 0.0, "infl_right": 0.1},
                  {"length": L2, "h": 900, "cgs_left": 150, "cgs_left_from": "top", "cgs_low": 100,
                   "cgs_right": 450, "infl_left": 0.1, "infl_right": 0.0}]})
    r = analyse(model)
    lay, prof, P = model.lay, r.profile, 1200.0 * 1250.0 / 1000.0
    x = r.x
    n = model.elements_per_span
    xm = 0.5 * (x[1:] + x[:-1])
    in1 = xm < L1
    EI = E * 1000.0 * np.where(in1, lay.props[0].I, lay.props[1].I)
    yc1, yc2 = lay.centroid(0), lay.centroid(1)
    # independent route: the tendon's equivalent loads on the stepped beam, plus the couple at the step
    curv = np.zeros(len(xm))
    le = np.diff(x)
    for seg in prof.segments:
        curv += seg.curvature * np.clip(np.minimum(x[1:], seg.x1) - np.maximum(x[:-1], seg.x0), 0.0, None) / le
    nodal = np.zeros(2 * len(x))
    Lt = L1 + L2
    nodal[0] += P * float(prof.slope(0.0)[0])
    nodal[1] += P * (yc1 - float(prof.y(0.0)[0]))
    nodal[-2] += -P * float(prof.slope(Lt)[0])
    nodal[-1] += -P * (yc2 - float(prof.y(Lt)[0]))
    for xk, ds in prof.kinks():
        nodal[2 * int(np.argmin(np.abs(x - xk)))] += P * ds
    nodal[2 * n + 1] += P * (yc2 - yc1)
    M_b = ContinuousBeam(x, prof.supports, EI).solve(q=-P * curv, nodal=nodal).M
    M_a = r.M1_eff + r.M2_eff
    i = int(np.argmin(np.abs(r.xs - L1)))                    # station left of the step; i + 1 is right of it
    scale = float(np.max(np.abs(M_a)))
    sw = [lay.props[j].A * 25.0 for j in (0, 1)]
    M_tr = M_a + r.M_sw                                       # transfer = effective here (no losses)
    hand = [-P / lay.props[j].A / 1000.0 - float(M_tr[i + j]) * lay.props[j].yt / lay.props[j].I / 1000.0
            for j in (0, 1)]
    tr = r.stresses[0]
    return CaseResult(
        "V19", "Different section per span: complete analysis of a stepped beam", "Prestress actions",
        "Statics (closed form) and internal consistency of two formulations", "internal consistency",
        "Model input with a section per span: 10 m span 500 x 600 mm and 8 m span 500 x 900 mm, tops flush; "
        "the tendon height at the common support is given as 150 mm below the top from both sides. "
        "P = 1500 kN constant (friction and losses zero). The full analysis is compared with the tendon's "
        "equivalent loads plus the couple P x shift of centroid on a beam with the stiffness of each span.",
        [Comparison("Centroid shift at the step", -150.0, lay.steps()[0][1] * 1000.0, "mm", 1e-9),
         Comparison("Jump of the primary moment at the step = P x shift", 225.0,
                    abs(float(r.M1_eff[i + 1] - r.M1_eff[i])), "kN*m", 1e-6),
         Comparison("Reported moment at the change of section", 225.0, r.steps[0]["moment"], "kN*m", 1e-6),
         Comparison("Total PT moment left of the step, equivalent loads vs analysis", float(M_a[i]), float(M_b[i]),
                    "kN*m", 0.005 * scale),
         Comparison("Total PT moment right of the step, equivalent loads vs analysis", float(M_a[i + 1]),
                    float(M_b[i + 1]), "kN*m", 0.005 * scale),
         Comparison("Max |difference| over the member", 0.0, float(np.max(np.abs(M_b - M_a))), "kN*m",
                    0.005 * scale),
         Comparison("Self weight of span 1", 7.5, r.span_balance[0]["sw"], "kN/m", 1e-9),
         Comparison("Self weight of span 2", 11.25, r.span_balance[1]["sw"], "kN/m", 1e-9),
         Comparison("Top stress at transfer left of the step (section of span 1)", hand[0], float(tr.top_max[i]),
                    "MPa", 1e-9),
         Comparison("Top stress at transfer right of the step (section of span 2)", hand[1],
                    float(tr.top_max[i + 1]), "MPa", 1e-9)],
        f"Self weight per span: {sw[0]:.2f} and {sw[1]:.2f} kN/m. At the step the two sections carry the "
        "same axial force and different moments (the PT moment differs by P x shift), so the fibre stresses "
        "differ; both are checked. Tolerance of the moment comparison 0.5 % of the peak moment, as in V13.")


def _example(name: str) -> dict:
    """A bundled example as a model dictionary."""
    from .. import examples, tomlio
    return tomlio.loads(examples.text(name))


def _one(res: dict, key: str) -> float:
    return float(np.atleast_1d(res[key])[0])


def v20_aci_flexure_unbonded() -> CaseResult:
    """phi Mn of a slab section with unbonded tendons and bars, against a hand calculation."""
    strand = STRANDS["A416-270-0.5"]                      # fpu 1860, fpy 1674
    r = aci318_19.flexural_strength(0.25, 1.0, 1.0, 0.25, 35.0, 500.0, 0.210, 1100.0, strand, False, 400.0, 0.215,
                                    420.0, 200000.0, 30.0)
    return CaseResult(
        "V20", "ACI 318-19 flexural strength: unbonded tendons and bars, rectangular section",
        "Strength", "Hand calculation (ACI 318-19 Table 20.3.2.4.1, 22.2.2.4.1, Table 21.2.2)", "hand calculation",
        "b = 1000 mm, h = 250 mm, f'c = 35 MPa (beta1 = 0.80). Aps = 500 mm2 at dp = 210 mm, fse = 1100 MPa, "
        "ln/h = 30; As = 400 mm2 at d = 215 mm, fy = 420 MPa. Hand: rho_p = 500 / (1000 x 210) = 0.002381; "
        "fps = 1100 + 70 + 35 / (100 x 0.002381) = 1317.0 MPa (< fse + 420, < fpy); T = 658.5 + 168.0 = 826.5 kN; "
        "a = 826 500 / (0.85 x 35 x 1000) = 27.78 mm; c = 34.73 mm; eps_t = 0.003 (215 - 34.73) / 34.73 = 0.0156 "
        "(tension controlled, phi = 0.90; the bars yield); Mn = 658.5 (0.210 - 0.01389) + 168.0 (0.215 - 0.01389) "
        "= 162.92 kN*m.",
        [Comparison("fps", 1317.0, _one(r, "sp"), "MPa", 0.05),
         Comparison("Depth of the stress block a", 27.78, _one(r, "a") * 1000, "mm", 0.01),
         Comparison("Neutral axis depth c", 34.73, _one(r, "c") * 1000, "mm", 0.01),
         Comparison("Net tensile strain eps_t", 0.01557, _one(r, "eps_t"), "-", 2e-5),
         Comparison("Mn", 162.92, _one(r, "M"), "kN*m", 0.02),
         Comparison("phi Mn", 146.63, _one(r, "MRd"), "kN*m", 0.02)],
        "The program finds the neutral axis by bisection on the equilibrium of forces with the bars at their own "
        "strain; the hand calculation uses the closed form that follows when the bars yield.")


def v21_aci_flexure_bonded_t() -> CaseResult:
    """Bonded tendon in a T-section with the stress block below the flange and phi in the transition zone."""
    strand = STRANDS["A416-270-0.5"]
    r = aci318_19.flexural_strength(0.10, 1.2, 0.3, 0.70, 28.0, 2100.0, 0.600, 1100.0, strand, True, 0.0, 0.65,
                                    420.0, 200000.0, 20.0)
    return CaseResult(
        "V21", "ACI 318-19 flexural strength: bonded tendons, T-section, transition zone",
        "Strength", "Hand calculation (ACI 318-19 Eq. 20.3.2.3.1, 22.2.2.4.1, Table 21.2.2)", "hand calculation",
        "T-section bf = 1200, hf = 100, bw = 300, h = 700 mm in sagging, f'c = 28 MPa (beta1 = 0.85). "
        "Aps = 2100 mm2 at dp = 600 mm, fpy / fpu = 0.90 (gamma_p = 0.28), no bars. Hand: rho_p = 2100 / (1200 x 600) "
        "= 0.002917; fps = 1860 [1 - 0.28 / 0.85 x 0.002917 x 1860 / 28] = 1741.3 MPa; T = 3656.7 kN; the flange "
        "carries 0.85 x 28 x 1200 x 100 = 2856.0 kN, the web the remaining 800.7 kN over 800 700 / (0.85 x 28 x 300) "
        "= 112.1 mm: a = 212.1 mm, c = 249.6 mm; eps_t = 0.003 (600 - 249.6) / 249.6 = 0.00421, between 0.002 and "
        "0.005: phi = 0.65 + 0.25 (0.00421 - 0.002) / 0.003 = 0.834; Mn = 2856.0 x 0.550 + 800.7 x 0.4439 = "
        "1926.3 kN*m.",
        [Comparison("fps", 1741.29, _one(r, "sp"), "MPa", 0.05),
         Comparison("Depth of the stress block a", 212.14, _one(r, "a") * 1000, "mm", 0.02),
         Comparison("Net tensile strain eps_t", 0.004212, _one(r, "eps_t"), "-", 2e-6),
         Comparison("phi", 0.8343, _one(r, "factor"), "-", 2e-4),
         Comparison("Mn", 1926.26, _one(r, "M"), "kN*m", 0.1),
         Comparison("phi Mn", 1607.15, _one(r, "MRd"), "kN*m", 0.1)],
        "rho_p is formed with the width of the compression face (the flange), as in the usual hand calculation.")


def v22_ec2_flexure() -> CaseResult:
    """MRd of a rectangular section with a tendon and bars: bonded (strain compatibility) and unbonded."""
    strand = STRANDS["Y1860S7-15.7"]                      # fp0.1k 1640, Ep 195000
    args = (0.80, 0.4, 0.4, 0.80, 40.0, 1200.0, 0.700, 1100.0, strand)
    rb = ec2_2004.flexural_strength(*args, True, 600.0, 0.750, 500.0, 200000.0)
    ru = ec2_2004.flexural_strength(*args, False, 600.0, 0.750, 500.0, 200000.0)
    return CaseResult(
        "V22", "EN 1992-1-1 moment of resistance: bonded and unbonded tendon with bars",
        "Strength", "Hand calculation (EN 1992-1-1 3.1.7(3), 3.3.6, 5.10.8(2), Table 2.1N)", "hand calculation",
        "b = 400 mm, h = 800 mm, fck = 40 MPa (fcd = 26.67 MPa, lambda = 0.8, eta = 1.0). Ap = 1200 mm2 at 700 mm "
        "with sigma_p,eff = 1100 MPa and fp0.1k = 1640 MPa (fpd = 1426.1 MPa); As = 600 mm2 at 750 mm, fyk = 500 MPa "
        "(fyd = 434.8 MPa). Bonded: T = 1711.3 + 260.9 = 1972.2 kN, lambda x = 1 972 200 / (26.67 x 400) = 184.9 mm, "
        "x = 231.1 mm; tendon strain 1100 / 195 000 + 0.0035 (700 - 231.1) / 231.1 = 0.01274 > fpd / Ep = 0.00731 "
        "and bar strain 0.00786 > 0.00217, so both are at their design strength; MRd = 1711.3 (0.700 - 0.0924) + "
        "260.9 (0.750 - 0.0924) = 1211.2 kN*m. Unbonded: sigma_p = 1100 + 100 = 1200 MPa, T = 1700.9 kN, "
        "x = 199.3 mm, MRd = 1068.0 kN*m.",
        [Comparison("Bonded: stress in the tendon", 1426.09, _one(rb, "sp"), "MPa", 0.01),
         Comparison("Bonded: neutral axis depth x", 231.11, _one(rb, "c") * 1000, "mm", 0.02),
         Comparison("Bonded: MRd", 1211.25, _one(rb, "MRd"), "kN*m", 0.05),
         Comparison("Unbonded: stress in the tendon", 1200.0, _one(ru, "sp"), "MPa", 0.01),
         Comparison("Unbonded: neutral axis depth x", 199.32, _one(ru, "c") * 1000, "mm", 0.02),
         Comparison("Unbonded: MRd", 1068.04, _one(ru, "MRd"), "kN*m", 0.05)],
        "The decompression strain of the concrete at the tendon level is neglected in the bonded case (safe side); "
        "it does not matter here because the tendon is on the horizontal branch of the design diagram.")


def v23_shear_and_minimum_values() -> CaseResult:
    """One-way shear strength of both codes and the minimum reinforcement values, against hand numbers."""
    a = aci318_19.shear_strength(35.0, 0.4, 0.6, 0.45, 0.45, 1000.0, 1100.0, STRANDS["A416-270-0.5"], 0.0, 420.0,
                                 300.0, 450.0, 500.0, 420.0)
    e = ec2_2004.shear_strength(40.0, 0.4, 0.6, 0.54, 0.54, 1000.0, 1100.0, STRANDS["Y1860S7-15.7"], 0.0, 500.0,
                                500.0, 0.0, 800.0, 500.0, sigma_cp=3.0, Asl=1500.0)
    t = TSection(bf=1200, hf=100, bw=300, h=700)
    return CaseResult(
        "V23", "One-way shear strength and minimum reinforcement values (ACI 318-19 and EN 1992-1-1)",
        "Strength", "Hand calculation (ACI 318-19 Table 22.5.6.2, 22.5.8.5.3, Table 9.6.3.4, 9.6.2.3; "
        "EN 1992-1-1 6.2.2, 6.2.3, Eq. 9.1N, Eq. 9.5N)", "hand calculation",
        "ACI: f'c = 35 MPa, bw = 400 mm, h = 600 mm, dp = 450 mm (d = 0.8 h = 480 mm governs), Vu = 300 kN with "
        "Mu = 450 kN*m: Vu dp / Mu = 0.30, vc = 0.05 sqrt(35) + 4.8 x 0.30 = 1.736 MPa (below 0.42 sqrt(f'c) = 2.485 "
        "and above 0.17 sqrt(f'c) = 1.006), Vc = 1.736 x 400 x 480 = 333.3 kN; links 500 mm2/m, fyt = 420 MPa: "
        "Vs = 500 x 420 x 0.48 = 100.8 kN; phi Vn = 0.75 x 434.1 = 325.6 kN. Av,min/s = min(max(0.062 sqrt(35), 0.35) "
        "x 400 / 420, 1000 x 1860 / (80 x 420 x 480) x sqrt(480 / 400)) = min(349.3, 126.3) mm2/m. "
        "EC2: fck = 40 MPa, bw = 400 mm, d = 540 mm, Asl = 1500 mm2, sigma_cp = 3 MPa: k = 1 + sqrt(200 / 540) = "
        "1.609, rho_l = 0.00694, v = 0.12 x 1.609 x (100 x 0.00694 x 40)^(1/3) = 0.585 MPa (vmin = 0.452), "
        "VRd,c = (0.585 + 0.15 x 3) x 400 x 540 = 223.5 kN. VEd = 500 kN needs links: z = 486 mm, nu1 = 0.504, "
        "alpha_cw = 1 + 3 / 26.67 = 1.1125, alpha_cw bw z nu1 fcd = 2906.7 kN, so cot(theta) = 2.5 is allowed: "
        "VRd,max = 2906.7 / 2.9 = 1002.3 kN, VRd,s = 0.8 x 486 x 434.8 x 2.5 = 422.6 kN. "
        "Tension zone of a T-section 1200 / 100 / 300 / 700 mm (centroid 440 mm above the soffit): bottom "
        "300 x 440 = 132 000 mm2, top 1200 x 100 + 300 x 160 = 168 000 mm2.",
        [Comparison("ACI Vc (Table 22.5.6.2)", 333.27, float(a["Vc"]), "kN", 0.01),
         Comparison("ACI Vs", 100.8, float(a["Vs"]), "kN", 0.001),
         Comparison("ACI phi Vn", 325.56, float(a["VRd"]), "kN", 0.01),
         Comparison("ACI minimum links Av,min/s", 126.33, float(a["links_min"]), "mm2/m", 0.01),
         Comparison("EC2 VRd,c", 223.47, float(e["Vc"]), "kN", 0.01),
         Comparison("EC2 cot(theta)", 2.5, float(e["cot"]), "-", 1e-9),
         Comparison("EC2 VRd,max", 1002.30, float(e["Vmax"]), "kN", 0.01),
         Comparison("EC2 VRd,s = VRd", 422.61, float(e["VRd"]), "kN", 0.01),
         Comparison("EC2 minimum links (Eq. 9.5N)", 404.77, float(e["links_min"]), "mm2/m", 0.01),
         Comparison("EC2 As,min ratio (Eq. 9.1N), fck 40, fyk 500", 0.0018246,
                    ec2_2004.minimum_reinforcement_values(40.0, 0.30 * 40.0 ** (2.0 / 3.0), 500.0)["as_min_ratio"].value,
                    "-", 1e-7),
         Comparison("Act of the T-section, tension at the bottom", 132000.0,
                    flexure.tension_zone_area(t, bottom=True) * 1e6, "mm2", 1e-3),
         Comparison("Act of the T-section, tension at the top", 168000.0,
                    flexure.tension_zone_area(t, bottom=False) * 1e6, "mm2", 1e-3)],
        "The EC2 resistance with links is the smaller of VRd,s and VRd,max for the flattest admissible strut.")


def v24_simple_span_strength() -> CaseResult:
    """Factored actions, strength and cracking moment of a simple span through the full analysis."""
    model = model_from_dict({
        "project": {"title": "simple span", "code": "ACI318-19", "member": "beam", "elements_per_span": 200},
        "section": {"type": "rectangle", "b": 500, "h": 800},
        "concrete": {"fc": 40, "fci": 30, "density": 25.0},
        "strand": {"name": "resultant tendon", "area": 1250.0, "fpk": 1860, "fp01k": 1674, "Ep": 195000, "count": 1,
                   "bonded": True},
        "stressing": {"end": "left", "sigma_jack": 1200.0, "anchor_set": 0.0, "groups": 1},
        "friction": {"convention": "EC2", "mu": 0.0, "wobble": 0.0},
        "long_term": {"method": "none"},
        "loads": {"superimposed_dead": 20.0, "live": 0.0, "load_unit": "kN/m"},
        "spans": [{"length": 12.0, "cgs_left": 400, "cgs_low": 100, "cgs_right": 400, "infl_left": 0.0,
                   "infl_right": 0.0}]})
    r = analyse(model)
    mid = int(np.argmin(np.abs(r.xs - 6.0)))
    flex = r.strength["flexure"][0]
    crack = next(c for c in r.checks if c.name.startswith("Strength above cracking"))
    return CaseResult(
        "V24", "Simple span with a bonded tendon: factored actions, strength and cracking moment (ACI 318-19)",
        "Strength", "Hand calculation (statics; ACI 318-19 Eq. 5.3.1a, 20.3.2.3.1, 19.2.3.1, 9.6.2.1)",
        "hand calculation",
        "12 m simple span, 500 x 800 mm, f'c = 40 MPa (beta1 = 0.7643, fr = 0.62 sqrt(40) = 3.921 MPa). One bonded "
        "tendon of 1250 mm2 with a constant stress of 1200 MPa (P = 1500 kN; friction, anchor set and losses zero), "
        "parabola from mid-depth at the ends to 100 mm above the soffit at midspan (e = 300 mm, dp = 700 mm). "
        "Self weight 10 kN/m and superimposed dead load 20 kN/m, no live load, so 1.4 D governs: "
        "Mu = 1.4 x 30 x 12^2 / 8 = 756 kN*m and Vu = 1.4 x 30 x 6 = 252 kN at the support. "
        "Strength at midspan: rho_p = 1250 / (500 x 700) = 0.003571, fps = 1860 [1 - 0.28 / 0.7643 x 0.003571 x "
        "1860 / 40] = 1746.8 MPa, T = 2183.5 kN, a = 128.4 mm, c = 168.1 mm (tension controlled), "
        "Mn = 2183.5 (0.700 - 0.0642) = 1388.2 kN*m, phi Mn = 1249.4 kN*m. Cracking: Mcr = Zb (fr + P/A) + P e = "
        "0.05333 x (3.921 + 3.750) x 1000 + 1500 x 0.300 = 859.1 kN*m; 1.2 Mcr = 1031.0 kN*m.",
        [Comparison("Factored moment at midspan (1.4 D)", 756.0, float(r.Mu_max[mid]), "kN*m", 0.01),
         Comparison("Factored shear at the left support (1.4 D)", 252.0, float(r.Vu_max[0]), "kN", 0.01),
         Comparison("Governing station", 6.0, flex["x"], "m", 1e-9),
         Comparison("fps at midspan", 1746.84, flex["sp"], "MPa", 0.05),
         Comparison("Neutral axis depth c", 168.06, flex["c"], "mm", 0.02),
         Comparison("phi Mn at midspan", 1249.42, flex["MRd"], "kN*m", 0.1),
         Comparison("1.2 Mcr at midspan", 1030.96, crack.limit, "kN*m", 0.05),
         Comparison("Secondary moment of the simple span", 0.0, float(np.max(np.abs(r.M2_eff))), "kN*m", 1e-3)],
        "The shear is obtained from the end moments of the elements, V = dM/dx; the comparison at the support "
        "checks that route against statics.")


def v25_required_reinforcement() -> CaseResult:
    """Bar area for a moment and links for a shear, against closed-form hand numbers and a re-analysis."""
    us, eu = STRANDS["A416-270-0.5"], STRANDS["Y1860S7-15.7"]
    cap = np.array([1.0e4])
    aci_bars = flexure.bars_for(
        lambda As, k: aci318_19.flexural_strength(0.25, 1.0, 1.0, 0.25, 35.0, 500.0, 0.210, 1100.0, us, False, As,
                                                  0.215, 420.0, 200000.0, 30.0)["MRd"], np.array([180.0]), cap)
    ec2_bars = flexure.bars_for(
        lambda As, k: ec2_2004.flexural_strength(0.80, 0.4, 0.4, 0.80, 40.0, 1200.0, 0.700, 1100.0, eu, True, As,
                                                 0.750, 500.0, 200000.0)["MRd"], np.array([1400.0]), cap)
    a = aci318_19.shear_strength(35.0, 0.4, 0.6, 0.45, 0.45, 1000.0, 1100.0, us, 0.0, 420.0,
                                 np.array([450.0, 200.0, 900.0]), np.array([675.0, 300.0, 1350.0]), 0.0, 420.0)
    e = ec2_2004.shear_strength(40.0, 0.4, 0.6, 0.54, 0.54, 1000.0, 1100.0, eu, 0.0, 500.0,
                                np.array([500.0, 1200.0, 200.0, 1500.0]), 0.0, 0.0, 500.0, sigma_cp=3.0, Asl=1500.0)

    def beam(bottom, links):
        return analyse(model_from_dict({
            "project": {"title": "simple span", "code": "ACI318-19", "member": "beam", "elements_per_span": 200},
            "section": {"type": "rectangle", "b": 500, "h": 800},
            "concrete": {"fc": 40, "fci": 30, "density": 25.0},
            "strand": {"name": "resultant tendon", "area": 1250.0, "fpk": 1860, "fp01k": 1674, "Ep": 195000,
                       "count": 1, "bonded": True},
            "stressing": {"end": "left", "sigma_jack": 1200.0, "anchor_set": 0.0, "groups": 1},
            "friction": {"convention": "EC2", "mu": 0.0, "wobble": 0.0},
            "long_term": {"method": "none"},
            "loads": {"superimposed_dead": 50.0, "live": 0.0, "load_unit": "kN/m"},
            "reinforcement": {"fy": 420, "axis_bottom": 60, "bottom": [bottom], "top": [0, 0], "fyt": 420,
                              "links": [links]},
            "spans": [{"length": 12.0, "cgs_left": 400, "cgs_low": 100, "cgs_right": 400, "infl_left": 0.0,
                       "infl_right": 0.0}]}))
    bars = beam(0.0, 0.0).strength["reinforcement"][0]["strength"]
    links = beam(bars, 0.0).strength["shear"][0]["links_req"]         # the bars change d, so the links come second
    ratio = {c.name.split(",")[0]: c.demand / c.limit for c in beam(bars, links).checks
             if c.name.startswith(("Flexural strength, sagging", "One-way shear"))}
    return CaseResult(
        "V25", "Required reinforcement: bars for a moment and links for a shear (ACI 318-19 and EN 1992-1-1)",
        "Strength", "Hand calculation (closed form of the sections of V20, V22 and V23); re-analysis with the "
        "required reinforcement", "hand calculation",
        "Bars, ACI (section of V20, unbonded so fps = 1317.0 MPa does not depend on the bars): Mu = 180 kN*m, "
        "phi = 0.90, Mn = 200 kN*m. With T = 658.5 kN + As fy and a = T / (0.85 x 35 x 1000) the moment equation "
        "658.5 (210 - a/2) + As fy (215 - a/2) = 200 000 kN*mm is a quadratic in T: T = 1028.2 kN, "
        "As = 369.7 kN / 420 MPa = 880.2 mm2 (a = 34.6 mm, c = 43.2 mm, eps_t = 0.0119: tension controlled, the "
        "bars yield). Bars, EC2 (section of V22, bonded): MEd = 1400 kN*m, tendon at fpd (1711.3 kN), "
        "lambda x = T / (26.67 x 400): T = 2316.0 kN, As = 604.7 kN / 434.8 MPa = 1390.8 mm2 (x = 271.4 mm, tendon "
        "strain 0.0112 > 0.0073 and bar strain 0.0062 > 0.0022, as assumed). "
        "Links, ACI (data of V23, Vc = 333.27 kN, d = 480 mm, fyt = 420 MPa): Vu = 450 kN needs Vs = 450 / 0.75 - "
        "333.27 = 266.73 kN, Av/s = 266 730 / (420 x 0.48) = 1323.0 mm2/m; Vu = 200 kN needs none "
        "(phi Vc = 250 kN); Vu = 900 kN would need Vs = 866.7 kN, above 0.66 sqrt(f'c) bw d = 749.7 kN: the section "
        "is too small. Links, EC2 (data of V23, z = 486 mm, fywd = 434.8 MPa, alpha_cw bw z nu1 fcd = 2906.7 kN): "
        "VEd = 500 kN with cot(theta) = 2.5: Asw/s = 500 000 / (0.486 x 434.8 x 2.5) = 946.5 mm2/m; VEd = 1200 kN: "
        "cot + tan = 2906.7 / 1200 = 2.4222, cot = 1.8943, Asw/s = 2997.9 mm2/m; VEd = 200 kN < VRd,c: none; "
        "VEd = 1500 kN > VRd,max(cot = 1) = 1453.3 kN: too small. "
        "Re-analysis: the simple span of V24 with 50 kN/m superimposed dead load and no bars or links is "
        "analysed, the required bottom bars are read from the result and put into the model, then the "
        "required links likewise (in that order, because the bars change the effective depth for shear); the "
        "governing ratios Mu / phi Mn and Vu / phi Vn must then be 1.",
        [Comparison("ACI: bars for Mu = 180 kN*m", 880.20, float(aci_bars[0]), "mm2", 0.02),
         Comparison("EC2: bars for MEd = 1400 kN*m", 1390.78, float(ec2_bars[0]), "mm2", 0.02),
         Comparison("ACI: links for Vu = 450 kN", 1323.04, float(a["links_req"][0]), "mm2/m", 0.02),
         Comparison("ACI: links for Vu = 200 kN", 0.0, float(a["links_req"][1]), "mm2/m", 1e-9),
         Comparison("ACI: Vu = 900 kN is beyond the limit on Vs (1 = yes)", 1.0,
                    float(np.isnan(a["links_req"][2])), "-", 1e-9),
         Comparison("ACI: links at the limit on Vs", 3718.68, float(a["links_max"]), "mm2/m", 0.02),
         Comparison("EC2: links for VEd = 500 kN", 946.50, float(e["links_req"][0]), "mm2/m", 0.02),
         Comparison("EC2: cot(theta) for VEd = 1200 kN", 1.8943, float(e["cot"][1]), "-", 1e-4),
         Comparison("EC2: links for VEd = 1200 kN", 2997.89, float(e["links_req"][1]), "mm2/m", 0.02),
         Comparison("EC2: links for VEd = 200 kN", 0.0, float(e["links_req"][2]), "mm2/m", 1e-9),
         Comparison("EC2: VEd = 1500 kN is beyond VRd,max (1 = yes)", 1.0,
                    float(np.isnan(e["links_req"][3])), "-", 1e-9),
         Comparison("Re-analysis: Mu / phi Mn with the required bars", 1.0, ratio["Flexural strength"], "-", 1e-6),
         Comparison("Re-analysis: Vu / phi Vn with the required links", 1.0, ratio["One-way shear"], "-", 1e-6)],
        "The bar area is found by bisection on the strength function that V20-V22 verify; the links follow in "
        "closed form from the shear strength that V23 verifies.")


def v26_equivalent_frame() -> CaseResult:
    """Equivalent frame of a published three-span flat plate: stiffnesses and frame moments."""
    inch, ft, psi, kip = 0.0254, 0.3048, 6.894757e-3, 4.4482216          # m, m, MPa, kN
    l1, l2, h, c = 18 * ft, 14 * ft, 7 * inch, 16 * inch
    Ecs, Ecc, n = 3834e3 * psi, 4696e3 * psi, 216                        # one element per inch
    w = 0.193 * 14 * kip / ft                                            # 193 psf on the 14 ft strip [kN/m]
    span = {"length": l1, "cgs_left": 89, "cgs_low": 40, "cgs_right": 89, "infl_left": 0.1, "infl_right": 0.1}
    r = analyse(model_from_dict({
        "project": {"title": "flat plate", "code": "ACI318-19", "member": "two-way slab", "elements_per_span": n},
        "section": {"type": "rectangle", "b": l2 * 1000, "h": h * 1000},
        "concrete": {"fc": 27.58, "fci": 20.0, "density": 0.0, "Ec": Ecs, "Eci": Ecs},
        "strand": {"type": "A416-270-0.5", "count": 8},
        "stressing": {"end": "left", "sigma_jack": 0.8, "anchor_set": 6.0, "groups": 1},
        "friction": {"convention": "ACI", "mu": 0.07, "wobble": 0.0033},
        "long_term": {"method": "lump_sum", "loss": 100.0},
        "loads": {"superimposed_dead": w, "live": 0.0, "load_unit": "kN/m"},
        "supports": {"width": [c * 1000] * 4, "column_c2": [c * 1000] * 4, "column_below": [9 * ft - h] * 4,
                     "column_above": [9 * ft - h] * 4, "column_Ec": Ecc},
        "spans": [dict(span), dict(span), dict(span)]}))
    f = r.frame[1]["frame"]
    inlb = 1000.0 / (kip * inch) / 1e6                                   # kN*m/rad -> 10^6 in.-lb
    ftk = kip * ft
    M = r.M_sdl
    end, mid = slice(0, 2 * n), slice(2 * n, 4 * n)
    # the design sections of the checks: stations inside a column take the value at its face
    faces = frame.face_map(r.xs, np.repeat(np.arange(3), 2 * n), [0.0, l1, 2 * l1, 3 * l1],
                           [q["frame"] for q in r.frame], limit=0.175)
    Mf = faces(M)

    # slab-beam of one span with both ends held: stiffness factor, carry-over and fixed-end moment
    nodes = np.linspace(0.0, l1, n + 1)
    EI = frame.stiffen(np.full(n, Ecs * 1000.0 * l2 * h ** 3 / 12.0), nodes, [0.0, l1],
                       [frame.SupportFrame(0, "columns", c1=c, factor=f.factor),
                        frame.SupportFrame(1, "columns", c1=c, factor=f.factor)])
    fem = -ContinuousBeam(nodes, [0.0, l1], EI, [1e15, 1e15]).solve(q=np.ones(n)).M[0] / l1 ** 2
    couple = np.zeros(2 * (n + 1))
    couple[1] = 1.0
    turned = ContinuousBeam(nodes, [0.0, l1], EI, [1000.0, 1e15]).solve(nodal=couple)
    share = abs(turned.M[0])                                             # part of the couple taken by the member
    k_sb = 1000.0 * share / (1.0 - share) * l1 / (Ecs * 1000.0 * l2 * h ** 3 / 12.0)
    cof = abs(turned.M[-1] / turned.M[0])

    def c_(name, printed, got, unit, rel=0.005):
        return Comparison(name, printed, got, unit, rel * abs(printed))

    return CaseResult(
        "V26", "Equivalent frame of a three-span flat plate: stiffnesses and moments (published example)",
        "Equivalent frame",
        "StructurePoint, Two-Way Flat Plate Concrete Floor System Analysis and Design (ACI 318-14), version "
        "April-10-2023, sections 2.2.2 to 2.2.4 and Table 5 (hand solution by the equivalent frame method with the "
        "design aids of PCA Notes on ACI 318-11)", "published",
        "Three spans of 18 ft, strip 14 ft wide, slab 7 in., columns 16 x 16 in. above and below every support, "
        "storey height 9 ft (clear column length 101 in.), E of the slab 3834 ksi and of the columns 4696 ksi, "
        "factored load 193 psf on all spans. In ptconcrete (SI): the strip as a two-way slab with the columns "
        "entered by their dimensions and clear lengths, the load as a line load of 39.43 kN/m, self weight "
        "switched off; the moments compared are those of that load case (the tendon of the model does not enter). "
        "Stiffnesses are converted to 10^6 in.-lb and moments to ft-kips for the comparison.",
        [c_("Column stiffness Kc (one column)", 1125.59, f.Kc_below * inlb, "10^6 in.-lb"),
         c_("Column stiffness factor Kc lc / (E Ic)", 4.74, f.Kc_below * (9 * ft) / (Ecc * 1000.0 * c ** 4 / 12.0), "-"),
         c_("Torsional constant C", 1325.0, f.C / inch ** 4, "in.^4"),
         c_("Torsional stiffness Kt (one member)", 367.48, f.Kt / 2 * inlb, "10^6 in.-lb"),
         c_("Equivalent column stiffness Kec", 554.07, f.K * inlb, "10^6 in.-lb"),
         c_("Slab-beam stiffness factor k", 4.127, k_sb, "-"),
         c_("Slab-beam carry-over factor", 0.507, cof, "-"),
         c_("Slab-beam fixed-end moment coefficient", 0.08429, fem, "-"),
         c_("Moment at the exterior support (centreline)", -46.65, M[0] / ftk, "ft-kips"),
         c_("Moment at the first interior support, end span side", -83.91, M[2 * n - 1] / ftk, "ft-kips"),
         c_("Moment at the first interior support, interior span side", -76.21, M[2 * n] / ftk, "ft-kips"),
         c_("Largest positive moment, end span", 44.94, float(M[end].max()) / ftk, "ft-kips"),
         c_("Largest positive moment, interior span", 33.23, float(M[mid].max()) / ftk, "ft-kips"),
         c_("Design moment at the exterior support (face of the column)", -32.42, Mf[0] / ftk, "ft-kips"),
         c_("Design moment at the first interior support, end span (face)", -66.99, Mf[2 * n - 1] / ftk, "ft-kips"),
         c_("Design moment at the first interior support, interior span (face)", -60.61, Mf[2 * n] / ftk,
            "ft-kips"),
         Comparison("Distance of the design section from the column centre", 8.0, faces.faces[1][1] / inch, "in.",
                    1e-9)],
        "Tolerance 0.5 % of the printed value. The source takes the stiffness, carry-over and fixed-end moment "
        "factors from design tables (by interpolation) and distributes the moments by hand with distribution "
        "factors of three digits; ptconcrete computes the stiffnesses in closed form and solves the frame "
        "directly. The largest differences are 0.4 % for the carry-over factor and below 0.2 % for the moments. "
        "The column stiffness reproduces the tabulated factor 4.74 (4.737) from beam theory with a rigid part of "
        "half the slab depth, and the slab-beam factors follow from the moment of inertia divided by "
        "(1 - c2/l2)^2 inside the column, which confirms both readings of the method. The design moments are "
        "read at the stations on the column centrelines after the program has moved them to the faces of the "
        "columns - the values its checks use (the face, 8 in., is closer than 0.175 l1 = 37.8 in.).")


def v27_transfer_bars_acf_fctmfl() -> CaseResult:
    """Bars for transfer tension, Acf with the orthogonal strip and f_ctm,fl in the EC2 cracking rule."""
    def span(code, section, strand, fc, fci):
        return analyse(model_from_dict({
            "project": {"title": "simple span", "code": code, "member": "beam", "elements_per_span": 200},
            "section": section, "concrete": {"fc": fc, "fci": fci, "density": 25.0},
            "strand": {"name": "resultant tendon", "area": strand["area"], "fpk": 1860, "fp01k": 1674, "Ep": 195000,
                       "count": 1},
            "stressing": {"end": "left", "sigma_jack": 1200.0, "anchor_set": 0.0, "groups": 1},
            "friction": {"convention": "EC2", "mu": 0.0, "wobble": 0.0},
            "long_term": {"method": "none"},
            "loads": {"superimposed_dead": 20.0, "live": 0.0, "load_unit": "kN/m"},
            "spans": [{"length": 12.0, "cgs_left": section["h"] / 2, "cgs_low": section["h"] / 2 - strand["e"],
                       "cgs_right": section["h"] / 2, "infl_left": 0.0, "infl_right": 0.0}]}))
    a = span("ACI318-19", {"type": "rectangle", "b": 500, "h": 800}, {"area": 1250.0, "e": 300}, 40, 25)
    mid = int(np.argmin(np.abs(a.xs - 6.0)))
    bars = next(c for c in a.checks if c.name.startswith("Reinforcement for transfer tension"))
    e = span("EC2-2004", {"type": "rectangle", "b": 1000, "h": 250}, {"area": 600.0, "e": 85}, 40, 30)
    crack = next(c for c in e.checks if c.name.startswith("Strength above cracking"))
    slab = analyse(model_from_dict({**_example("flat_slab_strip_aci"),
                                    "reinforcement": {"fy": 420, "bottom": 0, "top": 0}}))
    acf = {c.name.rsplit(" ", 1)[-1]: c.limit for c in slab.checks
           if c.name.startswith("Minimum bonded reinforcement, top")}
    return CaseResult(
        "V27", "Bars for transfer tension, Acf of the orthogonal strip and f_ctm,fl in the cracking rule",
        "Strength", "Hand calculation (ACI 318-19 Table 24.5.3.2, 24.5.3.2.1 and R24.5.3.2, Table 8.6.2.3; "
        "EN 1992-1-1 3.1.8, 9.2.1.1(4))", "hand calculation",
        "Transfer (ACI): 12 m simple span, 500 x 800 mm, f'ci = 25 MPa, P = 1500 kN constant at e = 300 mm at "
        "midspan, self weight 10 kN/m. At midspan M = 180 - 450 = -270 kN*m, M / Z = 270 / 0.05333 = 5.0625 MPa, "
        "P / A = 3.75 MPa: top fibre +1.3125 MPa, bottom fibre -8.8125 MPa. The limit is 0.25 sqrt(25) = 1.25 MPa, "
        "so bonded bars must take the whole tensile force: tension zone 800 x 1.3125 / 10.125 = 103.7 mm, "
        "N = 0.5 x 1.3125 x 103.7 x 500 = 34.03 kN, steel stress min(0.6 x 420, 207) = 207 MPa, "
        "As = 34 030 / 207 = 164.4 mm2. Tensile force of a T-section (flange 1200 x 100 in tension, web 300, "
        "h = 700 mm) with +2.0 MPa at the top and -6.0 MPa at the bottom: zero stress at 175 mm; flange "
        "1200 x [2.0 x 100 - 11.43 x 100^2 / 2000] = 171.4 kN, web 300 x [2.0 x 75 - 11.43 (175^2 - 100^2) / 2000] "
        "= 9.6 kN, together 181.07 kN. "
        "Acf (ACI): example 1, strip 8000 x 250 mm, spans 8 / 9 / 8 m, supports 400 / 600 mm wide. Interior "
        "support: orthogonal strip 250 x (8000 + 9000) / 2 = 2 125 000 mm2 > 2 000 000 mm2, As = 0.00075 x "
        "2 125 000 = 1593.75 mm2. End support: 250 x (4000 + 200) = 1 050 000 mm2 < 2 000 000 mm2, As = 1500 mm2. "
        "Cracking rule (EC2, unbonded): 1000 x 250 mm slab strip, fck = 40 MPa, fctm = 0.30 x 40^(2/3) = 3.509 MPa, "
        "fctm,fl = (1.6 - 0.25) x 3.509 = 4.737 MPa; P = 720 kN at e = 85 mm, P / A = 2.88 MPa, Z = 0.010417 m3: "
        "Mcr = 0.010417 x (4.737 + 2.88) x 1000 + 720 x 0.085 = 140.54 kN*m, 1.15 Mcr = 161.62 kN*m. For a depth of "
        "600 mm or more the factor is 1.",
        [Comparison("Transfer stress, top fibre at midspan", 1.3125, float(a.stresses[0].top_max[mid]), "MPa", 1e-4),
         Comparison("Transfer stress, bottom fibre at midspan", -8.8125, float(a.stresses[0].bot_min[mid]), "MPa",
                    1e-4),
         Comparison("Tensile force at transfer (rectangle)", 34.03,
                    float(flexure.tension_force(0.8, 0.5, 0.5, 0.8, 1.3125, -8.8125)), "kN", 0.01),
         Comparison("Bars for the transfer tension", 164.4, bars.limit, "mm2", 0.1),
         Comparison("Tensile force of the T-section", 181.07,
                    float(flexure.tension_force(0.1, 1.2, 0.3, 0.7, 2.0, -6.0)), "kN", 0.01),
         Comparison("0.00075 Acf at an interior support (orthogonal strip governs)", 1593.75, acf["S2"], "mm2", 1e-6),
         Comparison("0.00075 Acf at an end support (this strip governs)", 1500.0, acf["S1"], "mm2", 1e-6),
         Comparison("fctm,fl / fctm for h = 250 mm", 1.35, float(ec2_2004.flexural_tensile_factor(0.25)), "-", 1e-12),
         Comparison("fctm,fl / fctm for h = 700 mm", 1.0, float(ec2_2004.flexural_tensile_factor(0.70)), "-", 1e-12),
         Comparison("1.15 Mcr with fctm,fl (EC2, unbonded, h = 250 mm)", 161.62, crack.limit, "kN*m", 0.02)],
        "The bars for the transfer tension are compared with the area the program requires in its check; the "
        "program reaches the same force by integrating the linear stress diagram over the section.")


CASES = [v01_ec2_friction_anchor_set, v02_aci_friction_anchor_set_us, v03_elongation,
         v04_wobble_convention, v05_aci_fps_unbonded, v06_ec2_relaxation, v07_sequential_factor,
         v08_stressing_limits, v09_simple_span_balancing, v10_two_span_straight,
         v11_two_span_parabolic, v12_anchor_set_closed_form, v13_equivalent_load_cross_check,
         v14_flat_top_geometry, v15_flat_top_equilibrium, v16_adapt_balanced_loading, v17_step_in_section,
         v18_adapt_t_beam, v19_section_per_span, v20_aci_flexure_unbonded, v21_aci_flexure_bonded_t,
         v22_ec2_flexure, v23_shear_and_minimum_values, v24_simple_span_strength,
         v25_required_reinforcement, v26_equivalent_frame, v27_transfer_bars_acf_fctmfl]

PLANNED = [
    PlannedCase("P01", "CSI SAFE PT-SL-001 one-way PT slab (ACI 318 and EC2 editions)",
                "CSI SAFE verification manual (official copy to be obtained)",
                "Needs the official SAFE verification manual: the SAFE Post-Tensioned Concrete Design Manual "
                "(2016) supplied by the user describes the method but contains no numerical example, and SAFE "
                "is not installed on the user's computer."),
    PlannedCase("P02", "Code_Aster ZZZZ111 / SSNV137 / SSNV164 / SSNV229 tendon force profiles",
                "code_aster validation manual V1.01.111, V6.04.137/164/229",
                "Documentation host blocked in the research session; reference numbers not yet extracted."),
    PlannedCase("P03", "FHWA-HIF-15-016 PT box girder design examples (losses, P(x))",
                "FHWA Post-Tensioned Box Girder Design Manual (2016)",
                "Public document; numbers to be extracted when the host is reachable."),
    PlannedCase("P04", "ADAPT-FELT 2017 Section 5 friction/elongation examples",
                "ADAPT-FELT 2017 manual", "Free PDF; numbers to be extracted."),
    PlannedCase("P07", "ADAPT-PT/RC 20 verification: one-way and two-way slab examples, drop panels",
                "ADAPT-PT/RC 20 Program Verification and Examples, Chapters 2-3 and Sections 5.1, 5.5, 5.6",
                "The T-beam example is covered by V18 and balanced loading by V16. The slab examples need "
                "cantilevers, a tendon force per span (added tendons) and a section that changes within a "
                "span (drop panels), which ptconcrete does not model yet."),
    PlannedCase("P08", "Published strength examples (flexure with bonded and unbonded tendons, one-way shear)",
                "PTI Post-Tensioning Manual / PCA Notes on ACI 318 / Concrete Centre worked examples to Eurocode 2",
                "V20-V24 are hand calculations made for this program; an example printed in a published source "
                "has still to be added."),
    PlannedCase("P05", "Cross-check of complete models against ADAPT-Builder / RAM Concept / SAFE",
                "User's licensed installations", "Requires access to the user's computer (Remote Control)."),
    PlannedCase("P06", "EC2 Eq. 5.46 against SOFiSTiK DCE-EN22 / DCE-EN23",
                "SOFiSTiK verification manual (free PDF)", "Numbers to be extracted."),
]


def run_all() -> list[CaseResult]:
    return [case() for case in CASES]
