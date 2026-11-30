# Code Design Provisions for Post-Tensioned (Ardgermeli / Öngerilmeli) Concrete Members: ACI 318-19/-25, EN 1992-1-1:2004/:2023, TS 500 / TS 3233 / TBDY 2018

> **How to read these notes (important for the report writer).**
> - **Session limits.** WebSearch worked, but every WebFetch failed with DNS/allow-list errors: informedinfrastructure.com, concrete.org, docs.bentley.com and ace.il.pw.edu.pl were tried. No full standard or paper text could be opened. The search snippets do confirm many items, and those are marked **[snippet-verified]**.
> - **Recalled code text.** Many exact equations and limits come from the researcher's working knowledge of the code text. They are marked **[code-recall, verify]** and cite the standard (or a public copy of it) as the source. I believe they are correct for the stated edition, but the report should present them as "per the code text, to be checked against the adopted edition." They should not be treated as independently web-verified.
> - **Turkish terms.** ardgermeli = post-tensioned, öngerilmeli = prestressed, öngerme = prestressing, kablo / halat = tendon / strand, ankraj = anchorage, kılıf = duct/sheathing, enjeksiyon = grouting, aderanslı / aderanssız = bonded / unbonded, kirişsiz döşeme / plak döşeme = flat plate/slab, zımbalama = punching, diyafram = diaphragm, süneklik = ductility, taşıyıcı sistem davranış katsayısı (R) = response modification factor.

---

## 1. Edition landscape and what changed (ACI 318-19 → 318-25; EN 1992-1-1:2004 → :2023; Turkish codes)

### Takeaway
ACI 318-25 is the current US edition, released July 2025 and expected in the 2027 IBC. Its main prestressed changes are a revised required concrete strength at transfer and removal of the approximate (simplified) Vc method for prestressed members. A new joint ACI/PTI CODE-320-25 now covers PT buildings specifically. In Europe, the second-generation EN 1992-1-1:2023 replaces the 2004 shear and punching expressions with CSCT/size-effect-based formulas. In Türkiye, TS 500 covers only reinforced concrete. Prestressed design formally relies on the old TS 3233 or, in practice, on TS EN 1992-1-1 and ACI 318. TBDY 2018 has no dedicated PT chapter that could be found.

