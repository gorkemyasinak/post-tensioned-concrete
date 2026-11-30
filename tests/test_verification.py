"""Every verification case must pass."""

import pytest

from ptconcrete.verification import CASES


@pytest.mark.parametrize("case", CASES, ids=lambda f: f.__name__)
def test_case(case):
    res = case()
    failed = [c for c in res.comparisons if not c.passed]
    assert not failed, "; ".join(f"{c.quantity}: expected {c.expected}, got {c.computed}" for c in failed)
