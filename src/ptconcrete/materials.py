"""Material definitions: prestressing strand and concrete.

Strand naming: ``fpk`` is the characteristic tensile strength (EC2 f_pk, ACI f_pu)
and ``fp01k`` the 0.1 % proof stress (EC2 f_p0.1k, ACI f_py).
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Strand:
    """A single prestressing strand type.

    Attributes:
        name: Human readable designation.
        area: Nominal cross-sectional area of ONE strand [mm^2].
        fpk: Characteristic tensile strength f_pk (ACI: f_pu) [MPa].
        fp01k: 0.1 % proof stress f_p0.1k (ACI: f_py) [MPa].
        Ep: Modulus of elasticity [MPa].
    """

    name: str
    area: float
    fpk: float
    fp01k: float
    Ep: float


#: Built-in strand presets. Values: EN 10138 draft (Y1860S7) and ASTM A416 Grade 270.
#: Always confirm against the supplier's certificate / ETA for the project.
STRANDS: dict[str, Strand] = {
    "Y1860S7-15.7": Strand("Y1860S7 15.7 mm", 150.0, 1860.0, 1640.0, 195000.0),
    "Y1860S7-15.2": Strand("Y1860S7 15.2 mm", 140.0, 1860.0, 1640.0, 195000.0),
    "Y1860S7-12.9": Strand("Y1860S7 12.9 mm", 100.0, 1860.0, 1640.0, 195000.0),
    "A416-270-0.5": Strand("ASTM A416 Gr.270 0.5 in", 98.7, 1860.0, 1674.0, 196500.0),
    "A416-270-0.6": Strand("ASTM A416 Gr.270 0.6 in", 140.0, 1860.0, 1674.0, 196500.0),
}


@dataclass(frozen=True)
class Concrete:
    """Concrete properties.

    Attributes:
        fc: Specified compressive strength at 28 days [MPa]
            (EC2 characteristic cylinder strength f_ck, ACI f'c).
        fci: Compressive strength at the time of stressing [MPa].
        density: Unit weight used for self weight [kN/m^3].
        Ec: Optional explicit modulus at 28 days [MPa]; computed from ``fc`` if None.
        Eci: Optional explicit modulus at stressing [MPa]; computed from ``fci`` if None.
    """

    fc: float
    fci: float
    density: float = 25.0
    Ec: float | None = None
    Eci: float | None = None

    def modulus(self, code: str, at_transfer: bool = False) -> float:
        """Return the concrete modulus [MPa] per the selected code family.

        EC2 (Table 3.1): E_cm = 22000 * (f_cm/10)^0.3 with f_cm = f_ck + 8.
        ACI 318-19 Eq. 19.2.2.1.b (normalweight concrete): E_c = 4700 * sqrt(f'c) in MPa
        (57 000 sqrt(f'c) in psi) - compared with the code text.
        """
        explicit = self.Eci if at_transfer else self.Ec
        if explicit is not None:
            return explicit
        f = self.fci if at_transfer else self.fc
        if code.upper().startswith("EC2"):
            return 22000.0 * ((f + 8.0) / 10.0) ** 0.3
        return 4700.0 * math.sqrt(f)

    def fctm(self, at_transfer: bool = False) -> float:
        """EC2 mean tensile strength f_ctm [MPa] (Table 3.1, f_ck <= C50/60 branch)."""
        f = self.fci if at_transfer else self.fc
        if f <= 50.0:
            return 0.30 * f ** (2.0 / 3.0)
        return 2.12 * math.log(1.0 + (f + 8.0) / 10.0)