### Cited Findings
- ACI 318-25: "the main two [prestressed changes] being changes in the required concrete strength at initial transfer of prestress and removal of the approximate shear method", made to align with current practice. A lower bound on the concrete shear contribution Vc was also added, and the SFRC shear provisions were realigned **[snippet-verified]**. Sources: [Informed Infrastructure – ACI CODE-318-25 updates](https://informedinfrastructure.com/post/code-update-aci-code-318-25-updates-you-need-to-know); [ICC – Overview of Significant Changes in ACI 318-25](https://shop.iccsafe.org/part-1-an-overview-of-significant-changes-in-aci-318-25.html).
- ACI released the print edition of ACI 318-25 on July 9 (2025), and it is expected to be adopted by the 2027 IBC. Other 318-25 changes: a sustainability appendix, a performance-based wind design appendix, post-installed reinforcing bar provisions and shear-friction changes **[snippet-verified]**. Sources: [ENR](https://www.enr.com/articles/61066-aci-318-25-structural-concrete-code-update-adds-sustainability-guide-performance-based-wind-design); [BD+C](https://www.bdcnetwork.com/home/news/55264945/new-standard-for-structural-concrete-released).
- ACI/PTI CODE-320-25 is a new joint code giving "minimum requirements … for the materials, design, and detailing of post-tensioned concrete buildings", for both bonded and unbonded tendons. It is formatted consistently with ACI 318 **[snippet-verified]**. Sources: [Roads & Bridges – ACI, PTI release new joint code](https://www.roadsbridges.com/road-construction/news/55285137/aci-pti-release-new-joint-code-for-post-tensioned-concrete); [ACI 320-25 preview PDF](https://concrete.org/Portals/0/Files/PDF/Previews/320-25_preview.pdf).
- The companion precast code ACI/PCI 319-25 has an erratum in 24.5.3.2 changing f'c to f'ci in the transfer-stress clause. This is evidence that the transfer provisions were reworked in the 2025 cycle **[snippet-verified]**. Source: [PCI 319-25 Errata](https://www.pci.org/PCI_Docs/Design_Resources/Guides_and_manuals/319-25_Errata.pdf).
- ACI 318-19 revised the definition of Acf (used in the 8.6.2.3 minimum bonded reinforcement) to "the greater gross cross-sectional area of the slab-beam strips" of the two orthogonal equivalent frames, "to avoid confusion with the term 'equivalent frames'" **[snippet-verified]**. Source: [PTI Journal 2020 (Baxi)](https://www.post-tensioning.org/Portals/13/Files/PDFs/Publications/Reprints/2020_December/PJ2020_V16_N2_Baxi.pdf).
- EN 1992-1-1:2023 (second generation): punching provisions are based on the Critical Shear Crack Theory (CSCT) with a closed-form formula, replacing iterative CSCT. The revision includes "significant changes to shear at interfaces, punching, and anchorage and laps". A TU Delft study found the new one-way shear formula predicts prestressed members without shear reinforcement more accurately than the 2004 formula, which was criticised for ignoring size effect **[snippet-verified]**. Sources: [Archives of Civil Eng. – EN 1992-1-1:2023 punching](https://ace.il.pw.edu.pl/EN-1992-1-1-2023-a-new-look-at-the-issue-of-punching-shear-design,207106,0,2.html); [Peikko – next-generation Eurocode 2](https://peikko.com/blog/next-generation-eurocode-2/); [TU Delft repository](https://repository.tudelft.nl/file/File_17d84320-ddec-45e5-b4c5-518b1f05e13c?preview=1); [JRC 2G Eurocodes Workshop EN1992 slides (2025)](https://eurocodes.jrc.ec.europa.eu/sites/default/files/2025-08/2025_2G-Eurocodes-Workshop_EN1992_Final_website.pdf).
- EN 1992-1-2:2023 (fire) changed the elevated-temperature properties of prestressing steel and the spalling treatment. It notes that some earlier tabulated data were on the unsafe side compared with advanced methods **[snippet-verified]**. Source: [Hormigón y Acero – new EN 1992-1-2](https://hormigonyacero.com/index.php/ache/article/download/3096/293).
- Turkish practice: Turkish certification documents list "TS 3233 Öngerilmeli Beton Yapıların Hesap ve Yapım Kuralları" as the reference for öngerme work. They list it alongside TS EN 1992 (Eurocode 2), TS 500, and TS 9967 (prefabricated reinforced and prestressed concrete) **[snippet-verified]**. Sources: [MYK – Öngerme Ustası Seviye 3 draft](https://www.myk.gov.tr/images/articles/editor/Taslak_OngermeUstasi_S3.pdf); [MYK – Öngermeci Seviye 3](https://www.myk.gov.tr/images/articles/editor/180912/DB_ngermecisi_Seviye_3EKL.pdf).
- A thesis by Dönmez (İTÜ, 2018) notes that TS 500 punching rules do not yet include the size effect **[snippet-verified]**. Source: search result summary pointing to [İTÜ Polen repository](https://polen.itu.edu.tr/bitstream/11527/6721/1/8148.pdf) (note: the exact thesis-to-URL mapping in the search summary was not confirmed).

### Inferences
- For a Turkish PT design today, the defensible workflow seems to be as follows. Use TBDY 2018 for seismic demand and system rules, TS 500 for the reinforced-concrete parts and punching baseline, and either TS EN 1992-1-1 (2004 generation) or ACI 318 for the prestress-specific checks. TS 3233 (1979 generation, pre-limit-state) would serve as the formal national prestressed reference. This is inferred from the standards cited together in MYK documents and the absence of PT clauses in TS 500.
- The "βp" term in the task brief's punching equation is ACI 318-11 notation. In ACI 318-14/-19 it is written as the lesser of two expressions in Table 22.6.5.5, described in Section 4 below.

### Gaps
- The new ACI 318-25 transfer-strength numbers and the exact replacement text for the deleted approximate Vc method were not found. The ACI/PTI 320-25 content could not be fetched (concrete.org was blocked).
- TS 3233 publication year, current status (active or withdrawn) and its allowable-stress tables were not found online. The researcher recalls a 1979 date, but this is not verified.
- No public source confirmed whether Türkiye has published a TS EN 1992-1-1:2023 adoption, or its National Annex values.

---

## 2. Service (SLS) stress limits and member classification

### Takeaway
ACI uses the Class U/T/C tension classification. Two-way PT slabs must be Class U with ft ≤ 0.5√f'c (MPa). Compression limits are 0.60 f'ci at transfer (0.70 f'ci at the ends of simply supported members) and 0.45/0.60 f'c in service. EC2 (2004) limits compression to 0.6 fck(t) at transfer and 0.6 fck (characteristic) / 0.45 fck (quasi-permanent, linear creep) in service. It controls cracking by exposure-class-dependent decompression or wk limits in Table 7.1N.

### Cited Findings
**ACI 318-19 (SI units, MPa)**, all **[code-recall, verify]** against [ACI 318-19 (ACI store)](https://www.concrete.org/store/productdetail/itemid/31899.aspx):
- Table 24.5.2.1 classes, by extreme-fiber tension ft in the precompressed tensile zone under service loads:
  - Class U: ft ≤ 0.62√f'c.
  - Class T: 0.62√f'c < ft ≤ 1.0√f'c.
  - Class C: ft > 1.0√f'c.
- Prestressed two-way slabs (8.3.4.1 and the Table 24.5.2.1 note) shall be designed as Class U with ft ≤ 0.50√f'c (6√f'c psi). Class U sections use gross-section properties for stress and deflection calculations.
- Transfer (Table 24.5.3.1): compression ≤ 0.70 f'ci at the ends of simply supported members and ≤ 0.60 f'ci elsewhere.
- Transfer tension (24.5.3.2): ≤ 0.50√f'ci at ends of simply supported members and ≤ 0.25√f'ci elsewhere, unless bonded reinforcement is provided to resist the total tension force.
- Service compression (Table 24.5.4.1, Classes U and T): ≤ 0.45 f'c for prestress plus sustained load, and ≤ 0.60 f'c for prestress plus total load.
- Class C members need crack-control spacing per 24.3.2, with the prestressing-steel stress change Δfps limited (≈250 MPa / 36 ksi) per 24.3.2.2.
- Tendon stress limits (Table 20.3.2.5.1):
  - At jacking: ≤ 0.94 fpy and ≤ 0.80 fpu (and ≤ the manufacturer's maximum).
  - Immediately after transfer: ≤ 0.82 fpy and ≤ 0.74 fpu.
  - At post-tensioning anchorages and couplers immediately after force transfer: ≤ 0.70 fpu.
- Recent ACI research confirms the unbonded fps stress limitations "are not imposed on bonded systems" (context for 20.3.2.4) **[snippet-verified]**. Source: [PTI Journal Baxi 2020](https://www.post-tensioning.org/Portals/13/Files/PDFs/Publications/Reprints/2020_December/PJ2020_V16_N2_Baxi.pdf).

**EN 1992-1-1:2004**, **[code-recall, verify]** against [EN 1992-1-1:2004 public copy](https://www.slideshare.net/LeQuyenNguyen2/en1992112004pdf):
- §5.10.2.1, maximum stress at tensioning: σp,max = min(k1·fpk; k2·fp0,1k), recommended k1 = 0.8, k2 = 0.9.
- §5.10.3(2), initial stress after transfer: σpm0 = min(k7·fpk; k8·fp0,1k), recommended k7 = 0.75, k8 = 0.85.
- §5.10.2.2, concrete at transfer: σc ≤ 0.6 fck(t). For pre-tensioned elements this may rise to k6·fck(t) = 0.7 fck(t) if justified. If σc > 0.45 fck(t), non-linear creep must be considered.
- §7.2(2): σc ≤ k1·fck = 0.6 fck under the characteristic combination where exposure is XD, XF or XS, unless the concrete is confined.
- §7.2(3): if σc > k2·fck = 0.45 fck under quasi-permanent loads, non-linear creep must be considered.
- §7.2(5): steel stress under the characteristic combination is ≤ 0.8 fyk for reinforcement and ≤ k5·fpk = 0.75 fpk for tendons (mean value of prestress).
- Table 7.1N, recommended wmax (mm):

  | Exposure | RC and unbonded PT (quasi-permanent) | Bonded PT (frequent) |
  |---|---|---|
  | X0, XC1 | 0.4 (appearance) | 0.2 |
  | XC2–XC4 | 0.3 | 0.2 + decompression check under quasi-permanent loads |
  | XD1, XD2, XS1–XS3 | 0.3 | Decompression under frequent loads |

- **[snippet-verified]**: decompression is checked for XC2, XC3 and XC4 under the quasi-permanent combination and for XD and XS under the frequent combination. For bonded PT, decompression is the governing crack check. The check confirms the whole bonded tendon lies ≥ 25 mm inside concrete in compression (§7.3.1(5)). Bonded tendons count for crack control only if the bars/tendons within hc,eff are at average spacing ≤ 300 mm. Source: [Bentley RAM Concept – EC2 7.3.1 crack width assessment](https://DOCS.BENTLEY.COM/LiveContent/web/RAM%20Concept%20Help-v17/en/GUID-6C29B783-36E8-43BA-9F3A-A7904182934B.html).
- Table 7.1N (UK: Table NA.4) separates "RC or unbonded" members from "prestressed members with bonded tendons" **[snippet-verified]**. Source: [Concrete Centre lecture 6 – deflection and crack control](https://concretecentre.com/tcc/media/tccmedialibrary/presentations/lecture-6-deflection-and-crack-control-cg-26-oct-16.pdf).

### Inferences
- An ACI unbonded PT flat plate is in effect a "no cracking" design in service, with ft ≤ 0.5√f'c ≈ 2.7 MPa for C40. EC2 allows unbonded PT slabs to crack up to wmax = 0.3 mm (XC2–XC4, quasi-permanent), because unbonded members fall in the RC column. EC2 is therefore more permissive on tension and stricter on bonded tendons in aggressive exposures (decompression).
- The ACI 0.45 f'c sustained-load limit and the EC2 0.45 fck linear-creep threshold coincide numerically, but they rest on different strength definitions (specified f'c vs characteristic fck).

### Gaps
- EN 1992-1-1:2023 SLS clause numbers and whether Table 7.1N values or the decompression concept changed could not be verified, because the 2023 text was not accessible.
- TS 3233 allowable stresses (transfer and service) were not found. TS 500 has no prestressed stress limits.
- No source found for how ACI 318-25 changed the transfer compression limits or the f'ci requirement.

---

## 3. ULS flexure: fps (bonded and unbonded), minimum strength, slab minimum bonded reinforcement, tendon spacing, minimum precompression

### Takeaway
ACI gives closed-form fps equations for bonded (20.3.2.3.1, with γp) and unbonded (20.3.2.4.1, split at span/depth = 35) tendons. EC2 instead uses strain compatibility for bonded tendons and a default Δσp,ULS = 100 MPa for unbonded tendons (§5.10.8). ACI 8.6.2 adds PT-slab-specific rules: a minimum average precompression of 0.9 MPa, minimum bonded reinforcement (0.00075 Acf over columns; Nc/(0.5 fy) in positive moment regions when ft > 0.17√f'c), and 1.2 Mcr for bonded tendons. Tendon spacing is limited to 8h or 1.5 m.

### Cited Findings
**ACI 318-19 fps**, **[code-recall, verify]**, [ACI 318-19](https://www.concrete.org/store/productdetail/itemid/31899.aspx):
- Bonded tendons, 20.3.2.3.1, valid if fse ≥ 0.5 fpu:
  - fps = fpu·{1 − (γp/β1)·[ρp·fpu/f'c + (d/dp)·(fy/f'c)·(ρ − ρ′)]}
  - γp = 0.55 for fpy/fpu ≥ 0.80, 0.40 for ≥ 0.85, and 0.28 for ≥ 0.90 (low-relaxation strand).
  - Alternatively, fps by strain compatibility (20.3.2.3).
- Unbonded tendons, 20.3.2.4.1 (SI), valid if fse ≥ 0.5 fpu:
  - ln/h ≤ 35: fps = least of [fse + 70 + f'c/(100ρp)], [fse + 420] and fpy.
  - ln/h > 35: fps = least of [fse + 70 + f'c/(300ρp)], [fse + 210] and fpy.
  - In psi the equations are fse + 10,000 + f'c/(100ρp) ≤ fse + 60,000, and fse + 10,000 + f'c/(300ρp) ≤ fse + 30,000.
- **[snippet-verified]** For unbonded sections with span/depth ≤ 35, fps "is the least of the empirical Equations 1, 2, and 3, per ACI 318-19 section 20.3.2.4.1", with a separate set for > 35. Test specimens' unbonded tendon strains exceeded yield, suggesting the ACI 318-19 limits may be conservative. Source: [EJSE paper on unbonded PT](https://ejsei.com/EJSE/article/download/483/383/2910).
- Ductility: sections are tension-controlled (φ = 0.90) when εt ≥ 0.005 and compression-controlled at εt ≤ εty (21.2.2). Strain compatibility is permitted in all cases.
- Minimum strength:
  - 9.6.2.1 (beams with bonded prestressed reinforcement): As + Aps adequate for φMn ≥ 1.2 Mcr. Waived if φVn and φMn ≥ 2× required.
  - 8.6.2.2 (two-way slabs with bonded tendons): the same 1.2 × cracking-load requirement.
  - Unbonded members are not subject to 1.2 Mcr. Instead they must meet the minimum bonded reinforcement of 9.6.2.3 (beams: As,min = 0.004 Act) and 8.6.2.3 (slabs).

**ACI 318-19 two-way PT slab rules**, **[code-recall, verify]** except where marked:
- 8.6.2.1: effective prestress Aps·fse shall give a minimum average compressive stress of 0.9 MPa (125 psi) on the slab section tributary to the tendon or tendon group.
- 8.6.2.3 / Table 8.6.2.3, minimum bonded deformed reinforcement in slabs with unbonded tendons:
  - Positive moment, ft ≤ 0.17√f'c (2√f'c psi): none required.
  - Positive moment, 0.17√f'c < ft ≤ 0.50√f'c: As,min = Nc/(0.5 fy), where Nc is the resultant tensile force in the concrete under service D + L.
  - Negative moment at columns: As,min = 0.00075·Acf.
  - **[snippet-verified]** "0.00075 times Acf". Bars go within 1.5h each side of the column face, with at least 4 bars each direction at spacing ≤ 300 mm (12 in). Positive-moment bonded reinforcement is required where the tensile stress exceeds a threshold (value garbled in snippet). Sources: [Design of Post-Tensioning Building (slides)](https://pt.slideshare.net/ChandrasekaranA3/designofposttensioningbuildingstructuresminpdf); [VTechWorks thesis](https://vtechworks.lib.vt.edu/server/api/core/bitstreams/9093ca2a-879b-4c06-8db8-81593d473d76/content); [Bentley RAM Concept – 8.6.2.3 support minimum](https://DOCS.BENTLEY.COM/LiveContent/web/RAM%20Concept%20Help-v17/en/GUID-9A145FD9-8898-4A30-9C58-150250C222BB.html).
- Detailing (8.7.5.3): positive-moment bonded bars have length ≥ ln/3, centred in the positive moment region. Negative-moment bonded bars extend ≥ ln/6 each side of the support face.
- Tendon spacing (8.7.5.4): in at least one direction, ≤ the lesser of 8h and 1.5 m (5 ft). Additional bonded reinforcement is needed at slab edges where tendon spacing > 1.37 m (54 in).
- Structural integrity (8.7.5.6): at least two tendons in each direction pass through the column core (or are anchored there). Banded/distributed tendon layouts are permitted.

**EN 1992-1-1:2004**, **[code-recall, verify]**, [EN 1992-1-1:2004 copy](https://www.slideshare.net/LeQuyenNguyen2/en1992112004pdf):
- Bonded tendons: section analysis per §6.1 with the strain εp(0) of the prestress added. Prestressing steel uses the bilinear stress-strain of §3.3.6 (fpd = fp0,1k/γs; εud = 0.9 εuk recommended).
- Unbonded tendons: §5.10.8(1) generally requires the whole-member deformation to be considered. If not calculated, §5.10.8(2) takes σp,0 + Δσp,ULS with recommended Δσp,ULS = 100 MPa (NDP).
- If the stress increase is calculated from member deformation, mean properties are used and γΔP,sup = 1.2 / γΔP,inf = 0.8 apply (linear analysis; NDP).
- Minimum reinforcement: §9.2.1.1(4) allows unbonded or external tendons to be ignored in the As,min check. Brittle-failure avoidance per §5.10.1(5)P uses methods (a)–(c), e.g. minimum reinforcement per §9.2.1.
- EC2 has no flat-slab tendon spacing rule. UK practice uses Concrete Society TR43 (not verified this session).
- **[snippet-verified]** RAM Concept implements a separate "TR-43 5.8.8 PT minimum reinforcement (UK National Annex only)". Source: [Bentley – TR-43 5.8.8](https://DOCS.BENTLEY.COM/LiveContent/web/RAM%20Concept%20Help-v17/en/GUID-9DC7AD04-6A4F-4331-B74C-581FBF4A9CC9.html).

**EN 1992-1-1:2023**: no verified clause text was obtained (see Gaps).

### Inferences
- ACI's unbonded fps for slabs (ln/h > 35) gives roughly fse + 70 to fse + 210 MPa (bounded). EC2's default +100 MPa is therefore of the same order as ACI for slender slabs, but EC2 applies no span/depth distinction.
- 0.9 MPa minimum precompression plus a maximum tendon spacing of 8h / 1.5 m are ACI-specific rules with no direct EN 1992-1-1:2004 equivalent. UK designers borrow them from TR43.

### Gaps
- Whether ACI 318-25 renumbered or changed 8.6.2.1–8.6.2.3 or 20.3.2.4 is not confirmed.
- The EN 1992-1-1:2023 treatment of unbonded tendon stress at ULS (whether Δσp,ULS = 100 MPa is retained) was not verified.
- TS 3233 / TS 500 equivalents for fps and minimum bonded reinforcement were not found.

---

## 4. Shear: one-way (beams) and punching (flat plates)

### Takeaway
ACI 318-19 offers an approximate Vc (deleted in 318-25) and detailed Vci/Vcw for prestressed beams. For PT flat plates, 22.6.5.5 gives vc = 0.29λ√f'c (or the αs-dependent value) + 0.3 fpc + Vp/(bo·d). EC2 2004 adds k1·σcp (k1 = 0.15 for beams, 0.1 for punching) to the empirical CRd,c formula, raises VRd,max through αcw, and reduces web width for ducts. EN 1992-1-1:2023 moves to CSCT-based closed-form expressions with size and aggregate effects (ddg).

### Cited Findings
**ACI 318-19 one-way shear for prestressed members**, **[code-recall, verify]**, [ACI 318-19](https://www.concrete.org/store/productdetail/itemid/31899.aspx):
- Approximate method (Table 22.5.6.2), applicable if Aps·fse ≥ 0.4(Aps·fpu + As·fy):
  - Vc = (0.05λ√f'c + 4.8·Vu·dp/Mu)·bw·d, with Vu·dp/Mu ≤ 1.0.
  - Limits: 0.17λ√f'c·bw·d ≤ Vc ≤ 0.42λ√f'c·bw·d.
  - **ACI 318-25 removed this approximate method** **[snippet-verified]**, [Informed Infrastructure](https://informedinfrastructure.com/post/code-update-aci-code-318-25-updates-you-need-to-know).
- Detailed method (22.5.6.3), Vc = lesser of Vci and Vcw:
  - Vci = 0.05λ√f'c·bw·dp + Vd + (Vi·Mcre/Mmax) ≥ 0.14λ√f'c·bw·d
  - Mcre = (I/yt)·(0.5λ√f'c + fpe − fd)
  - Vcw = (0.29λ√f'c + 0.3 fpc)·bw·dp + Vp, with dp ≥ 0.8h.
- Duct effect on web width (22.5.?): for grouted ducts the web width is reduced by ½ the duct diameter; for ungrouted ducts, by the full diameter. Clause location to verify.

**ACI 318-19 punching (two-way) in PT slabs**, **[code-recall, verify]**:
- Table 22.6.5.5: vc = lesser of
  - (a) 0.29λ√f'c + 0.3 fpc + Vp/(bo·d)
  - (b) 0.083(1.5 + αs·d/bo)λ√f'c + 0.3 fpc + Vp/(bo·d)
  - where αs = 40 (interior), 30 (edge), 20 (corner). This is the ACI 318-11 "βp" form (βp = lesser of 3.5 and (αs·d/bo + 1.5) in psi units).
- Applicability (22.6.5.4): bonded reinforcement per 8.6.2.3 and 8.7.5.3; no part of the column cross-section closer to a discontinuous edge than 4h; √f'c ≤ 5.8 MPa (f'c ≤ 34 MPa used in the equation); fpc in each direction ≥ 0.9 MPa and ≤ 3.5 MPa.
- If these conditions are not met, the slab is treated as nonprestressed: 318-19 Table 22.6.5.2 with the size-effect factor λs and ρw-dependent terms introduced in 318-19 for nonprestressed two-way shear.
- d for prestressed punching need not be taken < 0.8h.
- **[snippet-verified]** Prestress affects punching "favorably" through precompression and through the vertical component of inclined tendons near the column. Codes' approaches "may differ significantly". Sources: [Clément, Ramos, Fernández Ruiz, Muttoni – Design for punching of prestressed concrete slabs (Structural Concrete 2013)](https://typeset.io/pdf/design-for-punching-of-prestressed-concrete-slabs-3v9zuzmmxc.pdf); [EPFL Infoscience record](https://infoscience.epfl.ch/record/186975?ln=fr).

**EN 1992-1-1:2004 one-way shear**, **[code-recall, verify]**, [EN 1992-1-1:2004 copy](https://www.slideshare.net/LeQuyenNguyen2/en1992112004pdf):
- §6.2.2(1): VRd,c = [CRd,c·k·(100ρl·fck)^(1/3) + k1·σcp]·bw·d ≥ (vmin + k1·σcp)·bw·d
  - CRd,c = 0.18/γc; k = 1 + √(200/d) ≤ 2.0; k1 = 0.15; σcp = NEd/Ac < 0.2 fcd; vmin = 0.035·k^(3/2)·fck^(1/2).
- §6.2.2(2), uncracked prestressed regions (σct ≤ fctd): VRd,c = (I·bw/S)·√(fctd² + αl·σcp·fctd).
- §6.2.3(3): VRd,max = αcw·bw·z·ν1·fcd/(cotθ + tanθ).
  - αcw = 1 (non-prestressed); 1 + σcp/fcd for 0 < σcp ≤ 0.25 fcd; 1.25 for 0.25 fcd < σcp ≤ 0.5 fcd; 2.5(1 − σcp/fcd) for 0.5 fcd < σcp < fcd.
- §6.2.3(6), web with ducts of diameter φ > bw/8:
  - bw,nom = bw − 0.5Σφ for grouted metal ducts.
  - bw,nom = bw − 1.2Σφ for non-grouted ducts, grouted plastic ducts and unbonded tendons.
  - If φ ≤ bw/8 (grouted metal ducts), bw,nom = bw.
- §6.2.1(4)/(6): design shear may include the effect of the inclined tendon component Vpd (in the VEd = VEd,0 − Vccd − Vtd framework).

**EN 1992-1-1:2004 punching**, partly **[snippet-verified]**:
- §6.4.4(1): vRd,c = CRd,c·k·(100ρl·fck)^(1/3) + k1·σcp ≥ vmin + k1·σcp, with k1 = 0.1 and σcp = (σcy + σcz)/2.
- **[snippet-verified]** the k1·σcp term with k1 = 0.1, and CRd,c = 0.18/γc (vendor note: 0.15/γc mentioned for some slab/foundation cases). Source: [Dlubal – EC2 6.4.4 formula](https://www.dlubal.com/en/support-and-learning/support/formulas/001303).
- σcy, σcz = NEd/Ac in each direction, from prestress in compression. Basic control perimeter u1 at 2d. vRd,max (NDP, commonly 0.4ν·fcd; raised to 0.5ν·fcd in the 2014 amendment) is checked at the column face u0.
- The vertical component of inclined tendons crossing the control section may be counted favourably (Vpd), and the EPFL paper confirms the mechanism (above). The exact EC2 clause text was not verified.

**fib Model Code 2010 / CSCT**, **[code-recall, verify]**, consistent with the EPFL papers above:
- VRd,c = kψ·(√fck/γc)·b0·dv, with kψ = 1/(1.5 + 0.9·kdg·ψ·d) ≤ 0.6 and kdg = 32/(16 + dg) ≥ 0.75.
- Level II: ψ = 1.5·(rs/d)·(fyd/Es)·[(msd − mPd)/mRd]^1.5, where mPd is the decompression moment from prestress, i.e. prestress reduces slab rotation.

**EN 1992-1-1:2023**:
- **[snippet-verified]** punching (Section 8.4) is CSCT-derived and closed-form. The revised one-way shear formula (8.2) better captures prestressed members without shear reinforcement. Sources: [ACE paper](https://ace.il.pw.edu.pl/EN-1992-1-1-2023-a-new-look-at-the-issue-of-punching-shear-design,207106,0,2.html); [Springer Materials & Structures 2025](https://link.springer.com/article/10.1617/s11527-025-02649-2); [TU Delft](https://repository.tudelft.nl/file/File_17d84320-ddec-45e5-b4c5-518b1f05e13c?preview=1); [TU Delft thesis on prestressed flat slabs EC2 vs draft](https://repository.tudelft.nl/file/File_b2239f01-7ad5-4b0b-ac71-4ff998840a7d).
- **[code-recall, verify — lower confidence]** One-way: τRd,c = (0.66/γV)·(100ρl·fck·ddg/d)^(1/3) ≥ τRdc,min, with ddg = 16 + Dlower ≤ 40 mm. Normal force and prestress enter through a modification factor (kvp) and the effective shear span.
- **[code-recall, verify — lower confidence]** Punching: τRd,c = (0.6/γV)·kpb·(100ρl·fck·ddg/dv)^(1/3) ≤ (0.5/γV)·√fck, with the control perimeter b0,5 at dv/2 and kpb a shear-gradient factor. Prestress effects enter via the shear span apd (reduced by the prestress moment) and the vertical tendon component.

### Inferences
- In ACI, PT precompression adds 0.3·fpc to punching resistance. Typical fpc = 1.0–2.0 MPa gives +0.3–0.6 MPa, about 15–30% of the 0.29√f'c term at C35. EC2 2004 gives only 0.1·σcp, so prestress in-plane benefit is a third of ACI's per MPa. EC2 users rely more on the Vpd (tendon deviation) benefit.
- The Vci/Vcw method becomes the only ACI 318-25 route for prestressed one-way Vc. That raises the importance of Mcre and Vp bookkeeping in software.

### Gaps
- The exact EN 1992-1-1:2023 clause numbers, kvp/kpb/apd definitions and how σcp or Vp enter punching could not be confirmed (the ACE paper fetch was blocked).
- The new 318-25 lower bound on Vc was not obtained.
- TS 500 punching formula with prestress (TS 500 §8.3.1: Vpr = γ·fctd·up·d) has no prestress term. Whether Turkish designers add 0.3fpc (ACI) or k1σcp (EC2) is undocumented in sources found.

---

## 5. Deflection, long-term deflection, span/depth and crack control

### Takeaway
ACI computes Class U slab deflections with Ig. Long-term effects come from the λΔ multiplier or detailed creep/shrinkage, with limits l/180–l/480 (Table 24.2.2). EC2 uses span/250 (quasi-permanent) and span/500 (post-construction) per §7.4.1, with explicit creep (φ) analysis. Prestressed members are not covered by the EC2 span/depth tables. Crack control is via Class C spacing rules (ACI) or Table 7.1N (EC2).

### Cited Findings
- ACI 318-19, **[code-recall, verify]**, [ACI 318-19](https://www.concrete.org/store/productdetail/itemid/31899.aspx):
  - 24.2.3.8/24.2.3.9: Class U uses gross-section Ig; Class T and C use cracked-section bilinear (or Ie) analysis.
  - Table 24.2.2 limits: l/180 (flat roofs, immediate L), l/360 (floors, immediate L), l/480 (after attachment of nonstructural elements likely to be damaged), l/240 (not likely to be damaged).
  - 24.2.4.2: long-term deflection of prestressed members is computed from creep and shrinkage of concrete and relaxation of steel. The nonprestressed λΔ = ξ/(1 + 50ρ′) multiplier does not apply directly.
- EN 1992-1-1:2004, **[code-recall, verify]**, [EN 1992-1-1:2004 copy](https://www.slideshare.net/LeQuyenNguyen2/en1992112004pdf):
  - §7.4.1(4) span/250 (quasi-permanent sag); §7.4.1(5) span/500 after construction.
  - §7.4.2 span/depth equations (7.16) are for RC only.
  - §5.10.6 time-dependent losses, Eq. 5.46.
- **[snippet-verified]** For EC2, wkmax comes from Table 7.1N (UK Table NA.4), with separate rows for RC/unbonded and bonded prestressed members. Source: [Concrete Centre lecture 6](https://concretecentre.com/tcc/media/tccmedialibrary/presentations/lecture-6-deflection-and-crack-control-cg-26-oct-16.pdf).
- **[snippet-verified]** ACI 318-19 shrinkage and temperature provisions as they affect PT were reviewed in a 2023 PTI paper. Source: [PTI 2023 (Baxi)](https://www.post-tensioning.org/Portals/13/Files/PDFs/Publications/Reprints/2023%20October/2023V1_Baxi.pdf).
- **[snippet-verified]** Practical span/depth of continuous PT structures in North America is discussed in [PCI Journal 1985 – partial prestressing practice](https://www.pci.org/PCI_Docs/Publications/PCI%20Journal/1985/January-1985/Practice%20of%20Partial%20Prestressing%20for%20Continuous%20Post-Tensioned%20Structures%20in%20North%20America.pdf), and in [PTI Technical Note 22](https://www.post-tensioning.org/Portals/13/Files/PDFs/Education/Technical_Note_22.pdf). Their numbers were not extracted.

### Inferences
- Commonly quoted PT flat-plate span/depth ratios (about 40–48 in PTI / TR43 guidance) are guidance, not code limits, under both ACI and EC2.

### Gaps
- Verified PTI/TR43 span/depth recommendations were not obtained. EN 1992-1-1:2023 SLS deflection clauses were not checked. The TS 500 §13.2 slab thickness rules (ln/30 etc. for flat slabs) do not address PT, and no Turkish PT span/depth rule was found.

---

## 6. Anchorage zones (ankraj bölgesi)

### Takeaway
ACI 318 §25.9 splits the anchorage zone into a local zone (bearing device and confinement, governed by system qualification/AASHTO) and a general zone. The general zone is designed by strut-and-tie, FE, or the approximate (Guyon/Mörsch-type) equations: Tburst = 0.25·ΣPpu·(1 − hanc/h), dburst = 0.5(h − 2e), with Ppu = 1.2 × maximum jacking force. EC2 §8.10.3 uses a 2β = 2·arctan(2/3) dispersion, strut-and-tie, and Pmax·γP = 1.2.

### Cited Findings
- **[snippet-verified]**:
  - The general zone is the part of the anchorage zone farther from the device and is the structural engineer's responsibility.
  - Bursting stresses are lateral tensions from spreading compression, resisted by transverse reinforcement in the general zone.
  - The ACI 318-19 bursting equation (force and location) derives from Mörsch's proposal.
  - Research (MDPI 2020) found ACI 318-19 and AASHTO equations could not predict the location of maximum bursting force.
  - Sources: [MDPI Applied Sciences 10(9):3039](https://www.mdpi.com/2076-3417/10/9/3039); [PTI 2016 convention – Zuniga](https://www.post-tensioning.org/Portals/13/Files/PDFs/Events/Conventions/TechnicalSessions/2016/042616Zuniga.pdf); [PCI Journal 1984 – Design of PT girder anchorage zones](https://www.pci.org/PCI_Docs/Publications/PCI%20Journal/1984/March/Design%20of%20Post-Tensioned%20Girder%20Anchorage%20Zones.pdf); [FDOT BDB14 report](https://www.fdot.gov/docs/default-source/structures/structuresresearchcenter/Final-Reports/BDB14.pdf); [UT CTR 208-3F](https://library.ctr.utexas.edu/digitized/TexasArchive/phase2/208-3F-CTR.pdf).
- ACI 318-19 §25.9, **[code-recall, verify]**:
  - 5.3.12: the factored tendon force for anchorage design is Ppu = 1.2 × maximum jacking force.
  - 25.9.4.4.x approximate general zone method, for rectangular sections without discontinuities: Tburst = 0.25·ΣPpu·(1 − hanc/h) and dburst = 0.5·(h − 2·eanc).
  - Concrete compressive stress in the general zone is limited to 0.7λ·f'ci. Tendon eccentricity must stay within the kern for the approximate method.
  - 25.9.4.4.6 / 25.9.4.? (slab monostrand anchorages): two horizontal bars (at least No. 4 / ≈12 mm) parallel to the slab edge in front of anchorages, plus hairpins or edge reinforcement. Spalling and edge-tension reinforcement are also required.
  - Local zone: bearing devices qualify per ACI 423.7 / PTI (unbonded) or AASHTO LRFD 5.8.4 special-anchorage tests.
- AASHTO LRFD Bridge Design Specifications (§5.8.4 in 9th ed.; 5.10.9 in earlier editions), **[code-recall, verify]**: Tburst = 0.25·ΣPpu·(1 − a/h) + 0.5·|Σ(Ppu·sinα)| and dburst = 0.5(h − 2e) + 5e·sinα, with a general-zone concrete compressive stress limit of 0.7φ·f'ci (φ = 0.80). The ACI form is the α = 0 special case.
- EN 1992-1-1:2004 §8.10.3, **[code-recall, verify]**, [EN 1992-1-1:2004 copy](https://www.slideshare.net/LeQuyenNguyen2/en1992112004pdf):
  - Design force = Pmax·γP,unfav with γP,unfav = 1.2 (§2.4.2.2(3)).
  - Bearing stress behind anchorage plates per §6.7 (partially loaded areas).
  - Tensile forces by strut-and-tie (§6.5); reinforcement stress ≤ fyd.
  - Prestress dispersion at angle 2β with β = arctan(2/3) ≈ 33.7° (§8.10.3(5)).
  - Anchorage devices qualify via European Technical Assessment (ETA, EAD 160004).

### Inferences
- ACI and EC2 both use a 1.2 load factor on the maximum jacking force and permit strut-and-tie. ACI is unique in offering a closed-form Tburst for routine slab and beam anchorages.

### Gaps
- Exact ACI 318-19 sub-clause numbers within 25.9.4.4 and any 318-25 changes, plus ACI/PTI 320-25 anchorage clauses, were not verified (fetch blocked). No Turkish (TS 3233) anchorage-zone provisions were found.

---

## 7. Seismic: ACI 318 Ch. 18, TBDY 2018, EC8

### Takeaway
ACI 318-19 permits prestressing in special moment frame beams only under strict conditions (18.6.3.5). It allows PT diaphragms subject to load-path and chord-stress rules (18.12), and requires a drift-dependent punching check for PT slab-column connections not designated as part of the SFRS (18.14.5). No public source confirming TBDY 2018 clauses specific to öngerilmeli or ardgermeli members was found. TBDY treats flat-slab (kirişsiz döşeme) systems through its system table (Tablo 4.1) and its RC chapter, and PT design defaults to the referenced standards.

### Cited Findings
- **[snippet-verified]** ACI 318-14 18.6.3.5 text: "Unless used in a special moment frame as permitted by 18.9.2.3, prestressing shall satisfy (a) through (d)". (a) is average prestress ≤ lesser of 3.5 MPa (500 psi) and f'c/10. Forum participants disagree on whether bonded tendons must be unbonded through plastic hinge zones; this is forum opinion, not authoritative. Source: [Eng-Tips thread 443942](https://www.eng-tips.com/threads/post-tensioned-as-smrf-system-maximum-precompression-p-a.443942/latest). Further background: [NIST GCR 16-917-40 (SMF Seismic Design Technical Brief No. 1, 2nd ed.)](https://nvlpubs.nist.gov/nistpubs/gcr/2016/NIST.GCR.16-917-40.pdf).
- ACI 318-19 18.6.3.5, remaining conditions **[code-recall, verify]**:
  - (b) Prestressed reinforcement unbonded in potential plastic-hinge regions, with design-displacement strains < 0.01.
  - (c) Prestressed reinforcement contributes no more than one-quarter of the positive or negative flexural strength at the joint face, and is anchored at or beyond the exterior face of the joint.
  - (d) Anchorages and couplings withstand 50 cycles between 40% and 85% of the specified tensile strength.
  - **Note:** the "700 psi" figure in the task brief was not found. The verified limit is 500 psi (3.5 MPa) or f'c/10.
- ACI 318-19 18.12 (diaphragms), **[code-recall, verify]**:
  - Precompression from unbonded tendons may resist diaphragm forces if a seismic load path is provided (18.12.7.x).
  - Bonded tendons used as chord or collector reinforcement are limited to 420 MPa (60 ksi) stress from design seismic forces.
  - The task brief's "18.14 diaphragms" is a numbering mismatch: in 318-19, 18.12 = diaphragms and 18.14 = members not designated as part of the SFRS.
- ACI 318-19 18.14.5.1, slab-column connections of two-way slabs not designated as part of the SFRS, **[code-recall, verify]**: shear reinforcement with vs ≥ 0.29√f'c (3.5√f'c psi) extending ≥ 4h from the column face is required unless the drift ratio Δx/hsx ≤ limits.
  - Nonprestressed: 0.035 − (1/20)(vuv/φvc) ≥ 0.005.
  - Unbonded PT connections meeting 22.6.5.4: 0.040 − (1/20)(vuv/φvc) ≥ 0.010.
- TBDY 2018 (Türkiye Bina Deprem Yönetmeliği, Resmî Gazete 18 March 2018, effective 1 Jan 2019):
  - **[snippet-verified]** R and D coefficients come from TBDY Tablo 4.1 according to the structural system selection. Source: [ideCAD – R and D coefficients](https://idecad.atlassian.net/wiki/x/JoPvQ); [ideCAD – overstrength factor 4.3.5.1](https://help.idecad.com/ideCAD/overstrength-factor-4-3-5-1).
  - **[snippet-verified]** Studies analyse kirişsiz (flat) slab buildings designed to TBDY 2018 and compare with the 2007 code. Slab modelling changed damage levels in a 72 m building. Flat-slab systems were valid under both codes. Sources: [Kara & Akkaş, DergiPark 2584844](https://dergipark.org.tr/en/download/article-file/2584844); [YÖK Açık Bilim thesis](https://acikbilim.yok.gov.tr/handle/20.500.12812/103807).
  - **[snippet-verified]** TBDY includes ΣMdev ≥ 0.75·Mo type wall-share conditions for wall-frame systems. Source: [Kurt thesis, Balıkesir Univ.](https://dspace.balikesir.edu.tr/xmlui/bitstream/handle/20.500.12462/13119/Mehmet_%20eref_Kurt.pdf?sequence=1).
  - **No source found** for any TBDY clause restricting or regulating öngerilmeli/ardgermeli beams, PT flat plates, or PT diaphragms specifically.
- **[code-recall, verify — moderate confidence]** TBDY 2018 Bölüm 7 covers cast-in-place RC buildings and Bölüm 8 covers precast (önüretimli) buildings, including prestressed precast members. TBDY Tablo 4.1 includes flat-slab (kirişsiz döşemeli) systems only in combination with structural walls (perdeler), with limited ductility and with height restrictions. These need checking against the TBDY PDF ([AFAD TBDY page](https://www.afad.gov.tr) / [Resmî Gazete 18.03.2018](https://www.resmigazete.gov.tr)).
- EN 1998-1 (EC8): no verified PT-specific clauses were obtained this session.

### Inferences
- For Turkish ardgermeli flat plates, the TBDY lateral system will almost certainly be walls (perdeli sistem) with the slab as gravity framing plus diaphragm. The ACI 18.14.5 drift-punching check and the 18.12 diaphragm rules are the most relevant imported provisions, because TBDY has no PT-specific equivalents in the sources found.

### Gaps
- TBDY 2018 clause numbers and wording on flat slabs (kirişsiz döşeme) and any prestress mention (öngerilmeli) could not be fetched or confirmed. This is the largest gap for the Turkish side.
- EC8 provisions on prestressed members (q-factors, ductility classes) were not found.
- ACI 318-25 changes to 18.6.3.5, 18.12 or 18.14.5 are unknown.

---

## 8. Fire resistance

### Takeaway
Prestressing steel loses strength at lower temperatures than reinforcing steel. EN 1992-1-2 tabulated data assume a critical temperature of 350 °C for strands/wires and 400 °C for bars, versus 500 °C for rebar, and add axis distance accordingly. US practice uses IBC §722 / ACI/TMS 216.1 cover tables for prestressed members, distinguishing restrained and unrestrained construction.

### Cited Findings
- **[snippet-verified]** Prestressing steel suffers structural effects once heated above ~300 °C. Source: [HKU – prestressing steel in and after fire](https://hub.hku.hk/bitstream/10722/234542/1/content.pdf).
- **[snippet-verified]** EN 1992-1-2:2023 revised prestressing-steel properties at temperature and spalling rules. Earlier tabulated data gave some unsafe results. Sources: [Hormigón y Acero](https://hormigonyacero.com/index.php/ache/article/download/3096/293); [EN 1992-1-2:2023 iTeh listing](https://standards.iteh.ai/catalog/standards/cen/011a7dcb-6658-45ab-859e-42c5f6d5f1a4/en-1992-1-2-2023).
- EN 1992-1-2:2004 §5.2(5), **[code-recall, verify]**, [EN 1992-1-2:2004 copy](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1992.1.2.2004.pdf):
  - Critical temperature θcr = 500 °C (reinforcing steel), 400 °C (prestressing bars), 350 °C (prestressing wires and strands).
  - Tabulated axis distance a is increased by 10 mm for prestressing bars and 15 mm for wires and strands.
  - Table 5.8 gives flat slabs minimum thickness (e.g., 180 mm for REI 90) and axis distances, subject to the prestress increment.

### Inferences
- An unbonded monostrand slab designer under EC2 who adds 15 mm axis distance typically ends up with 35–45 mm to strand centre for REI 60–120. That is similar to IBC restrained-slab cover requirements, though numbers were not verified.

### Gaps
- IBC Table 722.2.? / ACI 216.1 prestressed slab cover values were not retrieved. EN 1992-1-2:2023 new θcr values (if changed) are unknown. No Turkish fire regulation (Binaların Yangından Korunması Hakkında Yönetmelik) PT provisions were found.

---

## 9. Durability: cover, exposure, encapsulated tendons, TS 3233

### Takeaway
ACI 318-19 sets cover by exposure (Table 20.5.1.3.x for prestressed cast-in-place) and references ACI 423.7 for unbonded single-strand tendons, which must be encapsulated in aggressive environments. EC2 sets cmin,dur by exposure class and structural class (Table 4.4N/4.5N), with the cmin,b for post-tensioned ducts tied to duct diameter. EN 1992-1-1:2023 moves to Exposure Resistance Classes (ERC). TS 3233-specific durability rules were not found.

### Cited Findings
- **[snippet-verified]** MYK documents treat TS 3233 as the national öngerme rules reference, together with TS EN 1992, TS 500 and TS 9967. They frame ankraj, kılıf (sheathing) and enjeksiyon (grouting) workmanship for öngermeci (prestressing technicians, Level 3). Sources: [MYK Öngerme Ustası S3](https://www.myk.gov.tr/images/articles/editor/Taslak_OngermeUstasi_S3.pdf); [MYK Öngermeci Seviye 3](https://www.myk.gov.tr/images/articles/editor/180912/DB_ngermecisi_Seviye_3EKL.pdf).
- ACI 318-19, **[code-recall, verify]**:
  - Specified concrete cover for cast-in-place prestressed members is in Table 20.5.1.3.2: e.g. 20 mm for slabs not exposed to weather; 25 mm for slabs exposed to weather (more for "other members").
  - 20.5.1.4 increases cover for corrosive environments by 50% for prestressed members in precompressed tensile zones where tension exceeds Class U (unless Class U).
  - 20.3.? / 26.6.? requires unbonded single-strand tendons to conform to ACI 423.7 (encapsulated systems: sheathing, anchor caps and corrosion-inhibiting coating).
- EN 1992-1-1:2004, **[code-recall, verify]**, [EN 1992-1-1:2004 copy](https://www.slideshare.net/LeQuyenNguyen2/en1992112004pdf):
  - §4.4.1.2, Table 4.2: cmin,b for post-tensioned circular ducts is the duct diameter. Rectangular ducts use the greater of the smaller dimension and half the greater, with no need above 80 mm.
  - Pretensioned strand: 1.5φ (strand) / 2.5φ (indented wire).
  - Table 4.5N gives cmin,dur for prestressing steel ≈ 10 mm more than Table 4.4N for reinforcement in the same class, e.g. XC1 S4 = 20 mm vs 15 mm.
- EN 1992-1-1:2023 replaces the 2004 structural-class concept with Exposure Resistance Classes (ERC) for cover **[code-recall, verify]**. Not confirmed by fetched source.

### Inferences
- In Turkish practice, TS EN 206 / TS 13515 exposure classes with TS EN 1992-1-1 Table 4.5N covers are likely used for ardgermeli elements. Encapsulation standards come from PTI/ACI 423.7 or ETA-approved systems (EAD 160004), since no Turkish PT-durability clause was found.

### Gaps
- TS 3233 durability, grout and duct requirements were not found online. ACI 423.7-14/-19 details (e.g., the 1 mm sheathing thickness and watertightness tests) were not verified. ACI 318-25 cover tables were not checked for changes.
