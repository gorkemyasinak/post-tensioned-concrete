"""Bundled example models (TOML). Use ``ptconcrete example NAME`` to print one."""

from importlib import resources


def names() -> list[str]:
    return sorted(p.name[:-5] for p in resources.files(__name__).iterdir() if p.name.endswith(".toml"))


def text(name: str) -> str:
    if name not in names():
        raise ValueError(f"unknown example '{name}'. Available: {', '.join(names())}")
    return resources.files(__name__).joinpath(name + ".toml").read_text(encoding="utf-8")
