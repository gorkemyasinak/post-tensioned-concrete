# post-tensioned-concrete

Research and an open, verified calculation tool for **post-tensioned (PT) concrete design**.

## ptconcrete - the calculation tool (development preview)

`ptconcrete` is a Python package that analyses post-tensioned beams and slab strips:

* **desktop application** (and the same interface in the browser with `ptconcrete gui`): menu bar, native file
  dialogs, keyboard shortcuts, live longitudinal-section preview, report and manuals in tabs
* tendon profile entered with **CGS heights** (support / low point / support, reversed parabolas, inflection points,
  **flat top over the support width**)
* **longitudinal section drawing** of the member and tendon
* prestress losses: friction (EC2 and ACI conventions), anchor set, elongation, elastic shortening,
  long-term (lump sum or EC2 Eq. 5.46 with relaxation)
* equivalent (balancing) loads, **primary and secondary (hyperstatic) moments**
* service stresses at transfer / service / sustained loading with live-load pattern envelope
* stressing limits and stress checks for **ACI 318-19** and **EN 1992-1-1:2004**
* **strength checks with non-prestressed reinforcement**: flexural strength (bonded and unbonded tendons, bars),
  minimum reinforcement and one-way shear, with factored moments that include the secondary moment
  (punching shear is not checked)
* **equivalent frame**: supports restrained by their columns (column, torsional member and joint
  stiffness from the geometry, ACI 318-14 8.11), with the moments the columns take
* **required reinforcement**: diagrams of the bar area and of the links needed along the member, and a
  table per critical section (each span and each support)
* a self-contained HTML report with a built-in **user manual, theory manual and verification results**

**Desktop application for Windows (no Python needed):** download `ptconcrete-windows.zip`
from the [latest release](https://github.com/gorkemyasinak/post-tensioned-concrete/releases/latest), unzip and
double-click `ptconcrete.exe`. See [CHANGELOG.md](CHANGELOG.md). On macOS and Linux run it from the source code.

**From the source code:** install Python 3.11+ (Windows: tick "Add python.exe to PATH"), download this
repository as ZIP, unzip, then double-click `start_gui_windows.bat` (Windows) or
`start_gui_mac.command` (macOS). The first start installs everything into a local `.venv` folder.

From a terminal:

```bash
python -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
ptconcrete gui               # graphical user interface in the browser
ptconcrete example flat_slab_strip_aci > slab.toml
ptconcrete run slab.toml -o slab.html
ptconcrete verify            # 27 verification cases
pytest
```

Example reports (open in a browser): [`examples/output/`](examples/output/).

| Documentation | |
|---|---|
| User manual | [`src/ptconcrete/docs/user_manual.md`](src/ptconcrete/docs/user_manual.md) |
| Theory manual | [`src/ptconcrete/docs/theory.md`](src/ptconcrete/docs/theory.md) |
| Verification method | [`src/ptconcrete/docs/verification.md`](src/ptconcrete/docs/verification.md) |
| Verification results | [`docs/VERIFICATION_RESULTS.md`](docs/VERIFICATION_RESULTS.md) |

> ⚠ ACI 318-19 and EN 1992-1-1:2004 values have been checked against the code texts; the exceptions are listed in the
> user manual's Code value register and stay flagged **unverified** (EN 1992-1-1: recommended values, no National Annex;
> texts). Results must be reviewed by a qualified engineer.

## Research reports

| Language | Markdown | PDF |
|---|---|---|
| Türkçe | [Ardgermeli beton tasarımı ve doğrulama](reports/Ardgermeli%20beton%20tasarımı%20ve%20doğrulama.md) | [PDF](reports/pdf/Ardgermeli%20beton%20tasarımı%20ve%20doğrulama.pdf) |
| English | [Post-tensioned concrete design and verification](reports/Post-tensioned%20concrete%20design%20and%20verification.md) | [PDF](reports/pdf/Post-tensioned%20concrete%20design%20and%20verification.pdf) |

Raw research notes with source URLs: [`research_notes/`](research_notes/)
