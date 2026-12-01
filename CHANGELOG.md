# Changelog

One section per released version (`## vX.Y.Z`). The section of the version in
`pyproject.toml` becomes the GitHub release notes automatically.

## v0.3.0 - 2026-12-01 - reinforcement and strength checks

### Added

* **Non-prestressed reinforcement** as input: bottom bars per span, top bars per support and
  shear links per span (`[reinforcement]`, *Reinforcement* in the interface), and whether the
  tendons are **bonded or unbonded** (`[strand] bonded`).
* **Flexural strength** at every station, for ACI 318-19 (φM<sub>n</sub> with f<sub>ps</sub> of 20.3.2.3.1 or
  20.3.2.4.1 and φ of Table 21.2.2) and EN 1992-1-1 (M<sub>Rd</sub> with the rectangular stress block;
  bonded tendons by strain compatibility, unbonded with +100 MPa). The report names the governing
  station of each span and support and the bar area that would be needed for strength.
* **Minimum reinforcement:** ACI 1.2 M<sub>cr</sub> (bonded), 0.004 A<sub>ct</sub> (unbonded beams) and Table 8.6.2.3
  for two-way slabs; EC2 Eq. 9.1N and 1.15 M<sub>cr</sub> (unbonded).
* **One-way shear** per span with the links given, and the minimum links of beams: ACI Table
  22.5.6.2, EC2 6.2.2 and 6.2.3 (variable strut inclination).
* **Required reinforcement:** the bar area for strength at every station on both faces. The
  resultant of strength, cracking rule and minimum reinforcement is drawn on the member, coloured
  by what governs and labelled at the critical section of every span and support (the minimum
  with its ratio); a second diagram shows the components, and a table with one critical section
  per span (bottom bars) and per support (top bars) gives the area for strength, for the cracking
  rule, the minimum with its ratio, the resulting requirement, what governs it and the ratios ρ. The
  same for shear: the links for strength along the member (ACI V<sub>s</sub> = V<sub>u</sub>/φ − V<sub>c</sub>, EC2
  6.2.3 with the flattest strut), the minimum links and the provided links.
* A **Strength** tab in the report: factored moments against the strength along the member, the
  section calculation at each governing station, minimum reinforcement, required reinforcement
  and shear.
* Verification cases V20-V25 (hand calculations): 25 cases in total.

### Changed

* ACI factored moments now include 1.4D (Eq. 5.3.1a) where it governs.
* The Checks table shows the direction of every limit (≤ or ≥), so that minimum requirements such
  as the average precompression are not read as exceeded limits.
* The bundled examples carry reinforcement so that they satisfy the new checks.

### Not covered

* **Punching shear** (the model is a strip without column geometry), moments at support faces,
  redistribution, bar curtailment and anchorage - see *Checks performed* in the user manual.

### Code values

* The strength provisions were compared with the texts of ACI 318-19 and EN 1992-1-1:2004 on
  2026-12-01; they are listed in the code value register with the interpretations made.

## v0.2.0 - 2026-11-30 - desktop application

### Fixed

* **The desktop window stopped responding** shortly after it opened (the first click on an input
  appeared to freeze the program). While connecting the page to the program, the window toolkit
  walked through the whole native window object instead of only the few functions meant for the
  page, which blocked the program for minutes. The connection now exposes those functions only,
  and a test guards it.

### Changed - the interface is now laid out as a desktop program

* The window no longer scrolls as one long page: the input pane, the drawing and the report each
  scroll on their own, and the input pane can be resized by dragging its edge.
* **Views as tabs:** *Model* (live longitudinal section + result summary), *Report* (full height),
  *User manual*, *Theory* and *Verification* - the manuals open inside the program instead of in
  a browser.
* **Menu bar** (File, Analysis, View, Help) and **keyboard shortcuts**: F5 run, Ctrl+N / Ctrl+O /
  Ctrl+S / Ctrl+Shift+S, Ctrl+E export report, Ctrl+P print or save the report as PDF, Ctrl+1…5
  switch views, F1 manual.
* **Files:** native Open / Save / Save as dialogs, the file name and a "modified" mark in the title
  bar and status bar, a list of recent files, drag a `.toml` file onto the window to open it, and
  `ptconcrete.exe model.toml` opens a model directly (works with *Open with*).
* **Unsaved changes are protected:** New, Open and closing the window ask before discarding them.
* **Results that are out of date are marked:** after the model changes, the report and the summary
  show a warning until the analysis is run again.
* The program remembers the last session (including unsaved changes), the theme, the pane width
  and the window size in `settings.json` in the user's application-data folder.
* A status bar shows the model file, the last action and whether the calculation engine answers.
* The program has its own icon; the window size is limited to the screen.

### Added

* `ptconcrete.exe --window-test` opens the real window, changes an input, draws the preview, runs
  an analysis and closes again; the result is written to the log file. This is the check that
  catches "the window opens but does not respond".
* If the Microsoft Edge WebView2 runtime is missing, the program now opens in the web browser
  with an explanation instead of showing an old, non-working window.
* Messages of the window toolkit and unexpected errors are written to `ptconcrete_desktop.log`.

### Code values

