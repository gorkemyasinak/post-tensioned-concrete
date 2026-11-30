"""Code-specific limits and formulas.

IMPORTANT: every numerical code value in this package carries a ``verified`` flag.
``verified=False`` means the value was implemented from secondary sources or recall
and has NOT yet been checked against the licensed code text. Reports show these
values with a warning marker. See the "Code value register" in the user manual.

Status: ACI 318-19 and EN 1992-1-1:2004 were checked against the code texts on 2026-11-30.
aci318_19.py and ec2_2004.py list the few values that could not be confirmed. The EC2 values
are the recommended ones; National Annexes were not checked.
"""

from .base import Check, CodeValue  # noqa: F401
from . import aci318_19, ec2_2004  # noqa: F401

CODES = {"ACI318-19": aci318_19, "EC2-2004": ec2_2004}


def get_code(name: str):
    try:
        return CODES[name]
    except KeyError as exc:
        raise ValueError(f"unknown code '{name}'. Available: {', '.join(CODES)}") from exc
