"""EN 1992-1-1:2004 provisions used by ptconcrete (recommended values, no National Annex).

Checked on 2026-11-30 against the text of EN 1992-1-1:2004 (English version incorporating the
corrigenda of January 2008 and November 2010). The values below are the RECOMMENDED values of
the code; most of them are Nationally Determined Parameters, so a National Annex (including the
Turkish TS EN 1992-1-1 NA) may change them - that was not checked. Values confirmed in the text
carry ``verified=True``. Not confirmed, and therefore still ``verified=False``:

* the load factors 1.35 G + 1.5 Q, which are in EN 1990, not in this document
  (gamma_P,fav = 1.0 is in EN 1992-1-1 2.4.2.2 and was confirmed);
* the tension value at transfer: the program evaluates the f_ctm expression of Table 3.1 with
  f_ck(t), whereas 3.1.2(9) defines f_ctm(t) through the strength development function;
* the 0.7 MPa minimum average precompression, which is guidance from Concrete Society TR43
  and not a provision of EN 1992-1-1.

The formulas of the losses were checked as well: Eq. 5.44 with j = (n-1)/2n, Eq. 5.45,
Eq. 5.46, Eqs. 3.28-3.30 with mu = sigma_pi / f_pk and t = 500 000 h for the final value
(3.3.2(8)), and E_cm, f_cm, f_ctm of Table 3.1.
"""

from __future__ import annotations

import math

import numpy as np

from .. import flexure
from .base import CodeValue

NAME = "EC2-2004"
FRICTION_CONVENTION = "EC2"
LOAD_FACTORS = {"dead": 1.35, "live": 1.5, "secondary": 1.0}
DEAD_ONLY_FACTOR = None
LOAD_FACTOR_CLAUSE = "EN 1990 Eq. 6.10 (1.35G + 1.5Q); EN 1992-1-1 2.4.2.2 (gamma_P = 1.0)"
DEFAULT_FY = 500.0                # B500
RESISTANCE_SYMBOLS = {"M": "MRd", "V": "VRd", "sp": "σp"}
STRENGTH_VERIFIED = True          # the strength provisions below were compared with the code text
GAMMA_C, GAMMA_S, ALPHA_CC = 1.5, 1.15, 1.0     # Table 2.1N (persistent and transient), 3.1.6(1)


def stressing_limits(fpk: float, fp01k: float) -> dict[str, CodeValue]:
    """EN 1992-1-1 5.10.2.1 and 5.10.3(2)."""
    return {
        "jacking": CodeValue(min(0.80 * fpk, 0.90 * fp01k), "EN 1992-1-1 5.10.2.1(1)",
                             "sigma_p,max = min(k1 fpk, k2 fp0.1k), recommended k1 = 0.8, k2 = 0.9", verified=True),
        "after_transfer_max": CodeValue(min(0.75 * fpk, 0.85 * fp01k), "EN 1992-1-1 5.10.3(2)",
                                        "sigma_pm0 = min(k7 fpk, k8 fp0.1k), recommended k7 = 0.75, k8 = 0.85",
                                        verified=True),
    }


def concrete_stress_limits(fck: float, fck_t: float, fctm: float, fctm_t: float) -> dict[str, CodeValue]:
    return {
        "transfer_compression": CodeValue(0.60 * fck_t, "EN 1992-1-1 5.10.2.2(5)",
                                          "Compression at transfer 0.6 fck(t) (Eq. 5.42)", verified=True),
        "transfer_tension": CodeValue(fctm_t, "EN 1992-1-1 7.1(2) (reference)",
                                      "fctm(t): section assumed uncracked below this value (not a hard EC2 limit)",
                                      advisory=True),
        "service_compression_sustained": CodeValue(0.45 * fck, "EN 1992-1-1 7.2(3)",
                                                   "Quasi-permanent: k2 fck, recommended k2 = 0.45 (linear creep)",
                                                   verified=True),
        "service_compression_total": CodeValue(0.60 * fck, "EN 1992-1-1 7.2(2)",
                                               "Characteristic combination: k1 fck, recommended k1 = 0.6 "
                                               "(exposure XD/XF/XS)", verified=True),
        "service_tension": CodeValue(fctm, "EN 1992-1-1 7.1(2) (reference)",
                                     "fctm: uncracked-section reference; EC2 controls crack width, not tension",
                                     advisory=True, verified=True),
    }


