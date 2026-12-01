"""Self-contained HTML report: results, charts, user manual, theory and verification.

The file has no external dependencies (works offline, can be e-mailed or archived).
"""

from __future__ import annotations

import datetime as _dt
import html
import json
from importlib import resources

import markdown as _md
import numpy as np

from .. import __version__
from ..analysis.run import Results
from ..section import TSection, make_layout
from ..verification import PLANNED, to_markdown
from .svg import fmt, line_chart, rebar_chart, step_segments

E = html.escape


def _doc(name: str) -> str:
    return resources.files("ptconcrete").joinpath("docs", name).read_text(encoding="utf-8")


def _md_html(text: str) -> str:
    return _md.markdown(text, extensions=["tables", "fenced_code", "toc", "sane_lists"])


# --------------------------------------------------------------------------- elevation
def elevation_svg(profile, props, section, fig_id: str = "elev", layout=None) -> str:
    """Longitudinal section: member outline, centroid, tendon (CGS), supports, dimensions.

    Used by the report and by the GUI live preview (needs no analysis results). ``layout`` gives the
    section of every span and their vertical alignment; without it the member has ``section``
    throughout. Heights of the profile are above the datum of the layout (the lowest soffit).
    """
    sup = profile.supports
    if layout is None:
        layout = make_layout([section] * (len(sup) - 1))
    nsp = len(sup) - 1
    W, top, depth_px = 960, 46, 150
    left, right = 46, 46
    L, h = profile.length, layout.height
    hs = (W - left - right) / L
    vs = depth_px / h
    exag = vs / hs

    def X(x):
        return left + np.asarray(x) * hs

    def Y(height_m):
        return top + (h - np.asarray(height_m)) * vs

    def span_at(x):
        return int(min(max(np.searchsorted(sup[1:-1], x, side="right"), 0), nsp - 1))

    bot = top + depth_px
    Ht = bot + 92
    stepped = not layout.prismatic
    p = [f'<svg viewBox="0 0 {W} {Ht}" class="chart-svg elev" role="img" '
         f'aria-label="Longitudinal section with tendon profile">']
    if not stepped:
        p.append(f'<rect x="{left}" y="{top}" width="{W - left - right}" height="{depth_px}" class="member"/>')
    else:       # outline: along the tops from left to right, back along the soffits
        pts_o = []
        for i in range(nsp):
            pts_o += [(sup[i], layout.top[i]), (sup[i + 1], layout.top[i])]
        for i in reversed(range(nsp)):
            pts_o += [(sup[i + 1], layout.soffit[i]), (sup[i], layout.soffit[i])]
        p.append('<polygon points="' + " ".join(f"{float(X(a)):.1f},{float(Y(b)):.1f}" for a, b in pts_o)
                 + '" class="member"/>')
    # support faces (flat-top profile)
    for xf, lab in profile.faces:
        X0 = float(X(xf))
        j = span_at(xf if xf not in sup else xf + 1e-9)
        p.append(f'<line x1="{X0:.1f}" x2="{X0:.1f}" y1="{float(Y(layout.top[j])):.1f}" '
                 f'y2="{float(Y(layout.soffit[j])):.1f}" class="face"><title>{E(lab)} '
                 f'x = {xf:.3f} m</title></line>')
    for i in range(nsp):
        xa, xb = float(X(sup[i])), float(X(sup[i + 1]))
        sec = layout.sections[i]
        if isinstance(sec, TSection):
            yf = float(Y(layout.top[i] - sec.hf / 1000.0))
            p.append(f'<line x1="{xa:.1f}" x2="{xb:.1f}" y1="{yf:.1f}" y2="{yf:.1f}" class="flange"/>')
            if i == nsp - 1 or stepped:
                p.append(f'<text x="{xb - 4:.1f}" y="{yf - 4:.1f}" class="reflabel" text-anchor="end">'
                         f'flange {sec.hf:.0f} mm</text>')
        yc = float(Y(layout.centroid(i)))
        p.append(f'<line x1="{xa:.1f}" x2="{xb:.1f}" y1="{yc:.1f}" y2="{yc:.1f}" class="centroid"/>')
        if stepped:
            p.append(f'<text x="{(xa + xb) / 2:.1f}" y="{top - 22}" class="reflabel" text-anchor="middle">'
                     f'h = {layout.props[i].h * 1000:.0f} mm</text>')
    xx = np.linspace(0, L, 900)
    yy = profile.y(xx)
    pts = " ".join(f"{a:.1f},{b:.1f}" for a, b in zip(X(xx), Y(yy)))
    p.append(f'<polyline points="{pts}" class="tendon"/>')

    def local(x, height_mm):
        """Label of a tendon height: above the soffit of its span, or below the top where the depth changes."""
        if not stepped:
            return f"{height_mm:.0f}", f"CGS = {height_mm:.0f} mm"
        k = [i for i in range(1, nsp) if abs(sup[i] - x) < 1e-9]
        if k and abs(layout.soffit[k[0]] - layout.soffit[k[0] - 1]) > 1e-9:      # depth changes here
            d = layout.top[k[0]] * 1000.0 - height_mm
            return f"{d:.0f} (top)", f"CGS = {d:.0f} mm below the top"
        j = span_at(x) if not k else k[0]
        if abs(x - L) < 1e-9:
            j = nsp - 1
        v = height_mm - layout.soffit[j] * 1000.0
        return f"{v:.0f}", f"CGS = {v:.0f} mm above the soffit"

    # inflection / segment joints
    keys_x = {round(k.x, 6) for k in profile.key_points} | {round(f[0], 6) for f in profile.faces}
    for seg in profile.segments[1:]:
        if round(seg.x0, 6) not in keys_x:
            p.append(f'<circle cx="{float(X(seg.x0)):.1f}" cy="{float(Y(seg.y0)):.1f}" r="3.5" class="infl">'
                     f'<title>Inflection point x = {seg.x0:.2f} m, {local(seg.x0, seg.y0 * 1000)[1]}</title></circle>')
    for k in profile.key_points:
        cx, cy = float(X(k.x)), float(Y(k.cgs / 1000.0))
        p.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" class="key"/>')
        low = k.label.startswith("low")
        ty = cy + 17 if low else cy - 9
        if ty < top + 10 and not low:
            ty = top - 6
        anchor = "start" if k.x == 0 else ("end" if abs(k.x - L) < 1e-9 else "middle")
        dx = 6 if anchor == "start" else (-6 if anchor == "end" else 0)
        p.append(f'<text x="{cx + dx:.1f}" y="{ty:.1f}" class="cgslabel" text-anchor="{anchor}">'
                 f'{local(k.x, k.cgs)[0]}</text>')
    for i, s_ in enumerate(sup):
        sx = float(X(s_))
        near = [j for j in (i - 1, i) if 0 <= j < nsp]
        yb_ = float(Y(min(layout.soffit[j] for j in near)))      # under the deeper of the two spans
        w = profile.support_widths[i] / 1000.0
        if w > 0:
            xa_, xb_ = float(X(max(s_ - w / 2, 0.0))), float(X(min(s_ + w / 2, L)))
            p.append(f'<rect x="{xa_:.1f}" y="{yb_:.1f}" width="{xb_ - xa_:.1f}" height="{bot + 16 - yb_:.1f}" '
                     f'class="column"><title>Support S{i + 1}: width {w * 1000:.0f} mm</title></rect>')
        else:
            p.append(f'<path d="M{sx:.1f},{yb_:.1f} l-9,15 h18 z" class="support"/>')
        p.append(f'<text x="{sx:.1f}" y="{bot + 29}" class="tick" text-anchor="middle">S{i + 1}</text>')
    yd = bot + 52
    for a_, b_ in zip(sup[:-1], sup[1:]):
        xa, xb = float(X(a_)), float(X(b_))
        p.append(f'<line x1="{xa:.1f}" x2="{xb:.1f}" y1="{yd}" y2="{yd}" class="dim"/>')
        p.append(f'<line x1="{xa:.1f}" x2="{xa:.1f}" y1="{yd - 5}" y2="{yd + 5}" class="dim"/>')
        p.append(f'<line x1="{xb:.1f}" x2="{xb:.1f}" y1="{yd - 5}" y2="{yd + 5}" class="dim"/>')
        p.append(f'<text x="{(xa + xb) / 2:.1f}" y="{yd - 6}" class="tick" text-anchor="middle">{b_ - a_:.2f} m</text>')
    if not stepped:
        caption = (f'CGS labels in mm above soffit · dash-dot line = '
                   f'centroid (y_b = {layout.props[0].yb * 1000:.0f} mm) · depth h = {h * 1000:.0f} mm · vertical scale '
                   f'exaggerated x{exag:.0f}')
    else:
        caption = (f'CGS labels in mm above the soffit of the span; "(top)" = below the top, where the depth changes · '
                   f'dash-dot lines = centroid of each span · {"tops" if layout.align == "top" else "soffits"} flush · '
                   f'vertical scale exaggerated x{exag:.0f}')
    p.append(f'<text x="{left}" y="{Ht - 8}" class="reflabel">{caption}</text>')
    p.append(f'<line class="xhair" x1="0" x2="0" y1="{top}" y2="{bot}" visibility="hidden"/>')
    p.append(f'<rect class="hit" x="{left}" y="{top - 20}" width="{W - left - right}" height="{depth_px + 40}"/>')
    p.append("</svg>")
    xs = np.linspace(0, L, 601)
    jx = np.clip(np.searchsorted(sup[1:-1], xs, side="right"), 0, nsp - 1)
    soffit_x = np.array(layout.soffit)[jx]
    yc_x = np.array([layout.centroid(i) for i in range(nsp)])[jx]
    meta = {"x0": 0.0, "x1": L, "pl": left, "pr": W - right, "W": W, "unit": "mm", "series": [
        {"name": "CGS above soffit", "slot": 1, "x": xs.round(4).tolist(),
         "y": ((profile.y(xs) - soffit_x) * 1000).round(1).tolist()},
        {"name": "eccentricity e (+ below centroid)", "slot": 2, "x": xs.round(4).tolist(),
         "y": ((yc_x - profile.y(xs)) * 1000).round(1).tolist()}]}
    return (f'<figure class="chart" id="{fig_id}">' + "".join(p) + '<div class="tip" hidden></div>'
            f'<script type="application/json" class="chart-data">{json.dumps(meta)}</script></figure>')


