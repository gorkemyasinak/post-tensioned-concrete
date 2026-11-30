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

from ..analysis.beam import ContinuousBeam
from ..analysis.run import analyse
from ..codes import aci318_19, ec2_2004
from ..geometry import SpanProfile, build_profile
from ..losses.anchor_set import apply_anchor_set
from ..losses.elastic_shortening import sequential_factor
from ..losses.friction import Friction, friction_stress
from ..losses.relaxation import ec2_relaxation_ratio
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


CASES = [v01_ec2_friction_anchor_set, v02_aci_friction_anchor_set_us, v03_elongation,
         v04_wobble_convention, v05_aci_fps_unbonded, v06_ec2_relaxation, v07_sequential_factor,
         v08_stressing_limits, v09_simple_span_balancing, v10_two_span_straight,
         v11_two_span_parabolic, v12_anchor_set_closed_form, v13_equivalent_load_cross_check,
         v14_flat_top_geometry, v15_flat_top_equilibrium, v16_adapt_balanced_loading, v17_step_in_section,
         v18_adapt_t_beam, v19_section_per_span]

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
    PlannedCase("P05", "Cross-check of complete models against ADAPT-Builder / RAM Concept / SAFE",
                "User's licensed installations", "Requires access to the user's computer (Remote Control)."),
    PlannedCase("P06", "EC2 Eq. 5.46 against SOFiSTiK DCE-EN22 / DCE-EN23",
                "SOFiSTiK verification manual (free PDF)", "Numbers to be extracted."),
]


def run_all() -> list[CaseResult]:
    return [case() for case in CASES]
