"""EN 1992-1-1:2004 provisions used by ptconcrete (recommended values, no National Annex).

All values are flagged ``verified=False`` until checked against the licensed text.
National Annexes (including the Turkish TS EN 1992-1-1 NA) may change them.
"""

from __future__ import annotations

from .base import CodeValue

NAME = "EC2-2004"
FRICTION_CONVENTION = "EC2"
LOAD_FACTORS = {"dead": 1.35, "live": 1.5, "secondary": 1.0}
LOAD_FACTOR_CLAUSE = "EN 1990 Eq. 6.10 (1.35G + 1.5Q); EN 1992-1-1 2.4.2.2 (gamma_P = 1.0)"


def stressing_limits(fpk: float, fp01k: float) -> dict[str, CodeValue]:
    """EN 1992-1-1 5.10.2.1 and 5.10.3(2)."""
    return {
        "jacking": CodeValue(min(0.80 * fpk, 0.90 * fp01k), "EN 1992-1-1 5.10.2.1(1)",
                             "sigma_p,max = min(k1 fpk, k2 fp0.1k), k1 = 0.8, k2 = 0.9"),
        "after_transfer_max": CodeValue(min(0.75 * fpk, 0.85 * fp01k), "EN 1992-1-1 5.10.3(2)",
                                        "sigma_pm0 = min(k7 fpk, k8 fp0.1k), k7 = 0.75, k8 = 0.85"),
    }


def concrete_stress_limits(fck: float, fck_t: float, fctm: float, fctm_t: float) -> dict[str, CodeValue]:
    return {
        "transfer_compression": CodeValue(0.60 * fck_t, "EN 1992-1-1 5.10.2.2(5)",
                                          "Compression at transfer 0.6 fck(t)"),
        "transfer_tension": CodeValue(fctm_t, "EN 1992-1-1 7.1(2) (reference)",
                                      "fctm(t): section assumed uncracked below this value (not a hard EC2 limit)",
                                      advisory=True),
        "service_compression_sustained": CodeValue(0.45 * fck, "EN 1992-1-1 7.2(3)",
                                                   "Quasi-permanent: 0.45 fck (linear creep)"),
        "service_compression_total": CodeValue(0.60 * fck, "EN 1992-1-1 7.2(2)",
                                               "Characteristic combination: 0.6 fck (exposure XD/XF/XS)"),
        "service_tension": CodeValue(fctm, "EN 1992-1-1 7.1(2) (reference)",
                                     "fctm: uncracked-section reference; EC2 controls crack width, not tension",
                                     advisory=True),
    }


def min_precompression() -> CodeValue:
    return CodeValue(0.7, "Concrete Society TR43 (guidance, not EC2)",
                     "Typical minimum average precompression for PT floors (guidance only)", advisory=True)


def unbonded_stress_increase() -> CodeValue:
    return CodeValue(100.0, "EN 1992-1-1 5.10.8(2)",
                     "Delta sigma_p,ULS for unbonded tendons when deformation is not calculated")
