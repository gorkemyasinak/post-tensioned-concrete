"""Minimal SVG chart primitives for the HTML report (no plotting dependency).

Charts are drawn against CSS custom properties (--s1..--s8, --ink, --ink2, --grid,
--axis) so light/dark themes switch in one place. Each chart embeds its data as
JSON for the hover crosshair/tooltip implemented in html.py.
"""

from __future__ import annotations

import html
import json
import math

import numpy as np

W, H = 960, 300
ML, MR, MT, MB = 66, 128, 26, 42


def nice_ticks(lo: float, hi: float, n: int = 6) -> list[float]:
    if hi == lo:
        hi, lo = hi + 1.0, lo - 1.0
    raw = (hi - lo) / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=10 * mag)
    start = math.floor(lo / step + 1e-9) * step
    end = math.ceil(hi / step - 1e-9) * step
    k = int(round((end - start) / step))
    return [round(start + i * step, 10) for i in range(k + 1)]


def fmt(v: float, nd: int | None = None) -> str:
    if nd is not None:
        return f"{v:.{nd}f}"
    a = abs(v)
    if a >= 100:
        return f"{v:.0f}"
    if a >= 10:
        return f"{v:.1f}"
    return f"{v:.2f}"


def _downsample(x: np.ndarray, y: np.ndarray, n: int = 700):
    if len(x) <= n:
        return x, y
    idx = np.unique(np.linspace(0, len(x) - 1, n).astype(int))
    return x[idx], y[idx]


class Frame:
    def __init__(self, xmin, xmax, ymin, ymax, height=H):
        self.xmin, self.xmax, self.ymin, self.ymax, self.h = xmin, xmax, ymin, ymax, height

    def px(self, x):
        return ML + (np.asarray(x) - self.xmin) / (self.xmax - self.xmin) * (W - ML - MR)

    def py(self, y):
        return MT + (self.ymax - np.asarray(y)) / (self.ymax - self.ymin) * (self.h - MT - MB)


def _axes(fr: Frame, xticks, yticks, xlabel, ylabel, yfmt=None) -> list[str]:
    out = []
    for t in yticks:
        y = float(fr.py(t))
        out.append(f'<line x1="{ML}" x2="{W - MR}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>')
        out.append(f'<text x="{ML - 8}" y="{y + 4:.1f}" class="tick" text-anchor="end">'
                   f'{yfmt(t) if yfmt else fmt(t)}</text>')
    for t in xticks:
        x = float(fr.px(t))
        out.append(f'<text x="{x:.1f}" y="{fr.h - MB + 18}" class="tick" text-anchor="middle">{fmt(t)}</text>')
    if fr.ymin < 0 < fr.ymax:
        y0 = float(fr.py(0))
        out.append(f'<line x1="{ML}" x2="{W - MR}" y1="{y0:.1f}" y2="{y0:.1f}" class="axis"/>')
    out.append(f'<line x1="{ML}" x2="{W - MR}" y1="{fr.h - MB}" y2="{fr.h - MB}" class="axis"/>')
    out.append(f'<text x="{(ML + W - MR) / 2}" y="{fr.h - 6}" class="axlabel" text-anchor="middle">'
               f'{html.escape(xlabel)}</text>')
    out.append(f'<text x="14" y="{(MT + fr.h - MB) / 2}" class="axlabel" text-anchor="middle" '
               f'transform="rotate(-90 14 {(MT + fr.h - MB) / 2})">{html.escape(ylabel)}</text>')
    return out