def min_precompression() -> CodeValue:
    return CodeValue(0.7, "Concrete Society TR43 (guidance, not EC2)",
                     "Typical minimum average precompression for PT floors (guidance only)", advisory=True)


def unbonded_stress_increase() -> CodeValue:
    return CodeValue(100.0, "EN 1992-1-1 5.10.8(2)",
                     "Delta sigma_p,ULS for unbonded tendons when deformation is not calculated "
                     "(recommended value)", verified=True)


# ----------------------------------------------------------------------------- strength
# Compared with the code text on 2026-12-01 (recommended values): Table 2.1N (gamma_c = 1.5,
# gamma_s = 1.15), 3.1.6(1) (alpha_cc = 1.0), 3.1.7(3) with Eqs. 3.19-3.22 (rectangular block),
# Table 3.1 (eps_cu3), 3.3.6(6) and (7) (f_pd = f_p0.1k / gamma_s, horizontal top branch without
# strain limit), 5.10.8(2), 6.2.2(1) with Eqs. 6.2.a, 6.2.b and 6.3N, 6.2.3(3) with Eqs. 6.8,
# 6.9, 6.6N, 6.7N and Note 3, 9.2.1.1(1) and (4), 9.2.2(5) with Eq. 9.5N.

def cracking_strength(fck: float, fctm: float) -> CodeValue:
    return CodeValue(fctm, "EN 1992-1-1 Table 3.1, 3.1.8", "Mean tensile strength f_ctm; the cracking moment uses "
                     "the flexural tensile strength f_ctm,fl = max{(1.6 - h/1000) f_ctm; f_ctm} of Eq. 3.23 "
                     "(9.2.1.1(4) does not say which tensile strength to use)", verified=True)


def flexural_tensile_factor(h):
    """f_ctm,fl / f_ctm of 3.1.8, Eq. 3.23, for a member depth h [m]."""
    return np.maximum(1.6 - np.asarray(h, dtype=float), 1.0)


def minimum_reinforcement_values(fck: float, fctm: float, fyk: float) -> dict[str, CodeValue]:
    return {
        "cracking_factor": CodeValue(1.15, "EN 1992-1-1 9.2.1.1(4)",
                                     "Unbonded tendons: ultimate bending capacity at least 1.15 times the "
                                     "cracking moment", unit="-", verified=True),
        "as_min_ratio": CodeValue(max(0.26 * fctm / fyk, 0.0013), "EN 1992-1-1 9.2.1.1(1), Eq. 9.1N",
                                  "As,min = 0.26 fctm / fyk bt d, not less than 0.0013 bt d (recommended)",
                                  unit="-", verified=True),
        "links_min_ratio": CodeValue(0.08 * math.sqrt(fck) / fyk, "EN 1992-1-1 9.2.2(5), Eq. 9.5N",
                                     "Minimum ratio of shear reinforcement in beams (recommended)", unit="-",
                                     verified=True),
    }


def block_factors(fck: float) -> tuple[float, float, float]:
    """(lambda, eta, eps_cu3) of the rectangular stress distribution, 3.1.7(3) and Table 3.1."""
    if fck <= 50.0:
        return 0.8, 1.0, 0.0035
    return (0.8 - (fck - 50.0) / 400.0, 1.0 - (fck - 50.0) / 200.0,
            (2.6 + 35.0 * ((90.0 - fck) / 100.0) ** 4) / 1000.0)


def flexural_strength(t1, w1, w2, h, fc, Ap, dp, fse, strand, bonded, As, ds, fy, Es, span_to_depth=None):
    """Design moment of resistance MRd of sections (arrays, see ptconcrete.flexure).

    Bonded tendons: strain compatibility, sigma_p = Ep (eps_p0 + eps_cu3 (dp - x) / x) <= f_pd with
    eps_p0 = sigma_p,eff / Ep (the decompression strain of the concrete is neglected) and the
    horizontal top branch of 3.3.6(7). Unbonded tendons: sigma_p,eff + 100 MPa <= f_pd, 5.10.8(2).
    Bars: sigma_s = Es eps_s <= f_yd. Compression reinforcement is not counted.
    """
    lam, eta, eps_cu = block_factors(fc)
    fcd, fpd, fyd = ALPHA_CC * fc / GAMMA_C, strand.fp01k / GAMMA_S, fy / GAMMA_S
    fse = np.asarray(fse, dtype=float)
    dp = np.asarray(dp, dtype=float)
    if bonded:
        def stress(c):
            return np.minimum(fpd, np.maximum(strand.Ep * (fse / strand.Ep + eps_cu * (dp - c) / c), 0.0))
    else:
        def stress(c):
            return np.minimum(fpd, fse + unbonded_stress_increase().value)
    res = flexure.solve(t1, w1, w2, h, eta * fcd, lam, eps_cu, Ap, dp, stress, As, ds, fyd, Es)
    As_, ds_ = np.broadcast_arrays(np.asarray(As, dtype=float), np.asarray(ds, dtype=float))
    dt = np.where(As_ > 0, np.maximum(dp, ds_), dp)
    res.update(MRd=res["M"], factor=None, eps_t=eps_cu * (dt - res["c"]) / res["c"], x_over_d=res["c"] / dt)
    return res


