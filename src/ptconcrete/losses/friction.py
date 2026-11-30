"""Friction losses along a post-tensioned tendon.

Two conventions exist and they are NOT interchangeable:

* EC2 (EN 1992-1-1 Eq. 5.45):  P(x) = P_max * exp(-mu * (theta + k * x))
  k = "unintentional angular displacement" [rad/m], multiplied by mu.
* ACI / AASHTO / PTI:          P(x) = P_j   * exp(-(mu * alpha + K * x))
  K = wobble coefficient [1/m], NOT multiplied by mu.

Equivalence: K = mu * k. Entering an EC2 k into the ACI form overstates the
wobble loss by about 1/mu (~5x). That is why every Friction object carries its
convention explicitly (see verification case V04).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np

from ..units import per_ft_to_per_m

Convention = Literal["EC2", "ACI"]


@dataclass(frozen=True)
class Friction:
    """Friction parameters of a tendon system.

    Attributes:
        mu: Curvature friction coefficient [1/rad].
        wobble: k (EC2, rad/m) or K (ACI/AASHTO, 1/m) depending on ``convention``.
        convention: "EC2" or "ACI".
    """

    mu: float
    wobble: float
    convention: Convention = "EC2"

    def __post_init__(self):
        if self.convention not in ("EC2", "ACI"):
            raise ValueError("convention must be 'EC2' or 'ACI'")
        if self.mu < 0 or self.wobble < 0:
            raise ValueError("friction coefficients must be >= 0")

    @classmethod
    def aci_us(cls, mu: float, K_per_ft: float) -> "Friction":
        """ACI/AASHTO friction with the wobble coefficient given per foot."""
        return cls(mu=mu, wobble=per_ft_to_per_m(K_per_ft), convention="ACI")

    def exponent(self, theta, x):
        """Friction exponent for cumulative angle theta [rad] and length x [m]."""
        theta = np.asarray(theta, dtype=float)
        x = np.asarray(x, dtype=float)
        if self.convention == "EC2":
            return self.mu * (theta + self.wobble * x)
        return self.mu * theta + self.wobble * x

    @property
    def equivalent_K(self) -> float:
        """Wobble expressed in the ACI form K [1/m]."""
        return self.mu * self.wobble if self.convention == "EC2" else self.wobble


def friction_stress(sigma_jack: float, theta, x, friction: Friction) -> np.ndarray:
    """Tendon stress after friction, before anchor set [MPa].

    Args:
        sigma_jack: Stress at the jack (live end) [MPa].
        theta: Cumulative angular deviation from the live end [rad] (array).
        x: Distance along the tendon from the live end [m] (array). The horizontal
            projection is used for the tendon length (error < 0.1 % for usual drapes).
        friction: Friction parameters.
    """
    return sigma_jack * np.exp(-friction.exponent(theta, x))
