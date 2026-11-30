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
from ..codes import aci318_19, ec2_2004
from ..geometry import SpanProfile, build_profile
from ..losses.anchor_set import apply_anchor_set
from ..losses.elastic_shortening import sequential_factor
from ..losses.friction import Friction, friction_stress
from ..losses.relaxation import ec2_relaxation_ratio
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
        "Formula implemented from secondary sources: verify against ACI 318-19 Table 20.3.2.4.1.")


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
        "Limits implemented from secondary sources: verify against the licensed code texts.")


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


CASES = [v01_ec2_friction_anchor_set, v02_aci_friction_anchor_set_us, v03_elongation,
         v04_wobble_convention, v05_aci_fps_unbonded, v06_ec2_relaxation, v07_sequential_factor,
         v08_stressing_limits, v09_simple_span_balancing, v10_two_span_straight,
         v11_two_span_parabolic, v12_anchor_set_closed_form, v13_equivalent_load_cross_check,
         v14_flat_top_geometry, v15_flat_top_equilibrium]

PLANNED = [
    PlannedCase("P01", "CSI SAFE PT-SL-001 one-way PT slab (ACI 318 and EC2 editions)",
                "CSI SAFE verification manual (official copy to be obtained)",
                "Needs the official PDF (only mirror copies found); can run on the user's SAFE installation."),
    PlannedCase("P02", "Code_Aster ZZZZ111 / SSNV137 / SSNV164 / SSNV229 tendon force profiles",
                "code_aster validation manual V1.01.111, V6.04.137/164/229",
                "Documentation host blocked in the research session; reference numbers not yet extracted."),
    PlannedCase("P03", "FHWA-HIF-15-016 PT box girder design examples (losses, P(x))",
                "FHWA Post-Tensioned Box Girder Design Manual (2016)",
                "Public document; numbers to be extracted when the host is reachable."),
    PlannedCase("P04", "ADAPT-FELT 2017 Section 5 friction/elongation examples",
                "ADAPT-FELT 2017 manual", "Free PDF; numbers to be extracted."),
    PlannedCase("P05", "Cross-check of complete models against ADAPT-Builder / RAM Concept / SAFE",
                "User's licensed installations", "Requires access to the user's computer (Remote Control)."),
    PlannedCase("P06", "EC2 Eq. 5.46 against SOFiSTiK DCE-EN22 / DCE-EN23",
                "SOFiSTiK verification manual (free PDF)", "Numbers to be extracted."),
]


def run_all() -> list[CaseResult]:
    return [case() for case in CASES]
