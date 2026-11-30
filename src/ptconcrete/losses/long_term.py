"""Time-dependent losses - EC2 simplified method (EN 1992-1-1:2004 Eq. 5.46).

    d_sigma_p,c+s+r = [eps_cs*Ep + 0.8*d_sigma_pr + (Ep/Ecm)*phi*sigma_c,QP]
                      / [1 + (Ep/Ecm)*(Ap/Ac)*(1 + Ac/Ic*z_cp^2)*(1 + 0.8*phi)]

eps_cs: shrinkage strain magnitude (positive number), phi: creep coefficient
phi(t,t0), sigma_c,QP: concrete compressive stress at the tendon level under
self weight + initial prestress + quasi-permanent actions (positive = compression),
d_sigma_pr: relaxation loss [MPa], z_cp: tendon eccentricity [m].
For unbonded tendons, average values along the tendon are used (EC2 5.10.6(3)).
"""


def ec2_time_dependent_loss(eps_cs: float, Ep: float, Ecm: float, phi: float,
                            sigma_c_qp: float, d_sigma_pr: float,
                            Ap: float, Ac: float, Ic: float, zcp: float) -> float:
    """Return the combined creep + shrinkage + relaxation loss [MPa] (positive = loss).

    Units: Ep, Ecm, sigma_c_qp, d_sigma_pr in MPa; Ap and Ac in the SAME area unit;
    Ic in that area unit times m^2 when Ac is in m^2 (use m^2 / m^4 / m consistently).
    """
    n = Ep / Ecm
    num = abs(eps_cs) * Ep + 0.8 * d_sigma_pr + n * phi * max(sigma_c_qp, 0.0)
    den = 1.0 + n * (Ap / Ac) * (1.0 + Ac / Ic * zcp**2) * (1.0 + 0.8 * phi)
    return num / den