def _pt_label(r: Results, xv: float) -> str:
    for i, s in enumerate(r.profile.supports):
        if abs(s - xv) < 1e-9:
            return f"S{i + 1}"
    for xf, lab in r.profile.faces:
        if abs(xf - xv) < 1e-9:
            return lab
    for k in r.profile.key_points:
        if abs(k.x - xv) < 1e-9:
            return k.label
    return ""


def _table(headers: list[str], rows: list[list], cls: str = "") -> str:
    th = "".join(f"<th>{h}</th>" for h in headers)   # headers are trusted, may contain <sub>
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f'<div class="tablewrap"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def _badge(ok: bool) -> str:
    return ('<span class="badge good">&#10003; PASS</span>' if ok
            else '<span class="badge crit">&#10005; FAIL</span>')


def _status_badge(status: str) -> str:
    if status == "warn":
        return '<span class="badge warn">&#9888; ADVISORY</span>'
    return _badge(status == "pass")


UNVERIFIED = ('<span class="badge warn" title="Code value not yet checked against the licensed code '
              'text - see User manual, Code value register">&#9888; unverified</span>')


def _card(label: str, value: str, sub: str = "") -> str:
    return f'<div class="card"><div class="cl">{E(label)}</div><div class="cv">{value}</div><div class="cs">{sub}</div></div>'


# --------------------------------------------------------------------------- page
def _columns_text(m) -> str:
    """Column geometry of the supports for the input summary."""
    c = m.columns
    if c is None or not any(b > 0 or a > 0 for b, a in zip(c.below, c.above)):
        if any(k and k > 0 for k in (m.rot_springs or [])):
            return "rotational stiffness given: " + ", ".join(f"S{i + 1}: {k:.0f}" for i, k in enumerate(m.rot_springs)) \
                + " kN·m/rad"
        return "none (the member rotates freely on its supports)"
    parts = []
    for i, (b, a) in enumerate(zip(c.below, c.above)):
        if b <= 0 and a <= 0:
            parts.append(f"S{i + 1}: none")
            continue
        parts.append(f"S{i + 1}: {m.support_widths[i]:.0f} × {c.c2[i]:.0f} mm, "
                     + ", ".join(t for t in (f"{b:g} m below" if b > 0 else "", f"{a:g} m above" if a > 0 else "") if t)
                     + (", far end pinned" if c.far_end[i] == "pinned" else ""))
    tail = ["clear lengths; far ends fixed unless noted"]
    if c.Ec:
        tail.append(f"E of the columns {c.Ec:.0f} MPa")
    if m.member == "two-way slab":
        tail.append(f"{c.frame} frame")
    if not c.rigid_joint:
        tail.append("no rigid joint zones")
    return "; ".join(parts) + " (" + "; ".join(tail) + ")"


