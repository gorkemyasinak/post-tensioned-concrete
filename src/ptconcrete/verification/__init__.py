"""Built-in verification suite.

Run ``ptconcrete verify`` to execute every case and print / export the results.
The same cases run under pytest (tests/test_verification.py).
"""

from .cases import CASES, PLANNED, run_all  # noqa: F401
from .core import CaseResult, Comparison  # noqa: F401
from .report import to_markdown  # noqa: F401
