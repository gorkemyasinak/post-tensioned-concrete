"""Linear-elastic continuous beam solver (Euler-Bernoulli, 2 DOF per node).

Used for (a) moments from external loads and (b) the SECONDARY (hyperstatic)
moments caused by prestress.

Prestress is applied as an imposed (stress-free) curvature

    kappa0(x) = M1(x) / EI,     M1(x) = -P(x) * e(x)   (primary moment)

The beam is free to take this curvature only if it is statically determinate.
In a continuous beam the supports prevent it and develop reactions; the moment
produced by those reactions is the secondary moment

    M2(x) = EI * (kappa(x) - kappa0(x))

which the solver returns directly. Total prestress moment = M1 + M2. M2 varies
linearly between supports (no load acts between them). This is mathematically
identical to applying the tendon equivalent loads, but avoids differentiating
the profile and handles kinks, end eccentricities and variable P(x) automatically.

Element equivalent nodal load for a uniform imposed curvature kappa0 on an
element:  f = EI * kappa0 * [0, -1, 0, +1]   (DOFs: v1, theta1, v2, theta2).

Members whose cross-section changes along the length (EI given per element): the same
formulation holds with EI(x) and with the eccentricity e(x) measured from the centroid of
the LOCAL section. Where the section steps, e(x) jumps by the shift of the centroid, so the
primary moment jumps by P times that shift. In the equivalent-load picture this is the
concentrated couple P * (shift of centroid) that has to be added at every change of section
("extended load balancing"); the imposed-curvature formulation includes it automatically
(verification case V17).

Conventions: v upward, theta = dv/dx, sagging moment positive, distributed
load q positive DOWNWARD.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class BeamResult:
    x: np.ndarray          # station coordinates [m]; each interior node appears twice (left/right element end)
    M: np.ndarray          # sagging-positive moment at the stations [kN*m]
    reactions: np.ndarray  # vertical support reactions, upward positive [kN]


class ContinuousBeam:
    """Continuous beam on vertical supports, with optional rotational springs.

    Args:
        nodes: Node coordinates [m], strictly increasing (must include all support positions).
        supports: Support coordinates [m] (each must coincide with a node).
        EI: Flexural stiffness [kN*m^2]: one value (prismatic member) or one value per element
            (len(nodes) - 1) for a member whose section changes along its length.
        rot_springs: Optional rotational stiffness per support [kN*m/rad] (column restraint).
            Use a very large value (e.g. 1e12) for a fully fixed end.
    """

    def __init__(self, nodes: np.ndarray, supports: list[float], EI: float | np.ndarray,
                 rot_springs: list[float] | None = None):
        self.nodes = np.asarray(nodes, dtype=float)
        ne = len(self.nodes) - 1
        if np.ndim(EI) == 0:
            self.EI = float(EI)                      # prismatic: kept as a number for callers
            self.EI_e = np.full(ne, float(EI))
        else:
            self.EI = self.EI_e = np.asarray(EI, dtype=float)
            if self.EI_e.shape != (ne,):
                raise ValueError("EI needs one value per element (len(nodes) - 1)")
        if np.any(self.EI_e <= 0):
            raise ValueError("EI must be positive")
        self.support_nodes = [int(np.argmin(np.abs(self.nodes - s))) for s in supports]
        for s, n in zip(supports, self.support_nodes):
            if abs(self.nodes[n] - s) > 1e-9:
                raise ValueError(f"support at x={s} does not coincide with a node")
        self.rot_springs = rot_springs or [0.0] * len(supports)
        self._K = self._assemble()

    @staticmethod
    def _ke(EI: float, L: float) -> np.ndarray:
        return EI / L**3 * np.array([
            [12.0, 6 * L, -12.0, 6 * L],
            [6 * L, 4 * L * L, -6 * L, 2 * L * L],
            [-12.0, -6 * L, 12.0, -6 * L],
            [6 * L, 2 * L * L, -6 * L, 4 * L * L]])

    def _assemble(self) -> np.ndarray:
        n = len(self.nodes)
        K = np.zeros((2 * n, 2 * n))
        for i in range(n - 1):
            L = self.nodes[i + 1] - self.nodes[i]
            dofs = [2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3]
            K[np.ix_(dofs, dofs)] += self._ke(self.EI_e[i], L)
        for node, k in zip(self.support_nodes, self.rot_springs):
            K[2 * node + 1, 2 * node + 1] += k
        return K

    def solve(self, q: np.ndarray | None = None, kappa0: np.ndarray | None = None,
              nodal: np.ndarray | None = None) -> BeamResult:
        """Solve for element-wise UDL ``q`` [kN/m, down +] and imposed curvature ``kappa0`` [1/m].

        ``q`` and ``kappa0`` have one value per element (len(nodes) - 1). ``nodal`` is an optional
        vector of external nodal actions, 2 per node: [F_up_0, C_ccw_0, F_up_1, C_ccw_1, ...]
        (kN, kN*m). Returns moments at both ends of every element (stations), which captures
        moment jumps at spring supports and at applied couples.
        """
        n = len(self.nodes)
        ne = n - 1
        q = np.zeros(ne) if q is None else np.asarray(q, dtype=float)
        k0 = np.zeros(ne) if kappa0 is None else np.asarray(kappa0, dtype=float)
        F = np.zeros(2 * n)
        fe_all = []
        for i in range(ne):
            L = self.nodes[i + 1] - self.nodes[i]
            fe = (np.array([-q[i] * L / 2, -q[i] * L * L / 12, -q[i] * L / 2, q[i] * L * L / 12])
                  + self.EI_e[i] * k0[i] * np.array([0.0, -1.0, 0.0, 1.0]))
            fe_all.append(fe)
            F[2 * i:2 * i + 4] += fe
        if nodal is not None:
            F += np.asarray(nodal, dtype=float)
        fixed = [2 * s for s in self.support_nodes]
        free = np.setdiff1d(np.arange(2 * n), fixed)
        d = np.zeros(2 * n)
        d[free] = np.linalg.solve(self._K[np.ix_(free, free)], F[free])
        xs, Ms = [], []
        for i in range(ne):
            L = self.nodes[i + 1] - self.nodes[i]
            de = d[2 * i:2 * i + 4]
            end = self._ke(self.EI_e[i], L) @ de - fe_all[i]
            xs += [self.nodes[i], self.nodes[i + 1]]
            Ms += [-end[1], end[3]]
        R = self._K @ d - F
        reactions = np.array([R[2 * s] for s in self.support_nodes])
        return BeamResult(np.array(xs), np.array(Ms), reactions)
