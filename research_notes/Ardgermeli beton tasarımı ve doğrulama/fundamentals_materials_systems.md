# Post-Tensioned Concrete: Fundamentals, Materials, Hardware Systems and Core Analysis Concepts

> Method note for the report writer: In this session, WebFetch could not reach several key hosts (engr.psu.edu, risa.com, structuremag.org; DNS blocked by the session's network policy). Findings below come from web-search result extracts of the cited documents, not from full-text reads. Standard textbook equations that no fetched source confirmed are kept under **Inferences** and tagged **[textbook relation, not source-verified this session]**. They are standard mechanics (Lin & Burns, Naaman, Nawy, Collins & Mitchell, Gilbert & Mickleborough), but the writer should treat any exact code-clause numbers tagged this way as needing a check against the code text.

## 1. Systems: pre-tensioning vs post-tensioning; bonded vs unbonded; external tendons

### Takeaway
In pre-tensioning, strands are stressed against abutments before the concrete is cast, and force transfers by bond (precast plants). In post-tensioning, tendons in ducts or sheaths are stressed against the hardened concrete and locked off with anchorages. Bonded PT (multistrand in grouted ducts) is the high-capacity choice for bridges, transfer girders and beams. Unbonded PT (greased, plastic-sheathed monostrand) dominates building slabs in North America, and current PTI M10.2 requires it to be encapsulated in all ACI 318 applications.

### Cited Findings
- In unbonded internal monostrand systems, the tendons are not rigidly bonded to the concrete. Benefits: low induced stress range, less fretting fatigue, easy monitoring of stressing force, and the strands can be re-stressed or replaced. — [DYWIDAG – Internal unbonded PT system using monostrand](https://dywidag.com/products/internal-unbonded-post-tensioning-system-using-monostrand)
- PTI M10.2-00 Addendum No. 3 required unbonded tendons in *all* applications governed by ACI 318 to be encapsulated, not only those in corrosive environments. The 2024 public-review draft of M10.2 repeats this. — [PTI M10.2-24 public-review draft](https://post-tensioning.org/Portals/13/Files/PDFs/Education/Public_Review/2024/M10.2-24-for%20public%20review.pdf); [Krauser, "Challenges of the PT Industry", PTI Journal 2015](https://www.post-tensioning.org/Portals/13/Files/PDFs/Publications/Reprints/2015%20August/Krauser-Challenges%20of%20the%20PT%20Industry.pdf)
- In 2002 the US industry chose to require encapsulated PT systems for corrosive environments. Sealing sheathing with tape "may be adequate in a laboratory situation but in the field, a seal is virtually impossible to achieve with tape." — [STRUCTURE, Crigler, "Post-Tension Revisited"](https://www.structuremag.org/wp-content/uploads/2014/09/D-Product_Watch_Crigler_Post_Tension_Revisit1.pdf)
- Bonded multistrand systems are used in civil structures, transfer beams and slabs. In large members (beams, transfer girders) they allow longer spans, higher load capacity and smaller deflections. The grouted duct gives continuous bond and corrosion protection. — [PTI EDC-130 "PT Systems" course notes](https://www.post-tensioning.org/Portals/13/Files/PDFs/Education/140204-2-PTI%20EDC-130-PT%20Systems-40.pdf); [Bentley RAM Concept Help – About PT systems](https://DOCS.BENTLEY.COM/LiveContent/web/RAM%20Concept%20Help-v17/en/GUID-9FC586C7-E1A5-4861-BB13-5FC082FCCA73.html)
- Grout quality is the main durability risk in bonded systems. Chloride-contaminated grouts and segregated "non-bleed" thixotropic grouts have been linked to tendon corrosion (Florida bridge experience). — [FDOT report BC354-73](https://www.fdot.gov/docs/default-source/content-docs/structures/structuresresearchcenter/final-reports/BC354_73.pdf)
- European monostrand ETAs describe the PE sheathing of a monostrand with a 1.5 mm wall thickness. — [VSL ETA-13/0978 VSLab-S system](https://vsl.com/wp-content/uploads/2022/08/VSL_ETA-13-0978_VSLab-S-System-EN.pdf)

### Inferences
- **[textbook relation, not source-verified this session]** Pre-tensioning: straight or harped/deflected strands, transfer by bond over a transfer length of about 50–60 strand diameters, used in plant-made hollow-core, double-tees and bridge girders. Post-tensioning: on site, curved profiles possible, continuity across supports, used for in-situ slabs, beams, bridges (cantilever and incremental launching), tanks, silos and containment structures.
- **Bonded vs unbonded trade-offs [textbook]:**
  - Bonded: higher ultimate tendon stress (strain compatibility, f_ps close to f_py), better crack distribution, local damage stays local, and no full loss of prestress if a tendon is cut. Costs: grouting operations, sensitivity to grout voids, larger duct, and greater thickness needed in thin slabs.
  - Unbonded monostrand: thin slabs (strand diameter plus sheath about 15–17 mm OD), fast placement, low friction (μ ≈ 0.05–0.07), and no grouting. Costs: lower f_ps at ULS (member-dependent), reliance on anchorages for the life of the structure, and loss of the tendon if cut during later penetrations.
  - Europe and Australia commonly use flat-duct bonded slab systems (3–5 strands in a flat oval duct) as well as monostrand.
- **External tendons [textbook]:** placed outside the concrete section (box-girder voids, strengthening). They deviate at deviators and anchor at diaphragms, usually in HDPE ducts with grout, wax or grease. They are inspectable and replaceable and suit strengthening. Drawbacks: second-order eccentricity loss between deviators, lower f_ps at ULS (treated as unbonded), and deviator and anchor block detailing.

### Gaps
- No fetched source gave a side-by-side numerical comparison (costs, f_ps values) of bonded vs unbonded systems, nor details from the fib bulletins on external PT. The fib bulletins (e.g., fib Bulletin 33 on unbonded/external tendons, Bulletin 75 on polymer ducts) were not retrieved.

## 2. Materials: strand, bars, wire, concrete at transfer, ducts, grout, anchorages, couplers, ETA/EAD

### Takeaway
The standard strand is 7-wire low-relaxation. US Grade 270 (f_pu = 1860 MPa): 12.7 mm (0.5 in) at 98.7 mm² (0.153 in²) and 15.2 mm (0.6 in) at 140 mm² (0.217 in²). European Y1860S7: 15.7 mm at 150 mm² (F_m ≥ 279 kN, F_p0.1 = 246 kN) and 12.9/12.5 mm at 100/93 mm². Grout is governed by PTI M55.1 (US) or EN 445/446/447 (EU). In Europe, complete PT kits are approved through a European Technical Assessment (ETA) issued against EAD 160004-00-0301, which succeeded ETAG 013.

### Cited Findings
**Strand – ASTM A416/A416M (US)**
- Grade 270: 0.500 in (12.7 mm) strand has area 0.153 in² (98.7 mm²) and minimum breaking strength 41,300 lbf (183.7 kN). 0.600 in (15.24 mm) strand has area 0.217 in² (140 mm²) and minimum breaking strength 58,600 lbf (260.7 kN). — [ASTM A416/A416M-15 sample](https://cdn.standards.iteh.ai/samples/92780/ed858860ac2640f9b61feb1515287eae/ASTM-A416-A416M-15.pdf); [ASTM A416/A416M-17 sample](https://cdn.standards.iteh.ai/samples/97047/ceab6f96dc494a78a974f95c071beb09/ASTM-A416-A416M-17.pdf)
- Yield strength (load at 1% extension) must be at least 90% of the specified breaking strength for low-relaxation strand and 85% for stress-relieved strand. So f_py ≥ 0.90 f_pu = 243 ksi (1675 MPa) for low-relaxation strand. — [ASTM A416/A416M-12a sample](https://cdn.standards.iteh.ai/samples/81683/1dfb91aaf8c94202b8175af23c989dec/ASTM-A416-A416M-12a.pdf)
- Low-relaxation strand must show relaxation ≤ 2.5% after 1000 h when loaded initially to 70% of the specified minimum breaking strength, and ≤ 3.5% when loaded to 80%. Low-relaxation is the standard type, and the 2024 edition is titled as a low-relaxation specification. — [ASTM A416/A416M-15 sample](https://cdn.standards.iteh.ai/samples/92780/ed858860ac2640f9b61feb1515287eae/ASTM-A416-A416M-15.pdf); [ASTM A416/A416M-24 sample](https://cdn.standards.iteh.ai/samples/117540/d6fe428ea50e48d2a8769b132061b4a5/ASTM-A416-A416M-24.pdf)

**Strand – EN 10138-3 / prEN 10138-3 (Europe)**
- Y1860S7, 15.7 mm: nominal area 150 mm², mass ≈ 1172 g/m (density 7.81 kg/dm³), minimum breaking force F_m = 279 kN, and 0.1% proof force F_p0.1 = 246 kN (≈ 0.88 F_m; f_p0.1k ≈ 1640 MPa). Maximum F_m,max is 321 kN per Bekaert but 329 kN per voestalpine, so the suppliers disagree. Elongation at maximum load is ≥ 3.5%. Bekaert takes E_p = 195 GPa. Bekaert cites the *draft* prEN 10138-3, because EN 10138 has never been finalised as a harmonised standard. — [Bekaert 7-wire strand data sheet](https://www.bekaert.com/content/dam/corporate/en/products/construction/concrete-reinforcement/pdf/7-wire%20strand_DataSheet.pdf); [voestalpine prestressing 7-wire strands](https://www.voestalpine.com/wiretechnology/en/products/drawn-wire/prestressing-7-wire-strands/); [SEI bare strand data sheet](https://global-sei.com/steel-wire/download/pdf/Bare_strand_r1.pdf)
- EN 1992-1-1 worked example with Y1770 strand (f_pk = 1770 MPa, f_p0.1k = 1520 MPa): σ_p,max = min(0.80 f_pk; 0.90 f_p0.1k) = min(1416; 1368) = 1368 MPa. The 0.90 factor on f_p0.1k is a Nationally Determined Parameter. — [DIN EN 1992-1-1 worked example (DIN)](https://www.din.de/de/mitwirken/normenausschuesse/nabau/veroeffentlichungen/wdc-beuth:din21:134861307/toc-1741420/download); [EN 1992-1-1:2004 text](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1992.1.1.2004.pdf)

**Concrete at transfer**
- EC2: concrete compressive stress at transfer is limited to 0.6 f_ck(t), where f_ck(t) is the characteristic strength when the prestress is applied. Local crushing or splitting at the ends of pre- and post-tensioned members must be avoided. — [EN 1992-1-1:2004 (cl. 5.10.2.2)](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1992.1.1.2004.pdf); [Slideshare BS EN 1992-1-1](https://www.slideshare.net/LeQuyenNguyen2/en1992112004pdf)

**Grout and ducts**
- PTI M55.1 grout classes:
  - Class A and B are job-site mixes. Class C is prepackaged. In neither may aggregates or inert fillers be added.
  - Class D is a special grout that the design engineer approves for a project-specific need, and only Class D may contain fillers.
  - Bleed for prepackaged grouts is tested by the pressure-bleed test (ASTM C1741 at 30 psi, PTI M55.1-12 §4.4.6.2). A vendor reports < 2% bleed on this test (vendor claim).
  - Sources: [PTI M55.1-12 Addendum 1](https://www.post-tensioning.org/Portals/13/Files/Images/Publications/Addenda%20and%20Errata/M55.1-12-Specification%20for%20Grouting%20of%20Post-Tensioned%20Structures-Addendum%201-130617.pdf); [US SPEC NA grout TDS (vendor)](https://www.knowde.com/stores/us-spec/products/us-spec-na-grout)
- European grout standards: EN 447 gives the basic requirements (including wick-induced bleed and dimensional stability), EN 445 the test methods, and EN 446 the grouting procedures. The inclined-tube bleed test (EN 445) limit is quoted as 0.3% of initial grout volume after 3 h (secondary source). — [DIN listing EN 447](https://www.din.de/de/mitwirken/normenausschuesse/nabau/veroeffentlichungen/wdc-beuth:din21:274329353/toc-2738867/download); [IIT Madras MS thesis (Manu K. Mohan)](https://civil.iitm.ac.in/admin/civilcont/MS%20Thesis%20(Manu%20K%20Mohan)%20FullText.pdf); [FIU/VSL grout article](https://cee.fiu.edu/?p=2609)
- Bleed-focused grout testing did not catch segregation in thixotropic grouts, which caused corrosion. — [FDOT BC354-73](https://www.fdot.gov/docs/default-source/content-docs/structures/structuresresearchcenter/final-reports/BC354_73.pdf)

**European approval of PT kits**
- European PT kits (anchorages, couplers, ducts, strand, grout specification, installation rules) are assessed in ETAs under EAD 160004-00-0301 "Post-tensioning kits for prestressing of structures". Recent ETAs are issued under Regulation (EU) 2024/3110, the new CPR. Older ETAs cite EN 447:1996 or EN 447:2007 for grout and EN 446 for grouting procedures. — [VSL ETA-06/0006 v5 (Heijmans copy)](https://www.heijmans.nl/media/documents/2582/ETA_06-0006_v5_TSp6YRK.pdf); [DIBt ETA-05/0202](https://www.dibt.de/pdf_storage/2018/ETA-05!0202(8.03.01-23!18)e.pdf); [DIBt ETA-11/0123](https://www.dibt.de/pdf_storage/2023/ETA-11!0123(8.03.01-2!22)e.pdf); [DIBt ETA-08/0002](https://www.dibt.de/pdf_storage/2018/ETA-08!0002(8.03.01-21!17)e.pdf)

### Inferences
- **Other strand sizes [textbook/EN 10138, not source-verified this session]:**
  - EN Y1860S7 12.5 mm: 93 mm². 12.9 mm: 100 mm². 15.2 mm: 139/140 mm².
  - US 0.6 in strand is also used in Europe as 15.2 mm, 140 mm².
  - E_p ≈ 195 GPa (EC2 3.3.6 allows 195 GPa for strand), or 28,500 ksi ≈ 196.5 GPa (ACI common value).
- **Bars and wire [textbook/manufacturer, not verified]:**
  - Threadbar per ASTM A722 / EN prEN 10138-4: f_pu ≈ 1030–1050 MPa (150 ksi), 26–75 mm diameter. Used for short tendons, anchors and couplers, with nut anchorages (no wedge set).
  - Wire per ASTM A421 / prEN 10138-2: 5–7 mm, f_pu ≈ 1570–1770 MPa, button-head anchorages.
- **Stressing limits [code relations, not source-verified]:**
  - ACI 318-19 Table 20.3.2.5.1: at jacking ≤ min(0.94 f_py, 0.80 f_pu) → 0.80 × 1860 = 1488 MPa. Immediately after transfer ≤ 0.82 f_py and ≤ 0.74 f_pu → 1376 MPa for low-relaxation strand. Older editions had 0.70 f_pu at post-tensioning anchorages after transfer.
  - EC2 5.10.3: after transfer σ_pm0 ≤ min(0.75 f_pk, 0.85 f_p0.1k).
  - A Scribd textbook copy gives the "0.94 f_py ≤ 0.80 f_pu" jacking expression ([Scribd](https://www.scribd.com/document/758964368/2)), but the ACI table itself was not retrieved.
- **ACI concrete stress limits at transfer [code relation, not verified]:**
  - Compression 0.60 f'_ci, or 0.70 f'_ci at the ends of simply supported members (ACI 318-19 24.5.3.1).
  - Tension 3√f'_ci psi (0.25√f'_ci MPa), or 6√f'_ci at simply supported ends.
  - Typical PT slabs are stressed at about 3000 psi (≈ 21 MPa) concrete strength. ETAs specify a minimum f_cm,0 at stressing that depends on anchorage size and spacing (often about 20–30 MPa cube/cylinder).
- **Ducts [textbook/supplier knowledge]:**
  - Corrugated galvanized steel strip ducts, about 0.3–0.6 mm wall. Corrugated HDPE/PP ducts, about 2–3 mm wall, per fib Bulletin 7/75 and PTI M50.3.
  - Duct inner area is typically about 2.0–2.5 × the steel area for pull-through strand.
  - Flat ducts (about 20–25 mm high) are used for slabs.
- **Anchorages [textbook]:**
  - Live (stressing) anchorage: bearing plate or cast multi-plane casting, wedge plate, and 2- or 3-piece wedges.
  - Dead (fixed) anchorage: identical casting with pre-seated wedges, onion/bulb bond anchorage, or H-type.
  - Wedge draw-in (seating loss) is typically about 6 mm (1/4 in) for monostrand and about 4–8 mm for multistrand. It is reduced with power-seating.
  - Couplers continue tendons across construction joints.
  - Local zone reinforcement (spirals/hairpins) and minimum edge distances are specified in the ETA or the supplier data.

### Gaps
- Full EAD 160004 text and ETAG 013 history were not retrieved. The detailed EAD test regime (static load test with efficiency η_a ≥ 0.95 and ultimate elongation ≥ 2.0%, fatigue test at 0.65 f_pk with a stress range of 80 MPa for 2×10⁶ cycles, load transfer test) is from memory and is **unverified**.
- PTI M55.1 full numerical grout requirements (fluidity/efflux time, chloride limit ≤ 0.08% by weight of cement, strength ≥ 21 MPa at 7 d, ≥ 35 MPa at 28 d) were **not verified**.
- PTI M50.3 (bonded systems) and fib Bulletin 75 (polymer duct systems) were not retrieved.
- The ACI 318-19 Table 20.3.2.5.1 text was not retrieved. Exact coefficients should be checked.

## 3. Load balancing method (T.Y. Lin): equivalent loads, percentage of load balanced

### Takeaway
Load balancing (Lin, PCI Journal 1961; ACI Journal June 1963 for two-way slabs) replaces the tendon with the transverse forces it exerts on the concrete. For a parabolic tendon with sag (drape) a, the upward load is w_p = 8Pa/L². The design target is to balance a chosen fraction of the dead load, so that the balanced state has uniform compression P/A and no deflection. Practitioners typically balance about 40–80% of the slab self-weight or dead load, depending on occupancy (residential 40–70%, office 50–80%). Balancing over 100% of dead load is sometimes acceptable.

### Cited Findings
- T.Y. Lin introduced load balancing in "A New Concept for Prestressed Concrete" (PCI Journal, Dec 1961). It treats prestress as loads acting on the concrete. One option discussed is to balance dead load plus one half of live load, with a caution about excessive camber when live load is mostly transient. — [Lin, PCI Journal 1961](https://pci.org/PCI_Docs/Publications/PCI%20Journal/1961/December/A%20New%20Concept%20for%20Prestressed%20Concrete.pdf)
- Lin's extension to two-way floor slabs ("Load-Balancing Method for Design and Analysis of Prestressed Concrete Structures") was published in the June 1963 ACI Journal Proceedings, V. 60, No. 6. — [ACI abstract](https://www.concrete.org/publications/internationalconcreteabstractsportal/m/details/id/13440)
- Suggested balanced-load targets for slabs:
  - Apartments, condominiums and hotels (LL ≈ 40 psf ≈ 1.9 kPa): 40–70% of dead load.
  - Office buildings (LL > 75 psf ≈ 3.6 kPa): 50–80%.
  - Balanced loads above 100% of dead load are often acceptable and even desirable, provided the design is serviceable and code-compliant.
  - Source: [Kline Engineering, "Load Balancing as a Design Tool"](https://kline-engineering.squarespace.com/blog/2016/10/17/load-balancing-as-a-tool)
- RAM Concept reports "balanced load percentage" = (upward tendon equivalent load) / (self-weight or dead load) as a design metric. — [Bentley RAM Concept Help – Calculating the balanced load percentages](https://docs.bentley.com/LiveContent/web/RAM%20Concept%20Help-v16/en/GUID-FC462C06-8679-4983-804A-0B595B1BBA8F.html)
- Aalami's extended load-balancing approach (ACI Structural Journal 1990) treats it as the emerging standard for PT buildings, and examines redistribution of elastically computed moments. — [ACI abstract, Aalami 1990](https://www.concrete.org/publications/internationalconcreteabstractsportal/m/details/id/2970)

### Inferences
- **Equivalent loads [textbook relation, not source-verified this session; derivable from statics]:**
  - **Parabola, simple span, ends at the centroid:** y(x) = 4a x(L−x)/L², so y'' = −8a/L². The tendon exerts a uniform upward load w_p = P·|y''| = **8Pa/L²**. The midspan moment it balances is w_p L²/8 = P·a.
  - **End anchorage forces:** horizontal P (axial precompression). Vertical component P·sinθ ≈ P·4a/L, which acts on the support. If the anchor is eccentric (e_end) from the centroid, it adds an end moment P·e_end.
  - **Kinks or harped (draped) tendons:** a point load F = P(θ₁ + θ₂) at the deviation, e.g. F = 2P·(2a/L) = 4Pa/L for a central harp point.
  - **Continuous spans with reverse curvature over supports:**
    - Each span is made of parabolic segments. In the low-point (sag) region the load is upward, w = 8P·a₁/(2ℓ₁)², taking each half-parabola from the low point to the inflection point.
    - Near the support (between the inflection point and the high point) the curvature reverses. This gives a concentrated downward load over a short length: w_down = 2P·a₂/ℓ₂², where ℓ₂ is the reverse-curve segment length, typically 0.05–0.10 L, and a₂ is its drape.
    - A self-equilibrated tendon has the sum of all vertical equivalent loads equal to 0 (excluding anchorage forces at the ends).
  - **Effective drape in an end span with a high end anchor:** a = (e_left + e_right)/2 + e_mid, measured from the chord between the end high points. For an interior span with equal high points h_s at supports and a low point at midspan, a = h_s − h_low (measured from the slab soffit).
  - **Harmonic (cosine/sinusoidal) profiles** are sometimes used to approximate slab tendons; any smooth profile gives w(x) = P·d²y/dx².
- **Design use:**
  - Choose the target balanced load w_bal (e.g. 60–80% of self-weight for flat plates, about 80–100% of DL for transfer beams).
  - Required P = w_bal L²/(8a).
  - Check P/A against the precompression range (Section 5) and check service stresses under the unbalanced load (w − w_bal).
  - Two-way slabs: Lin's two-way approach requires the sum of the upward loads in both directions to equal the load to be balanced, w_bal = w_x + w_y, so the full load must be balanced in both directions together, not in each direction separately (a common error).

### Gaps
- No fetched source gave the explicit 8Pa/L² equation text or reverse-curvature equations. They are presented as standard statics (verifiable in Lin & Burns ch. 10, Aalami *Post-Tensioned Buildings* 2014, ADAPT TN notes). The ADAPT/RISA technical note TN503 could not be fetched (network block).
- Typical balanced-load ratios for **beams** (vs slabs) were not found in a retrievable source. Commonly quoted practice is 80–100% of DL for transfer girders (unverified).

## 4. Primary, secondary (hyperstatic) and total moments; line of pressure; concordancy; linear transformation; code treatment

### Takeaway
In an indeterminate structure, prestress causes support reactions. These reactions induce secondary (hyperstatic/parasitic) moments M₂ that vary linearly between supports. Total PT moment = primary moment (P·e) + secondary moment M₂. Equivalently, M_total is the moment from the equivalent loads, and M₂ = M_bal − P·e. Hyperstatic actions are included with a load factor of 1.0 in ULS (strength) combinations in ACI (318-08 §18.10.3; later editions §5.3.11). In EC2 they are part of the prestress action, with γ_P = 1.0. At SLS the full total (balanced) moment is used.

### Cited Findings
- Hyperstatic (secondary) moments arise because the structure is indeterminate once tendons are stressed: the supports restrain the free deformation that prestress would cause. The load-balancing method requires computing them, which is "a somewhat unfamiliar concept to many engineers." — [ACI abstract, Aalami 1990](https://www.concrete.org/publications/internationalconcreteabstractsportal/m/details/id/2970); [ADAPT/RISA TN503 Hyperstatic Moment from PT Computation](https://risa.com/risahelp/adaptbuilder/Content/TechnicalNotes/Post-Tensioning/TN503_Hyperstatic%20Moment%20from%20Post-Tensioning%20Computation.pdf) (search abstract only)
- Even with a rigorous (non-load-balancing) analysis, it remains necessary to compute hyperstatic actions from prestress and include them in the ULS load combination. — [Aalami, STRUCTURE 2019](https://www.structuremag.org/wp-content/uploads/2019/05/261906-C-StructuralDesign-Aalami-1.pdf)
- In ACI-based strength design, the hyperstatic actions are included with a factor of 1.0. Hufnagel & Kang cite ACI 318-08 §18.10.3 for a load factor of 1.0 on secondary moments from prestress-induced reactions. — [Hufnagel & Kang, PTI Journal Dec 2012](https://www.post-tensioning.org/Portals/13/Files/PDFs/Publications/Reprints/2012%20December/_Hufnagel%20and%20Kang_reprint.pdf); [ADAPT hyperstatic notes (Scribd)](https://www.scribd.com/document/359051576/hyperstatic-pdf)
- The serviceability (cracking) check includes both the primary moment (P·e) and the hyperstatic moment from support reactions. — [Aalami, "Cracking moment and safety of PT members", STRUCTURE](https://www.structuremag.org/article/cracking-moment-and-safety-of-post-tensioned-members/)
- Hirsch (Bentley) offers a "new perspective on secondary moments": the secondary moment is the difference between the effect of the equivalent loads on the real structure and the primary P·e effect. — [Bentley blog, Hirsch "On second thought: a new perspective on secondary moments"](https://blog.bentley.com/software/on-second-thought-a-new-perspective-on-secondary-moments); [PDF reprint](https://blog.bentley.com/wp-content/uploads/hirsch-reprint-new-perspective-secondary-moments.pdf)

### Inferences
- **Core equations [textbook relations, not source-verified this session]:**
  - M_1 (primary) = P·e(x), with e positive below the centroid giving hogging/negative moment in the sign convention where sagging is positive (M_1 = −P·e).
  - M_bal (total PT moment) = moment from analysing the indeterminate structure under the equivalent loads.
  - M_2 (secondary) = M_bal − M_1. M_2 varies **linearly** between supports, because it is caused only by support reactions. Secondary shears V_2 = dM_2/dx are constant within a span.
  - **Line of pressure (C-line, thrust line):** location of the resultant compression, e_C(x) = M_bal(x)/P. It coincides with the tendon (cgs) only when M_2 = 0.
  - **Concordant tendon:** a profile for which M_2 = 0 (reactions unchanged by prestress). The line of pressure then coincides with the tendon. Any profile proportional to a bending-moment diagram of the structure under some real load set is concordant.
  - **Linear transformation (Guyon's theorem):** moving the tendon at interior supports, without changing the intrinsic shape (curvature and kinks) within each span, does not change M_bal or the line of pressure. Only M_1 and M_2 change. Hence many tendon profiles share the same line of pressure.
- **Code treatment:**
  - **ACI 318-19 (§5.3.11 [unverified clause number]):** U includes the secondary effects of prestress with factor 1.0. Example: U = 1.2D + 1.6L + 1.0 Hyp.
  - At SLS (ACI 24.5) stresses use the total PT effect (P/A plus M_bal), with service load factors.
  - ACI permits moment redistribution (§6.6.5) of the factored moments including secondary moments.
  - The ULS flexural capacity check is M_u = 1.2M_D + 1.6M_L + 1.0M_2 ≤ φM_n. Here M_n is computed using the tendon's f_ps, so the primary effect is in the resistance and not in the demand.
  - **EC2 (EN 1992-1-1 §2.4.2.2, §5.10.8 [unverified clauses]):** γ_P,fav = γ_P,unfav = 1.0 for prestress at ULS (NDP). The "indirect" (hyperstatic) effects are included in E_d using P_m,t × γ_P. In the 2nd-generation EN 1992-1-1:2023 the treatment is similar.
  - SLS uses P_k,sup = r_sup·P_m,t and P_k,inf = r_inf·P_m,t. For post-tensioning, r_sup = 1.10 and r_inf = 0.90 for bonded tendons. For unbonded tendons, r_sup = 1.05 and r_inf = 0.95 [unverified].
- **Practical magnitude:** secondary moments in continuous PT slabs are typically positive (sagging) at interior supports. They therefore reduce the negative design moment at supports and increase the positive moment in spans. Ignoring them is unconservative in the span.

### Gaps
- The exact ACI 318-19 and EC2 clause texts on hyperstatic actions were not retrieved. Aalami (2019) notes that ACI 318-14 treats load factors of dead load and hyperstatic effects separately, with no blanket rule. EC2 γ_P values and r_sup/r_inf are from memory.
- No fetched numerical example of a computed M_2 (TN503 could not be accessed).

## 5. Section stress analysis: transfer and service, kern, Magnel diagram, average precompression

### Takeaway
Fibre stresses at transfer and service are found from f = −P/A ∓ Pe/S ± M/S. Each stage is checked against the code's compression and tension limits. These four inequalities, plotted as 1/P vs e, form the Magnel diagram (1948), which bounds the feasible prestress and eccentricity zone. For PT slabs, the average precompression after losses is at least 125 psi (0.86 MPa) per ACI, and practice is typically 125–300 psi (≈ 0.85–2.0 MPa). Some designers cap it at about 275 psi to limit shortening and restraint, and parking structures use higher minimums (150–200 psi).

### Cited Findings
- **ACI minimum:** two-way PT slabs need a minimum average effective precompression of 125 psi (0.86 MPa) after all losses (ACI 318-14/19 §8.6.2.1), plus at least two tendons in each direction over columns. — [CSU Seismic Review Board Guidelines](https://WWW2.CALSTATE.EDU/csu-system/doing-business-with-the-csu/capital-planning-design-construction/operations-center/Documents/guidelines/CSU_SRB_Guidelines_18.pdf); [PTI Technical Note 22](https://www.post-tensioning.org/Portals/13/Files/PDFs/Education/Technical_Note_22.pdf)
- **Initial target and upper bounds (sources conflict):**
  - A Penn State/PTI-based design guide says ACI 318-02 required at least 125 psi (0.85 MPa), recommends 125 psi as the initial target, and gives a maximum of 275 psi for slabs.
  - A PT manual example (Lin & Burns method) uses limits of 125 psi minimum and 300 psi maximum.
  - Another summary cites a maximum of 500 psi from ACI 314 to avoid excessive shortening.
  - Parking structures may need 150–200 psi.
  - So the upper bound is a practice or guide value, **not** an ACI 318 limit.
  - Sources: [PSU Guidelines for the Design of PT Floors](https://engr.psu.edu/AE/THESIS/portfolios/2006/fmb112/Guidelines%20for%20the%20Design%20of%20Post-tensioned%20Floors.pdf); [PT Manual (Scribd)](https://www.scribd.com/document/440347903/PT-Manual-pdf); [PT General Overview (Scribd)](https://www.scribd.com/document/445927261/PT-General-OV-pdf)
- **Magnel diagram:** introduced in 1948. For a known cross-section it defines the acceptable combinations of eccentricity and prestress force at a given location. A separate diagram is needed for each critical section, and Krishnamurthy extended the "safe zone" along the length. — [Scribd: Magnel diagram paper](https://www.scribd.com/doc/36494206/Prestrerss); [Inderscience (Krishnamurthy-type extension)](https://inderscience.com/filter.php?aid=130439)
- **Kern points:** a prestress force acting at the lower kern point produces exactly zero stress at the top fibre. The kern is the zone within which a compressive force produces no tension anywhere on the section. — [Bentley CONSPAN Help – Kern Points](https://DOCS.BENTLEY.COM/LiveContent/web/CONSPAN%20Canadian%20help-v3/en/GUID-CF209E4F-B1C5-4D0D-BB2A-497525EFAD24.html); [Georgia Tech kern notes](https://yavari.ce.gatech.edu/files/2023/05/kern.pdf)
- **EC2 transfer limits:** compression ≤ 0.6 f_ck(t). Lecture notes quote a tension limit of about 1 N/mm² at transfer for members not designed to be in tension. Transfer is critical because the concrete is immature. — [EN 1992-1-1:2004](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1992.1.1.2004.pdf); [Week 4 SLS lecture (Scribd)](https://www.scribd.com/document/579559772/Week-4-Design-for-Sls-1)
- **TR43 (UK) SLS stress limits** for PT flat slabs are implemented in RAM Concept "TR-43 5.8.1 PT Service Stresses". — [Bentley RAM Concept TR43 service stresses](https://DOCS.BENTLEY.COM/LiveContent/web/RAM%20Concept%20Help-v17/en/GUID-AF2063BB-6C31-482D-B339-86C08EC6C631.html)

### Inferences
- **Fibre stress equations [textbook relations, not source-verified this session]** (compression negative; e positive below the centroid; S_t = I/y_t, S_b = I/y_b):
  - Transfer (P_i, self-weight M_g):
    - f_t = −P_i/A + P_i e/S_t − M_g/S_t ≤ f_ti (tension limit)
    - f_b = −P_i/A − P_i e/S_b + M_g/S_b ≥ −f_ci (compression limit)
  - Service (P_e = η P_i, η ≈ 0.80–0.85; total M_T):
    - f_t = −P_e/A + P_e e/S_t − M_T/S_t ≥ −f_cs
    - f_b = −P_e/A − P_e e/S_b + M_T/S_b ≤ f_ts
- **Kern distances:** upper kern point lies k_t = S_b/A = r²/y_b above the centroid, and lower kern point lies k_b = S_t/A = r²/y_t below it (r² = I/A). For a rectangle, k = h/6.
- **Magnel form:** each inequality is rearranged as 1/P ≥ or ≤ (e − k)/(…). This gives four straight lines in the (e, 1/P) plane. The feasible region lies between them, bounded above by the physical maximum e (cover limit). The minimum P sits at the vertex with the largest feasible e.
- **ACI 318-19 service classes [code relation, not verified]:**
  - Two-way PT slabs must be Class U with f_t ≤ 6√f'_c psi (0.5√f'_c MPa) (ACI 24.5.2.1 / 8.3.4.1).
  - One-way members: Class U (≤ 7.5√f'_c), Class T (7.5–12√f'_c), or Class C (> 12√f'_c, cracked).
  - Compression at service: 0.45 f'_c (sustained) and 0.60 f'_c (total).
  - Transfer: 0.60 f'_ci compression; tension 3√f'_ci, or 6√f'_ci at ends.
- **ACI 318-19 average precompression bounds:** min 0.9 MPa (125 psi); no code maximum. SI: 125 psi = 0.862 MPa, 150 psi = 1.03 MPa, 200 psi = 1.38 MPa, 275 psi = 1.90 MPa, 300 psi = 2.07 MPa. The 0.85–2.0 MPa practical range in the brief matches 125–300 psi.

### Gaps
- No fetched source reproduced the Magnel 1/P–e inequalities verbatim. The equations above are standard textbook forms (Naaman, Nawy, Collins & Mitchell).
- Exact ACI 318-19 service tension coefficients and EC2/TR43 PT slab service stress limits were not verified.

## 6. Tendon profile geometry, span/depth ratios, tendon layouts

### Takeaway
Slab tendons are draped as a series of parabolas: high points over supports, low points near midspan (or about 0.4L in end spans), and short reverse-curvature segments, with inflection points typically about 0.05–0.10L from the support. UK TR43 gives flat-slab span/depth ratios of about 40 (internal spans), 36 and 30 as loads rise from 2.5 to 10 kN/m², about 35 for end spans, and about 10% more with drops or slab bands. US practice starts flat plates at L/h ≈ 40–45. ACI permits a layout with tendons banded over the column lines in one direction and distributed in the other. Spacing of the distributed tendons is limited to 8h and 5 ft (1.5 m).

### Cited Findings
- **TR43-based span/depth table** for 6 m ≤ L ≤ 13 m:
  - Solid flat slab: L/h = 40, 36, 30 for imposed loads of 2.5, 5.0, 10.0 kN/m².
  - With drop panels: 44, 40, 35.
  - Source: [CCL PT slabs brochure (Slideshare)](https://de.slideshare.net/prestressedconcrete/ccl-ptslabsbrochureeng)
- **Arup PT design notes (reproducing TR43):** multi-span flat plates use L/D = 40 for internal spans and 35 for end spans, +10% with drop panels or slab bands. — [Arup PT Design Notes (Scribd)](https://www.scribd.com/document/602493637/Arup-PT-Design-Notes)
- TR43 is now in its 3rd edition, aligned with BS EN 1992-1-1:2004. — [The Concrete Centre, Concrete Quarterly spring 2020](https://concretecentre.com/getmedia/ed57571d-9ee7-4da3-b025-65ca092b5781/Application_CQspring2020.aspx)
- A US PT manual worked example starts two-way slab sizing at L/h = 45 on the longest span (a preliminary assumption). — [PT Manual (Scribd)](https://www.scribd.com/document/440347903/PT-Manual-pdf)
- The banded-in-one-direction / distributed-in-the-other layout was first recognised in ACI 318-83. ACI 318-19 limits the spacing of distributed tendons to 8 × slab thickness and 5 ft (1.5 m). Sources disagree on whether it is the "larger of" (PTI TN22) or the "lesser of" (VT thesis, §8.7.2.3); the latter is the usual reading. Banded-banded layouts are not explicitly addressed by ACI 318-19, and PTI/Bekaert research seeks to allow them. — [PTI Technical Note 22](https://www.post-tensioning.org/Portals/13/Files/PDFs/Education/Technical_Note_22.pdf); [Virginia Tech thesis](https://vtechworks.lib.vt.edu/server/api/core/bitstreams/9093ca2a-879b-4c06-8db8-81593d473d76/content); [PTI Journal 2020, Baxi](https://www.post-tensioning.org/Portals/13/Files/PDFs/Publications/Reprints/2020_December/PJ2020_V16_N2_Baxi.pdf); [Structurae: banded-uniform vs banded-banded](https://structurae.net/en/literature/journal-article/comparison-of-post-tensioned-slabs-with-banded-uniform-and-banded-banded-tendon-arrangements)
- The 8h spacing limit is one reason 0.5 in (12.7 mm) strand is widely used in US slabs. — [STRUCTURE, Allred "Building Blocks"](https://www.structuremag.org/wp-content/uploads/2014/08/C-BuildingBlocks-Allred-Jan101.pdf)

### Inferences
- **Profile geometry [textbook/ADAPT practice, not source-verified]:**
  - Each span: high point over supports → reverse parabola → inflection point → sagging parabola → low point.
  - Inflection points are placed at a distance αL from the support, α ≈ 0.05–0.10 (PTI/ADAPT default 0.1L for beams, about 0.05–0.1L for slabs).
  - High and low points are set by cover plus half the tendon diameter, and by tendon crossings: in a two-way slab the tendons in the two directions cross, so one layer sits one strand diameter lower.
  - **Typical slab CGS:** for a 200–250 mm slab with 20–25 mm cover and 12.7 mm monostrand, the CGS is about 30–35 mm from the top at supports and 25–30 mm from the bottom at midspan, measured to the strand centroid.
  - **Minimum cover:**
    - ACI 318-19 Table 20.5.1.3.2: cast-in-place PT slabs not exposed to weather, ¾ in (19 mm).
    - Fire ratings (IBC Table 721.1(1)) may require 1–1.5 in for restrained/unrestrained slabs.
    - EC2 cover for prestressing steel is c_min,dur per exposure class, plus duct requirements (c_min,b ≥ duct diameter for circular ducts; for flat ducts, ≥ the smaller dimension or half the larger).
  - **Drape with inflection points:** the effective upward load in the span is w = 8P a_eff/L², with a_eff measured between the lines joining the inflection points.
- **Typical span/depth ratios:**
  - PT flat plates L/h ≈ 40–48. Beams/band beams L/h ≈ 20–30 (band beams about 25–30). One-way slabs L/h ≈ 40–48.
  - The PCI Journal 1985 "Partial Prestressing" paper tabulates these, but its values were not retrieved: [PCI Journal 1985](https://www.pci.org/PCI_Docs/Publications/PCI%20Journal/1985/January-1985/Practice%20of%20Partial%20Prestressing%20for%20Continuous%20Post-Tensioned%20Structures%20in%20North%20America.pdf).

### Gaps
- The exact ADAPT/PTI default inflection-point ratio and the PTI Post-Tensioning Manual span/depth table were not retrieved.
- The ACI 318-19 §8.7.2.3 wording ("lesser of 8h or 5 ft" vs "larger of") remains to be confirmed in the code text.

## 7. Restraint effects, pour strips, axial shortening

### Takeaway
Elastic shortening, creep, shrinkage and temperature shorten a PT floor. Stiff walls, cores and columns restrain this shortening, which reduces the effective precompression and causes cracking (often near stiff walls and at re-entrant corners). Mitigations include temporary pour (closure) strips, commonly left open 28–56 days or longer (some projects 9–12 weeks), sliding or slip joints, relief joints at walls, and limiting average precompression.

### Cited Findings
- Engineers of record commonly require pour strips to remain open for 28 or 56 days, sometimes longer. Because creep and shrinkage strains grow with time, keeping the strip open longer reduces cracking. The typical pour strip detail has long appeared in PTI's *Post-Tensioning Manual*. — [STRUCTURE, "Pour Strips"](https://www.structuremag.org/article/pour-strips/)
- A parking project specified pour strips to stay open 9–12 weeks. — [STRUCTURE, Bondy, "Often Overlooked and Misunderstood"](https://structuremag.org/?p=19304)
- Restraint is often greatest where slabs connect to stiff shear or basement walls. Relief joints at walls and vertical wall relief joints let the wall and slab move together during shortening. — [STRUCTURE, "A new approach to restraint to shortening"](https://www.structuremag.org/article/a-new-approach-to-restraint-to-shortening/)
- Gapless pour strips or strain-relief joints are offered as alternatives but must provide the same structural function as a conventional pour strip. — [CTS Cement "No More Pour Strips" reprint](https://www.ctscement.com/assets/doc/writeups/ARTICLE_REPRINT_NO_MORE_POUR_STRIPS_Article_AR_008_EN.pdf)
- Guo et al. (PTI Journal 2009) treat restraint design of PT slabs in underground parking with stiff perimeter walls, and evaluate pour strips, expansion joints and sliding connections. — [Guo et al., PTI Journal Aug 2009](https://www.post-tensioning.org/Portals/13/Files/PDFs/Publications/Reprints/2009%20August/Guo%20et%20al_reprint.pdf)
- Restraint-to-shortening cracking is a common distress in PT buildings. — [STRUCTURE, Bondy, "Building survey" (2010)](https://www.structuremag.org/wp-content/uploads/2014/08/f-4buildingsurvey-bondy-April101.pdf)

### Inferences
- **Shortening components [textbook relations, not source-verified]:**
  - ε_total = ε_elastic + ε_creep + ε_shrinkage + ε_thermal.
  - Elastic: ε_el = σ_avg/E_c (e.g., 1.0 MPa / 30 GPa ≈ 33 µε).
  - Creep: ε_cr ≈ φ·ε_el, with φ ≈ 2–2.5.
  - Shrinkage: about 300–500 µε for slabs.
  - Typical PT floor shortening is about 0.5–1.0 mm per m (around 25–50 mm over a 50 m pour). This is why maximum pour lengths of about 45–75 m (150–250 ft) between free joints or pour strips are common (PTI Manual guidance, unverified).
- Restraint makes columns or walls take shear (V = 12EIΔ/h³ for a fixed–fixed column), and the slab loses that part of its precompression. Stiff elements should be placed near the centre of stiffness of each pour, or detailed with slip or slide joints.

### Gaps
- No retrieved source quantified shortening strain or a recommended maximum pour length. The PTI Technical Note on restraint (e.g., PTI TAB.1 / DC20.x) was not accessed.

## 8. Historical development (Freyssinet, Magnel, Lin)

### Takeaway
Eugène Freyssinet's 1928 patent (pre-tensioning with high-strength bonded wires) and his 1939 post-tensioning anchorage (conical wedge/cone and jack) laid the foundations, though earlier patents existed (Doehring 1888). Gustave Magnel (Belgium, 1940) developed a flat-wedge anchorage and, in 1948, the Magnel diagram. T.Y. Lin's load-balancing concept (1961/1963) made PT design intuitive and fostered unbonded PT flat plates in the US.

### Cited Findings
- Freyssinet's first patent (1928) covered pre-tensioning with bonded high-strength wires. His 1939 patent for a parallel-wire system tensioned by special jacks and locked off by anchor cones is generally treated as the birth of post-tensioning. — [PCI 2008, "Eugène Freyssinet – the Origins of Prestressed Concrete"](https://www.pci.org/PCI_Docs/Papers/2008/Eugene-Freyssinet%e2%80%93the-Origins-of-Prestressed-Concrete.pdf); [Britannica – Freyssinet](https://www.britannica.com/biography/Eugene-Freyssinet)
- Freyssinet was not the sole inventor. Doehring and others patented prestressing methods as early as 1888, so "1928 = invention" is contested. — [Wikipedia – Eugène Freyssinet](https://en.wikipedia.org/wiki/Eug%C3%A8ne_Freyssinet); [ACI, "A Historical Review of Prestressed Concrete through Patents"](https://www.concrete.org/publications/internationalconcreteabstractsportal/m/details/id/14919)
- Magnel (1940) developed a post-tensioning anchorage using flat wedges. — [NPTEL Prestressed Concrete, 1.1 Introduction](https://archive.nptel.ac.in/content/storage2/courses/105106117/pdf/1_Introduction/1.1_Introduction.pdf)
- The Magnel diagram dates from 1948. — [Scribd: Magnel diagram paper](https://www.scribd.com/doc/36494206/Prestrerss)
- T.Y. Lin published "A New Concept for Prestressed Concrete" (load balancing) in the PCI Journal in Dec 1961, and the ACI Journal two-way-slab paper in June 1963. — [PCI Journal 1961](https://pci.org/PCI_Docs/Publications/PCI%20Journal/1961/December/A%20New%20Concept%20for%20Prestressed%20Concrete.pdf); [ACI abstract 1963](https://www.concrete.org/publications/internationalconcreteabstractsportal/m/details/id/13440)

### Inferences
- Freyssinet's Plougastel Bridge creep observations (late 1920s) showed why early prestress with mild steel failed: losses from creep and shrinkage (about 0.8 ‰) wiped out low initial strains. That is why high-strength steel is essential. This is commonly cited textbook history, not verified this session.
- US unbonded slab PT developed in the 1950s with lift-slab construction, and greased-sheathed monostrand became widespread in the 1960s–70s. The founding of PTI in 1976 is also commonly cited history, not verified this session.

### Gaps
- Searches returned nothing on the 1950s US lift-slab/unbonded PT origins or on PTI founding. These dates are unverified.
