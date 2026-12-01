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
from .section import Layout, RectangularSection, TSection, make_layout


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
class Reinforcement:
    """Non-prestressed (bonded) reinforcement and shear links.

    The bars are described by region: ``bottom`` holds one area per span (sagging moments in that
    span), ``top`` one area per support (hogging moments in the half spans next to it). Curtailment
    and anchorage are not checked. Areas are totals for the analysed section (strip width / beam).
    """

    fy: float = 420.0                # yield strength of the longitudinal bars [MPa] (EC2: f_yk)
    Es: float = 200000.0             # MPa
    axis_bottom: float = 40.0        # soffit to the centroid of the bottom bars [mm]
    axis_top: float = 40.0           # top surface to the centroid of the top bars [mm]
    bottom: list[float] = field(default_factory=list)    # mm^2, one per span
    top: list[float] = field(default_factory=list)       # mm^2, one per support
    fyt: float = 420.0               # yield strength of the links [MPa] (EC2: f_ywk)
    links: list[float] = field(default_factory=list)     # A_v / s [mm^2/m], one per span


@dataclass
class Columns:
    """Columns above and below the supports (equivalent frame); see ``analysis.frame``.

    The dimension of a column in the span direction (c1) is the support width. Lists hold one
    value per support; 0 means no column. Heights are clear lengths from the face of the member
    (soffit for the column below, top surface for the column above) to the far end.
    """

    c2: list[float]                       # column dimension across the span [mm]
    below: list[float]                    # clear length of the column below [m]
    above: list[float]                    # clear length of the column above [m]
    far_end: list[str]                    # "fixed" or "pinned"
    Ec: float | None = None               # modulus of the column concrete [MPa]; None: that of the member
    frame: str = "interior"               # two-way slabs: "interior" or "edge" frame
    transverse_span: float | None = None  # l2 [m]; None: from the strip width
    rigid_joint: bool = True              # rigid column inside the member, stiffened member inside the column
    torsional_member: bool | None = None  # None: ACI two-way slabs yes, otherwise no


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
    end_zone: float = 0.0            # m from each end treated as "end of a simply supported member" (ACI)
    layout: Layout | None = None     # section per span and vertical alignment (None: ``section`` everywhere)
    cgs_refs: list[dict] | None = None   # how the CGS input was measured, per span (for the report)
    bonded: bool = False             # tendons bonded to the concrete (grouted ducts) or unbonded
    reinforcement: Reinforcement = field(default_factory=Reinforcement)
    columns: Columns | None = None   # column geometry of the supports (equivalent frame)

    @property
    def lay(self) -> Layout:
        """Vertical layout of the span sections. ``spans`` hold CGS heights above its datum."""
        return self.layout or make_layout([self.section] * len(self.spans))

    def span_width(self, i: int) -> float:
        """Width of span i used to convert area loads to line loads [m]."""
        s = self.lay.sections[i]
        return (s.b if isinstance(s, RectangularSection) else s.bf) / 1000.0

    @property
    def simply_supported(self) -> bool:
        """One span without rotational restraint at its supports."""
        cols = self.columns
        framed = cols is not None and any(b > 0 or a > 0 for b, a in zip(cols.below, cols.above))
        return len(self.spans) == 1 and not framed and not any(k and k > 0 for k in (self.rot_springs or []))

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


def _span_sections(sec_d: dict, spans_d: list[dict]) -> list:
    """Section of every span: the member section with the dimensions a span overrides."""
    base = _section(sec_d)
    out = []
    for i, sp in enumerate(spans_d):
        try:
            if isinstance(base, RectangularSection):
                out.append(RectangularSection(b=float(sp.get("b", base.b)), h=float(sp.get("h", base.h))))
            else:
                sec = TSection(bf=float(sp.get("bf", base.bf)), hf=float(sp.get("hf", base.hf)),
                               bw=float(sp.get("bw", base.bw)), h=float(sp.get("h", base.h)))
                sec.props()
                out.append(sec)
        except ValueError as exc:
            raise ValueError(f"span {i + 1}: {exc}") from exc
        if out[-1].h <= 0 or out[-1].props().A <= 0:
            raise ValueError(f"span {i + 1}: section dimensions must be positive")
    return out


