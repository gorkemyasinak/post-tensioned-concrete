"""Unit conversion constants (exact or to 7 significant figures)."""

IN_TO_MM = 25.4
FT_TO_M = 0.3048
KSI_TO_MPA = 6.894757
PSI_TO_MPA = 0.006894757
KIP_TO_KN = 4.448222
PSF_TO_KPA = 0.04788026


def per_ft_to_per_m(value_per_ft: float) -> float:
    """Convert a coefficient given per foot (e.g. AASHTO/ACI wobble K in 1/ft) to per metre."""
    return value_per_ft / FT_TO_M
