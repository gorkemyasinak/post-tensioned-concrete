# Changelog

One section per released version (`## vX.Y.Z`). The section of the version in
`pyproject.toml` becomes the GitHub release notes automatically.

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