def build_report(r: Results, verification_results) -> str:
    m = r.model
    L = r.profile.length
    sup = r.profile.supports
    n_fail = sum(c.status == "fail" for c in r.checks)
    n_warn = sum(c.status == "warn" for c in r.checks)

    # summary
    cards = [
        _card("Effective precompression P/A", f"{r.precompression:.2f} MPa",
              "average along the member" if m.lay.prismatic else "smallest span average"),
        _card("Jacking stress", f"{m.sigma_jack:.0f} MPa", f"{m.sigma_jack / m.strand.fpk:.2f} f<sub>pk</sub>"),
        _card("Anchor set", " / ".join(f'{a["L_set"]:.1f} m' for a in r.anchor_info),
              "influence length L<sub>set</sub>" + (" (short tendon!)" if any(a["short"] for a in r.anchor_info) else "")),
        _card("Elongation", " / ".join(f"{v:.0f} mm" for v in r.elongation_mm.values()),
              ", ".join(f"{k} end" for k in r.elongation_mm)),
        _card("Elastic shortening", f"{r.loss_es:.1f} MPa", f"{m.stressing_groups} stressing group(s)"),
        _card("Long-term loss", f"{r.loss_lt:.0f} MPa", m.long_term.method),
        _card("Checks", f"{len(r.checks) - n_fail - n_warn} / {len(r.checks)} pass",
              "see Checks tab" + (f" · <b>{n_fail} failing</b>" if n_fail else "")
              + (f" · {n_warn} advisory" if n_warn else "")),
    ]
    lay = m.lay
    so = [v * 1000.0 for v in lay.soffit]          # soffit of each span above the datum [mm]
    span_rows = [[i + 1, f"{s.length:.2f}", f"{s.cgs_left - so[i]:.0f}", f"{s.cgs_low - so[i]:.0f}",
                  f"{s.cgs_right - so[i]:.0f}", f"{s.low_at:.2f}", f"{s.infl_left:.2f}", f"{s.infl_right:.2f}"]
                 for i, s in enumerate(m.spans)]

    def sec_text(sec):
        return (f"Rectangle b = {sec.b:.0f} mm, h = {sec.h:.0f} mm" if not isinstance(sec, TSection) else
                f"T-section b<sub>f</sub> = {sec.bf:.0f}, h<sub>f</sub> = {sec.hf:.0f}, b<sub>w</sub> = {sec.bw:.0f}, "
                f"h = {sec.h:.0f} mm")
    sec_rows = [[i + 1, sec_text(sec), f"{pr.A:.4f}", f"{pr.I:.5f}", f"{pr.yb * 1000:.0f}", f"{pr.yt * 1000:.0f}",
                 f"{so[i]:.0f}", f"{b_['sw']:.1f}"]
                for i, (sec, pr, b_) in enumerate(zip(lay.sections, lay.props, r.span_balance))]
    step_rows = [[f"S{s_['support']}", f"{s_['shift_mm']:+.0f}", f"{s_['P']:.0f}", f"{s_['moment']:.0f}"]
                 for s_ in r.steps]
    bal_rows = [[b["span"], f'{b["w_bal"]:.1f}', f'{b["sw"]:.1f}', f'{b["sw"] + b["sdl"]:.1f}',
                 f'{b["pct_sw"]:.0f} %', f'{b["pct_dead"]:.0f} %',
                 ", ".join(f"{v:.0f}" for v in b["w_reverse"]) or "-"] for b in r.span_balance]
    sec_txt = (sec_text(lay.sections[0]) if lay.prismatic else
               f"different per span, {'tops' if lay.align == 'top' else 'soffits'} flush - see the table below")
    fr = m.friction
    rf = m.reinforcement
    aci = m.code == "ACI318-19"
    input_rows = [
        ["Design code", E(m.code)], ["Member type", E(m.member)], ["Section", sec_txt],
        ["A, I, y<sub>b</sub>", f"{r.props.A:.4f} m², {r.props.I:.5f} m⁴, {r.props.yb * 1000:.0f} mm"
                                if lay.prismatic else "per span - see the table below"],
        ["Concrete", f"f<sub>c</sub> = {m.concrete.fc:.0f} MPa, f<sub>ci</sub> = {m.concrete.fci:.0f} MPa, "
                     f"E<sub>c</sub> = {m.concrete.modulus(m.code):.0f} MPa, E<sub>ci</sub> = "
                     f"{m.concrete.modulus(m.code, True):.0f} MPa"],
        ["Strand", f"{E(m.strand.name)} × {m.strand_count} = {m.Aps:.0f} mm², f<sub>pk</sub> = {m.strand.fpk:.0f}, "
                   f"f<sub>p0.1k</sub> = {m.strand.fp01k:.0f}, E<sub>p</sub> = {m.strand.Ep:.0f} MPa, "
                   f"{'bonded' if m.bonded else 'unbonded'}"],
        ["Reinforcement", f"f<sub>y</sub> = {rf.fy:.0f} MPa; bottom bars per span: "
                          f"{', '.join(f'{v:.0f}' for v in rf.bottom)} mm² ({rf.axis_bottom:.0f} mm from the soffit); "
                          f"top bars per support: {', '.join(f'{v:.0f}' for v in rf.top)} mm² "
                          f"({rf.axis_top:.0f} mm from the top); links per span: "
                          f"{', '.join(f'{v:.0f}' for v in rf.links)} mm²/m, f<sub>yt</sub> = {rf.fyt:.0f} MPa"],
        ["Stressing", f"{E(m.stressing_end)} end(s), set = {m.anchor_set:.1f} mm"],
        ["Support widths", ", ".join(f"S{i + 1}: {w:.0f}" for i, w in enumerate(r.profile.support_widths))
         + " mm (flat top over supports with reverse curvature)" if any(r.profile.support_widths) else "not given (high points at support centrelines)"],
        ["Columns", _columns_text(m)],
        ["Friction", f"{fr.convention} convention: μ = {fr.mu}, wobble = {fr.wobble:.5f} /m "
                     f"(equivalent ACI K = {fr.equivalent_K:.5f} /m)"],
        ["Loads", f"SDL = {m.loads.superimposed_dead} {E(m.loads.load_unit)}, LL = {m.loads.live} "
                  f"{E(m.loads.load_unit)}, ψ<sub>2</sub> = {m.loads.psi2}, pattern = {m.loads.live_pattern}"],
    ]
    notes = "".join(f"<li>{E(n)}</li>" for n in r.notes)
    summary = (f'<div class="cards">{"".join(cards)}</div>'
               f'<h3>Input</h3>{_table(["Item", "Value"], input_rows)}'
               + ("" if lay.prismatic else
                  '<h3>Sections</h3>'
                  + _table(["Span", "Section", "A [m²]", "I [m⁴]", "y<sub>b</sub> [mm]", "y<sub>t</sub> [mm]",
                            "soffit above lowest soffit [mm]", "self weight [kN/m]"], sec_rows)
                  + '<h3>Changes of section</h3>'
                  + _table(["Support", "shift of centroid, upward + [mm]", "P<sub>eff</sub> [kN]",
                            "jump of the primary moment P × shift [kN·m]"], step_rows)
                  + "<p class='cap'>The eccentricity is measured from the centroid of the local section, so this "
                    "moment is part of M<sub>1</sub> (theory manual, section 8).</p>")
               + f'<h3>Tendon profile input (CGS above {"soffit" if lay.prismatic else "the soffit of each span"})</h3>'
               + _table(["Span", "L [m]", "CGS left [mm]", "CGS low [mm]", "CGS right [mm]", "low at [L]",
                         "infl. left [L]", "infl. right [L]"], span_rows)
               + '<h3>Load balancing (effective prestress)</h3>'
               + _table(["Span", "w<sub>bal</sub> up [kN/m]", "self weight [kN/m]", "SW + SDL [kN/m]",
                         "% of SW", "% of SW+SDL", "reverse-curvature loads [kN/m]"], bal_rows)
               + (f"<h3>Notes</h3><ul>{notes}</ul>" if notes else ""))

    # elevation
    seg_rows = [[f"{s.x0:.2f}", f"{s.x1:.2f}", f"{s.y0 * 1000:.0f}", f"{s.curvature:.5f}",
                 f"{sl.w_up:.1f}"] for s, sl in zip(r.profile.segments, r.segment_loads)]
    elev = (elevation_svg(r.profile, r.props, m.section, layout=lay) + "<p class='cap'>Hover over the drawing to read CGS and eccentricity. "
            "Filled dots: supports and low points; hollow dots: inflection points; thin vertical lines: support "
            "faces (flat-top profile over the support width).</p>"
            "<h3>Parabolic segments</h3>"
            + _table(["x start [m]", "x end [m]",
                      "CGS at start [mm]" if lay.prismatic else "height at start above the lowest soffit [mm]",
                      "y'' [1/m]", "w<sub>up</sub> [kN/m]"], seg_rows))

    # tendon force
    short = {"jacking": "jacking limit", "anchorage_after_transfer": "anchor limit",
             "after_transfer_max": "σpm0 limit"}
    lims = []
    for key, val in r.limits.items():
        if key.startswith("tendon:"):
            k = key.split(":")[1]
            lims.append((val.value, f"{short.get(k, k)} {val.value:.0f}"))
    force_chart = line_chart("c-force", [
        {"name": "after friction (jacking)", "x": r.x, "y": r.sigma_friction, "slot": 1, "dash": True},
        {"name": "after anchor set", "x": r.x, "y": r.sigma_set, "slot": 2},
        {"name": "at transfer (after elastic shortening)", "x": r.x, "y": r.sigma_transfer, "slot": 3},
        {"name": "effective (after long-term losses)", "x": r.x, "y": r.sigma_eff, "slot": 4},
    ], "x [m]", "Tendon stress [MPa]", "MPa", hlines=lims, xmin=0, xmax=L,
        vlines=[(s, f"S{i + 1}") for i, s in enumerate(sup)])
    pts = sorted({0.0, L, *sup, *[k.x for k in r.profile.key_points], *[f[0] for f in r.profile.faces]})
    frows = []
    for xv in pts:
        f = [float(np.interp(xv, r.x, a)) for a in (r.sigma_friction, r.sigma_set, r.sigma_transfer, r.sigma_eff)]
        frows.append([f"{xv:.2f}"] + [f"{v:.0f}" for v in f] + [f"{f[3] * m.Aps / 1000:.0f}"])
    anc_rows = [[a["end"], f'{a["L_set"]:.2f}', f'{a["loss"]:.1f}', f'{a["sigma_anchor"]:.0f}',
                 f'{a["sigma_at_Lset"]:.0f}', "yes" if a["short"] else "no"] for a in r.anchor_info]
    force = (force_chart + "<h3>Anchor set</h3>"
             + _table(["End", "L<sub>set</sub> [m]", "Loss at anchor [MPa]", "σ at anchor [MPa]",
                       "σ at L<sub>set</sub> (peak) [MPa]", "Short tendon"], anc_rows)
             + "<h3>Stress at key points</h3>"
             + _table(["x [m]", "friction", "after set", "transfer", "effective", "P<sub>eff</sub> [kN]"], frows))

    # equivalent loads
    sx, sy = step_segments([(sl.x0, sl.x1, sl.w_up) for sl in r.segment_loads])
    sw = r.span_balance[0]["sw"]
    sdl = r.span_balance[0]["sdl"]
    eq_chart = line_chart("c-eq", [{"name": "equivalent load w_up (effective)", "x": sx, "y": sy, "slot": 1}],
                          "x [m]", "Upward load [kN/m]", "kN/m",
                          hlines=([(sw, f"self weight {sw:.1f}"), (sw + sdl, f"SW + SDL {sw + sdl:.1f}")]
                                  if len({(b_["sw"], b_["sdl"]) for b_ in r.span_balance}) == 1 else []),
                          xmin=0, xmax=L, vlines=[(s, f"S{i + 1}") for i, s in enumerate(sup)])
    pl_rows = [[f"{xv:.2f}", f"{F:.1f}", E(lab)] for xv, F, lab in r.point_loads]
    eq = (eq_chart + "<p class='cap'>Positive = upward on the concrete. Downward spikes near interior supports are the "
          "reverse-curvature loads; they are carried directly into the supports.</p>"
          "<h3>Concentrated tendon forces (vertical, upward +)</h3>" + _table(["x [m]", "F [kN]", "Type"], pl_rows))

    # moments
    vl = [(s, f"S{i + 1}") for i, s in enumerate(sup)]
    mpt = line_chart("c-mpt", [
        {"name": "primary M1 = -P·e", "x": r.xs, "y": r.M1_eff, "slot": 1, "dash": True},
        {"name": "secondary M2", "x": r.xs, "y": r.M2_eff, "slot": 2},
        {"name": "total prestress M1 + M2", "x": r.xs, "y": r.M1_eff + r.M2_eff, "slot": 3},
    ], "x [m]", "Moment [kN·m], sagging +", "kN·m", xmin=0, xmax=L, vlines=vl)
    mext = line_chart("c-mext", [
        {"name": "dead (SW + SDL)", "x": r.xs, "y": r.M_sw + r.M_sdl, "slot": 1},
        {"name": "live, max envelope", "x": r.xs, "y": r.M_ll_max, "slot": 2},
        {"name": "live, min envelope", "x": r.xs, "y": r.M_ll_min, "slot": 2, "dash": True},
    ], "x [m]", "Moment [kN·m], sagging +", "kN·m", xmin=0, xmax=L, vlines=vl)
    muls = line_chart("c-mu", [
        {"name": "Mu max (incl. 1.0·M2)", "x": r.xs, "y": r.Mu_max, "slot": 1},
        {"name": "Mu min (incl. 1.0·M2)", "x": r.xs, "y": r.Mu_min, "slot": 2},
    ], "x [m]", "Factored moment [kN·m], sagging +", "kN·m", xmin=0, xmax=L, vlines=vl)
    mrows = []
    for xv in pts:
        g = [float(np.interp(xv, r.xs, a)) for a in (r.M1_eff, r.M2_eff, r.M_sw + r.M_sdl, r.M_ll_max,
                                                    r.M_ll_min, r.Mu_max, r.Mu_min)]
        mrows.append([f"{xv:.2f}", E(_pt_label(r, xv))] + [f"{v:.1f}" for v in g])
    frows = []
    for q in r.frame:
        f = q["frame"]
        if f.K <= 0:
            frows.append([f"S{q['support']}", "free to rotate"] + ["-"] * 11)
            continue
        cols = f.source == "columns"
        frows.append([f"S{q['support']}", "columns" if cols else "given stiffness",
                      f"{f.c1 * 1000:.0f} × {f.c2 * 1000:.0f}" if cols else "-",
                      f"{f.Kc_below:.0f}" if cols else "-", f"{f.Kc_above:.0f}" if cols else "-",
                      f"{f.Kt:.0f}" if f.Kt is not None else "-", f"{f.K:.0f}",
                      f"{f.factor:.3f}" if cols and f.factor < 1e5 else ("rigid" if cols else "-")]
                     + [f"{q[k]:.1f}" for k in ("M_dead", "M_live_max", "M_live_min", "M_secondary")]
                     + [f"{max(abs(q['Mu_max']), abs(q['Mu_min'])):.1f}",
                        f"{100 * f.share_below:.0f} / {100 * (1 - f.share_below):.0f}" if cols and f.Kc > 0 else "-"])
    frame_html = ""
    if any(q["frame"].K > 0 for q in r.frame):
        frame_html = (
            "<h3>Supports: restraint and column moments (equivalent frame)</h3>"
            + _table(["Support", "Restraint", "c<sub>1</sub> × c<sub>2</sub> [mm]", "K<sub>c</sub> below",
                      "K<sub>c</sub> above", "K<sub>t</sub>", "K used", "I in the joint ×",
                      "M dead", "M live max", "M live min", "M secondary", "|M<sub>u</sub>|", "below / above [%]"],
                     frows)
            + "<p class='cap'>Stiffnesses in kN·m/rad: K<sub>c</sub> of the columns below and above (rigid between "
              "the member axis and its face), K<sub>t</sub> of the torsional members of a two-way slab, and the "
              "stiffness used for the support: K<sub>c</sub> below + above, in series with K<sub>t</sub> where "
              "there is one (equivalent column). I in the joint: factor on the moment of inertia of the member "
              "between the column centre and its face. M [kN·m]: the moment the columns take at the joint (member "
              "moment right of the support minus left, sagging positive), for dead load, the live load envelope "
              "and the secondary moment of the prestress; |M<sub>u</sub>| is the largest factored value, shared "
              "between the lower and the upper column in proportion to their stiffness.</p>")
    mom = ("<h3>Prestress moments (effective)</h3>" + mpt
           + "<h3>Service moments from external loads</h3>" + mext
           + "<h3>Factored moments (ultimate limit state) - compared with the strength in the Strength tab</h3>"
           + muls + frame_html
           + "<h3>Values at key points</h3>"
           + _table(["x [m]", "Point", "M1", "M2", "Dead", "LL max", "LL min", "Mu max", "Mu min"], mrows)
           + "<p class='cap'>At interior supports the moment is reported as the average of the two sides "
             "unless rotational springs are used.</p>")

    # stresses
    def lim(key):
        v = r.limits.get(f"concrete:{key}")
        return v.value if v else None
    st_html = ""
    lim_map = {"transfer": ("transfer_tension", "transfer_compression"),
               "service": ("service_tension", "service_compression_total"),
               "sustained": (None, "service_compression_sustained")}
    for st in r.stresses:
        tk, ck = lim_map[st.name]
        hl = []
        if tk and lim(tk) is not None:
            hl.append((lim(tk), f"tension {lim(tk):.2f}"))
        if ck and lim(ck) is not None:
            hl.append((-lim(ck), f"compr. -{lim(ck):.1f}"))
        st_html += f"<h3>{E(st.name.capitalize())}</h3>" + line_chart(f"c-st-{st.name}", [
            {"name": "top fibre, max", "x": r.xs, "y": st.top_max, "slot": 1},
            {"name": "top fibre, min", "x": r.xs, "y": st.top_min, "slot": 1, "dash": True},
            {"name": "bottom fibre, max", "x": r.xs, "y": st.bot_max, "slot": 2},
            {"name": "bottom fibre, min", "x": r.xs, "y": st.bot_min, "slot": 2, "dash": True},
        ], "x [m]", "Stress [MPa], tension +", "MPa", hlines=hl, xmin=0, xmax=L, vlines=vl)
    st_html = (("<p class='cap'><b>Supports with columns are checked at the faces of the columns</b>: inside a "
                "column the diagrams show the stress at its face.</p>" if r.strength.get("at_faces") else "")
               + "<p class='cap'>Transfer: P at transfer + self weight. Service: P effective + SW + SDL + live "
               "envelope. Sustained: P effective + SW + SDL + ψ<sub>2</sub>·live. Gross uncracked section.</p>"
               + st_html)

    # strength (ultimate limit state)
    u = r.strength
    sy = u["symbols"]

    def num(v, nd=0):
        return "-" if v is None or v != v else f"{v:.{nd}f}"
    cap_chart = line_chart("c-cap", [
        {"name": "factored moment, max", "x": r.xs, "y": u["Mu_max"], "slot": 1},
        {"name": "factored moment, min", "x": r.xs, "y": u["Mu_min"], "slot": 2},
        {"name": f"strength {sy['M']}, sagging", "x": r.xs, "y": u["MRd_pos"], "slot": 3, "dash": True},
        {"name": f"strength {sy['M']}, hogging", "x": r.xs, "y": -u["MRd_neg"], "slot": 4, "dash": True},
    ], "x [m]", "Moment [kN·m], sagging +", "kN·m", xmin=0, xmax=L, vlines=vl)
    frow = [[E(f["region"]), E(f["kind"]), f"{f['x']:.2f}", num(f["Mu"]), num(f["MRd"]), f"{f['Mu'] / f['MRd']:.2f}",
             num(f["dp"]), num(f["ds"]), num(f["As"]), num(f["c"]), num(f["a"]), num(f["sp"]), num(f["fs"]),
             (num(f["factor"], 2) if f["factor"] is not None else "-"), f"{f['eps_t'] * 1000:.1f}", num(f["As_req"])]
            for f in u["flexure"]]
    mrow = [[E(q["region"]), E(q["kind"]), E(q["rule"]), num(q["provided"]), num(q["required"]), E(q["unit"]),
             _badge(q["provided"] >= q["required"] - 1e-9), E(q["note"])] for q in u["minimum"]]
    v_chart = line_chart("c-shear", [
        {"name": "factored shear |V|", "x": r.xs, "y": u["V"], "slot": 1},
        {"name": f"strength {sy['V']}", "x": r.xs, "y": u["VRd"], "slot": 3, "dash": True},
        {"name": "concrete contribution" + (" φVc" if aci else " VRd,c"), "x": r.xs,
         "y": (0.75 if aci else 1.0) * u["Vc"], "slot": 4, "dash": True},
    ], "x [m]", "Shear [kN]", "kN", xmin=0, xmax=L, vlines=vl)
    srow = [[q["span"], f"{q['x']:.2f}", num(q["V"]), num(q["VRd"]), f"{q['V'] / q['VRd']:.2f}" if q["VRd"] else "-",
             num(q["d"]), num(q["links"]), num(q["links_req"]), num(q["links_min"]), num(q["links_total"]),
             _badge(q["links"] >= q["links_total"] * (1 - 1e-9) - 1e-9), E(q["note"])] for q in u["shear"]]

    def drawn(v, cap):                                        # NaN (not attainable) is drawn at its limit
        return np.where(np.isnan(v), cap, v)
    bar_chart = line_chart("c-bars", [
        {"name": "top bars: for strength", "x": r.xs, "y": drawn(u["As_req_top"], u["As_cap"]), "slot": 1},
        {"name": "top bars: minimum", "x": r.xs, "y": u["As_min_top"], "slot": 1, "dash": True},
        {"name": "top bars: provided", "x": r.xs, "y": u["As_top"], "slot": 3},
        {"name": "bottom bars: for strength", "x": r.xs, "y": -drawn(u["As_req_bot"], u["As_cap"]), "slot": 2},
        {"name": "bottom bars: minimum", "x": r.xs, "y": -u["As_min_bot"], "slot": 2, "dash": True},
        {"name": "bottom bars: provided", "x": r.xs, "y": -u["As_bot"], "slot": 4},
    ], "x [m]", "Bar area [mm²]: top ↑ bottom ↓", "mm²", xmin=0, xmax=L, vlines=vl,
        magnitude=True)
    crack_col = u["crack_rule"] and any(q["crack"] is not None for q in u["reinforcement"])
    tr_col = any(q["transfer"] is not None for q in u["reinforcement"])
    if tr_col:
        bar_chart = line_chart("c-bars", [
            {"name": "top bars: for strength", "x": r.xs, "y": drawn(u["As_req_top"], u["As_cap"]), "slot": 1},
            {"name": "top bars: minimum", "x": r.xs, "y": u["As_min_top"], "slot": 1, "dash": True},
            {"name": "top bars: transfer tension", "x": r.xs, "y": u["As_tr_top"], "slot": 6},
            {"name": "top bars: provided", "x": r.xs, "y": u["As_top"], "slot": 3},
            {"name": "bottom bars: for strength", "x": r.xs, "y": -drawn(u["As_req_bot"], u["As_cap"]), "slot": 2},
            {"name": "bottom bars: minimum", "x": r.xs, "y": -u["As_min_bot"], "slot": 2, "dash": True},
            {"name": "bottom bars: transfer tension", "x": r.xs, "y": -u["As_tr_bot"], "slot": 6, "dash": True},
            {"name": "bottom bars: provided", "x": r.xs, "y": -u["As_bot"], "slot": 4},
        ], "x [m]", "Bar area [mm²]: top ↑ bottom ↓", "mm²", xmin=0, xmax=L, vlines=vl, magnitude=True)

    def minimum_cell(q):
        if q["minimum"] is None:
            return "-"
        return num(q["minimum"]) + (f" <span class='cap'>({E(q['min_text'])})</span>" if q["min_text"] else "")
    brow = [[E(q["region"]), E(q["face"]), num(q["strength"]), "-" if q["x"] is None else f"{q['x']:.2f}"]
            + ([num(q["crack"])] if crack_col else [])
            + ([num(q["transfer"])] if tr_col else [])
            + [minimum_cell(q), f"<b>{num(q['required'])}</b>", E(q["governs"]), num(q["rho"], 2), num(q["provided"]),
               num(q["rho_provided"], 2), _badge(q["ok"])]
            for q in u["reinforcement"]]

    def bar_label(q):
        if q["required"] != q["required"]:
            return "section too small"
        why = {"minimum": "min. " + q["min_text"], "strength": "strength", "transfer tension": "transfer",
               "cracking rule": f"{u['crack_factor']:g} Mcr"}[q["governs"]]
        return f"{q['required']:.0f} mm² · {why}"
    cap_at = {"bottom": u["As_cap"], "top": u["As_cap"]}
    blabels = [{"x": q["x_req"], "text": bar_label(q),
                "y": (1 if q["face"] == "top" else -1)
                * (q["required"] if q["required"] == q["required"]
                   else float(np.interp(q["x_req"], r.xs, cap_at[q["face"]])))}
               for q in u["reinforcement"] if q["required"] != q["required"] or q["required"] > 0]
    res_chart = rebar_chart("c-rebar", r.xs, [
        {"name": "top bars", "sign": 1, "required": drawn(u["As_res_top"], u["As_cap"]), "provided": u["As_top"],
         "governs": u["governs_top"]},
        {"name": "bottom bars", "sign": -1, "required": drawn(u["As_res_bot"], u["As_cap"]),
         "provided": u["As_bot"], "governs": u["governs_bot"]},
    ], blabels, u["supports"], "x [m]", "Bar area [mm²]: top ↑ bottom ↓", "mm²", 0, L, vl)
    link_chart = line_chart("c-links", [
        {"name": "links for strength", "x": r.xs, "y": drawn(u["links_req"], u["links_max"]), "slot": 1},
        {"name": "minimum links", "x": r.xs, "y": u["links_min"], "slot": 1, "dash": True},
        {"name": "links provided", "x": r.xs, "y": u["links"], "slot": 3},
    ], "x [m]", "Links [mm²/m]", "mm²/m", xmin=0, xmax=L, vlines=vl)
    strength = (
        "<p class='cap'>Ultimate limit state with the factored moments and shears (secondary effects of prestress "
        "included). The strength is computed at every station; the tables give the governing station of each "
        "region. Bottom bars act in their span, top bars around their support."
        + (" <b>Supports with columns are designed at the faces of the columns</b>: inside a column the moment "
           "and the section at its face are shown." if u["at_faces"] else "") + "</p>"
        "<h3>Flexural strength</h3>" + cap_chart
        + _table(["Region", "Moment", "x [m]", "M<sub>u</sub> [kN·m]", f"{E(sy['M'])} [kN·m]", "ratio",
                  "d<sub>p</sub> [mm]", "d bars [mm]", "A<sub>s</sub> [mm²]", "c [mm]", "block [mm]",
                  f"{E(sy['sp'])} [MPa]", "bar stress [MPa]", "φ", "ε<sub>t</sub> [‰]",
                  "A<sub>s</sub> for strength [mm²]"], frow)
        + "<p class='cap'>d<sub>p</sub>, d: depths of the tendon and of the bars below the compression face. "
          "c: neutral axis depth; block: depth of the rectangular stress block. A<sub>s</sub> for strength: bar "
          "area with which the strength equals the factored moment at that station (0 = the tendons are "
          "enough); the minimum reinforcement below may ask for more.</p>"
        + "<h3>Minimum reinforcement</h3>"
        + (_table(["Region", "Moment", "Rule", "Provided", "Required", "Unit", "", "Note"], mrow) if mrow else
           "<p>No minimum reinforcement rule applies to this model.</p>")
        + "<p class='cap'>Cracking moment with "
          + (f"f<sub>r</sub> = {u['fct']:.2f} MPa" if aci else
             f"f<sub>ctm,fl</sub> = max{{(1.6 − h/1000) f<sub>ctm</sub>; f<sub>ctm</sub>}} (EN 1992-1-1 3.1.8), "
             f"f<sub>ctm</sub> = {u['fct']:.2f} MPa")
          + ": M<sub>cr</sub> = Z (f + P/A) ± P e, the moment (including the secondary moment) "
          "at which the extreme fibre reaches that tensile stress.</p>"
        + "<h3>Required longitudinal reinforcement</h3>" + res_chart
        + "<p class='cap'>Resultant reinforcement on the member (the thick line, with its supports): at every "
          "station the largest of the area for strength"
          + (f", the area for {u['crack_factor']:g} M<sub>cr</sub>" if crack_col else "")
          + " and the minimum reinforcement. The colour of the line says which of them governs there; the label at the critical section "
          "of each span and support gives the required area and what governs it, for the minimum reinforcement "
          "with its ratio. The dashed line is the reinforcement provided.</p>"
        + "<h3>Required longitudinal reinforcement: components</h3>" + bar_chart
        + _table(["Region", "Face", "For strength [mm²]", "at x [m]"]
                 + ([f"For {u['crack_factor']:g} M<sub>cr</sub> [mm²]"] if crack_col else [])
                 + (["For transfer tension [mm²]"] if tr_col else [])
                 + ["Minimum [mm²] (ratio)", "Required [mm²]", "Governs", "ρ required [%]", "Provided [mm²]",
                    "ρ provided [%]", ""], brow)
        + f"<p class='cap'>For strength: the bar area with which {E(sy['M'])} equals the factored moment, computed "
          "at every station (the curve); the table gives the largest value of each region and where it occurs - "
          "one critical section per span for the bottom bars and one per support for the top bars. "
          + (f"For {u['crack_factor']:g} M<sub>cr</sub>: the area with which the strength reaches that moment at "
             "the governing station of the region. " if crack_col else "")
          + ("For transfer tension: where the tensile stress at transfer exceeds its limit, the bars that take the "
             "whole tensile force of the uncracked section at 0.6 f<sub>y</sub> ≤ 207 MPa (ACI 318-19 24.5.3.2.1); "
             "the largest value of the span (bottom) or of the stations nearest to the support (top). "
             if tr_col else "")
          + "Minimum: the area of the minimum reinforcement rule and, in brackets, the ratio it comes from "
          "(A<sub>ct</sub>: tension zone of the gross section; A<sub>cf</sub>: gross section of the slab strip; "
          "b<sub>t</sub>·d: mean width of the tension zone times the effective depth). "
          "Required is the largest of these, Governs names it; it is an area at the bar "
          "centroid given in the input, without curtailment, anchorage or bar spacing. "
          "ρ = A<sub>s</sub> / (b<sub>w</sub>·d) with the web width (slab: strip width) and the depth of the bars. "
          "'-': no bar area up to 4 % of the section is enough (drawn at that limit).</p>"
        + "<h3>One-way shear</h3>" + v_chart
        + _table(["Span", "x [m]", "V<sub>u</sub> [kN]", f"{E(sy['V'])} [kN]", "ratio", "d [mm]",
                  "links [mm²/m]", "links for strength [mm²/m]", "minimum links [mm²/m]",
                  "links required [mm²/m]", "", "Note"], srow)
        + "<p class='cap'>The check excludes the support zones (the strength curve is drawn everywhere). "
          "x, V<sub>u</sub> and the strength belong to the governing station of the span; the three link columns "
          "are the largest values along the span outside the support zones. "
          "<b>Punching shear is not checked</b>: the model is a strip and has no column geometry.</p>"
        + "<h3>Required shear reinforcement</h3>" + link_chart
        + "<p class='cap'>Links for strength: "
          + ("A<sub>v</sub>/s = (V<sub>u</sub>/φ − V<sub>c</sub>) / (f<sub>yt</sub> d), zero where φV<sub>c</sub> is "
             "enough. " if aci else
             "A<sub>sw</sub>/s = V<sub>Ed</sub> / (z f<sub>ywd</sub> cot θ) with the flattest strut that does not "
             "crush, zero where V<sub>Rd,c</sub> is enough. ")
          + "Inside a support zone the value of the critical section is kept. "
          + ("Minimum links are drawn where the code asks for them in beams"
             + (" (V<sub>u</sub> &gt; 0.5 φV<sub>c</sub>)." if aci else " (everywhere).")
             if m.member == "beam" else "No minimum links are required in a slab.")
          + " Where the section is too small for the shear the curve is drawn at the largest admissible "
          "amount and the table shows '-'.</p>")

    # checks
    crow = [[_status_badge(c.status), E(c.name), E(c.location), f"{c.demand:.2f}",
             ("≤ " if c.kind == "max" else "≥ ") + f"{c.limit:.2f}", E(c.unit),
             f"{c.ratio:.2f}", E(c.clause) + ("" if c.verified else " " + UNVERIFIED), E(c.note)]
            for c in r.checks]
    checks = (_table(["Status", "Check", "Location", "Demand", "Limit", "Unit", "Ratio", "Clause", "Note"], crow,
                     "checks")
              + "<p class='cap'>Limit: ≤ = the demand may not exceed it, ≥ = the provided value may not be less "
                "(minimum requirements). Ratio ≤ 1.00 passes in both cases. "
                "Stresses: tension +, compression −; compression checks compare magnitudes. "
                "ADVISORY = a reference value (not a code limit) is exceeded; read the note. "
                "A code value is shown as <i>unverified</i> until it has been checked against the licensed "
                "code text (see User manual → Code value register).</p>")

    # verification
    ver_md = to_markdown(verification_results, PLANNED)
    ver = _md_html(_doc("verification.md")) + "<hr/>" + _md_html(ver_md)

    tabs = [("summary", "Summary", summary), ("elev", "Elevation & tendon", elev),
            ("force", "Tendon force", force), ("eq", "Equivalent loads", eq), ("mom", "Moments", mom),
            ("stress", "Stresses", st_html), ("strength", "Strength", strength), ("checks", "Checks", checks),
            ("manual", "User manual", _md_html(_doc("user_manual.md"))),
            ("theory", "Theory", _md_html(_doc("theory.md"))), ("verif", "Verification", ver)]
    nav = "".join(f'<button class="tabbtn{" on" if i == 0 else ""}" data-tab="{k}">{E(t)}</button>'
                  for i, (k, t, _) in enumerate(tabs))
    panels = "".join(f'<section class="tab" id="tab-{k}"{"" if i == 0 else " hidden"}><h2>{E(t)}</h2>{body}</section>'
                     for i, (k, t, body) in enumerate(tabs))
    n_ver = sum(v.passed for v in verification_results)
    return TEMPLATE.format(
        title=E(m.title), css=CSS, js=JS, nav=nav, panels=panels, version=__version__,
        date=_dt.datetime.now().strftime("%Y-%m-%d %H:%M"), code=E(m.code),
        ver=f"{n_ver}/{len(verification_results)} verification cases pass")


