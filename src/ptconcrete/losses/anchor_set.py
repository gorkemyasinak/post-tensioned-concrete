"""Anchor set (wedge draw-in) loss.

When the jack releases, the wedges slip by ``set`` (typically 6 mm). The strand
shortens near the live end and reverse friction acts, so the stress diagram after
seating is the MIRROR IMAGE of the friction diagram about a horizontal line at
sigma* = sigma(L_set), for 0 <= x <= L_set.

Compatibility condition (area between diagrams equals Ep * set):

    2 * integral_0^Lset (sigma(x) - sigma(Lset)) dx = Ep * set

The function below solves this numerically on any sampled, non-increasing
friction diagram (exponential, multi-segment, kinked...). For a linear diagram
with gradient p it reproduces the closed form L_set = sqrt(Ep*set/p) and an
anchor loss of 2*p*L_set (verification case V12).

If L_set would exceed the tendon length (short tendon), the whole diagram is
mirrored about sigma(L) and shifted down uniformly by c so that the area
condition still holds:  sigma_after = 2*sigma(L) - sigma(x) - c,
c = (Ep*set - 2*integral_0^L (sigma - sigma(L)) dx) / L.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class AnchorSetResult:
    sigma: np.ndarray        # stress after seating [MPa], same sampling as the input
    L_set: float             # influence length [m] (= tendon length if short tendon)
    short_tendon: bool       # True when the set affects the whole tendon
    loss_at_anchor: float    # stress loss at the live end [MPa]
    sigma_at_Lset: float     # stress at x = L_set after seating (local maximum) [MPa]


def _cumtrapz(y: np.ndarray, x: np.ndarray) -> np.ndarray:
    out = np.zeros_like(y)
    out[1:] = np.cumsum(0.5 * (y[1:] + y[:-1]) * np.diff(x))
    return out


def apply_anchor_set(x: np.ndarray, sigma: np.ndarray, Ep: float, set_mm: float) -> AnchorSetResult:
    """Apply anchor set at x = 0 (live end).

    Args:
        x: Distance from the live end [m], strictly increasing, x[0] = 0.
        sigma: Stress after friction [MPa], non-increasing along x.
        Ep: Strand modulus [MPa].
        set_mm: Wedge draw-in [mm].
    """
    x = np.asarray(x, dtype=float)
    sigma = np.asarray(sigma, dtype=float)
    if set_mm <= 0:
        return AnchorSetResult(sigma.copy(), 0.0, False, 0.0, float(sigma[0]))
    target = Ep * set_mm / 1000.0  # MPa*m
    I = _cumtrapz(sigma, x)
    F = 2.0 * (I - sigma * x) - target  # non-decreasing in x
    if F[-1] < 0.0:
        L = x[-1]
        c = -F[-1] / L
        after = 2.0 * sigma[-1] - sigma - c
        return AnchorSetResult(after, float(L), True, float(sigma[0] - after[0]), float(after[-1]))
    k = int(np.argmax(F >= 0.0))
    # bisection inside [x[k-1], x[k]] where sigma is linear (trapezoidal integration)
    xa, xb = x[k - 1], x[k]
    sa, sb = sigma[k - 1], sigma[k]

    def f(xs: float) -> tuple[float, float]:
        s = sa + (sb - sa) * (xs - xa) / (xb - xa)
        integ = I[k - 1] + 0.5 * (sa + s) * (xs - xa)
        return 2.0 * (integ - s * xs) - target, s

    lo, hi = xa, xb
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if f(mid)[0] < 0.0:
            lo = mid
        else:
            hi = mid
    L_set = 0.5 * (lo + hi)
    s_star = f(L_set)[1]
    after = np.where(x < L_set, 2.0 * s_star - sigma, sigma)
    return AnchorSetResult(after, float(L_set), False, float(sigma[0] - after[0]), float(s_star))
