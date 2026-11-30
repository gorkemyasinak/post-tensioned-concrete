"""ACI 318-19 provisions used by ptconcrete (SI units unless stated).

All values are flagged ``verified=False`` until checked against the licensed text.
"""

from __future__ import annotations

import math

from .base import CodeValue

NAME = "ACI318-19"
FRICTION_CONVENTION = "ACI"
LOAD_FACTORS = {"dead": 1.2, "live": 1.6, "secondary": 1.0}
LOAD_FACTOR_CLAUSE = "ACI 318-19 5.3.1b (1.2D+1.6L); 5.3.11 (secondary moments, factor 1.0)"


def stressing_limits(fpu: float, fpy: float) -> dict[str, CodeValue]:
    """Tendon stress limits, ACI 318-19 Table 20.3.2.5.1 (post-tensioned)."""
    return {
        "jacking": CodeValue(min(0.94 * fpy, 0.80 * fpu), "ACI 318-19 Table 20.3.2.5.1",
                             "During stressing: min(0.94 fpy, 0.80 fpu, manufacturer)"),
        "anchorage_after_transfer": CodeValue(0.70 * fpu, "ACI 318-19 Table 20.3.2.5.1",
                                              "Immediately after force transfer, at PT anchorages and couplers: 0.70 fpu"),
    }


def concrete_stress_limits(fc: float, fci: float, member: str = "two-way slab") -> dict[str, CodeValue]:
    """Concrete flexural stress limits (tension positive, values returned as magnitudes)."""
    tension_service = (CodeValue(0.5 * math.sqrt(fc), "ACI 318-19 8.3.4.1 / 24.5.2.1",
                                 "Two-way slab service tension 0.5 sqrt(f'c)")
                       if member == "two-way slab" else
                       CodeValue(0.62 * math.sqrt(fc), "ACI 318-19 Table 24.5.2.1",
                                 "Class U limit ft <= 0.62 sqrt(f'c)"))
    return {
        "transfer_compression": CodeValue(0.60 * fci, "ACI 318-19 Table 24.5.3.1",
                                          "Compression immediately after transfer 0.60 f'ci"),
        "transfer_tension": CodeValue(0.25 * math.sqrt(fci), "ACI 318-19 Table 24.5.3.2",
                                      "Tension immediately after transfer 0.25 sqrt(f'ci) (0.5 at simply supported ends)"),
        "service_compression_sustained": CodeValue(0.45 * fc, "ACI 318-19 Table 24.5.4.1",
                                                   "Compression, prestress + sustained load 0.45 f'c"),
        "service_compression_total": CodeValue(0.60 * fc, "ACI 318-19 Table 24.5.4.1",
                                               "Compression, prestress + all loads 0.60 f'c"),
        "service_tension": tension_service,
    }


def min_precompression() -> CodeValue:
    return CodeValue(0.9, "ACI 318-19 8.6.2.1",
                     "Minimum average effective precompression in two-way slabs (125 psi ~ 0.86 MPa; SI text 0.9 MPa)")


def fps_unbonded(fse: float, fc: float, rho_p: float, fpy: float, span_to_depth: float,
                 units: str = "SI") -> float:
    """Stress in unbonded tendons at nominal strength, ACI 318-19 Table 20.3.2.4.1.

    SI (MPa):  l/h <= 35: min(fse + 70 + f'c/(100 rho_p), fse + 420, fpy)
               l/h >  35: min(fse + 70 + f'c/(300 rho_p), fse + 210, fpy)
    US (psi):  70 -> 10 000, 420 -> 60 000, 210 -> 30 000.
    Valid for fse >= 0.5 fpu (not checked here).
    """
    a, b_low, b_high = (70.0, 420.0, 210.0) if units == "SI" else (10000.0, 60000.0, 30000.0)
    if span_to_depth <= 35.0:
        return min(fse + a + fc / (100.0 * rho_p), fse + b_low, fpy)
    return min(fse + a + fc / (300.0 * rho_p), fse + b_high, fpy)


def gamma_p(fpy_over_fpu: float) -> float:
    """Factor gamma_p for bonded tendons (ACI 318-19 Table 20.3.2.3.1)."""
    if fpy_over_fpu >= 0.90:
        return 0.28
    if fpy_over_fpu >= 0.85:
        return 0.40
    if fpy_over_fpu >= 0.80:
        return 0.55
    raise ValueError("fpy/fpu < 0.80 not covered")


def beta1(fc: float) -> float:
    """Stress-block factor beta1 (ACI 318-19 Table 22.2.2.4.3), fc in MPa."""
    if fc <= 28.0:
        return 0.85
    if fc >= 55.0:
        return 0.65
    return 0.85 - 0.05 * (fc - 28.0) / 7.0


def fps_bonded(fpu: float, fpy: float, fc: float, rho_p: float,
               d_over_dp: float = 0.0, fy: float = 0.0, rho_net: float = 0.0) -> float:
    """Stress in bonded tendons at nominal strength, ACI 318-19 Eq. 20.3.2.3.1 (fse >= 0.5 fpu).

    rho_net = rho - rho' of mild reinforcement (0 if none).
    """
    gp = gamma_p(fpy / fpu)
    return fpu * (1.0 - gp / beta1(fc) * (rho_p * fpu / fc + d_over_dp * fy / fc * rho_net))