TEMPLATE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>{title}</title><style>{css}</style></head>
<body><div class="page">
<header><div><h1>{title}</h1>
<div class="meta">ptconcrete {version} · {code} · {date} · {ver}</div></div>
<button class="themebtn" type="button" aria-label="Toggle light/dark theme">◐</button></header>
<nav>{nav}</nav>
<main>{panels}</main>
<footer>Generated by ptconcrete {version}. Results must be reviewed by a qualified engineer. Code values marked
&#9888; unverified have not yet been checked against the licensed code texts.</footer>
</div><script>{js}</script></body></html>"""

CSS = """
:root{color-scheme:light;--bg:#f9f9f9;--surf:#ffffff;--ink:#191919;--ink2:#666666;--grid:#e7e7e7;--axis:#c2c2c2;
--border:rgba(11,11,11,.10);--s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600;--s5:#ee7fac;--s6:#008a17;
--s7:#6a4ce2;--s8:#ec4647;--good:#0aac23;--goodtxt:#006c10;--warn:#fbb315;--crit:#dc3c3d;--member:#eceff3;--accent:#257de0}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])){color-scheme:dark;--bg:#0b0b0b;--surf:#191919;
--ink:#efefef;--ink2:#9c9c9c;--grid:#303030;--axis:#474747;--border:rgba(255,255,255,.10);--s1:#338ced;--s2:#e76624;
--s3:#00a888;--s4:#d28e05;--s5:#e24d8b;--s6:#0aac23;--s7:#9887ef;--s8:#eb6263;--goodtxt:#53c556;--member:#262a30;--accent:#338ced}}
:root[data-theme="dark"]{color-scheme:dark;--bg:#0b0b0b;--surf:#191919;--ink:#efefef;--ink2:#9c9c9c;--grid:#303030;
--axis:#474747;--border:rgba(255,255,255,.10);--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--s5:#e24d8b;
--s6:#0aac23;--s7:#9887ef;--s8:#eb6263;--goodtxt:#53c556;--member:#262a30;--accent:#338ced}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
.page{max-width:1100px;margin:0 auto;padding:16px}
header{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}
h1{font-size:20px;margin:4px 0}h2{font-size:18px;margin:8px 0 12px}h3{font-size:15px;margin:22px 0 8px}
.meta{color:var(--ink2);font-size:12.5px}
.themebtn{background:var(--surf);color:var(--ink);border:1px solid var(--border);border-radius:8px;padding:4px 10px;cursor:pointer;font-size:16px}
nav{display:flex;flex-wrap:wrap;gap:4px;margin:14px 0;border-bottom:1px solid var(--border);padding-bottom:8px}
.tabbtn{background:none;border:1px solid transparent;border-radius:8px;padding:6px 11px;color:var(--ink2);cursor:pointer;font:inherit}
.tabbtn:hover{background:var(--surf);color:var(--ink)}
.tabbtn.on{background:var(--surf);color:var(--ink);border-color:var(--border);font-weight:600}
section.tab{background:var(--surf);border:1px solid var(--border);border-radius:12px;padding:16px 18px 22px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px}
.card{border:1px solid var(--border);border-radius:10px;padding:10px 12px}
.cl{color:var(--ink2);font-size:12px}.cv{font-size:20px;font-weight:600;margin:2px 0}.cs{color:var(--ink2);font-size:12px}
.tablewrap{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:13px;font-variant-numeric:tabular-nums}
th,td{border-bottom:1px solid var(--border);padding:5px 8px;text-align:left;vertical-align:top}
th{color:var(--ink2);font-weight:600;font-size:12px}
.chart{margin:6px 0;position:relative}
.chart-svg{width:100%;height:auto;display:block}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:12.5px;color:var(--ink2);margin:4px 0 2px}
.lg{display:inline-flex;align-items:center;gap:6px}
.grid{stroke:var(--grid);stroke-width:1}.axis{stroke:var(--axis);stroke-width:1}
.tick{fill:var(--ink2);font-size:11.5px}.axlabel{fill:var(--ink2);font-size:12px}
.ln{fill:none;stroke-width:2;stroke-linejoin:round}
.href{stroke:var(--ink2);stroke-dasharray:3 4;stroke-width:1.2}.vref{stroke:var(--grid);stroke-width:1}
.reflabel{fill:var(--ink2);font-size:11px}
.xhair{stroke:var(--ink2);stroke-width:1}.hit{fill:transparent;cursor:crosshair}
.member{fill:var(--member);stroke:var(--axis);stroke-width:1.2}
.flange{stroke:var(--axis);stroke-dasharray:4 4}
.centroid{stroke:var(--ink2);stroke-dasharray:8 4 2 4;stroke-width:1}
.tendon{fill:none;stroke:var(--s1);stroke-width:2.6}
.key{fill:var(--s1);stroke:var(--surf);stroke-width:2}.infl{fill:var(--surf);stroke:var(--s1);stroke-width:1.8}
.cgslabel{fill:var(--ink);font-size:12px;font-weight:600}
.beamline{stroke:var(--ink);stroke-width:3.2;stroke-linecap:round}
.barlabel{fill:var(--ink);font-size:11.5px;font-weight:600;paint-order:stroke;stroke:var(--surf);stroke-width:3px}
.barpoint{fill:var(--ink);stroke:var(--surf);stroke-width:1.5}
.support{fill:var(--ink2)}.column{fill:var(--axis);stroke:var(--ink2);stroke-width:1}
.face{stroke:var(--ink2);stroke-dasharray:2 3;stroke-width:1}.dim{stroke:var(--ink2);stroke-width:1}
.tip{position:absolute;pointer-events:none;background:var(--surf);color:var(--ink);border:1px solid var(--border);
border-radius:8px;padding:6px 9px;font-size:12px;box-shadow:0 2px 10px rgba(0,0,0,.15);white-space:nowrap;z-index:5}
.tip .sw{display:inline-block;width:10px;height:3px;margin-right:6px;vertical-align:middle}
.cap{color:var(--ink2);font-size:12.5px}
.badge{display:inline-block;border-radius:6px;padding:1px 6px;font-size:11.5px;font-weight:600;white-space:nowrap}
.badge.good{color:var(--goodtxt);border:1px solid var(--good)}
.badge.crit{color:#fff;background:var(--crit)}
.badge.warn{color:#0b0b0b;background:var(--warn)}
footer{color:var(--ink2);font-size:12px;margin:16px 4px}
section.tab pre{background:var(--bg);border:1px solid var(--border);border-radius:8px;padding:10px;overflow-x:auto;font-size:12.5px}
section.tab code{font-family:ui-monospace,"JetBrains Mono",Consolas,monospace;font-size:12.5px}
section.tab blockquote{border-left:3px solid var(--axis);margin:8px 0;padding:2px 12px;color:var(--ink2)}
@media (max-width:640px){.page{padding:10px}section.tab{padding:12px}.cv{font-size:17px}}
@media print{nav,.themebtn{display:none}section.tab{display:block!important;break-before:page;border:none}}
"""

JS = r"""
(function(){
const btns=document.querySelectorAll('.tabbtn');
btns.forEach(b=>b.addEventListener('click',()=>{btns.forEach(x=>x.classList.toggle('on',x===b));
document.querySelectorAll('section.tab').forEach(s=>s.hidden=(s.id!=='tab-'+b.dataset.tab));
try{localStorage.setItem('pt-tab',b.dataset.tab)}catch(e){}}));
try{const t=localStorage.getItem('pt-tab');const b=t&&document.querySelector('.tabbtn[data-tab="'+t+'"]');if(b)b.click()}catch(e){}
const tb=document.querySelector('.themebtn');tb.addEventListener('click',()=>{const r=document.documentElement;
const dark=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;
r.dataset.theme=dark?'light':'dark'});
function interp(xs,ys,x){let lo=0,hi=xs.length-1;if(x<=xs[0])return ys[0];if(x>=xs[hi])return ys[hi];
while(hi-lo>1){const m=(lo+hi)>>1;if(xs[m]<=x)lo=m;else hi=m}const d=xs[hi]-xs[lo];
return d?ys[lo]+(ys[hi]-ys[lo])*(x-xs[lo])/d:ys[hi]}
document.querySelectorAll('figure.chart').forEach(fig=>{
 const meta=JSON.parse(fig.querySelector('.chart-data').textContent);
 const svg=fig.querySelector('svg.chart-svg'),hit=svg.querySelector('.hit'),xh=svg.querySelector('.xhair'),tip=fig.querySelector('.tip');
 hit.addEventListener('pointermove',ev=>{const r=svg.getBoundingClientRect();const sx=(ev.clientX-r.left)*meta.W/r.width;
  const x=meta.x0+(sx-meta.pl)/(meta.pr-meta.pl)*(meta.x1-meta.x0);
  xh.setAttribute('x1',sx);xh.setAttribute('x2',sx);xh.setAttribute('visibility','visible');
  let h='<b>x = '+x.toFixed(2)+' m</b>';
  meta.series.forEach(s=>{let v=interp(s.x,s.y,x);if(meta.abs)v=Math.abs(v);
   h+='<br><span class="sw" style="background:var(--s'+s.slot+',var(--ink2))"></span>'+s.name+': <b>'+
   v.toFixed(Math.abs(v)>=100?0:2)+'</b> '+meta.unit});
  tip.innerHTML=h;tip.hidden=false;const fr=fig.getBoundingClientRect();
  let left=ev.clientX-fr.left+14;if(left+tip.offsetWidth>fr.width)left=ev.clientX-fr.left-tip.offsetWidth-14;
  tip.style.left=Math.max(0,left)+'px';tip.style.top=(ev.clientY-fr.top+12)+'px'});
 hit.addEventListener('pointerleave',()=>{tip.hidden=true;xh.setAttribute('visibility','hidden')});
});
})();
"""
