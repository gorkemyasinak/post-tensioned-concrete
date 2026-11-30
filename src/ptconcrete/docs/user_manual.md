# ptconcrete - User manual

**Version 0.1.1 (development preview).** ptconcrete analyses post-tensioned (PT) concrete members
along their length: it builds the tendon profile from CGS heights, computes prestress losses,
primary and secondary (hyperstatic) moments, equivalent (balancing) loads, fibre stresses, and
checks them against ACI 318-19 or EN 1992-1-1:2004 limits. Every result is shown in a
self-contained HTML report that also contains this manual, the theory manual and the
verification results.

> **Important.** ptconcrete is an engineering aid, not a substitute for engineering judgement.
> Results must be reviewed by a qualified engineer. In version 0.1 **all code values are marked
> "unverified"**: they were implemented from secondary sources and have not yet been checked
> against the licensed code texts (see [Code value register](#code-value-register)).

## Contents

1. [Quick start](#quick-start)
2. [Graphical user interface](#graphical-user-interface)
3. [Workflow](#workflow)
4. [Units and sign conventions](#units-and-sign-conventions)
5. [Input file reference](#input-file-reference)
6. [Describing the tendon with CGS heights](#describing-the-tendon-with-cgs-heights)
7. [The report](#the-report)
8. [Checks performed](#checks-performed)
9. [Code value register](#code-value-register)
10. [Scope, limitations and roadmap](#scope-limitations-and-roadmap)
11. [Command-line reference](#command-line-reference)
12. [Troubleshooting](#troubleshooting)

## Quick start

```bash
pip install -e .                       # from the repository root (Python 3.11+)
ptconcrete gui                         # graphical user interface in the browser
# or, from the command line:
ptconcrete example flat_slab_strip_aci > slab.toml
ptconcrete run slab.toml -o slab.html
ptconcrete verify                      # run the built-in verification suite
```

Open `slab.html` in any browser. No internet connection is needed.

### Desktop application (recommended)

A stand-alone program that needs **no Python installation**. It opens the same interface as
`ptconcrete gui` in its own window and runs the same calculation engine.

1. Download `ptconcrete-windows.zip` (or `ptconcrete-macos.zip`) from the *Releases* page of the
   GitHub repository and unzip it. (Development builds are also available for 90 days under
   *Actions* → *test-and-build-desktop* → run → *Artifacts*.)
2. **Windows:** open the `ptconcrete` folder and double-click `ptconcrete.exe`
   (tip: right-click → *Send to* → *Desktop (create shortcut)*).
   **macOS:** double-click `ptconcrete.app` (first time: right-click → *Open*).
3. The program is not code-signed yet, so Windows SmartScreen may show "Windows protected your
   PC": click *More info* → *Run anyway*. macOS Gatekeeper behaves similarly.

If the program window cannot be opened on your computer, ptconcrete opens in your web browser
instead and shows a small control window (close it to stop the program); technical details are
written to `ptconcrete_desktop.log` in your temporary folder (`%TEMP%` on Windows).
`ptconcrete.exe --self-test` checks the installation and writes the result to the same file.

In the desktop application *Save TOML* and *Download report* open a native "Save as" dialog,
and *Open report in new tab* opens the report in your default browser. On Windows the window
uses Microsoft Edge WebView2, which is part of Windows 10 and 11.

To build it yourself: `pip install ".[desktop]" pyinstaller` and `python packaging/build_desktop.py`
on the target operating system (`ptconcrete-desktop` starts it without packaging).

### Running from the source code (Python installed)

1. Install **Python 3.11 or newer** from <https://www.python.org/downloads/>.
   On Windows tick **"Add python.exe to PATH"** in the installer.
2. Download the repository (GitHub: *Code → Download ZIP*) and unzip it, for example to
   `Documents\ptconcrete`.
3. Start the program:
   * **Windows:** double-click `start_gui_windows.bat`.
   * **macOS:** double-click `start_gui_mac.command` (first time: right-click → *Open*).
   * **Linux:** run `./start_gui.sh`.

   The first start creates a private Python environment in the `.venv` folder and installs
   ptconcrete (about a minute, needs internet once). Later starts take a few seconds and work
   offline. The browser opens automatically; keep the console window open while you work and
   close it to stop the program.
4. Optional desktop shortcut (Windows): right-click `start_gui_windows.bat` → *Send to* →
   *Desktop (create shortcut)*.

To update, replace the files with a newer download (keep your own `.toml` models elsewhere).
If something goes wrong, delete the `.venv` folder and start again.

## Graphical user interface

`ptconcrete gui` starts a small local server (address `http://127.0.0.1:8765`, reachable only
from your own computer) and opens the browser. Everything is calculated by the same engine as
the command line, so GUI results are covered by the same verification suite.

| Area | What it does |
|---|---|
| **Toolbar** | *Load example*, *New* (simple template), *Open…* a `.toml` file, *Save TOML*, *Run analysis*, light/dark theme |
| **Input panel (left)** | One group per input block. The **?** next to each field explains it. Fields that do not apply (e.g. T-section dimensions for a rectangle) are hidden |
| **Supports table** | One row per support: CGS at the support, support width (flat-top profile) and rotational stiffness. Because the support CGS is entered once, adjacent spans can never disagree |
| **Spans table** | Length, CGS at the low point, low-point position and inflection distances. *+ Add span* copies the last span; × removes a span |
| **Longitudinal section** | Redrawn automatically 0.25 s after every change. Hover to read CGS and eccentricity. Geometry errors (e.g. an inflection point beyond the low point) and CGS values outside the section are shown below the drawing |
| **Results** | Summary cards and the full report (same as `ptconcrete run`) inside the page; *Open report in new tab* and *Download report* |

The last model is remembered by the browser. Use *Save TOML* to keep a model permanently; the
file can be re-opened in the GUI or run with `ptconcrete run`. Options: `ptconcrete gui --port 9000`,
`--no-browser`.

## Workflow

1. **Describe the member** in a TOML text file: section, materials, spans, tendon CGS
   heights, stressing data, friction, long-term losses and loads.
2. **Run** `ptconcrete run model.toml`. The console prints the main results and any failing
   checks; the HTML report contains everything else.
3. **Review the report**, tab by tab: first the *Elevation* (is the tendon where you intended?),
   then *Tendon force*, *Equivalent loads*, *Moments*, *Stresses* and *Checks*.
4. **Iterate**: change strand count, CGS heights or drape and re-run.

## Units and sign conventions

| Quantity | Unit | Convention |
|---|---|---|
| Span lengths, x coordinate | m | x runs from the left end to the right end |
| Section dimensions, CGS | mm | CGS measured **upward from the soffit** |
| Eccentricity e | mm (reports) | **positive below** the centroid |
| Forces | kN | |
| Moments | kN·m | **sagging positive** (bottom fibre in tension) |
| Stresses | MPa | **tension positive**, compression negative |
| Distributed loads (input) | kN/m² or kN/m | downward |
| Equivalent tendon loads (output) | kN/m | **upward positive** |

## Input file reference

Input files use [TOML](https://toml.io). Lines starting with `#` are comments. Two complete
examples are bundled: list them with `ptconcrete example`, print one with
`ptconcrete example flat_slab_strip_aci`. The GUI writes the same format (*Save TOML*).

### `[project]`

| Key | Type | Default | Meaning |
|---|---|---|---|
| `title` | text | "Untitled" | Report title |
| `code` | text | "ACI318-19" | `"ACI318-19"` or `"EC2-2004"`: selects stress limits, stressing limits and load factors |
| `member` | text | "two-way slab" | `"two-way slab"` (enables slab-specific limits such as minimum precompression) or `"beam"` |
| `elements_per_span` | integer | 120 | Finite elements per span (accuracy vs. speed; 60-200 is reasonable) |

### `[section]`

| Key | Meaning |
|---|---|
| `type = "rectangle"` with `b`, `h` | Rectangle, mm. For a slab design strip, `b` is the strip width |
| `type = "T"` with `bf`, `hf`, `bw`, `h` | T-section with the flange at the top, mm |

Gross concrete properties are used (strands are not transformed). The section is constant
along the member in version 0.1.

### `[concrete]`

| Key | Default | Meaning |
|---|---|---|
| `fc` | required | 28-day strength, MPa (EC2 f<sub>ck</sub>, ACI f'<sub>c</sub>) |
| `fci` | = `fc` | Strength at stressing, MPa |
| `density` | 25 | kN/m³, used for self weight |
| `Ec`, `Eci` | computed | Optional explicit moduli, MPa. Otherwise EC2: E<sub>cm</sub> = 22000·((f+8)/10)<sup>0.3</sup>; ACI: 4700·√f |

### `[strand]`

| Key | Meaning |
|---|---|
| `type` | Preset name (see `ptconcrete strands`): `Y1860S7-15.7`, `Y1860S7-15.2`, `Y1860S7-12.9`, `A416-270-0.5`, `A416-270-0.6` |
| `count` | Number of strands in the analysed member / strip |
| `area`, `fpk`, `fp01k`, `Ep` | Override preset values, or define a custom strand (then all four are required) |

All strands are treated as one resultant tendon with the CGS profile.

### `[stressing]`

| Key | Default | Meaning |
|---|---|---|
| `end` | "left" | `"left"`, `"right"` or `"both"` |
| `sigma_jack` | 0.80 | ≤ 1.0: ratio of f<sub>pk</sub>; > 1.0: stress in MPa |
| `anchor_set` | 6 | Wedge draw-in, mm |
| `groups` | 1 | Number of sequential stressing groups (elastic shortening, factor (N-1)/2N) |

### `[friction]`

Friction must be entered **in the convention of its source** - the program never converts
silently:

| Key | Meaning |
|---|---|
| `convention = "EC2"` with `mu`, `wobble` | P = P<sub>max</sub>·e<sup>-μ(θ + k·x)</sup>, `wobble` = k in rad/m |
| `convention = "ACI"` with `mu`, `wobble` | P = P<sub>j</sub>·e<sup>-(μ·α + K·x)</sup>, `wobble` = K in 1/m |
| `mu`, `K_per_ft` | ACI convention with K given per foot (converted to per metre) |

Take μ and k/K from the European Technical Assessment (ETA) or supplier data of the actual
PT system. The report shows the equivalent ACI K so different sources can be compared.

### `[long_term]`

| Key | Default | Meaning |
|---|---|---|
| `method` | "lump_sum" | `"lump_sum"`, `"ec2"` (EN 1992-1-1 Eq. 5.46) or `"none"` |
| `loss` | 100 | Lump-sum loss, MPa |
| `phi` | 2.0 | Creep coefficient φ(t,t<sub>0</sub>) (ec2) |
| `eps_cs` | 0.0004 | Total shrinkage strain magnitude (ec2) |
| `rho1000`, `relax_class`, `t_hours` | 2.5, 2, 500000 | Relaxation input, EC2 3.3.2 (ec2) |

Creep coefficient and shrinkage strain are inputs in version 0.1 (compute them, for example,
with EN 1992-1-1 Annex B or the `structuralcodes` library).

### `[loads]`

| Key | Default | Meaning |
|---|---|---|
| `superimposed_dead` | 0 | Superimposed dead load |
| `live` | 0 | Live load |
| `load_unit` | "kN/m2" | `"kN/m2"` (multiplied by the section width) or `"kN/m"` |
| `psi2` | 0.3 | Quasi-permanent (sustained) fraction of live load |
| `live_pattern` | true | Envelope of live load on every combination of spans |

Self weight is always included (A × density).

### `[[spans]]` (one block per span, left to right)

| Key | Default | Meaning |
|---|---|---|
| `length` | required | Span, centre to centre of supports, m |
| `cgs_left` | required | CGS at the left support, mm above soffit |
| `cgs_low` | required | CGS at the low point, mm above soffit |
| `cgs_right` | required | CGS at the right support, mm above soffit |
| `low_at` | 0.5 | Low point position as a fraction of the span from the left support |
| `infl_left` | 0.1 | Inflection point distance from the left support as a fraction of the span; **0 = simple parabola** (no reverse curvature) |
| `infl_right` | 0.1 | Same, from the right support |

`cgs_right` of a span must equal `cgs_left` of the next span.

### `[supports]` (optional)

| Key | Meaning |
|---|---|
| `rot_stiffness` | List with one rotational stiffness per support (kN·m/rad), e.g. the stiffness of the columns above and below. 0 = pin (default); use 1e12 for a fully fixed end |
| `width` | List with one support width in the span direction per support (mm), e.g. column or wall thickness. Activates the **flat-top profile** (see below). Default: 0 (high point at the support centreline) |

## Describing the tendon with CGS heights

CGS (centre of gravity of strand) is the height of the strand resultant above the soffit.
Per span you give three heights and three positions:

```
 cgs_left                                                         cgs_right
   ●───╮                                                       ╭───●      <- supports (high points)
        ╲  reverse curvature (concave down)                   ╱
         ○  inflection point at infl_left·L     infl_right·L ○
          ╲                                                 ╱
           ╲___________          concave up         _______╱
                       ‾‾‾‾‾‾‾‾‾‾‾‾‾●‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾
                               cgs_low at low_at·L
```

* At supports and at the low point the tendon is horizontal.
* Each half of a span consists of two parabolas joined at the inflection point with a common
  tangent. The inflection point lies on the straight line between the high point and the low
  point (see Theory, section 1).
* `infl_left = 0` (or `infl_right = 0`) gives one simple parabola from the support to the low
  point. Use this at an **exterior anchorage**, where the tendon usually starts near the
  centroid and enters the span with a slope.
* Typical slab values: CGS at interior supports = h - cover - strand radius
  (about h - 30 mm), at the low point about 30-40 mm, inflection points at 0.05-0.10 L.

### Flat top over the support width

Over wide supports (columns, walls, band beams) the tendon is usually kept horizontal across the
support and starts to curve at the **support face**. Give the support widths in `[supports]`:

```toml
[supports]
width = [400, 600, 600, 400]   # mm, one value per support (S1 ... S4)
```

```
             support face   support face
                  |←  width  →|
      ╲       ____|___________|____       ╱
       ╲    ╱     |     ●     |     ╲    ╱       ● = support centreline
        ╲__╱      |   (flat)  |      ╲__╱
                  ███████████████              column
```

* On each side of a support where the adjacent span uses reverse curvature (`infl_left` /
  `infl_right` > 0) the high point moves to the face, w/2 from the centreline, and the tendon
  is horizontal between the faces. The CGS value given for the support applies to the whole
  flat part.
* Inflection distances are then measured **from the face** (still as a fraction of the span L).
* A side with a simple parabola (inflection distance = 0, e.g. an exterior anchorage) still
  starts at the support centreline; the width is ignored on that side.
* The flat part has no curvature: no friction loss and no equivalent load. The reverse-curvature
  load near the support acts over a shorter length and is therefore more concentrated.
* Moments at the support faces are listed in the *Moments* tab.

Check the *Elevation & tendon* tab after every change: the drawing is to scale horizontally
and exaggerated vertically, with CGS values at supports and low points.

## The report

| Tab | Contents |
|---|---|
| **Summary** | Key results, input echo, load-balancing table, notes and warnings |
| **Elevation & tendon** | Longitudinal section: member, centroid, tendon (CGS), supports, inflection points, span dimensions; segment table with curvature and equivalent load |
| **Tendon force** | Stress along the tendon after friction, after anchor set, at transfer and effective, with stressing limits; anchor-set table |
| **Equivalent loads** | Upward load of each parabolic segment compared with self weight and dead load; concentrated tendon forces |
| **Moments** | Primary, secondary and total prestress moments; external service moments; factored (ULS) demand including 1.0·M2 |
| **Stresses** | Top and bottom fibre stress envelopes at transfer, service and sustained loading with limits |
| **Checks** | Every check with demand, limit, ratio, clause and verification status |
| **User manual / Theory / Verification** | This documentation and the verification results |

Hover over any chart to read values at that position.

### Load balancing

For each span the report gives the **balanced load w<sub>bal</sub>**: the length-weighted upward
load of the two parabolas that meet at the low point (the concave-up region). The downward
reverse-curvature loads near supports are listed separately - they are carried directly into
the supports. Typical targets: 60-80 % of self weight for slabs, up to about 100 % of
permanent load; values above 100 % can cause camber and tension at transfer.

## Checks performed

| Check | ACI 318-19 | EC2-2004 |
|---|---|---|
| Jacking stress | ✓ | ✓ |
| Tendon stress after transfer | at anchorages (0.70 f<sub>pu</sub>) | maximum along the tendon (σ<sub>pm0</sub>) - usually at x = L<sub>set</sub> |
| Concrete stress at transfer (tension, compression) | ✓ | ✓ (tension vs f<sub>ctm</sub>(t), reference only) |
| Concrete stress in service (tension, compression) | ✓ (two-way slab 0.5√f'c, beam Class U 0.62√f'c) | ✓ (tension vs f<sub>ctm</sub>, reference only) |
| Sustained compression | ✓ 0.45 f'c | ✓ 0.45 f<sub>ck</sub> |
| Minimum average precompression (two-way slab) | ✓ 0.9 MPa | guidance 0.7 MPa (TR43, not EC2) |
| ULS flexural demand incl. secondary moment | demand only | demand only |

**Not yet implemented in v0.1:** flexural capacity (f<sub>ps</sub> functions exist but are not yet
wired to a section capacity check), shear, punching shear, deflection, crack width, anchorage
zone, minimum bonded reinforcement, fire, seismic provisions.

## Code value register

Every numerical code value used by the program, with its status. **All values are currently
"unverified".** Before relying on results, check each line against the licensed code text and
the National Annex in force (for Turkey: TS EN 1992-1-1 and its National Annex, TS 500, TBDY 2018).

| Code | Value | Clause (as implemented) | Status |
|---|---|---|---|
| ACI 318-19 | Jacking ≤ min(0.94 f<sub>py</sub>, 0.80 f<sub>pu</sub>) | Table 20.3.2.5.1 | unverified |
| ACI 318-19 | After transfer at anchorages ≤ 0.70 f<sub>pu</sub> | Table 20.3.2.5.1 | unverified |
| ACI 318-19 | Transfer compression 0.60 f'<sub>ci</sub> | Table 24.5.3.1 | unverified |
| ACI 318-19 | Transfer tension 0.25√f'<sub>ci</sub> | Table 24.5.3.2 | unverified |
| ACI 318-19 | Service compression 0.45 f'c (sustained), 0.60 f'c (total) | Table 24.5.4.1 | unverified |
| ACI 318-19 | Two-way slab service tension 0.5√f'c | 8.3.4.1 / 24.5.2.1 | unverified |
| ACI 318-19 | Class U tension limit 0.62√f'c | Table 24.5.2.1 | unverified |
| ACI 318-19 | Minimum average precompression 0.9 MPa | 8.6.2.1 | unverified |
| ACI 318-19 | f<sub>ps</sub> unbonded (span/depth ≤ 35 and > 35) | Table 20.3.2.4.1 | unverified |
| ACI 318-19 | f<sub>ps</sub> bonded, γ<sub>p</sub>, β<sub>1</sub> | 20.3.2.3.1, 22.2.2.4.3 | unverified |
| ACI 318-19 | Load factors 1.2D + 1.6L, secondary moment 1.0 | 5.3.1, 5.3.11 | unverified |
| EC2-2004 | σ<sub>p,max</sub> = min(0.8 f<sub>pk</sub>, 0.9 f<sub>p0.1k</sub>) | 5.10.2.1 | unverified |
| EC2-2004 | σ<sub>pm0</sub> = min(0.75 f<sub>pk</sub>, 0.85 f<sub>p0.1k</sub>) | 5.10.3(2) | unverified |
| EC2-2004 | Transfer compression 0.6 f<sub>ck</sub>(t) | 5.10.2.2(5) | unverified |
| EC2-2004 | Service compression 0.6 f<sub>ck</sub> (characteristic), 0.45 f<sub>ck</sub> (quasi-permanent) | 7.2(2), 7.2(3) | unverified |
| EC2-2004 | Friction Eq. 5.45, elastic shortening Eq. 5.44 | 5.10.5 | unverified |
| EC2-2004 | Time-dependent losses Eq. 5.46 | 5.10.6 | unverified |
| EC2-2004 | Relaxation Eqs. 3.28-3.30 | 3.3.2 | unverified |
| EC2-2004 | E<sub>cm</sub>, f<sub>ctm</sub> | Table 3.1 | unverified |
| EN 1990 | Load factors 1.35G + 1.5Q; γ<sub>P</sub> = 1.0 | Eq. 6.10; EC2 2.4.2.2 | unverified |

When a value is verified, its `verified` flag in `src/ptconcrete/codes/` is set to `True`, the
clause reference is corrected if needed, and this table is updated.

## Scope, limitations and roadmap

**Assumptions in v0.1**

* One resultant tendon per member (all strands follow the same CGS profile).
* Prismatic member, gross uncracked section, linear elastic analysis.
* Supports are points at their centrelines for the frame analysis (pins or rotational springs);
  the support width only shapes the tendon profile. No cantilevers yet.
* Tendon length taken as the horizontal projection (error < 0.1 % for usual drapes).
* Stressing from both ends: envelope (maximum) of the two friction/anchor-set diagrams.
* Elastic shortening and EC2 long-term losses use values averaged along the tendon
  (appropriate for unbonded tendons; an approximation for bonded tendons).
* Live load pattern: envelope of all span combinations; no load on parts of spans.

**Roadmap**

1. Flexural strength (bonded/unbonded, with mild reinforcement) and minimum bonded reinforcement.
2. One-way shear (V<sub>ci</sub>/V<sub>cw</sub>; EC2 6.2.2/6.2.3) and punching shear for flat plates.
3. Further profile types (harped, straight length at anchorages), cantilevers, variable
   sections, multiple tendons, plan (horizontal) curvature.
4. Deflection (immediate and long-term) and crack width.
5. Verification of all code values against licensed texts; National Annex parameters
   (Turkish NA); EN 1992-1-1:2023 and ACI 318-25 modules.
6. Cross-checks against ADAPT-Builder, RAM Concept and SAFE models (see Verification).
7. Option to check slab stresses and moments at support faces instead of centrelines.
8. GUI: drag-to-edit tendon points, unit system switch, hosted version that needs no installation.

## Command-line reference

| Command | Purpose |
|---|---|
| `ptconcrete run MODEL.toml [-o FILE.html]` | Analyse and write the HTML report |
| `ptconcrete verify [-v] [--markdown FILE.md]` | Run the verification suite; optionally export results |
| `ptconcrete manual [user\|theory\|verification]` | Print a manual chapter |
| `ptconcrete strands` | List strand presets |
| `ptconcrete gui [--port N] [--no-browser]` | Start the graphical user interface |
| `ptconcrete example [NAME]` | List bundled example models, or print one as TOML |

Python use:

```python
from ptconcrete import load_model, analyse
res = analyse(load_model("slab.toml"))
print(res.precompression, res.loss_lt)
```

## Troubleshooting

| Message | Cause / remedy |
|---|---|
| `CGS mismatch at support n` | `cgs_right` of a span differs from `cgs_left` of the next span |
| `infl_left must be smaller than low_at` | The inflection point must lie between the support and the low point |
| `friction coefficients must be >= 0` / `convention must be 'EC2' or 'ACI'` | Check the `[friction]` block |
| Note "Friction coefficients are given in the ... convention" | Allowed, but confirm μ and the wobble value come from the same source |
| "short tendon" in the anchor-set table | The wedge set affects the whole tendon: consider a smaller set, stressing at both ends or a longer tendon |
| Tension at transfer exceeds the limit | Too much prestress for self weight alone: reduce drape or strand count, or add bonded reinforcement |
