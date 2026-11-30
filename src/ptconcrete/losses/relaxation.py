"""EC2 relaxation of prestressing steel (EN 1992-1-1:2004, 3.3.2, Eqs. 3.28-3.30).

    Class 1 (wire/strand, ordinary):  d_sigma/sigma_pi = 5.39 rho1000 e^(6.7 mu) (t/1000)^(0.75(1-mu)) 1e-5
    Class 2 (wire/strand, low relax): d_sigma/sigma_pi = 0.66 rho1000 e^(9.1 mu) (t/1000)^(0.75(1-mu)) 1e-5
    Class 3 (hot-rolled bars):        d_sigma/sigma_pi = 1.98 rho1000 e^(8.0 mu) (t/1000)^(0.75(1-mu)) 1e-5

mu = sigma_pi / f_pk, rho1000 in percent, t in hours. The long-term value is
usually taken at t = 500 000 h (approx. 57 years).

NOTE (verification case V06): with rho1000 = 2.5 % the Class 2 equation gives
0.96 % (not 2.5 %) at mu = 0.70 and t = 1000 h. This is how the published
equation behaves (rho1000 is defined at 70 % of the ACTUAL strength while mu uses
the characteristic strength). The implementation follows the published equation.
"""

import math

_COEF = {1: (5.39, 6.7), 2: (0.66, 9.1), 3: (1.98, 8.0)}


def ec2_relaxation_ratio(mu: float, t_hours: float, rho1000: float = 2.5, relax_class: int = 2) -> float:
    """Relaxation loss as a FRACTION of the initial stress (e.g. 0.0096 = 0.96 %)."""
    if relax_class not in _COEF:
        raise ValueError("relax_class must be 1, 2 or 3")
    a, b = _COEF[relax_class]
    return a * rho1000 * math.exp(b * mu) * (t_hours / 1000.0) ** (0.75 * (1.0 - mu)) * 1e-5
