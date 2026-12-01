"""Minimal TOML writer for ptconcrete model dictionaries (reading uses the standard tomllib)."""

from __future__ import annotations

import json
import tomllib

SECTION_ORDER = ["project", "section", "concrete", "strand", "stressing", "friction",
                 "long_term", "loads", "reinforcement", "supports"]


def _value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)   # a JSON string is a valid TOML basic string
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(_value(x) for x in v) + "]"
    raise TypeError(f"cannot write {type(v).__name__} to TOML")


def dumps(d: dict, header: str = "") -> str:
    """Serialise a model dictionary (tables + [[spans]]) to TOML text."""
    lines = [f"# {line}" if line else "#" for line in header.splitlines()] if header else []
    keys = [k for k in SECTION_ORDER if k in d] + [k for k in d if k not in SECTION_ORDER and k != "spans"]
    for k in keys:
        table = d[k]
        if not isinstance(table, dict):
            raise TypeError(f"top-level key '{k}' must be a table")
        lines += ["", f"[{k}]"] + [f"{kk} = {_value(vv)}" for kk, vv in table.items() if vv is not None]
    for sp in d.get("spans", []):
        lines += ["", "[[spans]]"] + [f"{kk} = {_value(vv)}" for kk, vv in sp.items()]
    return "\n".join(lines).lstrip("\n") + "\n"


def loads(text: str) -> dict:
    return tomllib.loads(text)
