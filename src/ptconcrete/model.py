"""Model definition and TOML input reader.

See the user manual (``ptconcrete manual`` or docs/user_manual.md) for every key.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from .geometry import SpanProfile
from .losses.friction import Friction
from .materials import STRANDS, Concrete, Strand
from .section import RectangularSection, TSection


@dataclass
class LongTerm:
    method: str = "lump_sum"         # "lump_sum" | "ec2" | "none"
    loss: float = 100.0              # MPa, lump sum
    phi: float = 2.0                 # creep coefficient (ec2)
    eps_cs: float = 400e-6           # shrinkage strain magnitude (ec2)
    rho1000: float = 2.5             # % (ec2 relaxation)
    relax_class: int = 2
    t_hours: float = 500000.0


@dataclass
class Loads:
    superimposed_dead: float = 0.0   # in load_unit
    live: float = 0.0                # in load_unit
    load_unit: str = "kN/m2"         # "kN/m2" (multiplied by section width) or "kN/m"
    psi2: float = 0.3                # quasi-permanent factor for live load
    live_pattern: bool = True        # envelope of live load on any combination of spans


@dataclass
class Model:
    title: str
    code: str
    member: str
    section: RectangularSection | TSection
    concrete: Concrete
    strand: Strand
    strand_count: int
    sigma_jack: float                # MPa
    stressing_end: str               # "left" | "right" | "both"
    anchor_set: float                # mm
    stressing_groups: int
    friction: Friction
    spans: list[SpanProfile]
    long_term: LongTerm = field(default_factory=LongTerm)
    loads: Loads = field(default_factory=Loads)
    rot_springs: list[float] | None = None
    support_widths: list[float] | None = None   # mm, one per support (flat-top profile)
    elements_per_span: int = 120

    @property
    def Aps(self) -> float:
        """Total strand area [mm^2]."""
        return self.strand.area * self.strand_count

    @property
    def width(self) -> float:
        """Width used to convert area loads to line loads [m]."""
        s = self.section
        return (s.b if isinstance(s, RectangularSection) else s.bf) / 1000.0


def _section(d: dict):
    t = d.get("type", "rectangle").lower()
    if t == "rectangle":
        return RectangularSection(b=float(d["b"]), h=float(d["h"]))
    if t in ("t", "tsection", "t-section"):
        return TSection(bf=float(d["bf"]), hf=float(d["hf"]), bw=float(d["bw"]), h=float(d["h"]))
    raise ValueError(f"unknown section type '{t}'")


def _strand(d: dict) -> Strand:
    if "type" in d and d["type"] in STRANDS:
        base = STRANDS[d["type"]]
        return Strand(base.name, float(d.get("area", base.area)), float(d.get("fpk", base.fpk)),
                      float(d.get("fp01k", base.fp01k)), float(d.get("Ep", base.Ep)))
    if "type" in d:
        raise ValueError(f"unknown strand preset '{d['type']}'. Presets: {', '.join(STRANDS)}")
    return Strand(d.get("name", "custom"), float(d["area"]), float(d["fpk"]), float(d["fp01k"]), float(d["Ep"]))


def model_from_dict(d: dict) -> Model:
    """Build a Model from a parsed TOML/JSON dictionary."""
    proj = d.get("project", {})
    code = proj.get("code", "ACI318-19")
    strand = _strand(d["strand"])
    st = d.get("stressing", {})
    sj = float(st.get("sigma_jack", 0.80))
    sigma_jack = sj * strand.fpk if sj <= 1.0 else sj
    fr = d["friction"]
    if "K_per_ft" in fr:
        friction = Friction.aci_us(float(fr["mu"]), float(fr["K_per_ft"]))
    else:
        friction = Friction(float(fr["mu"]), float(fr["wobble"]), fr.get("convention", "EC2"))
    c = d["concrete"]
    concrete = Concrete(fc=float(c["fc"]), fci=float(c.get("fci", c["fc"])),
                        density=float(c.get("density", 25.0)),
                        Ec=c.get("Ec"), Eci=c.get("Eci"))
    spans = [SpanProfile(length=float(s["length"]), cgs_left=float(s["cgs_left"]),
                         cgs_low=float(s["cgs_low"]), cgs_right=float(s["cgs_right"]),
                         low_at=float(s.get("low_at", 0.5)),
                         infl_left=float(s.get("infl_left", 0.1)),
                         infl_right=float(s.get("infl_right", 0.1))) for s in d["spans"]]
    lt = LongTerm(**d.get("long_term", {}))
    loads = Loads(**d.get("loads", {}))
    sup = d.get("supports", {})
    springs = sup.get("rot_stiffness")
    if springs is not None and len(springs) != len(spans) + 1:
        raise ValueError("supports.rot_stiffness needs one value per support (spans + 1)")
    widths = sup.get("width")
    if widths is not None and len(widths) != len(spans) + 1:
        raise ValueError("supports.width needs one value per support (spans + 1)")
    return Model(title=proj.get("title", "Untitled"), code=code,
                 member=proj.get("member", "two-way slab"), section=_section(d["section"]),
                 concrete=concrete, strand=strand, strand_count=int(d["strand"]["count"]),
                 sigma_jack=sigma_jack, stressing_end=st.get("end", "left"),
                 anchor_set=float(st.get("anchor_set", 6.0)),
                 stressing_groups=int(st.get("groups", 1)), friction=friction, spans=spans,
                 long_term=lt, loads=loads, rot_springs=springs,
                 support_widths=[float(w) for w in widths] if widths is not None else None,
                 elements_per_span=int(proj.get("elements_per_span", 120)))


def load_model(path: str | Path) -> Model:
    """Read a TOML model file."""
    with open(path, "rb") as fh:
        return model_from_dict(tomllib.load(fh))
