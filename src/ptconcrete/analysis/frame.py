"""Equivalent frame: the rotational restraint of the supports from the column geometry.

The member is analysed as a strip on supports (``beam.ContinuousBeam``). This module turns the
columns above and below every support into the rotational spring of that support and stiffens
the member inside the joint, following the equivalent frame method of ACI 318-14 8.11 (which
ACI 318-19 8.2.1 still permits for gravity loads):

* **Column** (8.11.4): gross section, infinitely stiff between the member axis and the face of
  the member. For a column of clear length L (from that face to its far end) with a rigid part
  a at the joint, the moment for a unit rotation of the joint is

      far end fixed:   K = 4 EI / L * (1 + 3 a / L + 3 (a / L)^2)
      far end pinned:  K = 3 EI / L * (1 + a / L)^2

  (beam theory: the flexible part gets the rotation theta and the displacement a * theta).
* **Torsional member** of a two-way slab (8.11.5): the strip of slab as wide as the column,
  C = (1 - 0.63 x / y) x^3 y / 3, K_t = sum of 9 E C / (l2 (1 - c2 / l2)^3) over the arms (two
  for an interior frame, one for an edge frame). With a beam along the frame K_t is multiplied
  by I_sb / I_s. The columns and the torsional members act in series:
  1 / K_ec = 1 / sum(K_c) + 1 / K_t.
* **Slab-beam inside the joint** (8.11.3): from the centre of the column to its face the
  moment of inertia is that at the face divided by (1 - c2 / l2)^2.

Beams and one-way members frame directly into their columns: no torsional member, K = sum(K_c).
EN 1992-1-1 Annex I (equivalent frame analysis of flat slabs) uses gross sections without a
torsional member; ``torsional_member`` therefore defaults to ACI two-way slabs only.

Compared with the text of ACI 318-14 on 2026-12-01: 8.11.3.1, 8.11.4.1 (and R8.11.4: column
length between the mid-depths of the slabs), 8.11.5.1(a), 8.11.5.2, the expression for K_t in
R8.11.5, Eq. 8.10.5.2b for C and 8.11.6.1 / 8.11.6.2 for the critical sections. The series
expression for K_ec is not printed in 318-14 (R8.11.4 describes the equivalent column in words);
it is the one of the published example of verification case V26. Transverse beams (8.11.5.1(b),
(c)) are not modelled: the torsional member is the slab strip alone.

Units: lengths in m, E in MPa, stiffness in kN*m/rad.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..section import RectangularSection

RIGID = 1.0e6          # factor on EI where the joint is as wide as the member (c2 >= l2)


def column_stiffness(E: float, c1: float, c2: float, clear: float, rigid: float = 0.0,
                     far_end: str = "fixed") -> float:
    """Moment per unit rotation of the joint [kN*m/rad]; c1 is the dimension in the span direction."""
    if clear <= 0 or c1 <= 0 or c2 <= 0:
        return 0.0
    EI = E * 1000.0 * c2 * c1 ** 3 / 12.0
    r = rigid / clear
    if far_end == "pinned":
        return 3.0 * EI / clear * (1.0 + r) ** 2
    return 4.0 * EI / clear * (1.0 + 3.0 * r + 3.0 * r * r)


def torsional_constant(x: float, y: float) -> float:
    """C of a rectangle with the shorter side x and the longer side y [m^4]."""
    x, y = min(x, y), max(x, y)
    return (1.0 - 0.63 * x / y) * x ** 3 * y / 3.0


def torsional_stiffness(E: float, C: float, l2: float, c2: float) -> float:
    """K_t of ONE torsional member [kN*m/rad]."""
    return 9.0 * E * 1000.0 * C / (l2 * (1.0 - c2 / l2) ** 3)


def joint_factor(c2: float, l2: float) -> float:
    """Factor on the moment of inertia of the member between the column centre and its face."""
    if c2 <= 0:
        return 1.0
    if c2 >= l2 * (1.0 - 1e-9):
        return RIGID
    return min(1.0 / (1.0 - c2 / l2) ** 2, RIGID)


@dataclass
class SupportFrame:
    """Restraint of one support."""

    index: int
    source: str                 # "none", "given" (rot_stiffness) or "columns"
    K: float = 0.0              # rotational stiffness used in the analysis [kN*m/rad]
    c1: float = 0.0             # m
    c2: float = 0.0
    below: float = 0.0          # clear column lengths [m]
    above: float = 0.0
    far_end: str = "fixed"
    rigid_below: float = 0.0    # rigid parts between the member axis and its faces [m]
    rigid_above: float = 0.0
    Kc_below: float = 0.0
    Kc_above: float = 0.0
    Kt: float | None = None     # sum over the torsional members; None: not applicable
    arms: int = 0
    l2: float = 0.0             # transverse span used [m]
    C: float = 0.0              # torsional constant [m^4]
    factor: float = 1.0         # factor on EI inside the joint

    @property
    def Kc(self) -> float:
        return self.Kc_below + self.Kc_above

    @property
    def share_below(self) -> float:
        """Part of the column moment taken by the lower column."""
        return self.Kc_below / self.Kc if self.Kc > 0 else 0.0


def _width(section) -> float:
    return (section.b if isinstance(section, RectangularSection) else section.bf) / 1000.0


def build(model, lay, E: float) -> list[SupportFrame]:
    """One SupportFrame per support of the model (E: modulus of the member concrete [MPa])."""
    nsp = len(model.spans)
    springs = model.rot_springs or [0.0] * (nsp + 1)
    col = model.columns
    widths = model.support_widths or [0.0] * (nsp + 1)
    out = []
    for k in range(nsp + 1):
        if springs[k] and springs[k] > 0:
            out.append(SupportFrame(k, "given", K=float(springs[k]), c1=widths[k] / 1000.0))
            continue
        if col is None or (col.below[k] <= 0 and col.above[k] <= 0):
            out.append(SupportFrame(k, "none", c1=widths[k] / 1000.0))
            continue
        adjacent = [j for j in (k - 1, k) if 0 <= j < nsp]
        j = max(adjacent, key=lambda i: lay.props[i].h)          # the deeper member governs the joint
        p, sec = lay.props[j], lay.sections[j]
        c1, c2 = widths[k] / 1000.0, col.c2[k] / 1000.0
        f = SupportFrame(k, "columns", c1=c1, c2=c2, below=col.below[k], above=col.above[k], far_end=col.far_end[k])
        if col.rigid_joint:
            f.rigid_below, f.rigid_above = p.yb, p.yt
        Ecol = col.Ec or E
        f.Kc_below = column_stiffness(Ecol, c1, c2, f.below, f.rigid_below, f.far_end)
        f.Kc_above = column_stiffness(Ecol, c1, c2, f.above, f.rigid_above, f.far_end)
        b = max(_width(lay.sections[i]) for i in adjacent)
        two_way = model.member == "two-way slab"
        f.l2 = col.transverse_span or ((2.0 * b - c2) if (two_way and col.frame == "edge") else b)
        torsion = col.torsional_member
        if torsion is None:
            torsion = two_way and model.code == "ACI318-19"
        if torsion and two_way:
            slab = (sec.h if isinstance(sec, RectangularSection) else sec.hf) / 1000.0
            f.C = torsional_constant(slab, c1)
            f.arms = 1 if col.frame == "edge" else 2
            kt = f.arms * torsional_stiffness(E, f.C, f.l2, c2)
            if not isinstance(sec, RectangularSection):          # beam along the frame: K_ta = K_t I_sb / I_s
                kt *= p.I / (b * slab ** 3 / 12.0)
            f.Kt = kt
            f.K = 1.0 / (1.0 / f.Kc + 1.0 / kt) if f.Kc > 0 else 0.0
        else:
            f.K = f.Kc
        if col.rigid_joint:
            f.factor = joint_factor(c2, f.l2)
        out.append(f)
    return out


def stiffen(EI: np.ndarray, nodes: np.ndarray, supports, frames: list[SupportFrame]) -> np.ndarray:
    """EI per element with the joint regions stiffened (unchanged object if there is nothing to do).

    An element that lies partly inside a joint gets the stiffness that gives the same end
    rotations under a constant moment: 1 / EI_eff = t / (f EI) + (1 - t) / EI with t the part
    of its length inside the joint.
    """
    if not any(f.factor != 1.0 and f.c1 > 0 for f in frames):
        return EI
    xa, xb = nodes[:-1], nodes[1:]
    out = np.array(EI, dtype=float)
    for f in frames:
        if f.factor == 1.0 or f.c1 <= 0:
            continue
        s = float(supports[f.index])
        cover = np.clip(np.minimum(xb, s + f.c1 / 2.0) - np.maximum(xa, s - f.c1 / 2.0), 0.0, None) / (xb - xa)
        out = out / (cover / f.factor + (1.0 - cover))
    return out


@dataclass
class FaceMap:
    """Design sections at the faces of the columns.

    A station inside a column is given the value at the face of that column on its own side
    (linear between the two stations that enclose the face), so that the checks never use a
    section inside the joint. ``x`` is the position each station stands for.
    """

    i0: np.ndarray
    i1: np.ndarray
    w: np.ndarray
    x: np.ndarray
    inside: np.ndarray               # stations that were moved to a face
    faces: list[tuple[int, float, float]]     # (support index, distance left, distance right) [m]

    def __call__(self, values: np.ndarray) -> np.ndarray:
        v = np.asarray(values, dtype=float)
        return v[self.i0] * (1.0 - self.w) + v[self.i1] * self.w


def face_map(xs: np.ndarray, span_of_st: np.ndarray, supports, frames: list[SupportFrame],
             limit: float | None = None) -> FaceMap | None:
    """FaceMap for the supports that have columns, or None if there are none.

    The critical section is the face of the column, c1 / 2 from its centre; at interior supports
    not farther than ``limit`` times the span (ACI 318-14 8.11.6.1: 0.175 l1; 8.11.6.2 gives
    the face for exterior supports without that limit).
    """
    sup = np.asarray(supports, dtype=float)
    nsp = len(sup) - 1
    i0 = np.arange(len(xs))
    i1, w, xd = i0.copy(), np.zeros(len(xs)), np.array(xs, dtype=float)
    inside = np.zeros(len(xs), dtype=bool)
    faces = []
    for f in frames:
        if f.source != "columns" or f.c1 <= 0:
            continue
        k, dist = f.index, [0.0, 0.0]
        for side, j in ((0, k - 1), (1, k)):                  # span on the left, span on the right
            if not 0 <= j < nsp:
                continue
            a = f.c1 / 2.0
            if limit and 0 < k < nsp:
                a = min(a, limit * (sup[j + 1] - sup[j]))
            dist[side] = a
            xf = sup[k] - a if side == 0 else sup[k] + a
            st = np.where(span_of_st == j)[0]
            move = st[(xs[st] > xf + 1e-9) if side == 0 else (xs[st] < xf - 1e-9)]
            if not len(move):
                continue
            p = int(np.clip(np.searchsorted(xs[st], xf), 1, len(st) - 1))
            a0, a1 = st[p - 1], st[p]
            span = xs[a1] - xs[a0]
            i0[move], i1[move] = a0, a1
            w[move] = (xf - xs[a0]) / span if span > 0 else 0.0
            xd[move] = xf
            inside[move] = True
        faces.append((k, dist[0], dist[1]))
    return FaceMap(i0, i1, w, xd, inside, faces) if faces else None


def unbalanced(M: np.ndarray, elements_per_span: int, nsp: int) -> np.ndarray:
    """Moment taken by the columns at every support: member moment right of the joint minus left [kN*m]."""
    ne = elements_per_span * nsp
    out = np.zeros(nsp + 1)
    for k in range(nsp + 1):
        n = k * elements_per_span
        right = M[2 * n] if n < ne else 0.0
        left = M[2 * n - 1] if n > 0 else 0.0
        out[k] = right - left
    return out
