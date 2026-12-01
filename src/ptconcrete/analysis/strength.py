"""Ultimate limit state: flexural strength, minimum reinforcement and one-way shear.

Called by ``run.analyse`` once the factored moments and shears are known. The section
calculations are in ``ptconcrete.flexure`` (code independent) and in the code modules
(``flexural_strength``, ``shear_strength``, ``minimum_reinforcement_values``).

What is checked, per region of the member:

* flexural strength at every station; the governing station of each span (sagging) and of each
  support (hogging) is reported;
* minimum reinforcement: ACI 318-19 7.6.2 / 8.6.2 / 9.6.2, EN 1992-1-1 9.2.1.1;
* one-way shear outside the support zones (ACI h/2, EC2 d from the support face), with the
  links of each span, and the minimum links of beams.

What is designed (required reinforcement, not a check):

* the bar area with which the flexural strength equals the factored moment, at every station
  and on both faces; per region the largest of these, the area for the cracking rule and the
  minimum reinforcement are collected in ``data["reinforcement"]``;
* the links with which the shear strength equals the factored shear, at every station; inside
  the support zones the value of the critical section is kept.

Modelling decisions (see the theory manual):

* bottom bars are given per span and top bars per support; a station uses the bottom bars of its
  span and the top bars of the nearest support. Curtailment and anchorage are not checked;
* bars in the compression zone are ignored;
* moments are those at the support centrelines, or at the column faces where a support has columns
  (``face``); no redistribution;
* the vertical component of the tendon force is not deducted from the shear;
* punching shear is not checked: the model is a strip and has no column geometry.
"""

from __future__ import annotations

import numpy as np

from .. import flexure
from ..codes.base import Check
from ..section import RectangularSection

UNIT_M, UNIT_V, UNIT_A, UNIT_L = "kN·m", "kN", "mm²", "mm²/m"


def _check(name, clause, demand, limit, unit, kind, location="", note="", verified=True, advisory=False) -> Check:
    ok = (demand <= limit * (1 + 1e-9) + 1e-9) if kind == "max" else (demand >= limit * (1 - 1e-9) - 1e-9)
    return Check(name, clause, float(demand), float(limit), unit, bool(ok), kind, location, note, verified, advisory)


