"""ACI 318-19 provisions used by ptconcrete (SI units unless stated).

Checked on 2026-11-30 against the code text of ACI 318-19 (inch-pound edition). Coefficients
that depend on the unit system were checked against the SI-metric column of the code's own
table of equivalent equations (Appendix C in that printing). Values confirmed there carry
``verified=True``. Not confirmed, and therefore still ``verified=False``:

* the 0.9 MPa minimum average precompression: 8.6.2.1 of the inch-pound edition gives 125 psi
  (0.86 MPa); 0.9 MPa is the rounded value of the SI edition (ACI 318M-19), which was not
  available. The program keeps the larger (more demanding) 0.9 MPa.
* the SI strength bounds of beta1 (17, 28, 55 MPa): the inch-pound table gives 2500, 4000 and
  8000 psi and the equivalence table only the SI form of the interpolation line.

Ends of simply supported members: Tables 24.5.3.1 and 24.5.3.2 allow 0.70 f'ci in compression
and 0.50 sqrt(f'ci) in tension there. The code does not say how long an "end" is, so the
program uses these limits only over the length the user enters (``[stressing] end_zone``,
default 0 = general limits everywhere) and only for a single span without rotational restraint.

Simplifications of the program relative to the text (all on the safe side):

* 24.5.3.2.1 allows the transfer tension limits to be exceeded if bonded reinforcement resists
  the whole tensile force; the program does not design that reinforcement.
* Beams are checked against the Class U limit of Table 24.5.2.1; a beam above it is not
  necessarily inadequate - it is Class T (up to 1.0 sqrt(f'c)) or C, with other requirements.
"""

from __future__ import annotations

import math

import numpy as np

from .. import flexure
from .base import CodeValue

NAME = "ACI318-19"
FRICTION_CONVENTION = "ACI"
LOAD_FACTORS = {"dead": 1.2, "live": 1.6, "secondary": 1.0}
DEAD_ONLY_FACTOR = 1.4            # Eq. 5.3.1a
LOAD_FACTOR_CLAUSE = ("ACI 318-19 Eqs. 5.3.1a and 5.3.1b (1.4D; 1.2D+1.6L); 5.3.11 (effects of prestress "
                      "reactions, factor 1.0)")
# Compared with the code text. The roof/snow/rain term of 5.3.1b and the wind and earthquake
# combinations are not included.
DEFAULT_FY = 420.0                # Grade 60 / Grade 420
RESISTANCE_SYMBOLS = {"M": "φMn", "V": "φVn", "sp": "fps"}
STRENGTH_VERIFIED = True          # the strength provisions below were compared with the code text


def stressing_limits(fpu: float, fpy: float) -> dict[str, CodeValue]:
    """Tendon stress limits, ACI 318-19 Table 20.3.2.5.1 (post-tensioned)."""
    return {
        "jacking": CodeValue(min(0.94 * fpy, 0.80 * fpu), "ACI 318-19 Table 20.3.2.5.1",
                             "During stressing, at the jacking end: least of 0.94 fpy, 0.80 fpu and the maximum "
                             "jacking force recommended by the anchorage supplier (the last is not checked)",
                             verified=True),
        "anchorage_after_transfer": CodeValue(0.70 * fpu, "ACI 318-19 Table 20.3.2.5.1",
                                              "Immediately after force transfer, at PT anchorages and couplers: 0.70 fpu",
                                              verified=True),
    }


def concrete_stress_limits(fc: float, fci: float, member: str = "two-way slab") -> dict[str, CodeValue]:
    """Concrete flexural stress limits (tension positive, values returned as magnitudes)."""
    tension_service = (CodeValue(0.5 * math.sqrt(fc), "ACI 318-19 8.3.4.1 / Table 24.5.2.1",
                                 "Two-way slab: Class U with ft <= 0.50 sqrt(f'c) (6 sqrt(f'c) in psi)",
                                 verified=True)
                       if member == "two-way slab" else
                       CodeValue(0.62 * math.sqrt(fc), "ACI 318-19 Table 24.5.2.1",
                                 "Class U limit ft <= 0.62 sqrt(f'c) (7.5 sqrt(f'c) in psi)", verified=True))
    return {
        "transfer_compression": CodeValue(0.60 * fci, "ACI 318-19 Table 24.5.3.1",
                                          "Compression immediately after transfer 0.60 f'ci (all locations except "
                                          "the ends of simply supported members)",
                                          verified=True),
        "transfer_tension": CodeValue(0.25 * math.sqrt(fci), "ACI 318-19 Table 24.5.3.2",
                                      "Tension immediately after transfer 0.25 sqrt(f'ci) without additional bonded "
                                      "reinforcement (all locations except the ends of simply supported members)",
                                      verified=True),
        "transfer_compression_end": CodeValue(0.70 * fci, "ACI 318-19 Table 24.5.3.1",
                                              "Compression immediately after transfer at the end of a simply "
                                              "supported member 0.70 f'ci", verified=True),
        "transfer_tension_end": CodeValue(0.50 * math.sqrt(fci), "ACI 318-19 Table 24.5.3.2",
                                          "Tension immediately after transfer at the ends of a simply supported "
                                          "member 0.50 sqrt(f'ci) (6 sqrt(f'ci) in psi)", verified=True),
        "service_compression_sustained": CodeValue(0.45 * fc, "ACI 318-19 Table 24.5.4.1",
                                                   "Compression, prestress + sustained load 0.45 f'c (Class U and T)",
                                                   verified=True),
        "service_compression_total": CodeValue(0.60 * fc, "ACI 318-19 Table 24.5.4.1",
                                               "Compression, prestress + total load 0.60 f'c (Class U and T)",
                                               verified=True),
        "service_tension": tension_service,
    }


