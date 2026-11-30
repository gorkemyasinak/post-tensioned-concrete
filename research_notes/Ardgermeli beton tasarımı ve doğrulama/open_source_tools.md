# Open-source and free tools for designing / verifying post-tensioned (PT) and prestressed concrete calculations

Research date: 2026-11-30. Method notes: PyPI JSON API and wheel downloads (source code inspected directly), GitHub web pages and GitHub repository search (via web fetch), web search. The `gh api` route was blocked in this session (GitHub API access not enabled), so GitHub "last commit" dates come from the GitHub web UI/search ("updated N days ago") or from PyPI release dates. Several documentation hosts could not be reached from this session (robbievanleeuwen.github.io, openseespydoc.readthedocs.io, the code_aster GitLab docs mirror, ericca.uqtr.ca, www-mdp.eng.cam.ac.uk); claims from those sites rely on search-result snippets only and are flagged.

Legend: **OSS** = open-source licence; **Free-closed** = free to use but source not open; **Commercial** = paid.

## Python section-analysis and calculation libraries (concreteproperties, sectionproperties, structuralcodes, handcalcs/forallpeople, efficalc, PyCBA, PyNite, anastruct)

### Takeaway
The most directly PT-useful Python tools are **concreteproperties** (prestressed section stresses, cracking moment, moment-curvature, ultimate capacity with a strand prestress stress you supply — it does not compute losses), **PyCBA** (as of v1.0.x a dedicated post-tensioning equivalent-load preprocessor that yields balanced and secondary/parasitic moments for continuous beams), and **structuralcodes** (EC2 2004/2023 and MC2010 creep/shrinkage functions, EC2 prestressed-shear terms and an `InitialStrain` constitutive-law wrapper for prestrained tendons in fibre/Marin section integration). None of the Python libraries found compute friction/wobble/anchor-set losses out of the box.

### Cited Findings

**Summary table (versions/dates verified on PyPI on 2026-11-30)**

| Tool | Status | Licence | Language | Latest release (PyPI) | PT-relevant capability |
|---|---|---|---|---|---|
| concreteproperties (robbievanleeuwen/concrete-properties) | OSS | MIT | Python | 0.8.0, 2026-07-06 | `PrestressedSection`: uncracked/cracked/service/ultimate stresses, cracking moment, moment-curvature, ultimate bending; strands carry a user-given `prestress_stress` |
| sectionproperties | OSS | MIT | Python | 3.10.2, 2026-01-24 | Gross/transformed section properties (A, I, centroid, kern) for arbitrary sections; geometry engine used by concreteproperties |
| structuralcodes (fib-international) | OSS | Apache-2.0 | Python | 0.7.3, 2026-10-29 | EC2 2004 / EC2 2023 / MC2010 (+ mc2020 stub) material laws, creep & shrinkage, EC2 shear incl. prestress terms, fibre & Marin section integrators, `InitialStrain` law |
| PyCBA (ccaprani/pycba) | OSS | AGPL-3.0-or-later | Python | 1.0.2, 2026-09-15 | Continuous beam analysis + `pycba.prestress` PT equivalent-load preprocessor (Parabola, CompoundParabola, Harp, DoubleHarp profiles) |
| handcalcs (connorferster) | OSS | Apache-2.0 | Python/Jupyter | 2.0.1, 2026-11-27 | Renders Python calc code as LaTeX hand-calc (transparent loss / stress calcs) |
| forallpeople (connorferster) | OSS | Apache-2.0 | Python | 4.0.0, 2026-11-18 | SI/US units-aware arithmetic for calcs |
| efficalc (youandvern) | OSS | MIT | Python | 1.2.7, 2024-12-06 (no release in ~2 years) | Report-style calculation documents |
| PyNiteFEA (JWock82/Pynite) | OSS | MIT | Python | 3.2.1, 2026-10-29 | General 3D frame/plate FEM; no prestress-specific code found |
| anastruct (ritchie46/anaStruct) | OSS | GPL-3.0-or-later | Python (+compiled) | 1.7.1, 2026-10-31 | 2D frame FEM; no prestress-specific code found |
| openseespy | OSS-ish (see licence notes) | UC Regents licence (LICENSE.md) | Python wrapper of C++ | 3.8.0.0, 2026-03-18 | See FEM section |

