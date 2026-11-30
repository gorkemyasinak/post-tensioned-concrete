# Post-Tensioned Concrete: Applications, Analysis Approaches, Construction Practice and Failure Lessons

> Research method note: this session could not fetch several primary hosts directly (highways.dot.gov, ntsb.gov, post-tensioning.org, freysas.com.tr were blocked by the session network). Findings below come from search-engine extracts of those primary documents and from secondary sources that were reachable. Where a claim rests only on a search extract of a primary PDF, the primary URL is still given. The report writer should treat numbers flagged "(extract)" as needing a final check against the full PDF.

## 1. Two-way PT slab analysis methods (EFM, strip method, FEM, design strips, secondary moments, column stiffness/restraint)

### Takeaway
Two-way PT floors are analysed either with a 2D Equivalent Frame Method (EFM, permitted by ACI 318) on design strips, or with 3D plate finite-element models in which the engineer lays out every tendon (profile and force); in both, tendons act on the concrete as equivalent (balanced) loads, and the restraint of columns/walls generates secondary (hyperstatic) moments and axial forces that must be added to design actions. EFM suits regular grids; FEM with design strips/sections (RAM Concept, ADAPT-Builder, SAFE) suits irregular layouts.

### Cited Findings
- ADAPT (Spencer Lee, PTI Convention 2016) contrasts two common software approaches: a simplified 2D frame program using the Equivalent Frame Method, and an advanced 3D finite element analysis; 2D EFM is suited to regular layouts with easily defined design strips, while 3D FEM is better for irregular two-way flat plates/slabs. — [Lee, PTI 2016 technical session (PDF)](https://www.post-tensioning.org/Portals/13/Files/PDFs/Events/Conventions/TechnicalSessions/2016/042516Lee.pdf) (extract)
- With current FEM technology the engineer must lay out the tendons explicitly, including the shape and force of each tendon, whereas EFM treats the prestress per strip/frame. — [Penn State AE "Guidelines for the Design of Post-tensioned Floors" (Aalami-based guideline)](https://engr.psu.edu/AE/THESIS/portfolios/2006/fmb112/Guidelines%20for%20the%20Design%20of%20Post-tensioned%20Floors.pdf) (extract)
- Post-tensioning is treated as a system of loads (load balancing) that counteracts dead load; a two-way prestressed slab's capacity is governed mainly by the total prestressing force rather than by tendon distribution, although distribution affects the balanced load pattern. — [Penn State AE guideline (PDF)](https://engr.psu.edu/AE/THESIS/portfolios/2006/fmb112/Guidelines%20for%20the%20Design%20of%20Post-tensioned%20Floors.pdf)
- Restraint of the slab at supports causes secondary moments in the slab as well as secondary axial forces in the columns, and both must be considered in design. — [Penn State AE guideline (PDF)](https://engr.psu.edu/AE/THESIS/portfolios/2006/fmb112/Guidelines%20for%20the%20Design%20of%20Post-tensioned%20Floors.pdf)
- A PTI Journal paper (Hufnagel & Kang, Dec 2012) compares secondary moments in PT flat slabs computed by 2D EFM versus 3D plate FEM (RAM Concept) across five column layouts. Its conclusions could not be retrieved in this session. — [Hufnagel & Kang, PTI Journal reprint](https://www.post-tensioning.org/Portals/13/Files/PDFs/Publications/Reprints/2012%20December/_Hufnagel%20and%20Kang_reprint.pdf)
- ICC/PTI design seminar: ACI 318 permits the EFM for two-way slabs, and two-way PT slabs must be designed as Class U (uncracked) for service stress checks. — [ICC/PTI "Design of Post-Tensioning Building Structures" (PDF)](https://iccsafe.org/wp-content/uploads/Design-of-Post-Tensioning-Building-Structures-min.pdf)
- Two-way flat-plate PT systems are described as the most efficient for least depth and material use, with typical spans of 18–30 ft (5.5–9 m). — [ICC/PTI seminar (PDF)](https://iccsafe.org/wp-content/uploads/Design-of-Post-Tensioning-Building-Structures-min.pdf)

### Inferences
- In FEM, tendons are modelled either as equivalent loads (upward curvature loads + anchorage forces) applied to the shell, or as explicit tendon elements; either way, the FEM solution automatically contains the "total" PT effect, so the secondary (hyperstatic) part has to be extracted by subtracting the primary (P·e) effect on design sections. This is the main conceptual difference from EFM, where secondary moments are computed explicitly from the frame reactions. (Inference from the load-balancing and restraint findings above; not stated verbatim in reachable sources.)
- Column stiffness matters twice: it attracts secondary moments and also restrains axial shortening (elastic shortening, creep, shrinkage), reducing the precompression actually reaching the slab — relevant to stiff walls/cores and pour-strip decisions (see Section 3).

### Gaps
- Could not access RAM Concept / ADAPT-Builder / CSI SAFE manuals to quote exactly how each software defines design strips vs. design sections and how they compute hyperstatic actions; report writer should rely on general description only.
- No reachable source on the "strip method" (Hillerborg) applied to PT slabs.
- Conclusions of Hufnagel & Kang (EFM vs FEM secondary moments) not retrieved.

## 2. Typical geometry and application types (flat plates, banded beams, transfer, parking, slabs-on-ground, bridges, tanks, containment)

### Takeaway
PT flat plates typically run at span/depth about 40–45 (continuous ~45), parking structures commonly use one-way PT slabs on PT beams; slabs-on-ground on expansive soils are designed to PTI DC10.5 (referenced by IRC/IBC); circular wire/strand-wrapped tanks follow ACI 372R-13 (supplementing ACI 350); bridge and containment data were only partially verified.

### Cited Findings
**Building floors and parking**
- A parking-structure design guide recommends a minimum PT slab depth of 5 in. and maximum span/depth of 1/40 for simple spans and 1/45 for continuous spans, subject to PTI and ACI requirements. — [AISC Engineering Journal article (PDF)](https://ej.aisc.org/index.php/engj/article/download/502/501)
- A STRUCTURE magazine article notes that a slab carrying a larger column grid above parking must be thicker than the usual span/depth ratio of 45 for PT slabs. — [STRUCTURE, Russillo, Nov 2009 (PDF)](https://www.structuremag.org/wp-content/uploads/2014/08/C-InSights-Russillo-Nov091.pdf)
- The PTI Design Manual gives recommended span/thickness ratios for slabs and span/depth ratios for beams (values not in the extract). — [Penn State AE guideline (PDF)](https://engr.psu.edu/AE/THESIS/portfolios/2006/fmb112/Guidelines%20for%20the%20Design%20of%20Post-tensioned%20Floors.pdf)
- PTI parking case study: 6 in. thick PT slab supported by 31 in. deep PT girders (typical one-way slab + beam garage scheme). — [ICC/PTI seminar (PDF)](https://iccsafe.org/wp-content/uploads/Design-of-Post-Tensioning-Building-Structures-min.pdf)
- PTI maintains an applications page for parking structures. — [PTI – Parking structures](https://www.post-tensioning.org/education/ptapplications/parkingstructures.aspx)
- Cover in PT floors is set by corrosion protection, fire protection and wear; extra cover is sometimes specified in parking garages where abrasion causes wear. — [Penn State AE guideline (PDF)](https://engr.psu.edu/AE/THESIS/portfolios/2006/fmb112/Guidelines%20for%20the%20Design%20of%20Post-tensioned%20Floors.pdf)

**Slabs-on-ground (PTI DC10.5)**
- PTI DC10.5 covers shallow post-tensioned foundations on expansive and stable soils, for use by licensed design professionals; it does not address compressible or collapsible soils. — [PTI DC10.5-24 public-review draft (PDF)](https://post-tensioning.org/Portals/13/Files/PDFs/Education/Public_Review/2024/DC10.5-24_DRAFT.pdf)
- The 2024 IRC (R506.2) references DC10.5 for PT slab-on-ground floors; the IBC reaches it through section 1808.6.2 (expansive soils). DC10.5-19 is the edition widely adopted. — [STRUCTURE, "The Building Code Highway"](https://www.structuremag.org/article/the-building-code-highway/)
- The geotechnical engineer must supply soil-movement parameters (edge-moisture variation distance, differential movement), not just bearing pressure. — [STRUCTURE, Allred, Jan 2010 (PDF)](https://www.structuremag.org/wp-content/uploads/2014/08/C-BuildingBlocks-Allred-Jan101.pdf)
- PTI slab-on-ground applications page. — [PTI – Slab on ground](https://post-tensioning.org/education/ptapplications/slab-on-ground.aspx)

**Liquid-containing tanks**
- ACI 372R-13 is the guide to design and construction of circular wire- and strand-wrapped prestressed concrete structures; it covers floors, floor-wall connections, walls, wall-roof connections, dome and flat roofs, circumferential wrapping and vertical prestressing, supplementing ACI 350 and ACI 350.5. — [ACI 372R-13 preview (PDF)](https://www.concrete.org/Portals/0/Files/PDF/Previews/372R-13_PREVIEW.pdf)
- ACI 372R explicitly excludes nuclear reactor pressure vessels and cryogenic containment structures from its scope; its earlier edition emphasised preventing corrosion of the prestressing elements. — [ACI 372R-13 preview (PDF)](https://www.concrete.org/Portals/0/Files/PDF/Previews/372R-13_PREVIEW.pdf); [ACI abstract](https://www.concrete.org/publications/internationalconcreteabstractsportal/m/details/id/10255)

**Bridges** (see also case studies in Section 5)
- Segmental PT box-girder bridges with external tendons (e.g., Niles Channel, Mid-Bay in Florida) and spliced/precast segmental schemes are the bridge types most represented in U.S. tendon-corrosion records. — [FHWA-HRT-24-148 TechBrief (PDF)](https://rosap.ntl.bts.gov/view/dot/77388/dot_77388_DS1.pdf)
- UK BD 58 covers external prestressing in bridges and highway structures (plus some guidance on ungrouted ducted PT). — [Standards for Highways (DMRB attachment)](https://www.standardsforhighways.co.uk/tses/attachments/3a9f678b-418d-4d32-9dac-20a977631d80)

### Inferences
- The commonly quoted flat-plate span/depth "40–48" is consistent with the 40 (simple)/45 (continuous) guidance found; values toward 48 are likely for roofs/light loads, but no reachable source confirmed 48.
- Transfer girders/plates are a natural PT application (load balancing the heavy column loads), but no reachable source gave typical geometry.

### Gaps
- No verified figures for banded-beam or waffle PT geometry, transfer plates/girders, balanced-cantilever span ranges, spliced girder practice.
- Nuclear containment (unbonded greased tendons, ASME Section XI Subsection IWL / NRC tendon surveillance) not verified in this session.

## 3. Construction practice (stressing, strength at stressing, elongations, grouting, pour strips, backpropping, coring/GPR, demolition)

### Takeaway
Stressing is verified by comparing measured and calculated elongations (typical tolerance ±7% for PT, ±10% allowed for short slab-on-ground tendons); minimum concrete strength at stressing is a project/EOR specification; tendons must be located (usually GPR, plus electromagnetic methods) before any cutting or coring, and openings near anchorages must be avoided.

### Cited Findings
- Elongation tolerance: ±7% on theoretical elongation is cited for a parking structure; pretensioned work, stressed in air with little friction, uses ±5%, and PT is allowed slightly more. — [ASCC "Guidance for Concrete Contractors" (Klinger, Apr 2025)](https://ascconline.org/Home/News/ID/531/April-2025-Guidance-for-Concrete-Contractors38-in-a-Series)
- PTI's slab-on-ground committee raised the allowable elongation tolerance to ±10% because residential tendons are short and small absolute differences give large percentage deviations. — [PTI FAQ No. 6 (PDF)](https://www.post-tensioning.org/Portals/13/Files/pdfs/Education/FAQ%20no.%206.pdf)
- STRUCTURE magazine article on best practice for PT elongation records (recording, reviewing, acting on out-of-tolerance elongations). — [STRUCTURE – Best practices for post-tensioning elongation records](https://www.structuremag.org/article/best-practices-for-post-tensioning-elongation-records/)
- Example project specification: 3000 psi (~21 MPa) at 3 days for stressing and 5000 psi at 28 days — this is one project's requirement; the PT EOR/specification governs. — [STRUCTURE, Allred, Jul 2010 (PDF)](https://www.structuremag.org/wp-content/uploads/2014/08/C-StrucDesign-Allred-July101.pdf) (extract)
- STRUCTURE article on stressing order ("which end to stress first"). — [STRUCTURE – Which End to Stress First?](https://structuremag.org/?p=17460)
- Before any drilling, cutting or coring in a PT slab, the location and depth of tendons must be known (not estimated); tendons bunch near columns, so risk is highest there. — [CMC – Importance of understanding the depth of post-tension cables](https://www.cmc.com/en-us/what-we-do/america/cable-articles/the-importance-of-understanding-the-depth-of-post); [GP Radar – cutting near columns](https://www.gp-radar.com/article/how-to-safely-cut-around-or-near-columns-in-post-tension-construction)
- GPR is the usual method; its effectiveness depends on surface condition and is often paired with electromagnetic induction; tendons and rebar both appear on scans and must be distinguished. — [GP Radar – how to locate PT cables](https://gp-radar.com/article/how-to-locate-post-tension-cables-in-concrete-techniques-best-practices) (vendor source)
- PTI guidance cited: openings should not be placed near anchorage zones because disturbing concrete can cause anchors to burst through the slab; PTI DC80.3/ICRI 320.6 covers evaluation and repair of unbonded PT structures. — [Construction Canada – How to evaluate and manage post-tensioned concrete](https://www.constructioncanada.net/how-to-evaluate-manage-post-tensioned-concrete/2/)
- Bonded PT slabs do not require de-tensioning/re-tensioning when cut, unlike unbonded tendons (relevant to openings/demolition). — [UTHM IJIE paper (PDF)](https://penerbit.uthm.edu.my/ojs/index.php/ijie/article/download/12702/5923/68146)
- PTI technical session on PT repair/alterations (Jimenez, 2015). — [PTI 2015 (PDF)](https://www.post-tensioning.org/Portals/13/Files/PDFs/Events/Conventions/TechnicalSessions/2015/042715Jimenez.pdf)
- Grouting reference document from a specialist contractor (grouting of tendons). — [Structural Technologies – PT Grouting Tendons (PDF)](https://www.structuraltechnologies.com/wp-content/uploads/2018/02/PT_Grouting_Tendons.pdf)

### Inferences
- Unbonded single-strand tendons store substantial elastic energy; cutting one without de-tensioning can eject the strand and drop precompression along the whole tendon length, which is why scanning and EOR involvement precede any penetration.

### Gaps
- PTI M55 (grouting specification) and M50 (unbonded tendon spec) and PTI/ASBI grouting certification details were not retrievable (post-tensioning.org blocked).
- No reachable source for pour-strip practice, backpropping/reshoring sequence specific to PT, or typical minimum stressing strength in ACI/PTI documents (often quoted as ~0.75 f'c or a fixed value; not verified).

## 4. Durability problems (grout voids, bleed water, tendon corrosion, UK moratorium, garages, encapsulation)

### Takeaway
Grout voids and bleed water at high points/anchorages, segregated "soft" grout and water/chloride ingress caused a cluster of U.S. bridge tendon failures from ~1999 onward (Niles Channel, Mid-Bay, Varina-Enon); in the UK, collapses led the Highways Agency to ban grouted PT bridges in 1992 until new standards (Concrete Society TR47, later TR72) were in place; the moratorium was lifted except for internal grouted segmental construction.

### Cited Findings
- FHWA TechBrief FHWA-HRT-24-148 tabulates U.S. corrosion-induced major tendon failures 1990–2020 and finds they tracked with wet/moist conditions and grout voids. — [FHWA-HRT-24-148 (PDF)](https://rosap.ntl.bts.gov/view/dot/77388/dot_77388_DS1.pdf)
- FHWA-HRT-22-090 (Sept 2022) is a synthesis with chapters on major corrosion cases including Mid-Bay. — [FHWA-HRT-22-090 (PDF)](https://highways.dot.gov/sites/fhwa.dot.gov/files/2022-09/FHWA-HRT-22-090.pdf)
- Niles Channel Bridge (Florida Keys): in 1999 one external tendon was found failed after 16 years due to intensive corrosion in a grout void formed by bleed water. — [FHWA case summary](https://highways.dot.gov/media/56751)
- Mid-Bay Bridge (Florida): strand corrosion occurred where grout voids and bleed water were present, leading to replacement of several tendons; FDOT's 2001 "Mid-Bay Bridge Post-Tensioning Evaluation" covers inspections, grout testing, magnetic-flux testing and repairs. — [FDOT/rosap document (PDF)](https://rosap.ntl.bts.gov/view/dot/68945/dot_68945_DS1.pdf); [FDOT Temporary Design Bulletin C01-01 (PDF)](https://fdotwww.blob.core.windows.net/sitefinity/docs/default-source/structures/bulletins/2001/temporarydesignbulletinc01-01.pdf)
- Varina-Enon Bridge (Virginia, built ~1990): voids found in many tendons in 2001 (strands not yet corroded), vacuum grouting in 2003–04; a failed tendon found 22 May 2007 attributed to bleeding and segregation of the water-cement grout; FHWA lists it as failure at 17 years near an anchorage, cause weak grout; two tendons replaced; a 2012 investigation found corrosion in 16 ducts, 8 severe. — [Sprinkel, VDOT experience with grouts (PTI Journal reprint)](https://www.post-tensioning.org/Portals/13/Files/PDFs/Publications/Reprints/2015%20August/Sprinkel-VDOT%20Experience%20with%20Grouts%20and%20Grouted%20PT%20Tendons.pdf); [ACI webinar slides, Sprinkel](https://concrete.org/portals/0/files/pdf/webinars/Sprinkel.pdf); [FHWA-HRT-24-148](https://rosap.ntl.bts.gov/view/dot/77388/dot_77388_DS1.pdf)
- FDOT methods for NDT of PT tendons. — [FDOT NDT Methods (PDF)](https://www.fdot.gov/docs/default-source/content-docs/structures/manuals/NDTMethods.pdf)
- UK: the Highways Agency introduced a ban on grouted post-tensioned concrete bridges in 1992 until satisfactory new standards and practices were introduced; producing them took four years, culminating in Concrete Society TR47. — [Concrete Society-linked paper (IHS)](https://cis.ihs.com//CIS/document/85343) (extract); [Scribd copy of PT grouting paper](https://www.scribd.com/document/383761602/PT-Grouting-Tendons-pdf)
- The updated BD 57/BA 57 included "lifting of the moratorium on internal grouted post-tensioned construction (excluding internal grouted post-tensioned segmental structures)". — [Standards for Highways (DMRB attachment)](https://standardsforhighways.co.uk/tses/attachments/2a072a9e-94f2-4390-81e1-8f51e6e462bf) (extract)
- One source describes the 1992 ban as "temporary" and "partially lifted" in 1996, retaining a ban on precast segmental bridges because of tendon protection at joints. — [ENR – Churchill Way viaduct article](https://enr.com/articles/47495-uk-contractor-to-raze-liverpools-churchill-way-viaduct); [Bridgeforum HA report SSR](https://www-old.bridgeforum.org/dir/ha/original/SSR-TRL-WP14.html?print=1)
- Concrete Society TR72 "Durable post-tensioned concrete structures" revises TR47 "Durable bonded post-tensioned concrete bridges" (2nd ed., 2001). — [IHS listing](https://cis.ihs.com//CIS/document/295590)
- Current UK guidance (CS 465 / formerly BD 54/15, "Management of post-tensioned concrete bridges") notes PT bridges are particularly vulnerable where internal grouted tendons pass through joints, at anchorages and over intermediate supports of continuous decks. — [IHS – Management of PT concrete bridges](https://cis.ihs.com/cis/document/329306)
- Liverpool's Churchill Way viaduct (PT) was demolished; ENR ties the UK special-inspection regime (PTSI) to the 1992 ban after two collapses (Ynys-y-Gwas and Melle, Belgium). — [ENR](https://enr.com/articles/47495-uk-contractor-to-raze-liverpools-churchill-way-viaduct)

### Inferences
- The common thread is not prestressing per se but loss of the grout/duct barrier: bleed water → voids at high points/anchorages → moisture/chlorides → localized strand corrosion, often invisible from outside. This drove modern practice: thixotropic prepackaged low-bleed grouts, plastic ducts, encapsulated anchorages, and multi-level protection (PL1–PL3 in fib/PTI terminology).
- Unbonded single-strand tendons in parking garages (chloride from de-icing salts, early unencapsulated systems with grease voids and exposed anchorages) are the building analogue; PTI encapsulated-system requirements arose from this, but this was not verified in reachable sources.

### Gaps
- No reachable primary source detailing unbonded-tendon corrosion in U.S. garages or PTI encapsulation requirements (PTI M10.2 etc.).
- Exact date the UK moratorium was lifted (1996 widely quoted) only supported by secondary/extract sources.
- Sunshine Skyway and Ringling bridge cases not checked.

## 5. Failure cases and lessons (verification of which are PT-related)

### Takeaway
Of the listed cases, Ynys-y-Gwas, Hammersmith Flyover, Varina-Enon/Niles/Mid-Bay, Troja footbridge (Prague), Morandi (prestressed-concrete-encased stays) and the FIU bridge are genuinely prestressing/PT-related; Champlain Towers South (conventionally reinforced flat plate) and de la Concorde (Laval, reinforced concrete, misplaced rebar) are not PT failures; "Kutná Hora" could not be verified as a PT failure.

### Cited Findings
**Ynys-y-Gwas (Wales, 1985) – PT, verified**
- Single-span segmental post-tensioned bridge built 1953; collapsed about 07:00 on 4 December 1985 without warning and with no traffic on it; cause: corrosion of longitudinal tendons at the segment joints. — [Bridgeforum failure database](https://www-old.bridgeforum.org/dir/collapse/bridge/1985GB1.html); [TRID – Collapse of a segmental post-tensioned concrete bridge](https://trid.trb.org/View/308412)
- Used as a case study for reliability analysis of deteriorated PT bridges. — [Structurae – Ynys-y-Gwas reliability paper](https://structurae.net/en/literature/journal-article/reliability-analysis-of-deteriorated-post-tensioned-concrete-bridges-the-case-study-of-ynys-y-gwas-bridge-in-uk)
- Lesson: segment joints with no continuous duct sealing let chloride-laden water reach tendons; this plus Melle (Belgium) triggered the 1992 UK ban. — [ENR](https://enr.com/articles/47495-uk-contractor-to-raze-liverpools-churchill-way-viaduct)

**Hammersmith Flyover (London) – PT, verified**
- 1960s prestressed segmental flyover; serious corrosion of the original post-tensioning from water and salt ingress; TfL closed it in late December 2011 (23 Dec reported); Freyssinet emergency Phase 1 completed May 2012 (reopened at full load capacity 28 May 2012); Phase 2 (Ramboll-led, ~£100m) completed 2015 replaced/supplemented tendons with new internal and external PT. — [Freyssinet UK project page](https://freyssinet.co.uk/additional-post-tensioning-strengthening-concrete-repair-hammersmith-flyover-strengthening-hammersmith-west-london); [Ramboll project page](https://www.ramboll.com/en-gb/projects/transport/hammersmith-flyover); [Constructing Excellence case study (PDF)](https://constructingexcellence.org.uk/wp-content/uploads/2017/01/CE-Hammersmith-Flyover-IIP-Design-Case-Study.pdf)
- Life-extension claims conflict (Ramboll states 70 years; other sources 15 years). — [Ramboll](https://www.ramboll.com/en-gb/projects/transport/hammersmith-flyover)
- Cambridge (Burgoyne) involved in assessment; acoustic monitoring of wire breaks used. — [Cambridge Enterprise news](https://www.enterprise.cam.ac.uk/news/concrete-expert-flyover-rescue/)

**Morandi / Polcevera Viaduct (Genoa, 14 Aug 2018) – prestressed stays, verified**
- Partial collapse killed 43; stays were steel tendons encased in prestressed concrete; corrosion of stay tendons central (≈30% of tendons corroded at pier 11 in the 1990s); few stays gave no redundancy. — [ENR – cable design eyed](https://www.enr.com/articles/45055-cable-design-eyed-in-italy-bridge-collapse); [Wikipedia – Ponte Morandi collapse](https://en.wikipedia.org/wiki/Ponte_Morandi_collapse)
- Forensic paper (Invernizzi, Montagnoli, Carpinteri) argues combined very-high-cycle fatigue and corrosion caused sudden failure of a strand, then progressive collapse. — [Carpinteri et al. (PDF)](https://staff.polito.it/alberto.carpinteri/papers/938_CARPINTERI_MOD.pdf)
- Final judicial conclusions not confirmed in this session; treat corrosion-driven account as leading explanation. — [MDPI Applied Sciences 11(17) 8098](https://www.mdpi.com/2076-3417/11/17/8098)
- Lesson: prestressed-concrete-encased stays hide tendon condition from inspection; low redundancy.

**FIU pedestrian bridge (Miami, 15 Mar 2018) – PT involved, verified**
- Partially constructed concrete truss bridge failed at the member 11/12 nodal region about 13:46 while a crew was re-tensioning the post-tensioning rods (bars) within diagonal member 11 as an attempted remedy for cracking; 6 died (1 worker, 5 vehicle occupants). — [NTSB HWY18MH009 page](https://ntsb.gov/investigations/Pages/HWY18MH009.aspx); [NTSB HAR-19/02 (PDF)](https://www.ntsb.gov/investigations/accidentreports/reports/har1902.pdf)
- Probable cause: FIGG's load and capacity calculation errors in design of the member 11/12 node and connection to the deck; contributing: inadequate peer review (Louis Berger), failure to recognise significance of cracks, not closing the road; re-tensioning done without independent peer review. — [NTSB HWY18MH009](https://ntsb.gov/investigations/Pages/HWY18MH009.aspx); [ENR – NTSB errors by FIGG](https://www.enr.com/articles/47966-ntsb-errors-by-figg-led-to-fatal-bridge-collapse)
- Cracks appeared as soon as the span carried its own weight (after the move) and grew over 19 days; no redundancy in load path. — [NBC News](https://www.nbcnews.com/news/us-news/ntsb-finds-design-errors-bridge-collapsed-miami-killing-6-n936846)
- Lesson: PT was not the root cause (design of the node was), but re-tensioning added demand on an already-cracked node; never use stressing operations as an unreviewed remedy.

**Troja footbridge (Prague, 2 Dec 2017) – PT stress-ribbon, verified**
- Prestressed concrete stress-ribbon footbridge collapsed; experts (CTU) attributed it to breakage of corroded prestressing cables; moisture ingress through opening joints; deflection monitoring since 2013 showed nothing abnormal; prosecutors later charged two people citing inadequate safety review and poorly executed repairs; a sister bridge in Nymburk was closed. — [Archiweb – experts on corroded cables](https://archiweb.cz/en/n/home/odbornici-lavka-se-zritila-asi-kvuli-pretrzeni-zkorodovanych-lan); [Radio Prague – two charged](https://english.radio.cz/node/8107567); [Archiweb – Nymburk closure](https://www.archiweb.cz/en/n/home/nymburk-uzavrel-lavku-stejne-konstrukce-jako-byla-trojska-lavka)
- Lesson: deflection monitoring did not give warning of brittle tendon rupture.

**Champlain Towers South (Surfside, 2021) – NOT PT**
- NIST: reinforced concrete flat plate; collapse initiated by punching-shear failure of pool-deck slab-column connections weeks before; slab lightly reinforced, parts below half of required strength; added fill/pavers; corrosion of pool-deck steel. — [NIST technical findings (2026)](https://www.nist.gov/node/1918471); [STRUCTURE forensic analysis](https://www.structuremag.org/article/the-champlain-towers-south-collapsea-forensicengineering-analysis/); [ENR](https://www.enr.com/articles/63213-nist-report-details-how-design-construction-flaws-led-to-surfside-condo-collapse)
- Relevance: flat-plate punching and corrosion lessons transfer to PT flat plates, but it is not a PT case.

**De la Concorde overpass (Laval, 2006) – NOT PT (reinforced concrete)**
- Johnson Commission (Oct 2007): main cause misplaced reinforcement (and poor-quality concrete) in the cantilever seats; poor supervision/inspection magnified it. — [Canadian Consulting Engineer](https://canadianconsultingengineer.com/commission-reports-on-causes-for-laval-overpass-collapse); [Concorde Blvd exec summary (PDF)](https://cdm.syr.edu/wp-content/uploads/2014/10/Concorde_Blvd_ExecSummary.pdf)

### Inferences
- The recurring PT failure mechanism is hidden tendon corrosion at discontinuities (segment joints, anchorages, high-point voids, stay sleeves) leading to brittle, unwarned failure; secondary theme is unreviewed field operations on PT (FIU).
- "Kutná Hora/Concordia" in the brief may be confusion with Troja (Czech) and de la Concorde (Laval); the latter is not PT.

### Gaps
- Kutná Hora: no PT-failure case found; not verifiable.
- Melle bridge (Belgium, 1992) details not retrieved beyond its role in the UK ban.
- Sampoong (Seoul, 1995) is not PT (RC flat slab punching) — not researched in this session; stated as unverified.

## 6. Advantages / disadvantages and economics

### Takeaway
PT enables thinner, flatter, longer-span floors with less material and controlled deflection/cracking; disadvantages are specialist labour, sensitivity to construction quality, durability dependence on grout/encapsulation, and constraints on later alterations.

### Cited Findings
- Two-way PT flat plate: efficient, least depth and material use; typical 18–30 ft spans. — [ICC/PTI seminar (PDF)](https://iccsafe.org/wp-content/uploads/Design-of-Post-Tensioning-Building-Structures-min.pdf)
- Load balancing counteracts dead load, controlling deflection. — [Penn State AE guideline (PDF)](https://engr.psu.edu/AE/THESIS/portfolios/2006/fmb112/Guidelines%20for%20the%20Design%20of%20Post-tensioned%20Floors.pdf)
- Alterations require locating tendons and avoiding anchorages; unbonded tendons need de-tensioning when cut. — [Construction Canada](https://www.constructioncanada.net/how-to-evaluate-manage-post-tensioned-concrete/2/); [UTHM IJIE (PDF)](https://penerbit.uthm.edu.my/ojs/index.php/ijie/article/download/12702/5923/68146)

### Gaps
- No reachable quantitative cost-comparison study (e.g., % concrete/rebar saving) for PT vs RC slabs.

## 7. Monitoring and assessment of existing PT structures (NDT)

### Takeaway
Assessment relies on special inspections (UK PTSI), intrusive opening of ducts, magnetic flux/magnetic main-flux testing, GPR, acoustic monitoring of wire breaks and vacuum/grout testing; none reliably finds all corrosion, and deflection monitoring alone failed to warn at Troja.

### Cited Findings
- FDOT compiled NDT methods for PT tendons; Mid-Bay evaluation used grout testing and magnetic flux testing. — [FDOT NDT Methods (PDF)](https://www.fdot.gov/docs/default-source/content-docs/structures/manuals/NDTMethods.pdf); [FDOT Bulletin C01-01 (PDF)](https://fdotwww.blob.core.windows.net/sitefinity/docs/default-source/structures/bulletins/2001/temporarydesignbulletinc01-01.pdf)
- UK PTSI regime (special inspections of PT bridges) originated after the 1992 ban. — [ENR](https://enr.com/articles/47495-uk-contractor-to-raze-liverpools-churchill-way-viaduct)
- UK guidance on management of PT bridges (formerly BD 54/15). — [IHS](https://cis.ihs.com/cis/document/329306)
- Troja: deflection sensors since 2013 gave no warning. — [Archiweb](https://archiweb.cz/en/n/home/odbornici-lavka-se-zritila-asi-kvuli-pretrzeni-zkorodovanych-lan)
- Varina-Enon: voids identified and vacuum-grouted. — [Sprinkel (PTI reprint)](https://www.post-tensioning.org/Portals/13/Files/PDFs/Publications/Reprints/2015%20August/Sprinkel-VDOT%20Experience%20with%20Grouts%20and%20Grouted%20PT%20Tendons.pdf)

### Gaps
- No verified quantitative performance of each NDT method; FHWA NDT reports (e.g., FHWA-HRT-13/14-series) not readable in session.

## 8. Use in Turkey (ardgermeli döşeme)

### Takeaway
Evidence of Turkish PT practice found in this session is thin: Freysas (Freyssinet's Turkish arm) markets "Ardgermeli Döşemeler" with İstanbul/Ankara projects; Turkish academic slab-cost literature (DergiPark) compares conventional slab types (plak, asmolen, mantar) and rarely PT.

### Cited Findings
- Freysas brochure "Döşemeler / Ardgermeli Döşemeler" lists İstanbul and Ankara projects and an "Ardgerme Metodu" section (could not open to extract project types). — [Freysas brochure (PDF)](https://freysas.com.tr/Uploads/PageFiles/80714086-3d17-45a1-9019-5c2d22fe7c25.pdf)
- Turkish slab cost studies: asmolen slabs were 1.33–15.37% more expensive than plak slabs across studied building types (Bikçe & Akyol); other DergiPark works compare kirişli plak, mantar and asmolen per TBDY 2018 — PT not among them. — [DergiPark FÜMBD (Bikçe & Akyol)](https://dergipark.org.tr/en/pub/fumbd/issue/29393/314648); [DergiPark article file](https://dergipark.org.tr/tr/download/article-file/304859)
- Useful terms: ardgermeli (post-tensioned), öngerilmeli (prestressed), ardgerme kablosu/halat (tendon/strand), aderanslı/aderanssız (bonded/unbonded), enjeksiyon (grouting), germe (stressing), ankraj (anchorage), plak/asmolen/mantar/kirişsiz döşeme (solid/ribbed/flat-slab with drop panel/flat plate). — terms used in [Freysas brochure](https://freysas.com.tr/Uploads/PageFiles/80714086-3d17-45a1-9019-5c2d22fe7c25.pdf) and [DergiPark FÜMBD](https://dergipark.org.tr/en/pub/fumbd/issue/29393/314648) (partially; "aderanslı/aderanssız" and "enjeksiyon" are standard Turkish engineering usage, not verified in a fetched source)

### Inferences
- PT in Turkey appears supplier-led (international PT companies' local branches) and concentrated in large-span commercial/parking projects; design generally references ACI 318/PTI or Eurocode 2 since TS 500 treats prestressing only lightly (TS 3233 is the Turkish prestressed concrete standard) — this is an inference, not verified.

### Gaps
- No IMO seminar, Turkish guidance document, or list of AVM/otopark PT projects was verified; freysas.com.tr not reachable for content extraction.
- No verified data on seismic design constraints for PT slabs under TBDY 2018 (e.g., slab-column connections in flat-plate systems).
