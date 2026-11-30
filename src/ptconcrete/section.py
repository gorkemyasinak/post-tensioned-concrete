"""Cross-section properties (gross, uncracked concrete; strands not transformed).

All inputs are in mm; properties are returned in m-based units
(A [m^2], I [m^4], yb / yt [m]).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SectionProps:
    A: float   # m^2
    I: float   # m^4
    yb: float  # centroid height above soffit [m]
    yt: float  # centroid depth below top fibre [m]
    h: float   # total depth [m]

    @property
    def Zb(self) -> float:
        """Bottom-fibre section modulus [m^3]."""
        return self.I / self.yb

    @property
    def Zt(self) -> float:
        """Top-fibre section modulus [m^3]."""
        return self.I / self.yt


@dataclass(frozen=True)
class RectangularSection:
    """Rectangle of width ``b`` and depth ``h`` [mm]. For a slab strip, ``b`` is the strip width."""

    b: float
    h: float

    @property
    def kind(self) -> str:
        return "rectangle"

    def props(self) -> SectionProps:
        b, h = self.b / 1000.0, self.h / 1000.0
        return SectionProps(A=b * h, I=b * h**3 / 12.0, yb=h / 2.0, yt=h / 2.0, h=h)


@dataclass(frozen=True)
class TSection:
    """T-section [mm]: flange width ``bf``, flange thickness ``hf``, web width ``bw``, total depth ``h``.

    Use it for banded beams / band-beam strips or slab-beam systems (flange at the top).
    """

    bf: float
    hf: float
    bw: float
    h: float

    @property
    def kind(self) -> str:
        return "T"

    def props(self) -> SectionProps:
        bf, hf, bw, h = (v / 1000.0 for v in (self.bf, self.hf, self.bw, self.h))
        if hf >= h or bw > bf:
            raise ValueError("TSection requires hf < h and bw <= bf")
        a1, y1 = bf * hf, h - hf / 2.0          # flange
        a2, y2 = bw * (h - hf), (h - hf) / 2.0  # web below flange
        A = a1 + a2
        yb = (a1 * y1 + a2 * y2) / A
        I = (bf * hf**3 / 12.0 + a1 * (y1 - yb) ** 2
             + bw * (h - hf) ** 3 / 12.0 + a2 * (y2 - yb) ** 2)
        return SectionProps(A=A, I=I, yb=yb, yt=h - yb, h=h)
