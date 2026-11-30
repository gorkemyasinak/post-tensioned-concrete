"""Data structures of the verification suite."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Comparison:
    """One compared quantity.

    ``tol`` is an absolute tolerance in the quantity's unit. A comparison passes when
    |computed - expected| <= tol.
    """

    quantity: str
    expected: float
    computed: float
    unit: str
    tol: float

    @property
    def diff(self) -> float:
        return self.computed - self.expected

    @property
    def rel_pct(self) -> float:
        return 100.0 * self.diff / self.expected if self.expected else float("nan")

    @property
    def passed(self) -> bool:
        return abs(self.diff) <= self.tol


@dataclass
class CaseResult:
    id: str
    title: str
    category: str
    reference: str            # where the expected values come from
    reference_type: str       # "closed-form", "hand calculation", "published", "internal consistency"
    description: str
    comparisons: list[Comparison] = field(default_factory=list)
    notes: str = ""

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.comparisons)


@dataclass(frozen=True)
class PlannedCase:
    id: str
    title: str
    reference: str
    status: str