def evaluate(model, code, *, xs, span_of_st, profile, sigma_st, e_st, Mu_max, Mu_min, Vu_max, Vu_min, service,
             face=None, transfer=None, transfer_limit=None):
    """Return (checks, data for the report, notes).

    ``face`` (frame.FaceMap or None): with columns the moments, stresses and tendon data arrive
    already moved to the faces of the columns; the tendon height is moved here and positions are
    reported at the face. ``transfer`` and ``transfer_limit`` (stress state and tension limit at
    transfer, ACI only): where the limit is exceeded the bonded reinforcement for the whole
    tensile force is worked out (ACI 318-19 24.5.3.2.1).
    """
    aci = model.code == "ACI318-19"
    lay, rf, conc, strand = model.lay, model.reinforcement, model.concrete, model.strand
    nsp = len(model.spans)
    sup = np.asarray(profile.supports, dtype=float)
    widths = np.asarray(list(profile.support_widths or []) or [0.0] * (nsp + 1), dtype=float) / 1000.0
    near = np.argmin(np.abs(xs[:, None] - sup[None, :]), axis=1)
    sym = code.RESISTANCE_SYMBOLS
    Ap = model.Aps

    def per_span(values):
        return np.asarray(values, dtype=float)[span_of_st]

    h = per_span([p.h for p in lay.props])
    soffit = per_span(lay.soffit)
    A = per_span([p.A for p in lay.props])
    Zb = per_span([p.Zb for p in lay.props])
    Zt = per_span([p.Zt for p in lay.props])
    y = profile.y(xs)                                         # tendon height above the datum
    xr = xs                                                   # position each station stands for
    if face is not None:
        y, xr = face(y), face.x
    geo = {True: [flexure.layers(s, True) for s in lay.sections],
           False: [flexure.layers(s, False) for s in lay.sections]}
    bw = per_span([(s.b if isinstance(s, RectangularSection) else s.bw) / 1000.0 for s in lay.sections])
    clear = [max(model.spans[j].length - 0.5 * (widths[j] + widths[j + 1]), 1e-6) for j in range(nsp)]
    l_over_h = per_span([clear[j] / lay.props[j].h for j in range(nsp)])
    side = {True: {"dp": soffit + h - y, "ds": h - rf.axis_bottom / 1000.0, "As": per_span(rf.bottom)},
            False: {"dp": y - soffit, "ds": h - rf.axis_top / 1000.0, "As": np.asarray(rf.top, dtype=float)[near]}}

    def strength(sagging, idx=slice(None), As=None):
        t1, w1, w2 = (per_span([g[k] for g in geo[sagging]])[idx] for k in range(3))
        s = side[sagging]
        return code.flexural_strength(t1, w1, w2, h[idx], conc.fc, Ap, s["dp"][idx], sigma_st[idx], strand,
                                      model.bonded, s["As"][idx] if As is None else As, s["ds"][idx], rf.fy, rf.Es,
                                      l_over_h[idx])

    cap = {True: strength(True), False: strength(False)}
    MRd = {k: v["MRd"] for k, v in cap.items()}

    As_cap = 0.04 * A * 1e6                                   # more than 4 % of the section: not a bar problem

    def bars_for(sagging, idx, target):
        """Bar area [mm^2] at the stations idx with which MRd = target (0: the tendons are enough)."""
        idx = np.asarray(idx)
        return flexure.bars_for(lambda As, k: strength(sagging, idx[k], As)["MRd"], target, As_cap[idx])

    everywhere = np.arange(len(xs))
    As_need = {True: bars_for(True, everywhere, np.maximum(Mu_max, 0.0)),
               False: bars_for(False, everywhere, np.maximum(-Mu_min, 0.0))}
    As_min = {True: np.zeros(len(xs)), False: np.zeros(len(xs))}
    As_crack = {True: np.zeros(len(xs)), False: np.zeros(len(xs))}

    checks: list[Check] = []
    notes: list[str] = []
    flex_rows, min_rows, shear_rows = [], [], []
    verified = code.STRENGTH_VERIFIED
    flex_clause = ("ACI 318-19 22.2, 21.2.2, " + ("20.3.2.3.1" if model.bonded else "20.3.2.4.1") if aci else
                   "EN 1992-1-1 6.1, 3.1.7(3), " + ("3.3.6" if model.bonded else "5.10.8(2)"))

    # regions: (label, sagging?, stations, bar area, index for the minimum reinforcement rules)
    regions = []
    for j in range(nsp):
        regions.append((f"span {j + 1}", True, np.where((span_of_st == j) & (Mu_max > 1e-6))[0], rf.bottom[j], j))
    for k in range(nsp + 1):
        regions.append((f"support S{k + 1}", False, np.where((near == k) & (Mu_min < -1e-6))[0], rf.top[k], k))

    governing = {}                                            # (sagging, index) -> station
    design = {}                                               # (sagging, index) -> required bars of the region
    for label, sagging, idx, As_reg, n in regions:
        rec = design[(sagging, n)] = {"region": label, "face": "bottom" if sagging else "top",
                                      "provided": float(As_reg), "strength": 0.0, "x": None, "crack": None,
                                      "x_crack": None, "minimum": None, "rule": "", "min_text": "",
                                      "active": bool(len(idx)), "idx": idx,
                                      "ref": int(np.where(span_of_st == n if sagging else near == n)[0][0])}
        if not len(idx):
            continue
        Mu = (Mu_max if sagging else -Mu_min)[idx]
        i = int(idx[int(np.argmax(Mu / np.maximum(MRd[sagging][idx], 1e-9)))])
        governing[(sagging, n)] = i
        c = cap[sagging]
        mu, mrd = float((Mu_max if sagging else -Mu_min)[i]), float(MRd[sagging][i])
        need = float(As_need[sagging][i])
        rec["ref"] = i
        a = As_need[sagging][idx]
        worst = int(idx[int(np.argmax(np.where(np.isnan(a), np.inf, a)))])
        rec["strength"] = float(As_need[sagging][worst])
        rec["x"] = float(xr[worst] if rec["strength"] != 0.0 else xr[i])
        txt = (f"c = {c['c'][i] * 1000:.0f} mm, {sym['sp']} = {c['sp'][i]:.0f} MPa"
               + (f", φ = {c['factor'][i]:.2f}" if c["factor"] is not None else f", x/d = {c['x_over_d'][i]:.2f}")
               + (f"; bars for strength {need:.0f} mm²" if need == need and need > As_reg + 0.5 else "")
               + ("; strength cannot be reached with bars alone" if need != need else ""))
        kind = "sagging" if sagging else "hogging"
        checks.append(_check(f"Flexural strength, {kind}, {label}", flex_clause, mu, mrd, UNIT_M, "max",
                             f"x = {xr[i]:.2f} m", txt, verified))
        flex_rows.append({"region": label, "kind": kind, "x": float(xr[i]), "Mu": mu, "MRd": mrd,
                          "c": float(c["c"][i]) * 1000, "a": float(c["a"][i]) * 1000, "sp": float(c["sp"][i]),
                          "fs": float(c["fs"][i]), "factor": None if c["factor"] is None else float(c["factor"][i]),
                          "eps_t": float(c["eps_t"][i]), "dp": float(side[sagging]["dp"][i]) * 1000,
                          "ds": float(side[sagging]["ds"][i]) * 1000, "As": float(As_reg), "As_req": need})
    if aci and np.any(sigma_st < 0.5 * strand.fpk):
        notes.append("The effective tendon stress is below 0.5 fpu at some sections: the fps expressions of "
                     "ACI 318-19 20.3.2.3.1 / 20.3.2.4.1 do not apply there and fps = fse is used.")

    # ------------------------------------------------------------------ minimum reinforcement
    P = sigma_st * Ap / 1000.0                                # kN
    fct = (code.modulus_of_rupture(conc.fc) if aci else code.cracking_strength(conc.fc, conc.fctm()))
    fct_st = fct.value * code.flexural_tensile_factor(h)      # EC2: f_ctm,fl, depends on the depth
    Mcr = {True: Zb * (fct_st + P / A / 1000.0) * 1000.0 + P * e_st,
           False: Zt * (fct_st + P / A / 1000.0) * 1000.0 - P * e_st}
    vals = (code.minimum_reinforcement_values(conc.fc, rf.fy) if aci else
            code.minimum_reinforcement_values(conc.fc, conc.fctm(), rf.fy))
    crack_rule = (aci and model.bonded) or (not aci and not model.bonded)

    def adjacent(k):
        return [j for j in (k - 1, k) if 0 <= j < nsp]

    for label, sagging, idx, As_reg, n in regions:
        i = governing.get((sagging, n))
        kind = "sagging" if sagging else "hogging"
        if i is not None and crack_rule:
            f = vals["cracking_factor"]
            mcr, mrd = float(Mcr[sagging][i]), float(MRd[sagging][i])
            mu = float((Mu_max if sagging else -Mu_min)[i])
            note = f"Mcr = {mcr:.0f} kN·m with {'fr' if aci else 'fctm,fl'} = {fct_st[i]:.2f} MPa"
            if aci and mrd >= 2.0 * mu and mrd < f.value * mcr:
                note += ("; the flexural strength is at least twice the required strength - this check need not "
                         "be satisfied if the shear strength is too (7.6.2.2 / 8.6.2.2.1 / 9.6.2.2)")
            checks.append(_check(f"Strength above cracking ({f.value:g} Mcr), {kind}, {label}", f.clause, mrd,
                                 f.value * mcr, UNIT_M, "min", f"x = {xr[i]:.2f} m", note,
                                 f.verified and fct.verified))
            min_rows.append({"region": label, "kind": kind, "rule": f"{sym['M']} ≥ {f.value:g} Mcr",
                             "provided": mrd, "required": f.value * mcr, "unit": UNIT_M, "note": note})
            design[(sagging, n)].update(
                crack=float(bars_for(sagging, [i], np.array([f.value * mcr]))[0]), x_crack=float(xr[i]))
            As_crack[sagging][idx] = design[(sagging, n)]["crack"]
        secs = [lay.sections[n]] if sagging else [lay.sections[j] for j in adjacent(n)]
        if aci and model.member == "two-way slab":
            if sagging:
                if not len(idx):                              # no positive moment region in this span
                    continue
                m = int(idx[int(np.argmax(service.bot_max[idx]))])
                ft, top = float(service.bot_max[m]), float(service.top_min[m])
                if ft <= vals["ft_not_required"].value:
                    min_rows.append({"region": label, "kind": kind, "rule": "Table 8.6.2.3: not required",
                                     "provided": float(As_reg), "required": 0.0, "unit": UNIT_A,
                                     "note": f"ft = {ft:.2f} MPa ≤ {vals['ft_not_required'].value:.2f} MPa"})
                    design[(sagging, n)].update(minimum=0.0, rule="ACI 318-19 Table 8.6.2.3",
                                                min_text="not required")
                    continue
                depth = float(h[m]) * ft / (ft - min(top, 0.0))           # tension zone, linear stresses
                Nc = 0.5 * ft * depth * float(bw[m]) * 1000.0             # kN
                req = Nc * 1000.0 / vals["nc_steel_stress"].value
                note = f"ft = {ft:.2f} MPa at x = {xr[m]:.2f} m, tension zone {depth * 1000:.0f} mm, Nc = {Nc:.0f} kN"
                if model.bonded and (y[m] - soffit[m]) <= depth:
                    req = max(req - Ap, 0.0)
                    note += f"; reduced by the bonded tendon area {Ap:.0f} mm² in the tension zone"
                cv, ratio = vals["nc_steel_stress"], "Nc / (0.5 fy)"
            else:
                cv = vals["acf_ratio"]
                ratio = f"{cv.value * 100:g} % Acf"
                near_spans = adjacent(n)
                slab = max((s.h if isinstance(s, RectangularSection) else s.hf) for s in secs) / 1000.0
                # the orthogonal strip is as wide as half the span on either side of this support
                across = sum(0.5 * model.spans[j].length for j in near_spans)
                if len(near_spans) == 1:                      # end support: to the outer face of the column
                    across += 0.5 * widths[n]
                a_here, a_across = max(lay.props[j].A for j in near_spans), slab * across
                req = cv.value * max(a_here, a_across) * 1e6
                note = (f"Acf = {max(a_here, a_across) * 1e6:.0f} mm²: the greater of this strip "
                        f"({a_here * 1e6:.0f} mm²) and the orthogonal strip, taken as the slab thickness times "
                        f"half the adjacent span(s), {across:.2f} m ({a_across * 1e6:.0f} mm²); applies where the "
                        "support is a column")
        elif aci and not model.bonded:
            if i is None:
                continue
            cv = vals["act_ratio"]
            ratio = f"{cv.value * 100:g} % Act"
            act = max(flexure.tension_zone_area(s, bottom=sagging) for s in secs) * 1e6
            req, note = cv.value * act, f"Act = {act:.0f} mm²"
        elif not aci:
            if i is None:
                continue
            cv = vals["as_min_ratio"]
            ratio = f"{cv.value * 100:.3g} % bt·d"
            if sagging:
                s0 = secs[0]
                bt = (s0.b if isinstance(s0, RectangularSection) else s0.bw) / 1000.0
            else:
                bt = max(flexure.tension_zone_area(s, bottom=False) / s.props().yt for s in secs)
            d = float(side[sagging]["ds"][i])
            req = cv.value * bt * d * 1e6
            note = f"bt = {bt * 1000:.0f} mm, d = {d * 1000:.0f} mm"
            if model.bonded:
                eq = As_reg + (Ap * strand.fp01k / rf.fy if side[sagging]["dp"][i] > 0.5 * h[i] else 0.0)
                note += (f"; the code does not say whether bonded tendons count: with them (Ap fp0.1k / fyk) "
                         f"the equivalent area is {eq:.0f} mm²")
        else:
            continue
        adv = (not aci) and model.bonded
        checks.append(_check(f"Minimum bonded reinforcement, {'bottom' if sagging else 'top'}, {label}", cv.clause,
                             As_reg, req, UNIT_A, "min", "", note, cv.verified, adv))
        min_rows.append({"region": label, "kind": kind, "rule": cv.clause, "provided": float(As_reg),
                         "required": float(req), "unit": UNIT_A, "note": note})
        design[(sagging, n)].update(minimum=float(req), rule=cv.clause, min_text=ratio)
        As_min[sagging][idx] = req

    # bars for the tensile force at transfer where the tension limit is exceeded (ACI 24.5.3.2.1)
    As_tr = {True: np.zeros(len(xs)), False: np.zeros(len(xs))}
    if transfer is not None and transfer_limit is not None:
        fs = code.transfer_tension_steel_stress(rf.fy)
        for bottom, ft, fo in ((True, transfer.bot_max, transfer.top_min), (False, transfer.top_max, transfer.bot_min)):
            t1, w1, w2 = (per_span([g[k] for g in geo[not bottom]]) for k in range(3))   # from the tension face
            Nt = flexure.tension_force(t1, w1, w2, h, ft, fo)
            over = ft > transfer_limit + 1e-9
            As_tr[bottom] = np.where(over, Nt * 1000.0 / fs.value, 0.0)
            for (sagging, n), rec in design.items():
                if sagging != bottom:
                    continue
                st = np.where(span_of_st == n if bottom else near == n)[0]
                if not len(st) or not np.any(As_tr[bottom][st] > 0):
                    continue
                m = int(st[int(np.argmax(As_tr[bottom][st]))])
                rec.update(transfer=float(As_tr[bottom][m]), x_transfer=float(xr[m]))
                far = (not bottom) and abs(xs[m] - sup[n]) > 0.25 * min(model.spans[j].length for j in adjacent(n))
                checks.append(_check(
                    f"Reinforcement for transfer tension, {'bottom' if bottom else 'top'}, {rec['region']}",
                    fs.clause, rec["provided"], rec["transfer"], UNIT_A, "min", f"x = {xr[m]:.2f} m",
                    f"transfer tension {ft[m]:.2f} MPa > {transfer_limit[m]:.2f} MPa: tensile force {Nt[m]:.0f} kN "
                    f"at a steel stress of {fs.value:.0f} MPa"
                    + ("; the top bars of the support are taken to reach this section - check their length"
                       if far else ""), fs.verified))

    # resultant: the largest of the requirements at every station, and which one it is
    resultant, governs = {}, {}                # governs: 0 nothing, 1 strength, 2 cracking, 3 minimum, 4 transfer
    for bottom in (True, False):
        stack = np.vstack([As_need[bottom], As_crack[bottom], As_min[bottom], As_tr[bottom]])
        bad = np.isnan(stack).any(axis=0)
        clean = np.where(np.isnan(stack), 0.0, stack)
        resultant[bottom] = np.where(bad, np.nan, clean.max(axis=0))
        governs[bottom] = np.where(bad, 1, np.where(clean.max(axis=0) > 0, clean.argmax(axis=0) + 1, 0))

    bar_rows = []
    for (sagging, n), rec in design.items():
        idx = rec.pop("idx")
        ref = rec.pop("ref")
        named = (("strength", rec["strength"]), ("cracking rule", rec["crack"]), ("minimum", rec["minimum"]),
                 ("transfer tension", rec.get("transfer")))
        parts = [(k, v) for k, v in named if v is not None]
        if not rec["active"] and rec["minimum"] is None and rec.get("transfer") is None:
            continue                                          # no moment of this sign and no rule: nothing to say
        rec.setdefault("transfer", None)
        rec.setdefault("x_transfer", None)
        lacking = [k for k, v in parts if v != v]
        rec["required"] = float("nan") if lacking else max(v for _, v in parts)
        rec["governs"] = (lacking[0] if lacking else "-" if rec["required"] <= 0 else
                          next(k for k, v in parts if v == rec["required"]))
        rec["ok"] = bool(rec["provided"] >= rec["required"] * (1 - 1e-9) - 1e-9)
        rec["rho"] = rec["required"] / (float(bw[ref]) * float(side[sagging]["ds"][ref]) * 1e6) * 100.0   # % of bw d
        rec["rho_provided"] = rec["provided"] / (float(bw[ref]) * float(side[sagging]["ds"][ref]) * 1e6) * 100.0
        if rec["transfer"] is not None:                       # the transfer requirement may lie outside idx
            idx = np.union1d(idx, np.where(span_of_st == n if sagging else near == n)[0]).astype(int)
        r = resultant[sagging][idx] if len(idx) else np.array([])
        if lacking:
            rec["x_req"], rec["drawn"] = rec["x"], True
        elif len(r) and np.max(r) > 0:                        # middle of the stretch where the requirement peaks
            rec["x_req"], rec["drawn"] = float(np.median(xs[idx[r >= 0.999 * np.max(r)]])), True
        else:                                                 # a rule without a moment region (slab end support)
            rec["x_req"] = float(sup[n] if not sagging else 0.5 * (sup[n] + sup[n + 1]))
            rec["drawn"] = False
        bar_rows.append(rec)

    # ------------------------------------------------------------------ one-way shear
    V = np.maximum(np.abs(Vu_max), np.abs(Vu_min))
    use_pos = np.abs(Mu_max) >= np.abs(Mu_min)
    M = np.where(use_pos, np.abs(Mu_max), np.abs(Mu_min))
    dp = np.where(use_pos, side[True]["dp"], side[False]["dp"])
    ds = np.where(use_pos, side[True]["ds"], side[False]["ds"])
    As_t = np.where(use_pos, side[True]["As"], side[False]["As"])
    w_p = np.where(dp > 0.5 * h, Ap, 0.0)                     # tendon on the tension side of mid-depth
    d = np.where(w_p + As_t > 0, (w_p * dp + As_t * ds) / np.maximum(w_p + As_t, 1e-9), 0.8 * h)
    links = per_span(rf.links)
    sh = code.shear_strength(conc.fc, bw, h, d, np.maximum(dp, 0.0), Ap, sigma_st, strand, As_t, rf.fy, V, M, links,
                             rf.fyt, sigma_cp=P / A / 1000.0, Asl=As_t + (w_p if model.bonded else 0.0))
    zone = widths[near] / 2.0 + (0.5 * h if aci else sh["d"])  # ACI 9.4.3.2 / EN 1992-1-1 6.2.1(8)
    outside = np.abs(xs - sup[near]) >= zone - 1e-9
    # links for strength and minimum links at every station; a support zone keeps its critical section
    beam = model.member == "beam"
    links_calc = np.where(sh["applicable"], sh["links_req"], np.nan)
    links_low = (np.where(sh["links_needed"] if aci else True, np.broadcast_to(sh["links_min"], xs.shape), 0.0)
                 if beam else np.zeros(len(xs)))
    for j in range(nsp):
        st = np.where(span_of_st == j)[0]
        o = st[outside[st]]
        if not len(o):
            links_calc[st], links_low[st] = np.nan, 0.0
            continue
        for part, crit in ((st[xs[st] < xs[o[0]]], o[0]), (st[xs[st] > xs[o[-1]]], o[-1])):
            links_calc[part], links_low[part] = links_calc[crit], links_low[crit]
    shear_clause = ("ACI 318-19 22.5.6.2, 22.5.8.5.3, 22.5.1.2" if aci else "EN 1992-1-1 6.2.2, 6.2.3")
    for j in range(nsp):
        idx = np.where((span_of_st == j) & outside)[0]
        if not len(idx):
            continue
        i = int(idx[int(np.argmax(V[idx] / np.maximum(sh["VRd"][idx], 1e-9)))])
        ok_method = bool(np.all(sh["applicable"][idx]))
        note = (f"Vc = {sh['Vc'][i]:.0f} kN, Vs = {sh['Vs'][i]:.0f} kN, d = {sh['d'][i] * 1000:.0f} mm" if aci else
                f"VRd,c = {sh['Vc'][i]:.0f} kN" + (f", VRd,s = {sh['Vs'][i]:.0f} kN, VRd,max = {sh['Vmax'][i]:.0f} kN, "
                                                   f"cot θ = {sh['cot'][i]:.2f}" if sh["links_needed"][i] else
                                                   " (no shear reinforcement needed by calculation)"))
        lc = links_calc[idx]
        total = np.maximum(lc, links_low[idx])
        l_req = float("nan") if np.isnan(lc).any() else float(lc.max())
        l_tot = float("nan") if np.isnan(lc).any() else float(total.max())
        x_req = float(xs[idx[int(np.argmax(np.where(np.isnan(total), np.inf, total)))]])
        if not ok_method:
            note += ("; Aps fse < 0.4 (Aps fpu + As fy): Table 22.5.6.2 does not apply and Vc of 22.5.5 is not "
                     "implemented - check the shear by hand")
        elif l_req != l_req:
            note += ("; the section is too small for this shear ("
                     + ("limit on Vs, 22.5.1.2" if aci else "VRd,max with cot θ = 1") + ")")
        elif l_req > rf.links[j] + 0.5:
            note += f"; links for strength {l_req:.0f} mm²/m"
        c = _check(f"One-way shear, span {j + 1}", shear_clause, V[i], sh["VRd"][i], UNIT_V, "max",
                   f"x = {xs[i]:.2f} m", note, verified, advisory=not ok_method)
        checks.append(c if ok_method else Check(c.name, c.clause, c.demand, c.limit, c.unit, False, c.kind,
                                                c.location, c.note, c.verified, True))
        row = {"span": j + 1, "x": float(xs[i]), "V": float(V[i]), "VRd": float(sh["VRd"][i]),
               "Vc": float(sh["Vc"][i]), "Vs": float(sh["Vs"][i]), "d": float(sh["d"][i]) * 1000,
               "links": float(rf.links[j]), "links_min": 0.0, "links_req": l_req, "links_total": l_tot,
               "x_req": x_req, "note": note}
        if beam:
            needed = idx[sh["links_needed"][idx]] if aci else idx
            if len(needed):
                lmin = float(np.max(np.broadcast_to(sh["links_min"], xs.shape)[needed]))
                row["links_min"] = lmin
                clause = ("ACI 318-19 9.6.3.2, Table 9.6.3.4" if aci else "EN 1992-1-1 9.2.2(5), Eq. 9.5N")
                where = (f"needed where Vu > 0.5 φVc: x = {xs[needed[0]]:.2f} to {xs[needed[-1]]:.2f} m" if aci
                         else "required in beams also where the calculation needs no shear reinforcement (6.2.1(4))")
                checks.append(_check(f"Minimum shear reinforcement, span {j + 1}", clause, rf.links[j], lmin, UNIT_L,
                                     "min", "", where, verified))
        shear_rows.append(row)

    notes.append(f"Strength: tendons {'bonded' if model.bonded else 'unbonded'}; bars fy = {rf.fy:g} MPa with "
                 f"their centroid {rf.axis_bottom:g} mm (bottom) and {rf.axis_top:g} mm (top) from the face. Bottom "
                 "bars are taken per span and top bars per support (nearest support); curtailment and anchorage "
                 "are not checked and bars in compression are ignored. Moments are those at the "
                 + ("faces of the columns (supports with columns) or at the support centrelines"
                    if face is not None else "support centrelines") + ", without redistribution.")
    notes.append("One-way shear is checked outside the support zones ("
                 + ("h/2 from the support face, ACI 318-19 9.4.3.2" if aci else
                    "d from the support face, EN 1992-1-1 6.2.1(8)")
                 + "); the vertical component of the tendon force is not deducted. "
                 + ("" if aci else "The web width is not reduced for ducts (6.2.3(6)). ")
                 + "Punching shear is NOT checked: the model is a strip and has no column geometry.")
    data = {"MRd_pos": MRd[True], "MRd_neg": MRd[False], "Mcr_pos": Mcr[True], "Mcr_neg": Mcr[False],
            "V": V, "VRd": sh["VRd"], "Vc": sh["Vc"], "outside": outside, "flexure": flex_rows,
            "minimum": min_rows, "shear": shear_rows, "symbols": sym, "fct": fct.value,
            "fct_by_depth": bool(np.any(fct_st > fct.value * (1 + 1e-12))),
            "As_tr_bot": As_tr[True], "As_tr_top": As_tr[False],
            "crack_rule": crack_rule, "crack_factor": vals["cracking_factor"].value,
            "reinforcement": bar_rows, "As_req_bot": As_need[True], "As_req_top": As_need[False],
            "As_min_bot": As_min[True], "As_min_top": As_min[False], "As_bot": side[True]["As"],
            "As_res_bot": resultant[True], "As_res_top": resultant[False], "governs_bot": governs[True],
            "governs_top": governs[False], "supports": sup, "Mu_max": Mu_max, "Mu_min": Mu_min,
            "at_faces": face is not None,
            "As_top": side[False]["As"], "As_cap": As_cap, "links": links, "links_req": links_calc,
            "links_min": links_low, "links_max": np.broadcast_to(sh["links_max"], xs.shape)}
    return checks, data, notes
