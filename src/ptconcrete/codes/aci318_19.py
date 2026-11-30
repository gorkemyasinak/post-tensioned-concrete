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

from .base import CodeValue

NAME = "ACI318-19"
FRICTION_CONVENTION = "ACI"
LOAD_FACTORS = {"dead": 1.2, "live": 1.6, "secondary": 1.0}
LOAD_FACTOR_CLAUSE = "ACI 318-19 Eq. 5.3.1b (1.2D+1.6L); 5.3.11 (effects of prestress reactions, factor 1.0)"
# Compared with the code text. Eq. 5.3.1a (1.4D) and the roof/snow/rain term of 5.3.1b are not included.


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
    if span_to_depth <= 35.0:
        return min(fse + a + fc / (100.0 * rho_p), fse + b_low, fpy)
    return min(fse + a + fc / (300.0 * rho_p), fse + b_high, fpy)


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