def min_precompression() -> CodeValue:
    # verified stays False: the checked inch-pound text gives 125 psi; 0.9 MPa is the SI edition's value
    return CodeValue(0.9, "ACI 318-19 8.6.2.1",
                     "Minimum average effective precompression in two-way slabs: 125 psi (0.86 MPa) in the "
                     "inch-pound text; 0.9 MPa of the SI edition is used and was not checked")


def fps_unbonded(fse: float, fc: float, rho_p: float, fpy: float, span_to_depth: float,
                 units: str = "SI") -> float:
    """Stress in unbonded tendons at nominal strength, ACI 318-19 Table 20.3.2.4.1.

    SI (MPa):  ln/h <= 35: min(fse + 70 + f'c/(100 rho_p), fse + 420, fpy)
               ln/h >  35: min(fse + 70 + f'c/(300 rho_p), fse + 210, fpy)
    US (psi):  70 -> 10 000, 420 -> 60 000, 210 -> 30 000.
    Valid for fse >= 0.5 fpu (not checked here). ``span_to_depth`` is the clear span over the
    member depth, ln/h. Compared with the code text in both unit systems.
    """
    a, b_low, b_high = (70.0, 420.0, 210.0) if units == "SI" else (10000.0, 60000.0, 30000.0)
    if np.ndim(fse) == 0 and np.ndim(rho_p) == 0 and np.ndim(span_to_depth) == 0:
        if span_to_depth <= 35.0:
            return min(fse + a + fc / (100.0 * rho_p), fse + b_low, fpy)
        return min(fse + a + fc / (300.0 * rho_p), fse + b_high, fpy)
    slender = np.asarray(span_to_depth) > 35.0             # one value per section
    k, cap = np.where(slender, 300.0, 100.0), np.where(slender, b_high, b_low)
    return np.minimum(np.minimum(fse + a + fc / (k * rho_p), fse + cap), fpy)


def gamma_p(fpy_over_fpu: float) -> float:
    """Factor gamma_p for bonded tendons (ACI 318-19 Table 20.3.2.3.1). Compared with the code text."""
    if fpy_over_fpu >= 0.90:
        return 0.28
    if fpy_over_fpu >= 0.85:
        return 0.40
    if fpy_over_fpu >= 0.80:
        return 0.55
    raise ValueError("fpy/fpu < 0.80 not covered")


def beta1(fc: float) -> float:
    """Stress-block factor beta1 (ACI 318-19 Table 22.2.2.4.3), fc in MPa.

    The interpolation 0.85 - 0.05 (f'c - 28) / 7 is the SI form given by the code. The bounds
    28 and 55 MPa stand for 4000 and 8000 psi of the checked inch-pound text (SI edition not
    checked); the table starts at 2500 psi (17 MPa), which is not enforced here.
    """
    if fc <= 28.0:
        return 0.85
    if fc >= 55.0:
        return 0.65
    return 0.85 - 0.05 * (fc - 28.0) / 7.0


def fps_bonded(fpu: float, fpy: float, fc: float, rho_p: float,
               d_over_dp: float = 0.0, fy: float = 0.0, rho_net: float = 0.0) -> float:
    """Stress in bonded tendons at nominal strength, ACI 318-19 Eq. 20.3.2.3.1 (fse >= 0.5 fpu,
    all prestressed reinforcement in the tension zone). Compared with the code text.

    rho_net = rho - rho' of mild reinforcement (0 if none). The two conditions the code attaches
    to compression reinforcement are NOT applied here and are the caller's responsibility:
    the bracketed term may not be taken less than 0.17, and compression reinforcement is
    neglected if d' exceeds 0.15 dp.
    """
    gp = gamma_p(fpy / fpu)
    return fpu * (1.0 - gp / beta1(fc) * (rho_p * fpu / fc + d_over_dp * fy / fc * rho_net))