def geometry_from_dict(d: dict) -> tuple[Layout, list[SpanProfile], list[dict]]:
    """Sections, their vertical layout and the tendon profile input, from a model dictionary.

    CGS values may be measured from the soffit ("bottom") or from the top ("top") of the span they
    belong to: ``section.cgs_from`` sets the default, ``cgs_from`` of a span overrides it for that
    span, and ``cgs_left_from`` / ``cgs_right_from`` override it for one support value - which is
    what is needed where the depth changes: the value is then measured from the face that is
    flush. The returned SpanProfile objects hold heights above the datum of the layout.
    """
    sec_d = d["section"]
    layout = make_layout(_span_sections(sec_d, d["spans"]), sec_d.get("align", "top"))
    default = sec_d.get("cgs_from", "bottom")
    vals, refs = [], []
    for i, sp in enumerate(d["spans"]):
        ref = sp.get("cgs_from", default)
        r = {"left": sp.get("cgs_left_from", ref), "low": ref, "right": sp.get("cgs_right_from", ref)}
        h = float(layout.sections[i].h)
        soffit = max(float(sec.h) for sec in layout.sections) - h if layout.align == "top" else 0.0
        v = {}
        for key, how in r.items():
            if how not in ("bottom", "top"):
                raise ValueError(f"span {i + 1}: CGS can be measured from 'bottom' or 'top', not '{how}'")
            raw = float(sp[f"cgs_{key}"])
            v[key] = soffit + raw if how == "bottom" else soffit + h - raw
        vals.append(v)
        refs.append(r)
    for i in range(1, len(vals)):
        a, b = vals[i - 1]["right"], vals[i]["left"]
        if abs(a - b) > 0.01:
            flush = "top" if layout.align == "top" else "bottom"
            hint = (f" The depth changes at this support: measure both values from the {flush}, which is flush "
                    f"(cgs_right_from / cgs_left_from = \"{flush}\")."
                    if abs(layout.soffit[i] - layout.soffit[i - 1]) > 1e-9
                    or abs(layout.top[i] - layout.top[i - 1]) > 1e-9 else "")
            raise ValueError(f"CGS mismatch at support {i + 1}: span {i} ends {a:.1f} mm and span {i + 1} starts "
                             f"{b:.1f} mm above the lowest soffit.{hint}")
        vals[i]["left"] = a
    spans = [SpanProfile(length=float(sp["length"]), cgs_left=v["left"], cgs_low=v["low"], cgs_right=v["right"],
                         low_at=float(sp.get("low_at", 0.5)), infl_left=float(sp.get("infl_left", 0.1)),
                         infl_right=float(sp.get("infl_right", 0.1))) for sp, v in zip(d["spans"], vals)]
    return layout, spans, refs


def _strand(d: dict) -> Strand:
    if "type" in d and d["type"] in STRANDS:
        base = STRANDS[d["type"]]
        return Strand(base.name, float(d.get("area", base.area)), float(d.get("fpk", base.fpk)),
                      float(d.get("fp01k", base.fp01k)), float(d.get("Ep", base.Ep)))
    if "type" in d:
        raise ValueError(f"unknown strand preset '{d['type']}'. Presets: {', '.join(STRANDS)}")
    return Strand(d.get("name", "custom"), float(d["area"]), float(d["fpk"]), float(d["fp01k"]), float(d["Ep"]))


def _per(value, n: int, what: str, key: str) -> list[float]:
    """One number per span / support: a list of n numbers, or one number used everywhere."""
    if value is None:
        return [0.0] * n
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return [float(value)] * n
    if not isinstance(value, (list, tuple)) or len(value) != n:
        raise ValueError(f"reinforcement.{key} needs one value per {what} ({n}) or a single number")
    out = [float(v) for v in value]
    if any(v < 0 for v in out):
        raise ValueError(f"reinforcement.{key} cannot be negative")
    return out


