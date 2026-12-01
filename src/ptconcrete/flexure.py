"""Flexural strength of a section by equilibrium with a rectangular concrete stress block.

The functions are code independent: the design codes supply the block (stress and depth
factor), the ultimate concrete strain and the stress in the tendon; see
``codes.aci318_19.flexural_strength`` and ``codes.ec2_2004.flexural_strength``.

All arguments are numpy arrays with one value per section (or scalars), so that the strength
is obtained for every station of a member in one call.

Geometry seen from the compression face: a first layer of thickness ``t1`` and width ``w1``
followed by concrete of width ``w2``. A rectangle has w1 = w2; a T-section in sagging has the
flange first (t1 = hf, w1 = bf, w2 = bw) and in hogging the web first (t1 = h - hf, w1 = bw,
w2 = bf).

Units: lengths in m, steel areas in mm^2, stresses in MPa, forces in kN, moments in kN*m.
"""

from __future__ import annotations

import numpy as np

from .section import RectangularSection


def layers(section, sagging: bool) -> tuple[float, float, float]:
    """(t1, w1, w2) in m of a section for the given sign of moment."""
    if isinstance(section, RectangularSection):
        return section.h / 1000.0, section.b / 1000.0, section.b / 1000.0
    if sagging:
        return section.hf / 1000.0, section.bf / 1000.0, section.bw / 1000.0
    return (section.h - section.hf) / 1000.0, section.bw / 1000.0, section.bf / 1000.0


def block(t1, w1, w2, a):
    """Area [m^2] and first moment about the compression face [m^3] of a block of depth a."""
    a1 = np.minimum(a, t1)
    a2 = np.maximum(a - t1, 0.0)
    return w1 * a1 + w2 * a2, w1 * a1 * a1 / 2.0 + w2 * a2 * (t1 + a2 / 2.0)


def tension_zone_area(section, bottom: bool) -> float:
    """Area between the tension face and the centroid of the gross section [m^2]."""
    p = section.props()
    if isinstance(section, RectangularSection):
        return section.b / 1000.0 * (p.yb if bottom else p.yt)
    t1, w1, w2 = layers(section, sagging=not bottom)      # measured from the TENSION face
    return float(block(t1, w1, w2, p.yb if bottom else p.yt)[0])


def solve(t1, w1, w2, h, f_block, k_block, eps_cu, Ap, dp, tendon_stress, As, ds, fy, Es, iterations: int = 60):
    """Neutral axis and moment of resistance.

    Args:
        t1, w1, w2, h: Geometry from the compression face [m] (see module text).
        f_block: Uniform stress of the concrete block [MPa] (ACI 0.85 f'c, EC2 eta f_cd).
        k_block: Depth of the block over the neutral axis depth (ACI beta1, EC2 lambda).
        eps_cu: Ultimate concrete strain at the compression face.
        Ap: Tendon area [mm^2]; dp: its depth below the compression face [m].
        tendon_stress: Function c -> stress in the tendon [MPa] for a neutral axis depth c [m].
        As: Area of the bars on the tension side [mm^2]; ds: their depth [m]; fy: their
            (design) yield strength [MPa]; Es: modulus [MPa]. Bars in compression are ignored.

    Returns a dictionary of arrays: c and a [m], sp and fs [MPa], C [kN], yc (centroid of the
    block below the compression face) [m] and M [kN*m].
    """
    t1, w1, w2, h, dp, As, ds = np.broadcast_arrays(*(np.asarray(v, dtype=float) for v in (t1, w1, w2, h, dp, As, ds)))

    def state(c):
        a = np.minimum(k_block * c, h)
        area, S = block(t1, w1, w2, a)
        sp = tendon_stress(c) * np.ones_like(c)
        fs = np.clip(Es * eps_cu * (ds - c) / c, 0.0, fy)
        return a, area, S, sp, fs

    lo = np.full(h.shape, 1e-9)
    hi = h / k_block
    for _ in range(iterations):
        c = 0.5 * (lo + hi)
        _a, area, _S, sp, fs = state(c)
        too_deep = f_block * area * 1000.0 > (Ap * sp + As * fs) / 1000.0
        hi = np.where(too_deep, c, hi)
        lo = np.where(too_deep, lo, c)
    c = 0.5 * (lo + hi)
    a, area, S, sp, fs = state(c)
    yc = np.where(area > 0, S / np.where(area > 0, area, 1.0), 0.0)
    M = Ap * sp / 1000.0 * (dp - yc) + As * fs / 1000.0 * (ds - yc)
    return {"c": c, "a": a, "sp": sp, "fs": fs, "C": f_block * area * 1000.0, "yc": yc, "M": M}


def tension_force(t1, w1, w2, h, ft, fo):
    """Resultant of the tensile stresses of a linear stress diagram on the gross section [kN].

    ft > 0 is the stress at the tension face and fo the stress at the opposite face [MPa];
    (t1, w1, w2) are the layers of the section seen from the TENSION face [m]. Zero where ft <= 0.
    """
    t1, w1, w2, h, ft, fo = np.broadcast_arrays(*(np.asarray(v, dtype=float) for v in (t1, w1, w2, h, ft, fo)))
    slope = (ft - fo) / h                                       # stress falls by this much per metre
    zt = np.where(fo < 0, ft / np.where(slope > 0, slope, 1.0), h)          # depth of the tension zone
    zt = np.clip(np.where(ft > 0, zt, 0.0), 0.0, h)

    def part(a, b):                                             # integral of the stress from a to b
        return ft * (b - a) - slope * (b * b - a * a) / 2.0
    a1 = np.minimum(zt, t1)
    force = w1 * part(0.0, a1) + w2 * np.where(zt > t1, part(t1, np.maximum(zt, t1)), 0.0)
    return np.where(ft > 0, force, 0.0) * 1000.0


def bars_for(strength, target, cap, start: float = 100.0, iterations: int = 40):
    """Smallest bar area [mm^2] with which strength(As) reaches the target, section by section.

    ``strength(As, k)`` returns the design strength of the sections k (an index array into
    ``target``) with the bar areas As; ``target`` and ``cap`` are arrays over the sections.
    The result is 0 where the strength without bars is enough and NaN where no area up to
    ``cap`` is enough (the upper bound is doubled from ``start`` until it is, so the first
    crossing is found even where the strength does not grow steadily with the bar area).
    """
    target = np.asarray(target, dtype=float)
    cap = np.broadcast_to(np.asarray(cap, dtype=float), target.shape)
    out = np.zeros(target.shape)
    k = np.where(target > 1e-9)[0]
    if len(k):
        k = k[strength(np.zeros(len(k)), k) < target[k]]
    if not len(k):
        return out
    hi = np.full(len(k), float(start))
    live = np.ones(len(k), dtype=bool)                     # upper bound not yet enough
    dead = np.zeros(len(k), dtype=bool)                    # beyond the cap
    while live.any():
        short = np.zeros(len(k), dtype=bool)
        short[live] = strength(hi[live], k[live]) < target[k[live]]
        live &= short
        hi[live] *= 2.0
        dead |= live & (hi > cap[k])
        live &= ~dead
    out[k[dead]] = np.nan
    k, hi = k[~dead], hi[~dead]
    if len(k):
        lo = np.zeros(len(k))
        for _ in range(iterations):
            mid = 0.5 * (lo + hi)
            short = strength(mid, k) < target[k]
            lo, hi = np.where(short, mid, lo), np.where(short, hi, mid)
        out[k] = hi
    return out