def line_chart(chart_id: str, series: list[dict], xlabel: str, ylabel: str, unit: str,
               hlines: list[tuple[float, str]] | None = None, height: int = H,
               xmin: float | None = None, xmax: float | None = None,
               vlines: list[tuple[float, str]] | None = None) -> str:
    """series: dicts with keys name, x, y, slot (1-8), dash (bool, optional)."""
    hlines = hlines or []
    xs_all = np.concatenate([np.asarray(s["x"], float) for s in series])
    ys_all = np.concatenate([np.asarray(s["y"], float) for s in series] + [np.array([h[0] for h in hlines])])
    x0 = float(xs_all.min()) if xmin is None else xmin
    x1 = float(xs_all.max()) if xmax is None else xmax
    ylo, yhi = float(ys_all.min()), float(ys_all.max())
    pad = 0.08 * (yhi - ylo if yhi > ylo else max(abs(yhi), 1.0))
    yt = nice_ticks(ylo - pad, yhi + pad, 6)
    fr = Frame(x0, x1, yt[0], yt[-1], height)
    parts = [f'<svg viewBox="0 0 {W} {height}" class="chart-svg" role="img" '
             f'aria-label="{html.escape(ylabel)} along the member">']
    parts += _axes(fr, nice_ticks(x0, x1, 10), yt, xlabel, ylabel)
    for xv, lab in vlines or []:
        X = float(fr.px(xv))
        parts.append(f'<line x1="{X:.1f}" x2="{X:.1f}" y1="{MT}" y2="{height - MB}" class="vref"/>')
        parts.append(f'<text x="{X:.1f}" y="{MT - 8}" class="reflabel" text-anchor="middle">{html.escape(lab)}</text>')
    placed: list[float] = []
    for yv, lab in sorted(hlines, key=lambda h: -h[0]):
        Y = float(fr.py(yv))
        parts.append(f'<line x1="{ML}" x2="{W - MR}" y1="{Y:.1f}" y2="{Y:.1f}" class="href"/>')
        ty = Y + 4
        while any(abs(ty - q) < 13 for q in placed):   # keep reference labels apart
            ty += 13
        placed.append(ty)
        parts.append(f'<text x="{W - MR + 6}" y="{ty:.1f}" class="reflabel">{html.escape(lab)}</text>')
    data = []
    for s in series:
        x, y = _downsample(np.asarray(s["x"], float), np.asarray(s["y"], float))
        pts = " ".join(f"{a:.1f},{b:.1f}" for a, b in zip(fr.px(x), fr.py(y)))
        dash = ' stroke-dasharray="6 4"' if s.get("dash") else ""
        parts.append(f'<polyline points="{pts}" class="ln" style="stroke:var(--s{s["slot"]})"{dash}/>')
        data.append({"name": s["name"], "slot": s["slot"], "x": [round(v, 4) for v in x.tolist()],
                     "y": [round(v, 4) for v in y.tolist()], "dash": bool(s.get("dash"))})
    parts.append(f'<line class="xhair" x1="0" x2="0" y1="{MT}" y2="{height - MB}" visibility="hidden"/>')
    parts.append(f'<rect class="hit" x="{ML}" y="{MT}" width="{W - ML - MR}" height="{height - MT - MB}"/>')
    parts.append("</svg>")
    meta = {"x0": x0, "x1": x1, "pl": ML, "pr": W - MR, "W": W, "unit": unit, "series": data}
    legend = ""
    for d in data:
        dash_attr = ' stroke-dasharray="5 3"' if d["dash"] else ""
        legend += (f'<span class="lg"><svg width="26" height="10"><line x1="1" x2="25" y1="5" y2="5" '
                   f'style="stroke:var(--s{d["slot"]})" stroke-width="2.5"{dash_attr}/></svg>'
                   f'{html.escape(d["name"])}</span>')
    return (f'<figure class="chart" id="{chart_id}"><div class="legend">{legend}</div>'
            + "".join(parts) + '<div class="tip" hidden></div>'
            + f'<script type="application/json" class="chart-data">{json.dumps(meta)}</script></figure>')


def step_segments(segs: list[tuple[float, float, float]]) -> tuple[list[float], list[float]]:
    """Convert (x0, x1, value) segments into a step polyline."""
    xs, ys = [], []
    for a, b, v in segs:
        xs += [a, b]
        ys += [v, v]
    return xs, ys