* **ACI 318-19 values checked against the code text** (inch-pound edition; unit-dependent
  coefficients against the code's own table of SI equivalents). Stressing limits, transfer and
  service stress limits, the two-way slab and Class U tension limits, f_ps formulas, E_c and the
  load factors agree with the text and are no longer shown as "unverified".
* **EN 1992-1-1:2004 values and loss formulas checked against the code text** (version with the
  corrigenda of 2008 and 2010): stressing limits, transfer and service compression limits,
  f_ctm reference, Eqs. 5.44, 5.45, 5.46 and 3.28-3.30, Table 3.1. These are the recommended
  values; National Annexes were not checked.
* Still unverified: the 0.9 MPa minimum average precompression of ACI 318 (the checked text
  gives 125 psi = 0.86 MPa; 0.9 MPa is the SI edition's value), the EN 1990 load factors, the
  tension value at transfer for EC2 and the TR43 precompression guidance.
* **New input `end_zone`** (*Stressing → End zone*): for a simply supported span checked to
  ACI 318-19, the higher transfer limits for the ends of simply supported members (0.70 f'ci,
  0.50 sqrt(f'ci); Tables 24.5.3.1 and 24.5.3.2) are used within this length from each end. The
  code does not define the length, so the default is 0 (general limits everywhere).
* The user manual's Code value register now also lists where the program is simpler than the
  text.

### Added - a different section per span

* Consecutive spans can have different dimensions (for example beams of different depth):
  per-span `b`, `h` / `bf`, `hf`, `bw`, `h` in the model file, or *Different section per span* in
  the Section group of the interface. The sections are aligned with tops flush (default) or
  soffits flush (`align`).
* CGS values can be measured from the soffit or from the top of their span (`cgs_from`), and a
  single support value from the other face (`cgs_left_from`, `cgs_right_from`). At a support
  where the depth changes the interface measures the height from the face that is flush and
  converts the number, so the tendon does not move.
* Stiffness, self weight, eccentricity and stresses use the section of each span; the moment
  P x shift of the centroid at a change of section is part of the prestress moments and is listed
  in the report; the drawing shows the stepped member. New example `stepped_two_span_beam_aci`.
* Results of members with one section are unchanged (checked to the last digit).

### Fixed

* A model with zero concrete unit weight stopped with a division by zero.

### Verification

* **Published third-party results:** V16 - the balancing loads of reversed parabolas agree to the
  printed precision (20 values) with the ADAPT-PT/RC 20 verification manual; V18 - the complete
  two-span T-beam example of that manual (moments from loads, prestress and secondary moments,
  service stresses; 26 values) agrees within 1 %, limited by the column stiffness the source does
  not print.
* **Change of section (V17, V19):** the prestress moment at a step jumps by P x the shift of the
  centroid, and the analysis agrees with the tendon's equivalent loads plus that couple, at solver
  level and through the model input.
* `docs/SAFE_COMPARISON.md` compares the method of ptconcrete with the CSI SAFE Post-Tensioned
  Concrete Design Manual (2016).

### Download

| System | File | How to start |
|---|---|---|
| Windows 10/11 | `ptconcrete-windows.zip` | unzip, open the `ptconcrete` folder, double-click `ptconcrete.exe` |

The packaged program is now built for Windows only; on macOS and Linux run ptconcrete from the
source code.

Calculation results are unchanged from v0.1.x unless `end_zone` is set.

## v0.1.1 - 2026-11-30 - desktop start-up fix

### Fixed

* **Windows desktop application did not start** after being downloaded as a zip
  ("Failed to resolve Python.Runtime.Loader.Initialize ... Python.Runtime.dll"). Windows marks
  files extracted from a downloaded zip as blocked, and the .NET component of the program window
  refuses to load blocked libraries. The program now removes this mark from its own libraries at
  start-up (the same as *Properties → Unblock*).
* If the program window still cannot be opened, ptconcrete now opens in the web browser with a
  small control window instead of showing a crash dialog.

### Added

* `ptconcrete.exe --self-test` checks an installation without opening a window; the CI build
  runs it on Windows (with files marked as downloaded) and on macOS.

### Download

| System | File | How to start |
|---|---|---|
| Windows 10/11 | `ptconcrete-windows.zip` | unzip, open the `ptconcrete` folder, double-click `ptconcrete.exe` |
| macOS | `ptconcrete-macos.zip` | unzip, right-click `ptconcrete.app` → *Open* (first time) |

Calculation results are unchanged from v0.1.0. All code values remain flagged "unverified".

## v0.1.0 - 2026-11-30 - first development preview

Post-tensioned concrete design toolkit with a desktop application, a browser GUI, a command-line
interface and a built-in verification suite.

### Download

| System | File | How to start |
|---|---|---|
| Windows 10/11 | `ptconcrete-windows.zip` | unzip, open the `ptconcrete` folder, double-click `ptconcrete.exe` |
| macOS | `ptconcrete-macos.zip` | unzip, right-click `ptconcrete.app` → *Open* (first time) |

No Python installation is needed. The program is not code-signed yet: on Windows click
*More info* → *Run anyway* if SmartScreen appears.

### Features

* Tendon profile entered with CGS heights: reversed parabolas, simple parabolas at anchorages,
  **flat top over the support width**; longitudinal-section drawing with live preview
* Prestress losses: friction (EC2 and ACI conventions kept explicit), anchor set (including short
  tendons and stressing from both ends), elongation, elastic shortening, long-term losses
  (lump sum or EN 1992-1-1 Eq. 5.46 with relaxation)
* Equivalent (balancing) loads, primary and secondary (hyperstatic) moments, live-load pattern envelope
* Fibre stresses at transfer, service and sustained loading; stressing limits and stress checks to
  ACI 318-19 and EN 1992-1-1:2004; ULS demand including 1.0·M2
* Self-contained HTML report with built-in user manual, theory manual and verification results
* Verification suite: 15 cases (closed-form solutions, independent hand calculations, internal
  consistency checks), all passing

### Limitations of this preview

* **All code values are flagged "unverified"** - they have not yet been checked against the
  licensed code texts (see the Code value register in the user manual).
* Not yet implemented: flexural / shear / punching capacity, deflection, crack width, anchorage
  zones, cantilevers, multiple tendons, plan curvature, stress checks at support faces.
* Results must be reviewed by a qualified engineer.
