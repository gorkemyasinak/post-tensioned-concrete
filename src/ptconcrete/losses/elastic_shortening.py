"""Elastic shortening loss for post-tensioned members.

With N tendons (or stressing groups) stressed one after another, each tendon
loses stress when the later ones are stressed. The average loss is

    d_sigma_ES = (N - 1) / (2N) * (Ep / Ec(t)) * sigma_c

(EC2 Eq. 5.44 with j = (n-1)/2n; AASHTO 5.9.3.2.3b; Zia et al. K_es = 0.5 as N -> inf).
sigma_c is the concrete compressive stress at the tendon level (positive = compression).
If all tendons are stressed simultaneously (N = 1) the loss is zero.
"""


def sequential_factor(n: int) -> float:
    """(N-1)/(2N) for N sequentially stressed tendons/groups."""
    if n < 1:
        raise ValueError("number of stressing groups must be >= 1")
    return (n - 1) / (2.0 * n)


def elastic_shortening_loss(sigma_c: float, Ep: float, Ec_t: float, n_groups: int) -> float:
    """Average elastic-shortening loss [MPa] (sigma_c compression positive, MPa)."""
    return sequential_factor(n_groups) * Ep / Ec_t * max(sigma_c, 0.0)
