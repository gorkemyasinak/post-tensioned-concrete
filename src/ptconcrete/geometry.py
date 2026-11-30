"""Tendon profile defined by CGS (centre of gravity of strand) heights.

The designer enters, per span, the CGS height above the soffit at the left
support, at the low point and at the right support, plus the position of the
low point and the inflection-point distances. The profile is built from
parabolic segments (the "reversed parabola" profile used by most PT software):

    support (high point, horizontal tangent)
      -> concave-down parabola -> inflection point
      -> concave-up parabola   -> low point (horizontal tangent)
      -> concave-up parabola   -> inflection point
      -> concave-down parabola -> support (high point, horizontal tangent)

Geometric property used: when two parabolas with horizontal tangents at the high
point and at the low point meet with a common tangent, the inflection point lies
on the straight chord between the high point and the low point. Hence, with the
inflection at a fraction ``lam`` of the horizontal distance high->low, its height is
``y_high + lam * (y_low - y_high)``.

Setting an inflection distance to 0 replaces the reversed curve on that side
with a single simple parabola from the support point to the low point (non-zero
slope at the support). This is the usual choice at an exterior anchorage.

Support widths (optional): with a support width w, the high point of a
reversed-parabola side moves to the support face (w/2 from the centreline) and
the tendon is horizontal ("flat top") across the support.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SpanProfile:
    """Tendon input for one span. Heights in mm above the soffit, length in m.

    Attributes:
        length: Span length (support centre to support centre) [m].
        cgs_left: CGS height at the left support [mm].
        cgs_low: CGS height at the low point [mm].
        cgs_right: CGS height at the right support [mm].
        low_at: Position of the low point as a fraction of the span from the left support.
        infl_left: Inflection-point distance from the left support as a fraction of the span
            (0 = simple parabola, no reverse curvature).
        infl_right: Same, measured from the right support.
    """

    length: float
    cgs_left: float
    cgs_low: float
    cgs_right: float
    low_at: float = 0.5
    infl_left: float = 0.1
    infl_right: float = 0.1

    def validate(self) -> None:
        if self.length <= 0:
            raise ValueError("span length must be positive")
        if not 0.0 < self.low_at < 1.0:
            raise ValueError("low_at must be between 0 and 1 (exclusive)")
        if self.infl_left < 0 or self.infl_right < 0:
            raise ValueError("inflection distances must be >= 0")
        if self.infl_left >= self.low_at:
            raise ValueError("infl_left must be smaller than low_at")
        if self.infl_right >= 1.0 - self.low_at:
            raise ValueError("infl_right must be smaller than (1 - low_at)")


@dataclass(frozen=True)
class ParabolicSegment:
    """y(x) = y0 + s0*(x - x0) + c*(x - x0)^2 on [x0, x1]; y in m."""

    x0: float
    x1: float
    y0: float
    s0: float
    c: float

    def y(self, x):
        d = np.asarray(x) - self.x0
        return self.y0 + self.s0 * d + self.c * d * d

    def slope(self, x):
        return self.s0 + 2.0 * self.c * (np.asarray(x) - self.x0)

    @property
    def slope_end(self) -> float:
        return float(self.slope(self.x1))

    @property
    def curvature(self) -> float:
        """Second derivative y'' [1/m] (constant on the segment)."""
        return 2.0 * self.c

    @property
    def angle_change(self) -> float:
        """Absolute angular deviation over the segment [rad]."""
        return abs(math.atan(self.slope_end) - math.atan(self.s0))


@dataclass(frozen=True)
class KeyPoint:
    """A labelled point of the profile (support or low point) for drawings and tables."""

    x: float        # m
    cgs: float      # mm
    label: str


class TendonProfile:
    """Piecewise-parabolic tendon profile over a multi-span member."""

    def __init__(self, segments: list[ParabolicSegment], supports: list[float],
                 key_points: list[KeyPoint]):
        self.segments = segments
        self.supports = supports
        self.key_points = key_points
        self.support_widths: list[float] = [0.0] * len(supports)   # mm
        self.faces: list[tuple[float, str]] = []                   # (x, label) of support faces
        self.length = supports[-1]
        # angle accumulated at the START of each segment (includes kinks between segments)
        starts = []
        acc = 0.0
        prev_slope = None
        for seg in segments:
            if prev_slope is not None:
                acc += abs(math.atan(seg.s0) - math.atan(prev_slope))
            starts.append(acc)
            acc += seg.angle_change
            prev_slope = seg.slope_end
        self._angle_start = starts
        self.total_angle = acc

    def _segment_index(self, x: np.ndarray) -> np.ndarray:
        edges = np.array([s.x0 for s in self.segments[1:]])
        return np.searchsorted(edges, x, side="right")

    def y(self, x) -> np.ndarray:
        """CGS height above soffit [m]."""
        x = np.atleast_1d(np.asarray(x, dtype=float))
        idx = self._segment_index(x)
        out = np.empty_like(x)
        for i, seg in enumerate(self.segments):
            m = idx == i
            out[m] = seg.y(x[m])
        return out

    def slope(self, x) -> np.ndarray:
        x = np.atleast_1d(np.asarray(x, dtype=float))
        idx = self._segment_index(x)
        out = np.empty_like(x)
        for i, seg in enumerate(self.segments):
            m = idx == i
            out[m] = seg.slope(x[m])
        return out

    def angle_from_left(self, x) -> np.ndarray:
        """Cumulative absolute angular deviation from the left end to x [rad]."""
        x = np.atleast_1d(np.asarray(x, dtype=float))
        idx = self._segment_index(x)
        out = np.empty_like(x)
        for i, seg in enumerate(self.segments):
            m = idx == i
            out[m] = self._angle_start[i] + np.abs(np.arctan(seg.slope(x[m])) - math.atan(seg.s0))
        return out

    def angle_from_right(self, x) -> np.ndarray:
        """Cumulative absolute angular deviation from the right end to x [rad]."""
        return self.total_angle - self.angle_from_left(x)

    def kinks(self) -> list[tuple[float, float]]:
        """Slope discontinuities (x [m], slope_right - slope_left) larger than 1e-9."""
        out = []
        for a, b in zip(self.segments[:-1], self.segments[1:]):
            d = b.s0 - a.slope_end
            if abs(d) > 1e-9:
                out.append((b.x0, d))
        return out


def _left_half(xs, xl, yl, ylow, infl, L) -> list[ParabolicSegment]:
    if infl == 0.0:
        c = (yl - ylow) / (xs - xl) ** 2
        return [ParabolicSegment(xs, xl, yl, 2.0 * c * (xs - xl), c)]
    xi = xs + infl * L
    lam = (xi - xs) / (xl - xs)
    yi = yl + lam * (ylow - yl)
    c1 = (yi - yl) / (xi - xs) ** 2
    c2 = (yi - ylow) / (xi - xl) ** 2
    return [ParabolicSegment(xs, xi, yl, 0.0, c1),
            ParabolicSegment(xi, xl, yi, 2.0 * c2 * (xi - xl), c2)]


def _right_half(xl, xe, ylow, yr, infl, L) -> list[ParabolicSegment]:
    if infl == 0.0:
        c = (yr - ylow) / (xe - xl) ** 2
        return [ParabolicSegment(xl, xe, ylow, 0.0, c)]
    xi = xe - infl * L
    lam = (xe - xi) / (xe - xl)
    yi = yr + lam * (ylow - yr)
    c1 = (yi - ylow) / (xi - xl) ** 2
    c2 = (yi - yr) / (xi - xe) ** 2
    return [ParabolicSegment(xl, xi, ylow, 0.0, c1),
            ParabolicSegment(xi, xe, yi, 2.0 * c2 * (xi - xe), c2)]


def build_profile(spans: list[SpanProfile], support_widths: list[float] | None = None) -> TendonProfile:
    """Build the tendon profile from the per-span CGS input (heights in mm).

    Args:
        spans: Per-span CGS input, left to right.
        support_widths: Optional width of every support in the span direction [mm]
            (one value per support, len(spans) + 1). On each side of a support where the
            adjacent span uses reverse curvature (inflection distance > 0), the high point
            moves from the support centreline to the support FACE (half the width away) and
            the tendon runs horizontally (flat top) across the support. Sides with a simple
            parabola (inflection distance = 0) still start at the support centreline.
            Inflection distances are then measured from the face.
    """
    if not spans:
        raise ValueError("at least one span is required")
    n = len(spans)
    widths = [0.0] * (n + 1) if support_widths is None else [float(w) for w in support_widths]
    if len(widths) != n + 1:
        raise ValueError(f"support widths: {n + 1} values expected (one per support), got {len(widths)}")
    if any(w < 0 for w in widths):
        raise ValueError("support widths must be >= 0")
    segments: list[ParabolicSegment] = []
    supports = [0.0]
    keys: list[KeyPoint] = []
    faces: list[tuple[float, str]] = []
    xs = 0.0
    for i, sp in enumerate(spans):
        sp.validate()
        if i > 0 and abs(spans[i - 1].cgs_right - sp.cgs_left) > 1e-6:
            raise ValueError(
                f"CGS mismatch at support {i + 1}: span {i} ends at {spans[i - 1].cgs_right} mm "
                f"but span {i + 1} starts at {sp.cgs_left} mm")
        L = sp.length
        xe = xs + L
        xl = xs + sp.low_at * L
        off_l = widths[i] / 2000.0 if sp.infl_left > 0 else 0.0
        off_r = widths[i + 1] / 2000.0 if sp.infl_right > 0 else 0.0
        xa, xb = xs + off_l, xe - off_r
        if xa + sp.infl_left * L >= xl - 1e-9:
            raise ValueError(f"span {i + 1}: support face + left inflection distance reaches the low point "
                             f"(reduce the support width or infl_left, or move the low point)")
        if xb - sp.infl_right * L <= xl + 1e-9:
            raise ValueError(f"span {i + 1}: support face + right inflection distance reaches the low point "
                             f"(reduce the support width or infl_right, or move the low point)")
        yl, ylow, yr = sp.cgs_left / 1000.0, sp.cgs_low / 1000.0, sp.cgs_right / 1000.0
        if off_l > 0:
            segments.append(ParabolicSegment(xs, xa, yl, 0.0, 0.0))
            faces.append((xa, f"S{i + 1} face"))
        segments += _left_half(xa, xl, yl, ylow, sp.infl_left, L)
        segments += _right_half(xl, xb, ylow, yr, sp.infl_right, L)
        if off_r > 0:
            segments.append(ParabolicSegment(xb, xe, yr, 0.0, 0.0))
            faces.append((xb, f"S{i + 2} face"))
        if i == 0:
            keys.append(KeyPoint(xs, sp.cgs_left, "S1"))
        keys.append(KeyPoint(xl, sp.cgs_low, f"low {i + 1}"))
        keys.append(KeyPoint(xe, sp.cgs_right, f"S{i + 2}"))
        supports.append(xe)
        xs = xe
    prof = TendonProfile(segments, supports, keys)
    prof.support_widths = widths
    prof.faces = faces
    return prof