Sources for table metadata: [PyPI concreteproperties](https://pypi.org/project/concreteproperties/), [PyPI sectionproperties](https://pypi.org/project/sectionproperties/), [PyPI structuralcodes](https://pypi.org/project/structuralcodes/), [PyPI PyCBA](https://pypi.org/project/PyCBA/), [PyPI handcalcs](https://pypi.org/project/handcalcs/), [PyPI forallpeople](https://pypi.org/project/forallpeople/), [PyPI efficalc](https://pypi.org/project/efficalc/), [PyPI PyNiteFEA](https://pypi.org/project/PyNiteFEA/), [PyPI anastruct](https://pypi.org/project/anastruct/), [PyPI openseespy](https://pypi.org/project/openseespy/).

**concreteproperties**
- `PrestressedSection` requires sections symmetric about the vertical (y) axis, with flexure only about the x axis; meshed reinforcement geometries are not permitted — [docs: Prestressed Analysis](https://concrete-properties.readthedocs.io/en/latest/user_guide/prestressed_analysis.html); confirmed in source (`"PrestressedSection must be symmetric about y-axis."`) — [source module](https://concrete-properties.readthedocs.io/en/latest/_modules/concreteproperties/prestressed_section.html)
- Methods in v0.8.0 source: `calculate_cracked_properties`, `calculate_cracking_moment`, `moment_curvature_analysis`, `ultimate_bending_capacity`, `calculate_uncracked_stress`, `calculate_cracked_stress`, `calculate_service_stress`, `calculate_ultimate_stress`; `moment_interaction_diagram` and `biaxial_bending_diagram` are stubs (not implemented for prestressed sections) — [docs](https://concrete-properties.readthedocs.io/en/latest/gen/concreteproperties.prestressed_section.PrestressedSection.html) and inspection of the 0.8.0 wheel from [PyPI](https://pypi.org/project/concreteproperties/)
- Prestress is entered via `SteelStrand(prestress_stress=...)` with a `StrandProfile`/`StrandHardening` stress-strain law; the internal axial force and moment from the strands are included automatically in all analyses; external loads (e.g. self-weight) enter cracked analysis via `m_ext`/`n_ext` — [docs](https://concrete-properties.readthedocs.io/en/latest/user_guide/prestressed_analysis.html), [worked example (C50/60 hollow box with strands)](https://concrete-properties.readthedocs.io/en/latest/examples/prestressed_section.html)
- Built-in design-code modules are AS 3600 and NZS 3101 only (`design_codes/as3600.py`, `nzs3101.py`) — inspection of 0.8.0 wheel, [PyPI](https://pypi.org/project/concreteproperties/)
- Repository: https://github.com/robbievanleeuwen/concrete-properties (MIT) — [PyPI](https://pypi.org/project/concreteproperties/)

**structuralcodes (fib)**
- Repo https://github.com/fib-international/structuralcodes, Apache-2.0, described as "A Python library for structural engineering calculations", ~195 commits — [GitHub](https://github.com/fib-international/structuralcodes)
- Two section integrators: fibre integrator and Marin (moment-of-area) integrator; `BeamSectionCalculator` defaults to Marin — [docs: section integrators](https://fib-international.github.io/structuralcodes/theory/section_integrator.html), [API](https://fib-international.github.io/structuralcodes/api/sections/section_calculator.html)
- v0.7.3 code tree: `codes/ec2_2004` (creep & shrinkage, material properties, crack control §7.3, restraint cracking, shear), `codes/ec2_2023` (Annex B time-dependent, §5 materials, §9 SLS incl. crack width & `Ec_eff`), `codes/mc2010` (creep & shrinkage, shear, punching, torsion, interface, bond), `codes/mc2020` (stub) — inspection of the 0.7.3 wheel from [PyPI](https://pypi.org/project/structuralcodes/)
- `materials/constitutive_laws/_initial_strain.py` defines `InitialStrain`, "a wrapper for another constitutive law that assigns an initial strain" — the mechanism to model a bonded tendon's prestrain in section analysis — 0.7.3 wheel, [PyPI](https://pypi.org/project/structuralcodes/)
- EC2 2004 `shear.py` includes average prestress σcp, the limit on σcp/fcd, relative anchorage/transmission length for pretensioned steel (Eq. 8.18) and shear resistance of uncracked prestressed elements — 0.7.3 wheel, [PyPI](https://pypi.org/project/structuralcodes/)
- No functions for prestressing-steel relaxation or friction/wobble losses were found in the 0.7.3 source (grep for "relax", "tendon" returned none in code modules) — 0.7.3 wheel, [PyPI](https://pypi.org/project/structuralcodes/)

**PyCBA**
- Self-described "focused, dependable 1-D continuous-beam engine built on the matrix (direct) stiffness method"; supports, hinges, Timoshenko/non-prismatic/Winkler elements, imposed-curvature loads (creep, shrinkage, thermal), influence lines/envelopes, AASHTO HL-93 and Eurocode LM1 vehicles; README lists "A post-tensioning preprocessor for prestress" — [GitHub ccaprani/pycba](https://github.com/ccaprani/pycba), [README raw](https://raw.githubusercontent.com/ccaprani/pycba/main/README.md)
- `pycba/prestress.py` (v1.0.2): "turns a draped post-tensioning tendon into the equivalent ('balanced') loads the tendon exerts on the concrete"; profiles mirror the RAPT / PT Designer library (12 profile types) citing the PT Designer Theory Manual Ch. 5–6; parabolic segment → w = F·e''; kink → P = F·Δe'; end anchorage eccentricity → M = F·e; analysis gives M_bal and "the secondary (parasitic) moment is M₂ = M_bal − F·e"; `equivalent_loads(model, force, profiles)` uses the constant-force method (one effective F per span) — inspection of v1.0.2 wheel from [PyPI](https://pypi.org/project/PyCBA/)
- Licence AGPL-3.0: usable commercially, but software that incorporates it or is offered as a network service must also be AGPL — [GitHub](https://github.com/ccaprani/pycba)

**handcalcs / forallpeople / efficalc, PyNite, anastruct**
- handcalcs and forallpeople are maintained by Connor Ferster, Apache licence, docs at handcalcs.structuralpython.com / forallpeople.structuralpython.com; both had releases in Nov 2026 — [PyPI handcalcs](https://pypi.org/project/handcalcs/), [PyPI forallpeople](https://pypi.org/project/forallpeople/)
- efficalc last release 2024-12-06, MIT, docs at youandvern.github.io/efficalc — [PyPI efficalc](https://pypi.org/project/efficalc/)
- A grep of the PyNiteFEA 3.2.1 and anastruct 1.7.1 wheels found no "prestress"/"tendon" code — [PyPI PyNiteFEA](https://pypi.org/project/PyNiteFEA/), [PyPI anastruct](https://pypi.org/project/anastruct/)

### Inferences
- A practical cross-check chain for PT beams/slab strips: compute effective force P(x) by hand (handcalcs) → PyCBA `equivalent_loads` for balanced moments and secondary moments M₂ → concreteproperties `PrestressedSection` for service stresses, Mcr and ultimate capacity (with P_eff given as `prestress_stress`) → structuralcodes for EC2/MC2010 creep/shrinkage coefficients feeding long-term losses.
- PyNite/anastruct can still serve PT checks by applying load-balancing equivalent loads manually (as for any frame program).
- concreteproperties' y-axis-symmetry requirement excludes asymmetric slab sections (e.g., edge beams with one-sided flange) from `PrestressedSection`.

### Gaps
- GitHub last-commit dates for these repos could not be obtained via the GitHub API (blocked); PyPI release dates are used instead as activity proxies.
- structuralcodes is not confirmed to have a ready-made "prestressed section" class; tendons appear to require the `InitialStrain` wrapper (inferred from source, not from a documented example).
- sectionproperties licence/role taken from PyPI only; its GitHub (robbievanleeuwen/section-properties) was not separately fetched.

## FEM frameworks with prestress / tendon modelling (OpenSees/OpenSeesPy, Code_Aster, CalculiX, FreeCAD FEM, Kratos, FEniCS; commercial ATENA/DIANA)

### Takeaway
**Code_Aster** (GPL, EDF) is the only verified open-source FEM with dedicated post-tensioning operators (DEFI_CABLE_BP → AFFE_CHAR_MECA/RELA_CINE_BP → CALC_PRECONT) that compute tendon tension profiles with losses per French BPEL 91 or ETC-C, and it ships documented validation tests (ZZZZ111, SSNV137, SSNV164, SSNV229). **OpenSees/OpenSeesPy** models prestress generically (InitStrainMaterial on truss/fibre tendons) and has a research 3D prestressed-beam element, but no loss routines; its licence is not OSI-standard.

### Cited Findings

**Code_Aster**
- Prestressing workflow uses three dedicated commands: DEFI_CABLE_BP (cable geometry and tension), AFFE_CHAR_MECA with RELA_CINE_BP (kinematic coupling / load), and CALC_PRECONT (macro that tensions the cables in the concrete using the `cable_precont` concept); STAT_NON_LINE loading via RELA_CINE_BP with SIGM_BPEL='OUI' — [code_aster R7.01.02 "Prestress cable modeling" (EN)](https://docaster-en-codeaster-doc-4113bb35b8213385c636b94f1536856d7f617.gitlab.io/manuals/man_r/r7/r7.01.02/index.html), [CALC_PRECONT section](https://docaster-en-codeaster-doc-4113bb35b8213385c636b94f1536856d7f617.gitlab.io/manuals/man_r/r7/r7.01.02/La_macro-commande_CALC_PRECONT.html) (search-snippet only; host unreachable from this session)
- DEFI_CABLE_BP determines the tension profile according to BPEL 91 or ETC-C — [U4.42.04 DEFI_CABLE_BP (FR, v14.6 mirror)](https://ericca.uqtr.ca/fr14.6/man_u/u4/u4.42.04.pdf) (search-snippet only)
- CALC_PRECONT keywords include CABLE_BP, CABLE_BP_INACTIF, ETAT_INIT, METHODE (NEWTON default or IMPLEX), PRECISION (default 1.0E-6); for non-simultaneous (staged) tensioning at least as many DEFI_CABLE_BP calls as loading steps are needed — [U4.42.05 CALC_PRECONT (FR)](https://ericca.uqtr.ca/fr14.4/man_u/u4/u4.42.05.pdf) (search-snippet only)
- Element compatibility: current R7.01.02 says operators work with solid elements and plate elements (DKT, Q4GG); an older v7.4 validation page says CALC_PRECONT was not compatible with plates — version-dependent — [R7.01.02 EN](https://docaster-en-codeaster-doc-4113bb35b8213385c636b94f1536856d7f617.gitlab.io/manuals/man_r/r7/r7.01.02/index.html); [older V-doc (Cambridge mirror)](https://www-mdp.eng.cam.ac.uk/web/CD/engapps/aster_docs/VDocs-HTML/V604164a/V604164a.pdf.html)
- Validation cases (useful as open, reproducible PT benchmarks):
  - ZZZZ111 — validates DEFI_CABLE_BP tension profiles under BPEL rules including losses from cable–concrete friction, anchorage recoil (draw-in), concrete shrinkage and creep, and steel relaxation — [V1.01.111 ZZZZ111 (EN)](https://docaster-en-codeaster-doc-4113bb35b8213385c636b94f1536856d7f617.gitlab.io/manuals/man_v/v1/v1.01.111/index.html), [FR mirror v14.4](https://ericca.uqtr.ca/fr14.4/man_v/v1/v1.01.111.pdf)
  - SSNV137 — equilibrium state of a prestressed concrete structure (3D elements + cable elements) vs analytical reference — [V6.04.137 (Cambridge mirror)](https://www-mdp.eng.cam.ac.uk/web/CD/engapps/aster_docs/VDocs-HTML/V604137a/V604137a.pdf.html)
  - SSNV164 — staged (successive-phase) cable tensioning, compared with CASTEM 2000 — [V6.04.164 (Cambridge mirror)](https://www-mdp.eng.cam.ac.uk/web/CD/engapps/aster_docs/VDocs-HTML/V604164a/V604164a.pdf.html)
  - SSNV229 — validation of ETCC formulas in DEFI_CABLE_BP and cable breakage/re-anchoring — [V6.04.229 (EN)](https://docaster-en-codeaster-doc-4113bb35b8213385c636b94f1536856d7f617.gitlab.io/manuals/man_v/v6/v6.04.229/index.html)
- Licence and status: open source under GNU GPL since 2001; 17.4 named as latest stable version in a CSMA 2026 paper — [CSMA 2026 paper](https://csma2026.sciencesconf.org/689811/document); conda-forge hosts 17.x builds — [conda-forge code-aster](https://anaconda.org/conda-forge/code-aster/files/manage?page=2); Docker image `simvia/code_aster` — [Docker Hub](https://hub.docker.com/r/simvia/code_aster)

**OpenSees / OpenSeesPy**
- `InitStrainMaterial` (uniaxial; wraps another material and applies an initial strain; the stress is computed from the wrapped material) — [OpenSees wiki: Initial Strain Material](https://opensees.berkeley.edu/wiki/index.php/Initial_Strain_Material), [OpenSeesPy doc](https://openseespydoc.readthedocs.io/en/latest/src/InitStrainMaterial.html); ND version `InitStrainNDMaterial` also exists — [OpenSeesPy doc](https://openseespydoc.readthedocs.io/en/stable/src/InitStrainNDMaterial.html)
- Research: Parente, Addessi & Spacone, 3D prestressed concrete beam element implemented in OpenSees, tendons as separate trusses with a bond relationship to the RC beam (mixed formulation) — [Engineering Structures 2023 paper PDF](https://ricerca.unich.it/retrieve/04ea7eb9-80e1-4012-9f31-e91f407c8f12/1-s2.0-S0141029623009161-main.pdf)
- Licence: copyright The Regents of the University of California; free for educational, research and non-profit non-commercial use; selling software containing OpenSees source requires a UC Berkeley licence — [OpenSees docs: licence](https://openseesdocumentation.readthedocs.io/en/latest/developer/license.html); forum posts report an Aug-2022 change requiring a commercial licence when earning revenue from OpenSees use, which other posters dispute — [OpenSees forum thread](https://opensees.berkeley.edu/community/viewtopic.php?p=123878); see also [STAIRlab licence page](https://stairlab.github.io/opensees-gallery/docs/about/license)
- openseespy 3.8.0.0 on PyPI, released 2026-03-18; repository https://github.com/zhuminjie/openseespy — [PyPI](https://pypi.org/project/openseespy/)

**Commercial FEM alternatives (not open source)**
- DIANA can be scripted via Python for post-tensioned beams (Norwegian Public Roads Administration thesis) — [vegvesen.brage thesis](https://vegvesen.brage.unit.no/vegvesen-xmlui/handle/11250/3103624)
- LUSAS has dedicated post-tensioning features — [LUSAS post-tensioning](https://lusas.com/products/information/post-tensioning.html)
- CSI (SAFE/ETABS/SAP2000/CSiBridge) tendon modelling and loss types (friction wobble/curvature, anchorage slip, elastic shortening, creep, shrinkage, relaxation) — [CSI wiki: Modeling different types of tendons](https://web.wiki.csiamerica.com/wiki/spaces/kb/pages/1999718), [CSI Tendon FAQ](https://web.wiki.csiamerica.com/wiki/spaces/kb/pages/2001479/Tendon+FAQ)
- Autodesk Robot has prestress/tendon help topics — [Robot help](https://help.autodesk.com/cloudhelp/2015/ENU/Robot/files/GUID-873DDBFA-190B-400A-AAA9-3644EA4ED50B.htm)

### Inferences
- For a code-independent FEM cross-check of tendon force profiles with friction and draw-in, Code_Aster with ZZZZ111 as a template is the strongest free option; its loss formulae are French (BPEL 91 / ETC-C, the nuclear containment code), so results compare well with EC2 friction (μ, k) and wedge-draw-in but long-term losses will follow BPEL/ETC-C formulae, not EC2/ACI.
- In OpenSees, a bonded PT tendon is typically modelled as a truss/fibre with `InitStrainMaterial(Steel02 or elastic, ε0 = P_eff/(Ep·Ap))`; friction and long-term losses must be computed outside and entered as varying initial strain along the tendon.

### Gaps
- CalculiX, FreeCAD FEM, Kratos Multiphysics and FEniCS were not verified in this session (no fetched source); I found no evidence of dedicated PT/tendon-loss features in any of them. They could only model prestress generically (initial stress/strain, thermal analogy). This was not confirmed from documentation.
- OpenSees `InitStressMaterial`, Steel02's optional initial-stress parameter (`sigInit`) and `corotTruss` tendon usage could not be confirmed because openseespydoc.readthedocs.io was unreachable. Verify them in the OpenSeesPy docs before citing.
- ATENA (Červenka) and DIANA are commercial; their prestress features were not researched further.
- The detailed DEFI_CABLE_BP keyword list (TENSION_INIT, RECUL_ANCRAGE, TYPE_ANCRAGE, FROT_COURB/FROT_LINE, RELAX_1000, BPEL_ACIER/ETCC_ACIER material blocks) could not be confirmed. The manual hosts were unreachable, so these names come from prior knowledge only and need checking against U4.42.04.

## Bridge-specific tools (WSDOT/TxDOT BridgeLink PGSuper/PGSplice, OpenBrIM, XBeam Rate)

### Takeaway
**PGSuper/PGSplice** (WSDOT + TxDOT, C++, Alternate Route Open Source License) is the most complete open-source code-check tool for prestressed girders. PGSplice adds multi-span, continuous, post-tensioned spliced girders under AASHTO LRFD. The repository is actively maintained, with a push about 3 days before 2026-11-30. OpenBrIM is free but cloud-hosted and closed. Its PT features were not confirmed.

### Cited Findings
- GitHub **WSDOT/PGSuper**: "BridgeLink PGSuper/PGSplice prestressed girder and post-tensioned spliced girder design, analysis, and load rating", C++, 12 stars, about 2,132 commits, Alternate Route Open Source License; jointly developed by the Washington State and Texas DOTs. The README says they cover "design, analysis, and load rating of pretensioned and post-tensioned spliced concrete bridge girders". [GitHub WSDOT/PGSuper](https://github.com/WSDOT/PGSuper)
- GitHub search showed WSDOT/PGSuper "updated 3 days ago" as of 2026-11-30, so it is actively maintained. [GitHub search "post-tensioned"](https://github.com/search?q=post-tensioned&type=repositories)
- BridgeLink is the open-source application framework. PGSuper and PGSplice are plug-ins, and the main difference is that PGSplice models multi-span continuous post-tensioned spliced girders. Building from source requires the WBFL (Washington Bridge Foundation Libraries). A separate BEToolbox repository exists. [WSDOT: More about BridgeLink](https://wsdot.wa.gov/eesc/bridge/software/Documentation/BridgeLink/1.0/more_about_bridgelink.html), [BridgeLink open source page](https://wsdot.wa.gov/eesc/bridge/software/documentation/BridgeLink/1.0/opensource.html), [GitHub WSDOT/BridgeLink](https://www.github.com/WSDOT/BridgeLink), [GitHub WSDOT/BEToolbox](https://www.github.com/WSDOT/BEToolbox)
- WSDOT says the license gives users access to the source code so they can check how each calculation is performed. Installers are distributed from the WSDOT bridge software site. [WSDOT bridge software tools & downloads](https://wsdot.wa.gov/engineering-standards/design-topics/bridge-software-tools-downloads), [WSDOT software index](https://wsdot.wa.gov/eesc/bridge/software/index.cfm)
- Version conflict: one search summary cited WSDOT listing 8.0.6 (July 2024), while a TxDOT support document refers to BridgeLink 8.0.7. [WSDOT downloads](https://wsdot.wa.gov/engineering-standards/design-topics/bridge-software-tools-downloads); [TxDOT support PGSuper PDF](https://ftp.dot.state.tx.us/pub/txdot-info/isd/txdotapps/support/support_pgsuper.pdf)
- PGSplice documentation: [WSDOT PGSplice 3.0 docs](https://wsdot.wa.gov/eesc/bridge/software/Documentation/PGSplice/3.0)
- OpenBrIM is described as a "community driven, free, open, on-cloud information modeling system" for bridges, using an XML-based parametric object library of about 30 FHWA standard components. [FHWA-sponsored OpenBrIM report](https://rosap.ntl.bts.gov/view/dot/42890). An industry article describes it as browser-based software with 3D modelling, FEA, AASHTO code check, CAD/quantities, load rating and monitoring. [STRUCTURE magazine article](https://structuremag.org/?p=25412)

### Inferences
- For US/AASHTO projects, PGSplice is the most directly relevant free verification tool for spliced PT girders, covering losses, staged construction and stress checks. Its source is open, so you can audit the formulas, but it is AASHTO-only and not a building PT-slab tool.

### Gaps
- XBeam Rate (WSDOT cross-beam rating; possibly with PT capability) was not verified this session.
- PGSplice's exact loss methods (AASHTO refined, time-step) were not extracted from its documentation.
- The latest BridgeLink release number and date are unresolved (8.0.6 vs 8.0.7).
- OpenBrIM's tendon or PT capability was not confirmed, and it is a hosted service, not open-source code.

## Spreadsheets, calculators and smaller GitHub repos (search: "post-tensioned", "prestressed concrete")

### Takeaway
GitHub has many small, mostly zero-star student or personal repos for prestressed girders and PT sections. Some are active in 2026, but none has a licence or community large enough to treat as a trusted verification reference. Use them as code to read, not as references. I found no widely used open-source PT tendon friction-loss calculator.

### Cited Findings
- GitHub repository search for "post-tensioned" returned 49 results (2026-11-30). Relevant ones [GitHub search](https://github.com/search?q=post-tensioned&type=repositories):
  - `irakliamb/concrete-section-analysis`: "Nonlinear cross-section analysis tool for post-tensioned concrete elements" (updated Apr 10).
  - `acaballeroj/pt-slab-optimizer`: PT slab design optimisation prototype in Python + cvxpy (updated Jul 25, 2025).
  - `marsenal1996-sys/PT-Library-V01`: "Post-tensioned structural engineering automation suite" (updated about 2 days ago).
  - `Ranvirkgpian/Post-tensioned-prestressed-concrete-I-girder` (Python, no description).
- GitHub search for "prestressed concrete" (24 results, sorted by update) [GitHub search](https://github.com/search?q=prestressed+concrete&type=repositories&s=updated):
  - `yoesroes/prestress_design`: "Standalone Python library for prestressed concrete bridge girder analysis, serviceability, and strength design" (updated Oct 6).
  - `taufiqrochman15101972/prestress-calc`: TypeScript PT I-girder bridge design per ACI 318, SNI 2847 and AASHTO LRFD (updated Jun 23).
  - `bilalakkaya/AASHTO-PC-Girder-Design-Tool` (Python, ACI 318/AASHTO).
  - `andreyaraujoo/prestressed_concrete`: MATLAB course samples.
  - `randomcrit2020/r2k-rs`: Rust MCFT sectional analysis, Response-2000-like.
  - `PhamVu1505/Midas-Transverse-Boxgirder`: Python MCT generator for Midas/Civil, for PSC box-girder transverse analysis.
- All the repos listed show 0–1 stars. [GitHub searches above](https://github.com/search?q=prestressed+concrete&type=repositories&s=updated)
- ADAPT technical note T9-04 on stress losses (ACI-style long-term loss approach, Kes = 0.5 for sequentially stressed post-tensioned tendons) is available via third-party uploads. [Scribd copy](https://www.scribd.com/doc/229174877/ADAPT-T904-Stress-Losses)
- The PT Designer (S.K. Ghosh Associates) Theory Manual is freely downloadable and is cited in PyCBA as the source of the 12 standard tendon profile types and equivalent-load formulas. [PT Designer Theory Manual](https://secure.skghoshassociates.com/product/PT/download/TheoryManual.pdf) (URL taken from the `pycba/prestress.py` docstring, [PyPI PyCBA](https://pypi.org/project/PyCBA/))

### Inferences
- If these repos are used, their licences need individual checks (many show no licence). Their results should only be accepted after reproducing a textbook example.
- `r2k-rs` (MCFT) may be useful for checking shear in prestressed members against Response-2000-type results, but this is unverified.

### Gaps
- Licences of the small repos were not checked (GitHub API blocked).
- CivilWeb and other free PT slab spreadsheets were not verified this session. CivilWeb spreadsheets are generally paid, so they are not open.
- Response-2000 (free-closed, University of Toronto, supports prestressed sections) was not verified this session.
- No search was done in Julia or JS ecosystems beyond the GitHub hits above.

## Open validation suites and verification manuals usable for reproducing PT hand calcs

### Takeaway
The best open, reproducible PT benchmarks found are the **Code_Aster validation manuals**: ZZZZ111 for tendon losses under BPEL, SSNV137 for prestressed equilibrium against an analytical solution, SSNV164 for staged tensioning against CASTEM, and SSNV229 for ETC-C losses and cable breakage. The concreteproperties prestressed example and PyCBA's PT preprocessor docstrings give small reproducible section-level and continuous-beam checks.

### Cited Findings
- Code_Aster ZZZZ111, SSNV137, SSNV164 and SSNV229 (details and links in the FEM section above). [ZZZZ111](https://docaster-en-codeaster-doc-4113bb35b8213385c636b94f1536856d7f617.gitlab.io/manuals/man_v/v1/v1.01.111/index.html), [SSNV229](https://docaster-en-codeaster-doc-4113bb35b8213385c636b94f1536856d7f617.gitlab.io/manuals/man_v/v6/v6.04.229/index.html), [SSNV137](https://www-mdp.eng.cam.ac.uk/web/CD/engapps/aster_docs/VDocs-HTML/V604137a/V604137a.pdf.html), [SSNV164](https://www-mdp.eng.cam.ac.uk/web/CD/engapps/aster_docs/VDocs-HTML/V604164a/V604164a.pdf.html)
- The concreteproperties prestressed example is a C50/60 hollow box with strands, with separate service and ultimate material profiles. [Prestressed Sections example](https://concrete-properties.readthedocs.io/en/latest/examples/prestressed_section.html)
- PyCBA prestress module docstring: for a simply supported span with sag *a*, w = −8Fa/L² (upward) and midspan moment −Fa. This is a hand-checkable closed form. [PyPI PyCBA 1.0.2](https://pypi.org/project/PyCBA/)

### Inferences
- A layered verification strategy is possible: (1) closed-form load balancing (PyCBA docstring formulas or PT Designer manual), (2) section stresses and capacity (concreteproperties), (3) tendon force profile with friction and draw-in, checked against a Code_Aster DEFI_CABLE_BP run using the same μ, wobble and draw-in inputs.

### Gaps
- Free vendor verification manuals (CSI SAFE/ETABS verification examples, RAM Concept, ADAPT-PT/RC) were not located or confirmed downloadable this session. Only CSI wiki pages and an ADAPT tech note on Scribd were found.
- Geometry and reference numbers inside the Code_Aster validation cases could not be extracted because the documentation hosts were unreachable. The case PDFs or HTML need to be opened directly, which requires allowing docaster GitLab pages, ericca.uqtr.ca or www-mdp.eng.cam.ac.uk in the session network settings.
