"""Full analysis pipeline for one model.

Steps (each documented in docs/theory.md):

 1. Discretise the member and build the tendon profile from the CGS input.
 2. Friction from the stressing end(s)                -> sigma_fr(x)
 3. Anchor set at each live end                       -> sigma_set(x)
 4. Elastic shortening (sequential stressing)          -> sigma_t(x)   ("at transfer")
 5. Long-term losses (lump sum or EC2 Eq. 5.46)        -> sigma_eff(x) ("effective")
 6. Prestress moments: primary M1 = -P e, secondary M2 by imposed curvature
 7. External moments: self weight, superimposed dead, live (pattern envelope)
 8. Fibre stresses at transfer, service (total) and sustained (quasi-permanent)
 9. Equivalent (balancing) loads per parabolic segment and per span
10. Code checks (stressing limits, stress limits, precompression)
11. Ultimate limit state: factored moments and shears, flexural strength, minimum
    reinforcement and one-way shear (analysis/strength.py)
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from ..codes import get_code
from ..codes.base import Check, CodeValue, check_max, check_min
from ..geometry import TendonProfile, build_profile
from ..losses.anchor_set import apply_anchor_set
from ..losses.elastic_shortening import elastic_shortening_loss
from ..losses.friction import friction_stress
from ..losses.long_term import ec2_time_dependent_loss
from ..losses.relaxation import ec2_relaxation_ratio
from ..model import Model
from ..section import SectionProps
from . import frame as _frame
from . import strength as _strength
from .beam import ContinuousBeam


@dataclass
class StressState:
    """Fibre stress envelopes at the beam stations [MPa], tension positive."""

    name: str
    top_max: np.ndarray
    top_min: np.ndarray
    bot_max: np.ndarray
    bot_min: np.ndarray


@dataclass
class SegmentLoad:
    x0: float
    x1: float
    w_up: float    # kN/m, upward positive (effective prestress)


@dataclass
class Results:
    model: Model
    profile: TendonProfile
    props: SectionProps
    x: np.ndarray                 # node coordinates [m]
    cgs: np.ndarray               # CGS height [mm]
    e: np.ndarray                 # eccentricity [m], + below centroid
    theta: np.ndarray             # cumulative angle from left end [rad]
    sigma_friction: np.ndarray    # MPa (envelope if both ends)
    sigma_set: np.ndarray         # MPa after anchor set
    sigma_transfer: np.ndarray    # MPa after elastic shortening
    sigma_eff: np.ndarray         # MPa after long-term losses
    loss_es: float
    loss_lt: float
    anchor_info: list[dict]
    elongation_mm: dict
    xs: np.ndarray                # beam stations [m]
    M1_eff: np.ndarray
    M2_eff: np.ndarray
    M2_transfer: np.ndarray
    M1_transfer: np.ndarray
    M_sw: np.ndarray
    M_sdl: np.ndarray
    M_ll_max: np.ndarray
    M_ll_min: np.ndarray
    Mu_max: np.ndarray
    Mu_min: np.ndarray
    stresses: list[StressState]
    segment_loads: list[SegmentLoad]
    point_loads: list[tuple[float, float, str]]   # (x, F_up kN, label)
    span_balance: list[dict]
    checks: list[Check]
    limits: dict[str, CodeValue]
    precompression: float
    notes: list[str] = field(default_factory=list)
    steps: list[dict] = field(default_factory=list)   # changes of section: support, centroid shift, P, moment
    Vu_max: np.ndarray | None = None                  # factored shear envelope at the stations [kN], dM/dx
    Vu_min: np.ndarray | None = None
    strength: dict = field(default_factory=dict)      # ULS results for the report (analysis/strength.py)
    frame: list = field(default_factory=list)         # restraint and column moments of every support


def _nodes(model: Model, supports: list[float]) -> np.ndarray:
    pts = []
    for a, b in zip(supports[:-1], supports[1:]):
        pts.append(np.linspace(a, b, model.elements_per_span + 1)[:-1])
    pts.append(np.array([supports[-1]]))
    return np.concatenate(pts)


def _interp_stations(xs: np.ndarray, x: np.ndarray, v: np.ndarray) -> np.ndarray:
    return np.interp(xs, x, v)


def analyse(model: Model) -> Results:
    code = get_code(model.code)
    notes: list[str] = []
    profile = build_profile(model.spans, model.support_widths)
    lay = model.lay                     # section per span; heights above its datum (lowest soffit)
    props = lay.props[0]
    x = _nodes(model, profile.supports)
    L = profile.length
    nsp = len(model.spans)
    span_of_el = np.repeat(np.arange(nsp), model.elements_per_span)
    span_of_st = np.repeat(span_of_el, 2)             # stations: both ends of every element
    span_of_node = np.append(span_of_el, nsp - 1)     # a support node is counted with the span on its right
    A_sp = np.array([p.A for p in lay.props])
    I_sp = np.array([p.I for p in lay.props])
    yc_sp = np.array([lay.centroid(i) for i in range(nsp)])    # centroid above the datum
    cgs_m = profile.y(x)
    # Eccentricity from the centroid of the LOCAL section. Where the section changes the centroid
    # shifts, e jumps and the primary moment jumps by P x shift (theory manual section 8, V17).
    e = yc_sp[span_of_node] - cgs_m
    theta_l = profile.angle_from_left(x)
    Ep = model.strand.Ep
    fr = model.friction
    if fr.convention != code.FRICTION_CONVENTION:
        notes.append(f"Friction coefficients are given in the {fr.convention} convention while the "
                     f"design code is {model.code}. This is allowed (the convention is applied "
                     f"explicitly) but confirm that mu and the wobble value come from the same source.")

    # 2-3 friction and anchor set
    anchor_info = []
    elong = {}
    sig_left = sig_right = None
    if model.stressing_end in ("left", "both"):
        sf = friction_stress(model.sigma_jack, theta_l, x, fr)
        r = apply_anchor_set(x, sf, Ep, model.anchor_set)
        sig_left = (sf, r.sigma)
        anchor_info.append({"end": "left", "L_set": r.L_set, "short": r.short_tendon,
                            "loss": r.loss_at_anchor, "sigma_anchor": r.sigma[0],
                            "sigma_at_Lset": r.sigma_at_Lset})
    if model.stressing_end in ("right", "both"):
        xr = (L - x)[::-1]
        th_r = profile.angle_from_right(x)[::-1]
        sf = friction_stress(model.sigma_jack, th_r, xr, fr)
        r = apply_anchor_set(xr, sf, Ep, model.anchor_set)
        sig_right = (sf[::-1], r.sigma[::-1])
        anchor_info.append({"end": "right", "L_set": r.L_set, "short": r.short_tendon,
                            "loss": r.loss_at_anchor, "sigma_anchor": r.sigma[0],
                            "sigma_at_Lset": r.sigma_at_Lset})
    if model.stressing_end not in ("left", "right", "both"):
        raise ValueError("stressing.end must be 'left', 'right' or 'both'")
    if sig_left and sig_right:
        s_fr = np.maximum(sig_left[0], sig_right[0])
        s_set = np.maximum(sig_left[1], sig_right[1])
        cross = int(np.argmin(np.abs(sig_left[0] - sig_right[0])))
        elong["left"] = np.trapezoid(s_fr[:cross + 1], x[:cross + 1]) / Ep * 1000.0
        elong["right"] = np.trapezoid(s_fr[cross:], x[cross:]) / Ep * 1000.0
    else:
        s_fr, s_set = sig_left if sig_left else sig_right
        elong[model.stressing_end] = np.trapezoid(s_fr, x) / Ep * 1000.0

    E_member = model.concrete.modulus(model.code)
    frames = _frame.build(model, lay, E_member)                               # restraint of every support
    EI = _frame.stiffen(E_member * 1000.0 * I_sp[span_of_el], x, profile.supports, frames)   # per element
    beam = ContinuousBeam(x, profile.supports, EI, [f.K for f in frames])
    xs_mid = 0.5 * (x[1:] + x[:-1])
    e_mid = yc_sp[span_of_el] - profile.y(xs_mid)
    x_st = np.repeat(x, 2)[1:-1]                                              # station coordinates
    e_st = yc_sp[span_of_st] - profile.y(x_st)

    def pt_moments(sigma_nodes: np.ndarray):
        P_nodes = sigma_nodes * model.Aps / 1000.0          # kN
        P_mid = np.interp(xs_mid, x, P_nodes)
        res = beam.solve(kappa0=(-P_mid * e_mid) / EI)
        M1 = -np.interp(res.x, x, P_nodes) * e_st
        return M1, res.M, res.x

    sw_sp = A_sp * model.concrete.density                      # kN/m, per span
    ne = len(x) - 1
    r_sw = beam.solve(q=sw_sp[span_of_el])
    xs = r_sw.x
    M_sw = r_sw.M
    le = np.diff(x)

    def shear(M: np.ndarray, q: np.ndarray | float = 0.0) -> np.ndarray:
        """Shear V = dM/dx at the stations [kN] from the end moments and the load of every element."""
        pairs = M.reshape(-1, 2)
        mean = (pairs[:, 1] - pairs[:, 0]) / le
        half = np.broadcast_to(np.asarray(q, dtype=float), le.shape) * le / 2.0
        return np.column_stack([mean + half, mean - half]).ravel()

    def node_avg(Mst: np.ndarray) -> np.ndarray:
        pairs = Mst.reshape(-1, 2)
        out = np.empty(len(x))
        out[0] = pairs[0, 0]
        out[-1] = pairs[-1, 1]
        out[1:-1] = 0.5 * (pairs[:-1, 1] + pairs[1:, 0])
        return out

    # 4 elastic shortening
    A_n, I_n = A_sp[span_of_node], I_sp[span_of_node]        # section at the nodes
    M1s, M2s, _ = pt_moments(s_set)
    Mn = node_avg(M1s + M2s + M_sw)
    P_set = s_set * model.Aps / 1000.0
    sigma_c = P_set / A_n / 1000.0 - Mn * e / I_n / 1000.0   # compression +, MPa
    Eci = model.concrete.modulus(model.code, at_transfer=True)
    loss_es = elastic_shortening_loss(float(np.mean(sigma_c)), Ep, Eci, model.stressing_groups)
    s_t = s_set - loss_es

    # line loads
    w_sp = np.array([model.span_width(j) if model.loads.load_unit == "kN/m2" else 1.0 for j in range(nsp)])
    q_sdl_sp = model.loads.superimposed_dead * w_sp
    q_ll_sp = model.loads.live * w_sp
    M_sdl = beam.solve(q=q_sdl_sp[span_of_el]).M
    V_dead = shear(M_sw, sw_sp[span_of_el]) + shear(M_sdl, q_sdl_sp[span_of_el])
    ll_parts, vl_parts = [], []
    for j in range(nsp):
        qj = np.where(span_of_el == j, q_ll_sp[j], 0.0)
        ll_parts.append(beam.solve(q=qj).M)
        vl_parts.append(shear(ll_parts[-1], qj))
    ll_parts, vl_parts = np.array(ll_parts), np.array(vl_parts)
    if model.loads.live_pattern:
        M_ll_max = np.clip(ll_parts, 0, None).sum(axis=0)
        M_ll_min = np.clip(ll_parts, None, 0).sum(axis=0)
        V_ll_max = np.clip(vl_parts, 0, None).sum(axis=0)
        V_ll_min = np.clip(vl_parts, None, 0).sum(axis=0)
    else:
        M_ll_max = M_ll_min = ll_parts.sum(axis=0)
        V_ll_max = V_ll_min = vl_parts.sum(axis=0)
    M_ll_all = ll_parts.sum(axis=0)

    # 5 long-term
    lt = model.long_term
    if lt.method == "lump_sum":
        loss_lt = lt.loss
    elif lt.method == "none":
        loss_lt = 0.0
    elif lt.method == "ec2":
        M1t, M2t, _ = pt_moments(s_t)
        Mqp = node_avg(M1t + M2t + M_sw + M_sdl + model.loads.psi2 * M_ll_all)
        P_t = s_t * model.Aps / 1000.0
        sc_qp = float(np.mean(P_t / A_n / 1000.0 - Mqp * e / I_n / 1000.0))
        s_pi = float(np.mean(s_t))
        d_pr = ec2_relaxation_ratio(s_pi / model.strand.fpk, lt.t_hours, lt.rho1000, lt.relax_class) * s_pi
        zcp = float(np.sqrt(np.mean(e**2)))
        loss_lt = ec2_time_dependent_loss(lt.eps_cs, Ep, model.concrete.modulus(model.code), lt.phi,
                                          sc_qp, d_pr, model.Aps / 1e6, float(np.mean(A_n)), float(np.mean(I_n)), zcp)
        notes.append(f"EC2 Eq. 5.46: sigma_c,QP(avg) = {sc_qp:.2f} MPa, relaxation = {d_pr:.1f} MPa, "
                     f"z_cp(rms) = {zcp*1000:.0f} mm, phi = {lt.phi}, eps_cs = {lt.eps_cs:.2e}.")
    else:
        raise ValueError("long_term.method must be 'lump_sum', 'ec2' or 'none'")
    s_eff = s_t - loss_lt

    # 6 PT moments
    M1_t, M2_t, _ = pt_moments(s_t)
    M1_e, M2_e, _ = pt_moments(s_eff)

    # 8 stresses
    # section of the span each station belongs to: at a change of section both sides are checked
    A, I = A_sp[span_of_st], I_sp[span_of_st]
    yb = np.array([p.yb for p in lay.props])[span_of_st]
    yt = np.array([p.yt for p in lay.props])[span_of_st]
    P_t_st = _interp_stations(xs, x, s_t) * model.Aps / 1000.0
    P_e_st = _interp_stations(xs, x, s_eff) * model.Aps / 1000.0

    # Supports with columns: the checks use the sections at the faces of the columns (ACI 318-19
    # 7.4.2.1 / 8.4.2.1 / 9.4.2.1, EN 1992-1-1 5.3.2.2(3)); a station inside a column shows the face.
    face = _frame.face_map(xs, span_of_st, profile.supports, frames,
                           limit=0.175 if model.code == "ACI318-19" else None)

    def at_face(values):
        return values if face is None else face(values)
    x_design = xs if face is None else face.x

    def fibre(P, Mmax, Mmin, name):
        top = [-P / A / 1000 - M * yt / I / 1000 for M in (Mmax, Mmin)]
        bot = [-P / A / 1000 + M * yb / I / 1000 for M in (Mmax, Mmin)]
        return StressState(name, *(at_face(v) for v in (np.maximum(*top), np.minimum(*top),
                                                         np.maximum(*bot), np.minimum(*bot))))

    Mpt_t, Mpt_e = M1_t + M2_t, M1_e + M2_e
    st_transfer = fibre(P_t_st, Mpt_t + M_sw, Mpt_t + M_sw, "transfer")
    base = Mpt_e + M_sw + M_sdl
    st_total = fibre(P_e_st, base + M_ll_max, base + M_ll_min, "service")
    p2 = model.loads.psi2
    st_sust = fibre(P_e_st, base + p2 * M_ll_max, base + p2 * M_ll_min, "sustained")

    # 9 equivalent loads (effective prestress)
    seg_loads = []
    for seg in profile.segments:
        m = (x >= seg.x0) & (x <= seg.x1)
        P_avg = float(np.mean(s_eff[m])) * model.Aps / 1000.0
        seg_loads.append(SegmentLoad(seg.x0, seg.x1, P_avg * seg.curvature))
    point_loads = []
    for xk, dslope in profile.kinks():
        Pk = float(np.interp(xk, x, s_eff)) * model.Aps / 1000.0
        point_loads.append((xk, Pk * dslope, "kink"))
    for xe_, sgn in ((0.0, 1.0), (L, -1.0)):
        Pk = float(np.interp(xe_, x, s_eff)) * model.Aps / 1000.0
        slope = float(profile.slope(xe_)[0])
        # anchor force acts on the concrete along the tendon tangent, pointing into the member
        point_loads.append((xe_, sgn * Pk * slope, "anchor (vertical)"))
    # Balanced load of a span = length-weighted upward load of the two parabolas that meet at
    # the low point (the "central" concave-up region). The downward reverse-curvature loads
    # near the supports are reported separately; they are carried directly into the supports.
    span_balance = []
    for j, (a, b) in enumerate(zip(profile.supports[:-1], profile.supports[1:])):
        xl = a + model.spans[j].low_at * (b - a)
        central = [sl for sl in seg_loads if abs(sl.x1 - xl) < 1e-9 or abs(sl.x0 - xl) < 1e-9]
        w_bal = sum(sl.w_up * (sl.x1 - sl.x0) for sl in central) / sum(sl.x1 - sl.x0 for sl in central)
        reverse = [sl.w_up for sl in seg_loads if sl.x0 >= a - 1e-9 and sl.x1 <= b + 1e-9
                   and sl not in central and abs(sl.w_up) > 1e-9]
        sw, q_sdl = float(sw_sp[j]), float(q_sdl_sp[j])
        span_balance.append({"span": j + 1, "w_bal": w_bal, "w_reverse": reverse, "sw": sw, "sdl": q_sdl,
                             "pct_sw": 100.0 * w_bal / sw if sw else float("nan"),
                             "pct_dead": 100.0 * w_bal / (sw + q_sdl) if sw + q_sdl else float("nan")})
    # changes of section: the couple P x (shift of centroid) that the eccentricity already contains
    steps = []
    for k, shift in lay.steps():
        Pk = float(np.interp(profile.supports[k], x, s_eff)) * model.Aps / 1000.0
        steps.append({"support": k + 1, "x": profile.supports[k], "shift_mm": shift * 1000.0, "P": Pk,
                      "moment": Pk * abs(shift)})
    if steps:
        notes.append("Section per span: " + ("tops" if lay.align == "top" else "soffits") + " flush. "
                     "Eccentricity, stiffness, self weight and fibre stresses use the section of each span. "
                     "At a change of section the centroid shifts and the primary moment jumps by P x shift: "
                     + "; ".join(f"S{s_['support']}: {s_['shift_mm']:+.0f} mm, {s_['moment']:.0f} kN*m" for s_ in steps)
                     + ". Stresses there are checked with both sections.")

    # 10 checks
    checks: list[Check] = []
    s = model.strand
    lim_t = code.stressing_limits(s.fpk, s.fp01k)
    checks.append(check_max("Jacking stress", model.sigma_jack, lim_t["jacking"], "live end"))
    if model.code == "ACI318-19":
        for a in anchor_info:
            checks.append(check_max("Stress at anchorage after transfer", a["sigma_anchor"],
                                    lim_t["anchorage_after_transfer"], f"{a['end']} anchor"))
        lim_c = code.concrete_stress_limits(model.concrete.fc, model.concrete.fci, model.member)
    else:
        i_max = int(np.argmax(s_set))
        checks.append(check_max("Max tendon stress after seating", float(s_set[i_max]),
                                lim_t["after_transfer_max"], f"x = {x[i_max]:.2f} m",
                                "Often governs at x = L_set, not at the anchor"))
        lim_c = code.concrete_stress_limits(model.concrete.fc, model.concrete.fci,
                                            model.concrete.fctm(), model.concrete.fctm(True))

    def stress_checks(stt, ten_key, comp_key, mask, where=""):
        """Worst tension and compression of a stress state over the stations selected by mask."""
        xm = x_design[mask]
        for fib, mx, mn in (("top", stt.top_max, stt.top_min), ("bottom", stt.bot_max, stt.bot_min)):
            mx, mn = mx[mask], mn[mask]
            tmax, xt, cmin, xc = float(np.max(mx)), float(xm[np.argmax(mx)]), float(np.min(mn)), float(xm[np.argmin(mn)])
            if ten_key and tmax > 0:
                adv = lim_c[ten_key].advisory
                over = tmax > lim_c[ten_key].value + 1e-9
                bars = over and stt.name == "transfer" and model.code == "ACI318-19"
                checks.append(check_max(f"{stt.name.capitalize()} tension, {fib} fibre{where}", tmax,
                                        lim_c[ten_key], f"x = {xt:.2f} m",
                                        "Exceeding f_ctm: section cracks - crack-width check required "
                                        "(not implemented)" if adv and over else
                                        "Above the limit: bonded reinforcement for the total tensile force is "
                                        "required (24.5.3.2.1) - see 'Reinforcement for transfer tension'"
                                        if bars else "", advisory=bars))
            checks.append(check_max(f"{stt.name.capitalize()} compression, {fib} fibre{where}", cmin,
                                    lim_c[comp_key], f"x = {xc:.2f} m"))

    everywhere = np.ones(len(xs), dtype=bool)
    # ACI Tables 24.5.3.1 / 24.5.3.2: higher transfer limits at the ends of simply supported members.
    # The code does not define the length of an "end": it is the user's input (model.end_zone).
    ends = np.zeros(len(xs), dtype=bool)
    if model.code == "ACI318-19" and model.simply_supported:
        if model.end_zone > 0:
            ends = (xs <= xs[0] + model.end_zone + 1e-9) | (xs >= xs[-1] - model.end_zone - 1e-9)
            notes.append(f"Transfer stresses within {model.end_zone:g} m of each end are checked against the limits "
                         f"for ends of simply supported members (ACI 318-19 Tables 24.5.3.1 and 24.5.3.2: "
                         f"0.70 f'ci, 0.50 sqrt(f'ci)). This length is an input: the code does not define it.")
        else:
            notes.append("Simply supported member: ACI 318-19 allows higher transfer stresses at the ends "
                         "(0.70 f'ci, 0.50 sqrt(f'ci)). They are not used because the end zone length is 0 "
                         "(Stressing - End zone).")
    elif model.end_zone > 0:
        notes.append("The end zone length is ignored: the higher transfer limits apply only to ACI 318-19 and to a "
                     "simply supported member (one span, no rotational restraint).")
    stress_checks(st_transfer, "transfer_tension", "transfer_compression", ~ends,
                  ", away from the ends" if ends.any() else "")
    if ends.any():
        stress_checks(st_transfer, "transfer_tension_end", "transfer_compression_end", ends,
                      ", simply supported end")
    stress_checks(st_total, "service_tension", "service_compression_total", everywhere)
    stress_checks(st_sust, None, "service_compression_sustained", everywhere)
    if lay.prismatic:
        precomp = float(np.mean(s_eff)) * model.Aps / 1000.0 / props.A / 1000.0
    else:       # every span must have the minimum precompression on its own section
        pa = [float(np.mean(s_eff[(x >= a - 1e-9) & (x <= b + 1e-9)])) * model.Aps / 1000.0 / A_sp[j] / 1000.0
              for j, (a, b) in enumerate(zip(profile.supports[:-1], profile.supports[1:]))]
        precomp = min(pa)
        notes.append("Average precompression P/A per span: " + ", ".join(f"{v:.2f}" for v in pa)
                     + " MPa; the smallest is checked.")
    pc = code.min_precompression()
    if model.member == "two-way slab":
        c = check_min("Average effective precompression P/A", precomp, pc)
        if pc.advisory:
            c = Check(c.name, c.clause, c.demand, c.limit, c.unit, c.ok, c.kind, c.location,
                      "guidance value", c.verified, True)
        checks.append(c)

    # 11 ultimate limit state: factored actions (secondary effects of prestress with their own factor)
    gf = code.LOAD_FACTORS
    V2_e = shear(M2_e)

    def factored(dead, live_max, live_min, secondary):
        hi = gf["dead"] * dead + gf["live"] * live_max
        lo = gf["dead"] * dead + gf["live"] * live_min
        if code.DEAD_ONLY_FACTOR:                     # ACI Eq. 5.3.1a
            hi = np.maximum(hi, code.DEAD_ONLY_FACTOR * dead)
            lo = np.minimum(lo, code.DEAD_ONLY_FACTOR * dead)
        return hi + gf["secondary"] * secondary, lo + gf["secondary"] * secondary

    Mu_max, Mu_min = factored(M_sw + M_sdl, M_ll_max, M_ll_min, M2_e)
    Vu_max, Vu_min = factored(V_dead, V_ll_max, V_ll_min, V2_e)
    notes.append(f"ULS demand uses {code.LOAD_FACTOR_CLAUSE}.")
    if model.loads.live_pattern:
        notes.append("Live load: envelope of every span-loading pattern (influence superposition).")

    # 12 moments taken by the columns: the unbalanced moment of every joint, per load case
    def joint(M):
        return _frame.unbalanced(M, model.elements_per_span, nsp)
    j_dead, j_sec = joint(M_sw + M_sdl), joint(M2_e)
    j_parts = np.array([joint(p) for p in ll_parts])
    if model.loads.live_pattern:
        j_ll_max, j_ll_min = np.clip(j_parts, 0, None).sum(axis=0), np.clip(j_parts, None, 0).sum(axis=0)
    else:
        j_ll_max = j_ll_min = j_parts.sum(axis=0)
    ju_max, ju_min = factored(j_dead, j_ll_max, j_ll_min, j_sec)
    frame_rows = [{"support": k + 1, "frame": f, "M_dead": float(j_dead[k]), "M_live_max": float(j_ll_max[k]),
                   "M_live_min": float(j_ll_min[k]), "M_secondary": float(j_sec[k]),
                   "Mu_max": float(ju_max[k]), "Mu_min": float(ju_min[k])} for k, f in enumerate(frames)]
    if any(f.source == "columns" for f in frames):
        col = model.columns
        notes.append("Equivalent frame: the supports are restrained by their columns"
                     + (" through torsional members (ACI 318-14 8.11.5)" if any(f.Kt is not None for f in frames)
                        else "")
                     + (", with the column rigid inside the member and the member stiffened inside the column "
                        "(8.11.3, 8.11.4)" if col.rigid_joint else ", without rigid joint zones")
                     + ". Sway is not considered.")
    if face is not None:
        aci = model.code == "ACI318-19"
        notes.append("Supports with columns: stresses and strength are checked at the faces of the columns ("
                     + ("ACI 318-19 7.4.2.1 / 8.4.2.1 / 9.4.2.1; not farther than 0.175 l1 from the column centre, "
                        "ACI 318-14 8.11.6.1" if aci else "EN 1992-1-1 5.3.2.2(3)")
                     + "): " + ", ".join(f"S{k + 1} at {max(a, b) * 1000:.0f} mm" for k, a, b in face.faces)
                     + " from the centreline. Inside a column the diagrams of the stresses and of the design "
                     "moments show the value at its face; the Moments tab keeps the moments of the frame analysis."
                     + ("" if aci else " The note to 5.3.2.2(3) - a moment at the face of at least 0.65 of the "
                        "full fixed end moment - is NOT applied: check it where a support is close to fixed."))
    uls_checks, uls, uls_notes = _strength.evaluate(
        model, code, xs=xs, span_of_st=span_of_st, profile=profile,
        sigma_st=at_face(_interp_stations(xs, x, s_eff)), e_st=at_face(e_st), Mu_max=at_face(Mu_max),
        Mu_min=at_face(Mu_min), Vu_max=Vu_max, Vu_min=Vu_min, service=st_total, face=face,
        transfer=st_transfer if model.code == "ACI318-19" else None,
        transfer_limit=(np.where(ends, lim_c["transfer_tension_end"].value, lim_c["transfer_tension"].value)
                        if model.code == "ACI318-19" else None))
    checks += uls_checks
    notes += uls_notes

    limits = {**{f"tendon:{k}": v for k, v in lim_t.items()}, **{f"concrete:{k}": v for k, v in lim_c.items()}}
    return Results(model, profile, props, x, cgs_m * 1000.0, e, theta_l, s_fr, s_set, s_t, s_eff,
                   loss_es, loss_lt, anchor_info, elong, xs, M1_e, M2_e, M2_t, M1_t, M_sw, M_sdl,
                   M_ll_max, M_ll_min, Mu_max, Mu_min, [st_transfer, st_total, st_sust],
                   seg_loads, point_loads, span_balance, checks, limits, precomp, notes, steps,
                   Vu_max, Vu_min, uls, frame_rows)
