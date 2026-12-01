"""Common data structures for code values and design checks."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CodeValue:
    """A numerical code provision with its provenance.

    Attributes:
        value: Numerical value (in the units stated by ``unit``).
        clause: Clause / table reference, e.g. "ACI 318-19 Table 20.3.2.5.1".
        description: What the value is.
        unit: Unit string.
        verified: True only once checked against the licensed code text.
    """

    value: float
    clause: str
    description: str
    unit: str = "MPa"
    verified: bool = False
    advisory: bool = False   # reference value, not a code limit


@dataclass(frozen=True)
class Check:
    """Result of one design check.

    ``ratio`` = demand / limit (<= 1.0 passes) for "max" checks; for "min" checks
    it is limit / demand. ``ok`` is the pass flag. ``verified`` mirrors the
    verification status of the code value(s) used.
    """

    name: str
    clause: str
    demand: float
    limit: float
    unit: str
    ok: bool
    kind: str = "max"      # "max": demand <= limit, "min": demand >= limit
    location: str = ""
    note: str = ""
    verified: bool = False
    advisory: bool = False   # True: exceeding the value is a warning, not a code failure

    @property
    def status(self) -> str:
        """'pass', 'fail' or 'warn' (advisory value exceeded)."""
        if self.ok:
            return "pass"
        return "warn" if self.advisory else "fail"

    @property
    def ratio(self) -> float:
        if self.kind == "max":
            return abs(self.demand) / abs(self.limit) if self.limit else float("inf")
        if not self.limit:                       # nothing is required
            return 0.0
        return abs(self.limit) / abs(self.demand) if self.demand else float("inf")


def check_max(name: str, demand: float, cv: CodeValue, location: str = "", note: str = "",
              advisory: bool = False) -> Check:
    """demand <= limit (both as magnitudes)."""
    return Check(name, cv.clause, demand, cv.value, cv.unit, abs(demand) <= abs(cv.value) + 1e-9,
                 "max", location, note, cv.verified, advisory or cv.advisory)


def check_min(name: str, demand: float, cv: CodeValue, location: str = "", note: str = "") -> Check:
    """demand >= limit."""
    return Check(name, cv.clause, demand, cv.value, cv.unit, demand >= cv.value - 1e-9,
                 "min", location, note, cv.verified)
