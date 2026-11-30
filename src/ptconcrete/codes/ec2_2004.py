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

from .base import CodeValue

NAME = "EC2-2004"
FRICTION_CONVENTION = "EC2"
LOAD_FACTORS = {"dead": 1.35, "live": 1.5, "secondary": 1.0}
LOAD_FACTOR_CLAUSE = "EN 1990 Eq. 6.10 (1.35G + 1.5Q); EN 1992-1-1 2.4.2.2 (gamma_P = 1.0)"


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