# ----------------------------------------------------------------------------- strength
# Compared with the code text on 2026-12-01: 22.2.2.1 (0.003), 22.2.2.4.1 (0.85 f'c over
# a = beta1 c), Table 21.2.2 and 21.2.2.1/21.2.2.2 (phi, eps_ty), Table 21.2.1 (phi = 0.75 for
# shear), 19.2.3.1 (fr), 7.6.2, 8.6.2.2, 8.6.2.3, 9.6.2 (minimum reinforcement), 22.5.1.2,
# 22.5.2.1, 22.5.3.1, 22.5.3.3 with Table 20.2.2.4(a), 22.5.6.1, 22.5.6.2, 22.5.8.5.3, 9.4.3.2,
# 9.6.3.2 and Table 9.6.3.4 (one-way shear). SI coefficients are those of the code's own table of
# equivalent equations.

def modulus_of_rupture(fc: float) -> CodeValue:
    return CodeValue(0.62 * math.sqrt(fc), "ACI 318-19 19.2.3.1",
                     "Modulus of rupture fr = 0.62 lambda sqrt(f'c) (7.5 sqrt(f'c) in psi), normalweight concrete",
                     verified=True)


def flexural_tensile_factor(h):
    """The modulus of rupture does not depend on the member depth."""
    return np.ones(np.shape(h))


def transfer_tension_steel_stress(fy: float) -> CodeValue:
    """Stress of the bonded reinforcement that takes the tensile force at transfer, 24.5.3.2.1."""
    return CodeValue(min(0.6 * fy, 207.0), "ACI 318-19 24.5.3.2.1, R24.5.3.2",
                     "Bonded reinforcement for the total tensile force where the transfer tension limit is "
                     "exceeded, at 0.6 fy but not more than 30 000 psi (207 MPa; commentary)", verified=True)


def minimum_reinforcement_values(fc: float, fy: float) -> dict[str, CodeValue]:
    """Values of the minimum flexural reinforcement rules of prestressed members."""
    return {
        "cracking_factor": CodeValue(1.2, "ACI 318-19 7.6.2.1 / 8.6.2.2 / 9.6.2.1",
                                     "Bonded tendons: As and Aps develop a factored load of at least 1.2 times "
                                     "the cracking load based on fr", unit="-", verified=True),
        "act_ratio": CodeValue(0.004, "ACI 318-19 7.6.2.3 / 9.6.2.3",
                               "Unbonded tendons, beams and one-way slabs: As,min = 0.004 Act (Act = area between "
                               "the flexural tension face and the centroid of the gross section)", unit="-",
                               verified=True),
        "acf_ratio": CodeValue(0.00075, "ACI 318-19 Table 8.6.2.3",
                               "Two-way slabs, negative moment at columns: As,min = 0.00075 Acf", unit="-",
                               verified=True),
        "ft_not_required": CodeValue(0.17 * math.sqrt(fc), "ACI 318-19 Table 8.6.2.3",
                                     "Two-way slabs, positive moment: no bonded reinforcement required if "
                                     "ft <= 0.17 sqrt(f'c) (2 sqrt(f'c) in psi)", verified=True),
        "nc_steel_stress": CodeValue(0.5 * min(fy, 420.0), "ACI 318-19 Table 8.6.2.3",
                                     "Two-way slabs, positive moment: As,min = Nc / (0.5 fy), fy <= 420 MPa "
                                     "(60 000 psi)", verified=True),
    }


def phi_flexure(eps_t, eps_ty):
    """Strength reduction factor of Table 21.2.2 (members without spirals)."""
    return np.clip(0.65 + 0.25 * (np.asarray(eps_t) - eps_ty) / 0.003, 0.65, 0.90)