def shear_strength(fc, bw, h, d, dp, Ap, fse, strand, As, fy, V, M, links, fyt, sigma_cp=0.0, Asl=0.0, **_):
    """Design shear resistance [kN] of 6.2.2 (no shear reinforcement) and 6.2.3 (vertical links).

    bw, h, d in m; V [kN] design shear (magnitude); links = Asw/s [mm^2/m]; sigma_cp [MPa]
    compression +; Asl [mm^2] tensile reinforcement. Where V exceeds VRd,c the links carry the
    whole shear: VRd = min(VRd,s, VRd,max) with z = 0.9 d and the flattest strut
    (1 <= cot(theta) <= 2.5) for which the strut does not crush. The reduction of the web width
    for ducts (6.2.3(6)) is NOT applied: no duct diameter is known to the program.

    ``links_req`` is the Asw/s with which VRd,s = V for that strut, V / (z fywd cot(theta)): zero
    where V <= VRd,c and NaN where V exceeds VRd,max with cot(theta) = 1 (the section is too
    small); ``links_max`` is the Asw/s at that limit.
    """
    fcd = ALPHA_CC * fc / GAMMA_C
    d_mm, bw_mm = d * 1000.0, bw * 1000.0
    k = np.minimum(1.0 + np.sqrt(200.0 / d_mm), 2.0)
    rho = np.minimum(Asl / (bw_mm * d_mm), 0.02)
    scp = np.minimum(sigma_cp, 0.2 * fcd)
    v = np.maximum(0.18 / GAMMA_C * k * (100.0 * rho * fc) ** (1.0 / 3.0), 0.035 * k ** 1.5 * math.sqrt(fc))
    VRdc = (v + 0.15 * scp) * bw_mm * d_mm / 1000.0
    z = 0.9 * d_mm
    nu1 = 0.6 * (1.0 - fc / 250.0)
    r = np.asarray(sigma_cp, dtype=float) / fcd
    acw = np.where(r <= 0, 1.0, np.where(r <= 0.25, 1.0 + r, np.where(r <= 0.5, 1.25, 2.5 * (1.0 - r))))
    crush = acw * bw_mm * z * nu1 * fcd / 1000.0           # VRd,max (cot + tan), kN
    # flattest strut that does not crush: cot + tan = crush / V  ->  cot = (q + sqrt(q^2 - 4)) / 2
    q = crush / np.maximum(V, 1e-9)
    cot = np.clip(np.where(q >= 2.0, (q + np.sqrt(np.maximum(q * q - 4.0, 0.0))) / 2.0, 1.0), 1.0, 2.5)
    VRdmax = crush / (cot + 1.0 / cot)
    VRds = links * z / 1000.0 * (fyt / GAMMA_S) * cot / 1000.0
    need = V > VRdc
    fywd = fyt / GAMMA_S
    by_calc = np.where(V <= VRdmax * (1 + 1e-9), V * 1e6 / (z * fywd * cot), np.nan)
    return {"VRd": np.where(need, np.minimum(VRds, VRdmax), VRdc), "Vc": VRdc, "Vs": VRds, "Vmax": VRdmax,
            "links_req": np.where(need, by_calc, 0.0), "links_max": 0.5 * crush * 1e6 / (z * fywd),
            "cot": cot, "factor": None, "d": d, "links_min": 0.08 * math.sqrt(fc) / fyt * bw_mm * 1000.0,
            "links_needed": need, "applicable": np.ones(np.shape(V), dtype=bool)}