def _reinforcement(d: dict, code: str, sections) -> Reinforcement:
    from .codes import get_code
    n = len(sections)
    fy = float(d.get("fy", get_code(code).DEFAULT_FY))
    r = Reinforcement(fy=fy, Es=float(d.get("Es", 200000.0)), axis_bottom=float(d.get("axis_bottom", 40.0)),
                      axis_top=float(d.get("axis_top", 40.0)), bottom=_per(d.get("bottom"), n, "span", "bottom"),
                      top=_per(d.get("top"), n + 1, "support", "top"), fyt=float(d.get("fyt", fy)),
                      links=_per(d.get("links"), n, "span", "links"))
    if r.fy <= 0 or r.fyt <= 0 or r.Es <= 0:
        raise ValueError("reinforcement: fy, fyt and Es must be positive")
    hmin = min(float(sec.h) for sec in sections)
    if not (0 < r.axis_bottom < hmin and 0 < r.axis_top < hmin):
        raise ValueError("reinforcement: axis_bottom and axis_top must lie inside the section depth")
    unknown = set(d) - {"fy", "Es", "axis_bottom", "axis_top", "bottom", "top", "fyt", "links"}
    if unknown:
        raise ValueError(f"reinforcement: unknown key(s) {', '.join(sorted(unknown))}")
    return r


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
    layout, spans, cgs_refs = geometry_from_dict(d)
    lt = LongTerm(**d.get("long_term", {}))
    loads = Loads(**d.get("loads", {}))
    sup = d.get("supports", {})
    springs = sup.get("rot_stiffness")
    if springs is not None and len(springs) != len(spans) + 1:
        raise ValueError("supports.rot_stiffness needs one value per support (spans + 1)")
    widths = sup.get("width")
    if widths is not None and len(widths) != len(spans) + 1:
        raise ValueError("supports.width needs one value per support (spans + 1)")
    end_zone = float(st.get("end_zone", 0.0) or 0.0)
    if end_zone < 0 or (end_zone > 0 and end_zone >= 0.5 * sum(s.length for s in spans)):
        raise ValueError("stressing.end_zone must be 0 or a length shorter than half the member")
    return Model(title=proj.get("title", "Untitled"), code=code,
                 member=proj.get("member", "two-way slab"), section=_section(d["section"]),
                 concrete=concrete, strand=strand, strand_count=int(d["strand"]["count"]),
                 sigma_jack=sigma_jack, stressing_end=st.get("end", "left"),
                 anchor_set=float(st.get("anchor_set", 6.0)),
                 stressing_groups=int(st.get("groups", 1)), friction=friction, spans=spans,
                 long_term=lt, loads=loads, rot_springs=springs,
                 support_widths=[float(w) for w in widths] if widths is not None else None,
                 elements_per_span=int(proj.get("elements_per_span", 120)), end_zone=end_zone,
                 layout=layout, cgs_refs=cgs_refs, bonded=bool(d["strand"].get("bonded", False)),
                 reinforcement=_reinforcement(d.get("reinforcement", {}), code, layout.sections),
                 columns=_columns(sup, len(spans) + 1, widths, springs))


SUPPORT_KEYS = {"width", "rot_stiffness", "column_c2", "column_below", "column_above", "column_far_end",
                "column_Ec", "frame", "transverse_span", "rigid_joint", "torsional_member"}


def _columns(sup: dict, n: int, widths, springs) -> Columns | None:
    """Column geometry from the [supports] table (n supports)."""
    unknown = set(sup) - SUPPORT_KEYS
    if unknown:
        raise ValueError(f"supports: unknown key(s) {', '.join(sorted(unknown))}")
    if not any(k in sup for k in ("column_c2", "column_below", "column_above")):
        return None

    def per(key):
        v = sup.get(key, 0.0)
        v = [v] * n if isinstance(v, (int, float)) and not isinstance(v, bool) else v
        if not isinstance(v, (list, tuple)) or len(v) != n or any(float(q) < 0 for q in v):
            raise ValueError(f"supports.{key} needs one value per support ({n}) or a single number, not negative")
        return [float(q) for q in v]
    below, above, c2 = per("column_below"), per("column_above"), per("column_c2")
    far = sup.get("column_far_end", "fixed")
    far = [far] * n if isinstance(far, str) else list(far)
    if len(far) != n or any(f not in ("fixed", "pinned") for f in far):
        raise ValueError("supports.column_far_end must be 'fixed' or 'pinned', one value or one per support")
    for k in range(n):
        if below[k] <= 0 and above[k] <= 0:
            continue
        if c2[k] <= 0 or not widths or widths[k] <= 0:
            raise ValueError(f"supports: the column at support S{k + 1} needs its dimensions: width (in the span "
                             "direction) and column_c2 (across the span), both in mm")
        if springs and springs[k] and springs[k] > 0:
            raise ValueError(f"supports: support S{k + 1} has both a column and a rot_stiffness; give one of them")
    frame = sup.get("frame", "interior")
    if frame not in ("interior", "edge"):
        raise ValueError("supports.frame must be 'interior' or 'edge'")
    Ec, l2 = sup.get("column_Ec"), sup.get("transverse_span")
    if Ec is not None and float(Ec) <= 0:
        raise ValueError("supports.column_Ec must be positive")
    if l2 is not None and float(l2) <= max(c2) / 1000.0:
        raise ValueError("supports.transverse_span [m] must be larger than the column dimension column_c2")
    tm = sup.get("torsional_member")
    return Columns(c2=c2, below=below, above=above, far_end=far, Ec=float(Ec) if Ec is not None else None,
                   frame=frame, transverse_span=float(l2) if l2 is not None else None,
                   rigid_joint=bool(sup.get("rigid_joint", True)), torsional_member=None if tm is None else bool(tm))


def load_model(path: str | Path) -> Model:
    """Read a TOML model file."""
    with open(path, "rb") as fh:
        return model_from_dict(tomllib.load(fh))