def flexural_strength(t1, w1, w2, h, fc, Ap, dp, fse, strand, bonded, As, ds, fy, Es, span_to_depth):
    """Design flexural strength phi Mn of sections (arrays, see ptconcrete.flexure).

    Tendon stress fps: Eq. 20.3.2.3.1 (bonded) or Table 20.3.2.4.1 (unbonded), both valid for
    fse >= 0.5 fpu. Where that is not the case, and where the tendon lies in the compression
    zone, fps = fse is used (safe side). Compression reinforcement is not counted, so the
    conditions attached to it in 20.3.2.3.1 do not arise. The bars are at their own strain:
    fs = Es eps_s <= fy.
    """
    t1, w1, w2, h, dp, fse, As, ds = np.broadcast_arrays(
        *(np.asarray(v, dtype=float) for v in (t1, w1, w2, h, dp, fse, As, ds)))
    b1 = beta1(fc)
    fpu, fpy = strand.fpk, strand.fp01k
    dps = np.maximum(dp, 1e-6)
    rho_p = Ap / (w1 * dps * 1e6)
    if bonded:
        fps = fpu * (1.0 - gamma_p(fpy / fpu) / b1 * (rho_p * fpu / fc + As * fy / (w1 * dps * 1e6 * fc)))
    else:
        fps = fps_unbonded(fse, fc, np.maximum(rho_p, 1e-12), fpy, span_to_depth)
    fps = np.where(fse >= 0.5 * fpu, fps, fse)
    kw = dict(t1=t1, w1=w1, w2=w2, h=h, f_block=0.85 * fc, k_block=b1, eps_cu=0.003, Ap=Ap, dp=dp,
              As=As, ds=ds, fy=fy, Es=Es)
    first = flexure.solve(tendon_stress=lambda c: fps, **kw)
    fps = np.where(dp > first["c"], fps, fse)              # tendon in the compression zone
    res = flexure.solve(tendon_stress=lambda c: fps, **kw)
    bars_outer = (As > 0) & (ds >= dp)
    dt = np.where(As > 0, np.maximum(dp, ds), dp)
    eps_t = 0.003 * (dt - res["c"]) / res["c"]
    phi = phi_flexure(eps_t, np.where(bars_outer, fy / Es, 0.002))
    res.update(MRd=phi * res["M"], factor=phi, eps_t=eps_t)
    return res


def shear_strength(fc, bw, h, d, dp, Ap, fse, strand, As, fy, V, M, links, fyt, **_):
    """One-way design shear strength phi (Vc + Vs) [kN], approximate method of Table 22.5.6.2.

    bw, h, d, dp in m; V [kN] and M [kN*m] are the factored shear and the moment used with it
    (magnitudes); links = Av/s [mm^2/m]. ``applicable`` is False where
    Aps fse < 0.4 (Aps fpu + As fy): the code then refers to 22.5.5, which is not implemented.

    ``links_req`` is the Av/s with which phi (Vc + Vs) = V: (V / phi - Vc) / (fyt d), zero where
    the concrete is enough and NaN where it would need Vs above the limit of 22.5.1.2 (the
    section is too small); ``links_max`` is the Av/s at that limit.
    """
    rt = min(math.sqrt(fc), 8.3)                           # 22.5.3.1: sqrt(f'c) <= 100 psi
    dd = np.maximum(d, 0.8 * h)                            # 22.5.2.1
    area = bw * dd * 1e6                                   # mm^2
    ratio = np.where(M > 1e-9, V * dp / np.where(M > 1e-9, M, 1.0), np.inf)   # dp, not 0.8 h
    vc = np.minimum(np.minimum(0.05 * rt + 4.8 * ratio, 0.05 * rt + 4.8), 0.42 * rt)
    Vc = np.maximum(vc, 0.17 * rt) * area / 1000.0
    fyt = min(fyt, 420.0)                                  # 22.5.3.3, Table 20.2.2.4(a)
    Vs_max = 0.66 * rt * area / 1000.0                     # 22.5.1.2
    Vs = np.minimum(links * fyt * dd / 1000.0, Vs_max)
    usual = np.maximum(0.062 * math.sqrt(fc), 0.35) * bw * 1000.0 / fyt                  # mm^2/mm
    by_tendon = Ap * strand.fpk / (80.0 * fyt * dd * 1000.0) * np.sqrt(dd / bw)
    Vs_req = np.maximum(V / 0.75 - Vc, 0.0)
    return {"VRd": 0.75 * (Vc + Vs), "Vc": Vc, "Vs": Vs, "factor": 0.75, "d": dd,
            "links_req": np.where(Vs_req <= Vs_max * (1 + 1e-9), Vs_req * 1000.0 / (fyt * dd), np.nan),
            "links_max": Vs_max * 1000.0 / (fyt * dd),
            "links_min": np.minimum(usual, by_tendon) * 1000.0,              # mm^2/m, Table 9.6.3.4
            "links_needed": V > 0.5 * 0.75 * Vc,                             # 9.6.3.2 (beams)
            "applicable": Ap * fse >= 0.4 * (Ap * strand.fpk + As * fy)}
