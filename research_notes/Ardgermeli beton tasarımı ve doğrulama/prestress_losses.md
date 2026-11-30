# Prestress Losses in Post-Tensioned Concrete: Calculation Methods Across Codes (ACI/PTI, AASHTO LRFD, EN 1992-1-1, fib MC2010)

> **How these notes were made, and how far to trust them (read first).**
> - Web *search* worked in this session. Web *fetch* did not: the session's network allowlist blocked every full-text host tried (www.fhwa.dot.gov, rosap.ntl.bts.gov, hiscs.gr, wsdot.wa.gov). As a result the FHWA-HIF-15-016 manual, the Caltrans appendices, the PGSuper/PGSplice docs and the code PDFs were **not read in full**. Evidence comes from search-result snippets plus well-known code equations.
> - Each equation or value carries a tag:
>   - **[S]**: a search snippet in this session confirmed it.
>   - **[K]**: the standard published code text as the researcher knows it, cited to the primary document but **not checked in this session**. Check every [K] item against the licensed code text before you use it in a production calculator.
>   - **[C]**: the researcher computed it in this session (Python), for verification test cases.
> - Units are SI first, with US units where the code is US-based. Conversions: 1 ksi = 6.895 MPa; 1/ft = 3.281/m; 1 in = 25.4 mm.

---

## 1. Friction losses: P(x) = P0·e^-(μθ + kx); typical μ and k values per ACI/PTI, EC2, AASHTO and ETA

### Takeaway
Every code uses the same capstan-type exponential. The codes differ on one point: **how the wobble term is defined**.
- **ACI and AASHTO:** wobble is `K·x`, with K in 1/ft or 1/m, applied directly.
- **EC2:** wobble is `μ·k·x`, where k is an "unintended angular displacement" in rad/m. The EC2 k is therefore multiplied by μ.

A calculator must keep the two conventions separate. Typical bonded values are μ ≈ 0.15–0.25 for metal ducts and 0.10–0.23 for plastic ducts. Wobble is about 0.0002/ft (6.6×10⁻⁴/m) under AASHTO, or k = 0.005–0.01 rad/m under EC2. Greased-and-sheathed monostrand has much lower μ (≈0.05–0.15).

### Cited Findings

**Governing equations**
- **EC2 (EN 1992-1-1:2004 §5.10.5.2, Eq. 5.45) [S]:** `ΔPμ(x) = Pmax·(1 − e^(−μ(θ + k·x)))`.
  - θ is the sum of angular displacements over distance x, whatever their direction or sign.
  - k is the unintended angular displacement for internal tendons, per unit length.
  - Recommended range 0.005 < k < 0.01 per metre. The designer may use other values based on engineering judgement.
  - Example value: μ = 0.19 for internal tendons (strand) in non-lubricated steel corrugated ducts.
  - Sources: [HISCS – K-μ values & elongation calculation (summary of EN 1992-1-1)](https://hiscs.gr/wp-content/uploads/2022/07/2.-K-μ-Values-–-Elongation-Calculation.pdf); [EN 1992-1-1:2004 text](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1992.1.1.2004.pdf).
- **AASHTO LRFD (§5.9.3.2.2b in 2017+ editions; §5.9.5.2.2b in earlier editions) [K]:** `ΔfpF = fpj·(1 − e^(−(K·x + μ·α)))`.
  - x is the length from the jacking end in ft (or mm).
  - α is the sum of absolute angle changes in rad.
  - A PCI paper gives the same form, with μ the friction coefficient and K the wobble coefficient in ft⁻¹ [S]: [PCI 2018 Convention paper 19](https://www.pci.org/PCI_Docs/Papers/2018/19_Final_Paper.pdf).
- **ACI 318 (through ACI 318-08 §18.6.2) [K]:** `Ppx = Ppj·e^(−(K·lpx + μp·αpx))`. When (K·lpx + μp·αpx) ≤ 0.3, the linear approximation `Ppx = Ppj / (1 + K·lpx + μp·αpx)` was permitted.
  - These friction-loss provisions, which first appeared in ACI 318-63, were **removed in ACI 318-11** [S]: [ACI 423.10R-16 preview](https://www.concrete.org/Portals/0/Files/PDF/Previews/423.10R-16_preview.pdf).
  - Current ACI practice points to ACI 423.10R and the PTI manuals.

**Coefficient tables**

**EN 1992-1-1:2004 Table 5.1: recommended μ values** [K, except where marked S]. Source: [EN 1992-1-1:2004 text](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1992.1.1.2004.pdf).

| Tendon type | Internal, bonded | External, steel duct, not lubricated | External, HDPE duct, not lubricated | External, steel duct, lubricated | External, HDPE duct, lubricated |
|---|---|---|---|---|---|
| Cold-drawn wire | 0.17 | 0.25 | 0.14 | 0.18 | 0.12 |
| Strand | **0.19 [S]** | 0.24 | 0.12 | 0.16 | 0.10 |
| Deformed bar | 0.65 | – | – | – | – |
| Smooth round bar | 0.33 | – | – | – | – |

- Tendons that fill about half the duct are assumed.
- For external tendons, the unintended-angle term may normally be ignored. k applies to internal tendons only.

**AASHTO LRFD Table 5.9.3.2.2b-1** [K]; ranges partly confirmed [S]:

| Tendon / duct | K (1/ft) | K (1/m) | μ (1/rad) |
|---|---|---|---|
| Wire or strand, rigid and semi-rigid galvanized metal sheathing | 0.0002 | 6.6×10⁻⁴ | 0.15–0.25 |
| Wire or strand, polyethylene duct | 0.0002 | 6.6×10⁻⁴ | 0.23 |
| Wire or strand, rigid steel pipe deviators (external tendons) | 0.0002 | 6.6×10⁻⁴ | 0.25 |
| High-strength bars, galvanized metal sheathing | 0.0002 | 6.6×10⁻⁴ | 0.30 |

- Caltrans: K = 0.0002 for galvanized metal sheathing, with μ chosen by frame length [S]:
  - μ = 0.15 for frames of 0–600 ft;
  - μ = 0.20 for 600–900 ft;
  - μ = 0.25 for 900–1200 ft.
  - Caltrans Memo to Designers 11-3 points to the AASHTO table [S].
  - Sources: [Caltrans Prestress Manual App. D](https://preview-dot-drp.dot.ca.gov/-/media/dot-media/programs/engineering/documents/structureconstruction/ps/ps-appendixd-a11y.pdf); [Caltrans MTD 11-3](https://dot.ca.gov/-/media/dot-media/programs/engineering/documents/memotodesigner/11-3.pdf).
- A Caltrans anchor-set worked example uses μ = 0.15 and K = 0.0002/ft [S]: [Caltrans Prestress Manual App. E](https://preview-dot-drp.dot.ca.gov/-/media/dot-media/programs/engineering/documents/structureconstruction/ps/ps-appendixe-a11y.pdf).
- WSDOT design assumptions: μ = 0.23, K = 0.0002/ft [S]: [WSDOT BDM Memo 09-2021, Post-Tensioned Concrete](https://wsdot.Wa.Gov/sites/default/files/2022-01/09-2021-BDM-Memo-Post-Tensioned-Concrete.pdf).

**ACI 318-08 Commentary Table R18.6.2: historical ACI/PTI values** [K]. Source: [ACI 423.10R-16 preview](https://www.concrete.org/Portals/0/Files/PDF/Previews/423.10R-16_preview.pdf); the table itself was not seen in this session.

| Tendon type | K (1/ft) | μ (1/rad) |
|---|---|---|
| Grouted, flexible metal sheathing: wire tendons | 0.0010–0.0015 | 0.15–0.25 |
| Grouted, flexible metal sheathing: 7-wire strand | 0.0005–0.0020 | 0.15–0.25 |
| Grouted, flexible metal sheathing: high-strength bars | 0.0001–0.0006 | 0.08–0.30 |
| Rigid metal duct, 7-wire strand | 0.0002 | 0.15–0.25 |
| Mastic-coated, wire or strand | 0.0010–0.0020 | 0.05–0.15 |
| Pre-greased (unbonded monostrand), wire or strand | 0.0003–0.0020 | 0.05–0.15 |

- **Greased, sheathed monostrand (PTI / ADAPT practice) [K, not verified]:** common software defaults are μ ≈ 0.07 and K ≈ 0.001 rad/ft. Searches in this session did **not** find an ADAPT or PTI document that confirms these numbers. The ADAPT T904 note says only that its friction and seating losses are based on ACI 318: [ADAPT T904 (Scribd)](https://www.scribd.com/doc/229174877/ADAPT-T904-Stress-Losses).

**Research evidence on plastic ducts**
- In friction tests, steel pipe and galvanized duct coefficients matched current design values. The coefficient for **HDPE ducts was significantly below the AASHTO-recommended value** of 0.23 [S]: [ASCE J. Bridge Eng. 13(1), 2008](https://ascelibrary.com/doi/10.1061/%28ASCE%291084-0702%282008%2913%3A1%28100%29).
- A study reported average plastic-duct values of **wobble 0.005/m and curvature friction 0.1/rad**, both lower than for steel ducts [S]: [Springer GeoMEast 2019 chapter](https://rd.springer.com/chapter/10.1007%252F978-3-030-34184-8_11).
- TxDOT report 1264-2: the wobble coefficient should be **increased for segmental girders**, because of duct misalignment at joints [S]: [UT Austin CTR 1264-2](https://library.ctr.utexas.edu/digitized/TexasArchive/phase2/1264-2.pdf).
- A Sandia data sheet (extraction garbled) lists k = 0.002/m for HDPE sheathing [S, low confidence]: [Sandia k_mu.pdf](https://www.sandia.gov/app/uploads/sites/172/2022/04/k_mu.pdf).

### Inferences
- **Converting EC2 to AASHTO form:** K_equiv = μ·k.
  - With μ = 0.19 and k = 0.005–0.01 rad/m, K_equiv = 0.00095–0.0019/m (0.00029–0.00058/ft).
  - This brackets the AASHTO 6.6×10⁻⁴/m.
  - **A calculator should store (μ, k, convention) per tendon type.** Entering an EC2 k into an AASHTO-form equation overstates wobble loss by a factor of 1/μ (about 5×).
- **Long tendons:** μ governs on curved, draped tendons, and K governs on long straight runs. Caltrans raising μ with frame length is an empirical correction for long continuous frames.
- **Implementation notes:**
  - Integrate segment by segment: P_{i+1} = P_i·exp(−(μ·Δθ_i + K·ΔL_i)), with Δθ taken as the absolute angle change of each parabolic or circular segment.
  - For a parabola with sag e over horizontal length L, the angle change is 8e/L in total, or 4e/L per half.
  - In 3-D, use the spatial angle, θ = √(θv² + θh²) per segment, which is common practice.

### Gaps
- **ETA values (ETAG 013 / EAD 160004-00-0301) were not found.** Typical ETA tables are not quoted here because no source was retrieved. From practice, they give roughly:
  - μ ≈ 0.17–0.19 for steel corrugated ducts;
  - μ ≈ 0.12–0.14 for PE/PP ducts;
  - μ ≈ 0.05–0.07 for greased-sheathed monostrand;
  - k ≈ 0.005–0.01 rad/m.
  - **These are unverified.** Obtain the actual ETA of the chosen PT system, e.g. from the EOTA website.
- The current PTI Post-Tensioning Manual (6th/7th ed.) values for monostrand μ and K were not retrieved.
- The current AASHTO LRFD (9th/10th ed.) table numbering and values were not seen directly.

---

## 2. Anchorage set / wedge draw-in: influence length, analytic and graphical methods, jacking from both ends

### Takeaway
After the jack releases, the wedges seat by Δset: typically 6 mm (¼ in) for power-seated monostrand and ≈ 6–10 mm (¼–⅜ in) for multistrand. The tendon slips back against **reversed friction** over an influence length L_set.
- **Exact rule:** the area between the before-seating and after-seating stress diagrams over L_set equals Ep·Δset.
- **Linear-friction closed form:** `L_set = √(Ep·Δset / p)`, and the loss at the anchor is `Δσ_A = 2·p·L_set`. Here p is the friction stress-loss gradient.
- **Exponential friction:** iterate.

### Cited Findings
- **Iterative algorithm (WSDOT PGSplice) [S]:**
  1. Estimate L_set.
  2. Compute the retraction as `Δset = (1/Ep)·∫₀^Lset 2·(f_px − f_a) dx`. Here f_a is the stress at the end of the influence zone.
  3. Revise L_set and repeat until the computed Δset equals the specified anchor set.
  - Source: [PGSplice 7.0 Theory – Anchor Set](https://wsdot.wa.gov/eesc/bridge/software/Documentation/PGSplice/7.0/tg_anchor_set.html).
- **Caltrans [S]:** approximate closed-form anchor-set equations in terms of the friction-loss gradient. They use anchor set "normally = ⅜ in" and E = 28,000 ksi (≈193 GPa). Caltrans states ⅜ in is usual for continuous structures.
  - Sources: [Caltrans Prestress Manual App. D](https://preview-dot-drp.dot.ca.gov/-/media/dot-media/programs/engineering/documents/structureconstruction/ps/ps-appendixd-a11y.pdf); [Caltrans Prestress Manual §8](https://preview-dot-drp.dot.ca.gov/-/media/dot-media/programs/engineering/documents/structureconstruction/ps/ps-section8-a11y.pdf).
- **Typical seating:** ¼ in to ⅜ in (6.35–9.53 mm) for two-piece wedges [S]. Another source cites about 10 mm (AASHTO LRFD 2007) [S].
  - Sources: [StructuralWiki – Anchorage set losses](https://www.structuralwiki.org/en/Anchorage_set_losses); [SlideShare – loss due to friction & anchorage take-up](https://www.slideshare.net/AyazWaseem/prestress-loss-due-to-friction-anchorage-take-up).
- **Short, straight, friction-free tendon [S]:** `Δσ = Δa·Es / L`. This is the special case where L_set exceeds the tendon length and friction is negligible. Source: [StructuralWiki – Anchorage set losses](https://www.structuralwiki.org/en/Anchorage_set_losses).
- **EC2 §5.10.5.3 [K]:** losses due to anchorage slip (wedge draw-in) are to be considered, using the value given in the ETA of the PT system. EC2 gives no default value. Source: [EN 1992-1-1:2004](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1992.1.1.2004.pdf).

**Analytic derivation for a calculator** [C, derived; consistent with the PGSplice integral]

- Before seating, with a linear friction profile: σ(x) = σ0 − p·x, where p is the gradient in MPa/mm. Over a length where curvature is roughly uniform, p ≈ σ0·(μ·θ/L + K) is a good approximation.
- After seating, the profile reverses its slope (mirror image): σ'(x) = σ(L_set) − p·(L_set − x).
- **Case 1: L_set ≤ L (tendon length, single-end jacking).**
  - Area condition: p·L_set² = Ep·Δset, so `L_set = √(Ep·Δset/p)`.
  - Stress at the anchor after seating: σ_A = σ0 − 2·p·L_set.
  - Beyond L_set, the stress is unchanged.
- **Case 2: L_set > L (short tendon).** The whole tendon loses force.
  - σ_A = σ0 − (Ep·Δset/L + p·L).
  - Dead-end stress: σ_dead = σ_A + p·L.
  - The validity condition is Ep·Δset ≥ p·L².
- **Non-linear friction (several curvature segments):** solve numerically.
  - Find the horizontal "mirror line" σ* such that `∫₀^{L_set} 2·(σ(x) − σ*) dx = Ep·Δset`, with σ(L_set) = σ*.
  - Then σ'(x) = 2σ* − σ(x) for x < L_set.
  - Use bisection on L_set. This is the "graphical method": reflect the friction curve about a horizontal line until the enclosed area equals Ep·Δset (or Ep·Ap·Δset in force units).
- **Jacking from both ends:** compute the friction profile from each end and take the envelope max(σ_left(x), σ_right(x)), i.e. the higher of the two friction curves. The minimum then sits near mid-length for a symmetric profile.
  - Apply anchor set at each end separately when L_set,end < the distance to the crossover point.
  - If the set zones from the two ends overlap, or a set zone reaches past the crossover, solve the area condition on the combined profile.
  - With sequential (one end, then the other) stressing, the second end's set can reduce the first end's zone only if the zones overlap.

**Worked example (verification case) [C]:**
- Inputs: EC2, Y1860 strand, fp0.1k = 1640 MPa, Ep = 195 GPa, σp,max = min(0.8×1860, 0.9×1640) = 1476 MPa.
- Tendon: L = 30 m, single end, uniform total angle θ = 0.20 rad, μ = 0.19, k = 0.0075 rad/m.

| Result | Value |
|---|---|
| Stress at dead end | 1476·e^(−0.19(0.20 + 0.225)) = **1361.5 MPa** (7.76 % friction loss) |
| Average gradient p | 3.82 MPa/m |
| Influence length, Δset = 6 mm | L_set = √(195000·6 / 0.003817) mm = **17.5 m** (< 30 m, so Case 1) |
| Anchor stress loss | 2·p·L_set = **133.6 MPa**, so σ_A ≈ 1342 MPa |

### Inferences
- Anchor-set loss matters most for **short tendons** (L_set > L means the whole tendon loses) and for **low-friction tendons**. With small p, L_set grows: unbonded monostrand often has L_set of 15–25 m.
- Where L_set is short relative to the tendon, the **peak stress after seating occurs at x = L_set**, not at the anchor. This point governs checks such as AASHTO's 0.74 fpu limit away from anchorages (§5).
- **Overstressing or re-jacking:** some practice jacks to a higher stress to offset the set loss. The code limits in §5 bound this.

### Gaps
- The closed-form anchor-set equations in Caltrans App. D, and the FHWA-HIF-15-016 worked example, were not retrieved because fetching was blocked.
- No source was found for a PTI-specific monostrand seating value. The 6 mm figure is common industry practice and sits within the ¼–⅜ in range above.

---

## 3. Elastic shortening of post-tensioned members with sequential stressing ((N−1)/2N)

### Takeaway
If all tendons were stressed at once, PT members would have **no** elastic-shortening loss. With N tendons stressed one after another, the average loss is `Δσ_ES = (N−1)/(2N) · (Ep/Ecm(t)) · σc`. For large N this is about ½ of the pretensioned value.
- ACI 423.10R/Zia uses Kes = 0.5.
- EC2 uses j = (n−1)/2n.

### Cited Findings
- **EC2 §5.10.5.1 (Eq. 5.44) [K]:** `ΔPel = Ap·Ep·Σ[ j·Δσc(t) / Ecm(t) ]`, where:
  - j = (n − 1)/2n, with n the number of identical tendons stressed successively;
  - j may be taken as ½ as an approximation;
  - j = 1 for variations due to permanent actions applied after prestressing.
  - Source: [EN 1992-1-1:2004](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1992.1.1.2004.pdf).
- **AASHTO LRFD §5.9.3.2.3b (post-tensioned) [K]:** `ΔfpES = ((N − 1)/(2N)) · (Ep/Eci) · fcgp`.
  - fcgp is the concrete stress at the tendon centroid due to prestress after jacking plus self-weight, at the critical sections.
  - For PT slabs, AASHTO permits using 25 % of the elastic-shortening loss.
  - Source: AASHTO LRFD Bridge Design Specifications (not retrieved; see [Caltrans BDP 5.2 (2022)](https://dot.ca.gov/-/media/dot-media/programs/engineering/documents/bridge-design-practices/202210bdpchapter52posttensionedconcretegirdera11y.pdf)).
- **Zia et al. (1979) / ACI 423.10R [K]:** `ES = Kes·Es·fcir/Eci`, where:
  - Kes = 1.0 for pretensioned members;
  - Kes = 0.5 for PT members when tendons are tensioned sequentially to the same tension (less if stressing is staged to compensate);
  - `fcir = Kcir·(Pi/Ag + Pi·e²/Ig) − Mg·e/Ig`, with Kcir = 1.0 for PT and 0.9 for pretensioned members;
  - **for unbonded tendons**, fcir is taken as the average compressive stress along the member at the tendon centroid.
  - Sources: [Zia et al., Concrete International 1(6), 1979 – ACI abstract](https://www.concrete.org/publications/internationalconcreteabstractsportal/m/details/id/15031); [ACI 423.10R-16 preview](https://www.concrete.org/Portals/0/Files/PDF/Previews/423.10R-16_preview.pdf).

### Inferences
- With N = 4, the factor is (N−1)/2N = 0.375 [C]. As N → ∞ it approaches 0.5. With N = 1 it is 0.
- **Slabs:** the "tendons" are many monostrands stressed over a large area, so the average-stress (P/A) form with Kes ≈ 0.5 is standard. ES in slabs is small: ≈ 1–3 ksi (7–20 MPa) at P/A = 1–2 MPa, because Ep/Eci ≈ 7.
- A calculator should take N as an input and compute σc at the tendon centroid, at the critical section (bonded) or as the average (unbonded).

### Gaps
- The verbatim AASHTO 25 % provision for slabs, and the exact current clause number, were not verified.

---

## 4. Long-term losses (creep, shrinkage, relaxation): methods by code

### Takeaway
Methods range from **lump sums** (PTI/ACI, historical AASHTO) to **simplified component methods** (Zia et al. 1979 / ACI 423.10R; AASHTO approximate §5.9.3.3) to **refined or age-adjusted methods**:
- AASHTO refined §5.9.3.4;
- EC2 Eq. 5.46, which uses the age-adjusted effective modulus with χ = 0.8 and reduces relaxation by 0.8;
- fib MC2010 creep and shrinkage models;
- step-by-step time analysis.

Relaxation of low-relaxation strand is small (~1–3 ksi; ≈ 7–20 MPa) [S]. Long-term losses in PT members are smaller than in pretensioned members [S].

### Cited Findings

**4.1 Lump-sum methods**
- ACI 423.10R covers lump-sum, simplified per-component, and refined methods. It includes a worked example for a PT slab with unbonded tendons (§8.2).
- The ACI 318-11 Commentary calls the lump-sum method obsolete, but it remains usable for preliminary design at the engineer's judgement [S].
- Source: [ACI 423.10R-16 preview](https://www.concrete.org/Portals/0/Files/PDF/Previews/423.10R-16_preview.pdf).
- For low-relaxation steel, relaxation losses are very small compared with the other loss components (~1–3 ksi) [S]: [PTI EDC-130 Prestress Losses](https://post-tensioning.org/Portals/13/Files/PDFs/Education/140204-4-PTI%20EDC-130-Prestress%20Losses-27.pdf).

**4.2 Zia, Preston, Scott & Workman (1979) / ACI 423.10R simplified method [K]** (source equations, US units, psi)
- The paper presents loss equations for pretensioned and post-tensioned, bonded and unbonded members [S]: [ACI abstract, Concrete International 1(6):32-38](https://www.concrete.org/publications/internationalconcreteabstractsportal/m/details/id/15031). PCI's Design Handbook method is based on it [S]: [Purdue CE572 notes](https://engineering.purdue.edu/~ramirez/CE572/NotesonPrestressLosses.pdf).

**Creep**
- Bonded: `CR = Kcr·(Es/Ec)·(fcir − fcds)`.
  - Kcr = 2.0 for pretensioned and 1.6 for post-tensioned members, normal-weight concrete.
  - For sand-lightweight concrete, reduce by 20 %.
  - fcds is the stress at the tendon centroid due to superimposed dead load.
- Unbonded: `CR = Kcr·(Es/Ec)·fcpa`, where fcpa is the average compressive stress at the tendon centroid.

**Shrinkage**
- `SH = 8.2×10⁻⁶·Ksh·Es·(1 − 0.06·V/S)·(100 − RH)`, with V/S in inches and RH in %.
- SI form: `SH = 8.2×10⁻⁶·Ksh·Es·(1 − 0.0024·V/S[mm])·(100 − RH)`.
- Ksh = 1.0 for pretensioned members. For PT members, Ksh depends on the time from end of moist curing to post-tensioning:

| Days | 1 | 3 | 5 | 7 | 10 | 20 | 30 | 60 |
|---|---|---|---|---|---|---|---|---|
| Ksh | 0.92 | 0.85 | 0.80 | 0.77 | 0.73 | 0.64 | 0.58 | 0.45 |

**Relaxation**
- `RE = [Kre − J·(SH + CR + ES)]·C`.
- Kre and J by steel type:

| Steel | Kre (psi) | J |
|---|---|---|
| 270-grade low-relaxation strand | 5,000 | 0.040 |
| 250-grade low-relaxation strand | 4,630 | 0.037 |
| 270-grade stress-relieved strand | 20,000 | 0.15 |
| 250-grade stress-relieved strand | 18,500 | 0.14 |
| Stress-relieved bar (145/160 ksi) | 6,000 | 0.05 |

- C depends on fpi/fpu. For low-relaxation strand: 0.80 → 1.28, 0.75 → 1.00, 0.70 → 0.75, roughly linear in between.

- Example [C]: Ksh = 0.77, Es = 195 GPa, V/S = 100 mm, RH = 70 % gives **SH ≈ 28 MPa (4.1 ksi)**.

**4.3 AASHTO LRFD approximate method §5.9.3.3 (pretensioned standard girders) [K]**
- The approximate method simplifies the refined creep and shrinkage estimates. It derives from NCHRP Report 496 [S]: [PCI Journal 2022, Al-Omaishi et al.](https://www.pci.org/PCI_Docs/Publications/PCI%20Journal/2022/September-October/20-0022_Al-Omaishi_SO22.pdf); [Bentley CONSPAN help](https://DOCS.BENTLEY.COM/LiveContent/web/CONSPAN%20US%20help-v4/en/GUID-1ACF271B-DC5F-46B1-81EC-58C730C87CDF.html).
- `ΔfpLT = 10.0·(fpi·Aps/Ag)·γh·γst + 12.0·γh·γst + ΔfpR` (ksi), where:
  - γh = 1.7 − 0.01H, with H the relative humidity in %;
  - γst = 5/(1 + f'ci), with f'ci in ksi;
  - ΔfpR = 2.4 ksi for low-relaxation strand.
- Example [C]: fpi = 202.5 ksi, Aps/Ag = 4/800, H = 70 %, f'ci = 5 ksi gives ΔfpLT ≈ **20.8 ksi (144 MPa)**.
- The first term's form was confirmed by a search summary. The search tool's own phrasing dropped the γ factors on the 12.0 term, so verify that against the code.

**4.4 AASHTO LRFD refined method §5.9.3.4 [K]** (source: AASHTO LRFD; background in [NCHRP 496 via PCI 2009](https://www.pci.org/PCI_Docs/Publications/PCI%20Journal/2009/Fall/Estimating%20prestress%20loss%20in%20pretensioned%20high-strength%20concrete%20members.pdf))
- Total: `ΔfpLT = (ΔfpSR + ΔfpCR + ΔfpR1)_id + (ΔfpSD + ΔfpCD + ΔfpR2 − ΔfpSS)_df`.
  - "id" is the interval from transfer to deck placement; "df" is from deck placement to final.
- Shrinkage: `ΔfpSR = εbid·Ep·Kid`.
- Transformed-section factor: `Kid = 1 / [1 + (Ep/Eci)(Aps/Ag)(1 + Ag·epg²/Ig)(1 + 0.7·ψb(tf, ti))]`.
- Creep: `ΔfpCR = (Ep/Eci)·fcgp·ψb(td, ti)·Kid`.
- Relaxation:
  - `ΔfpR1 = (fpt/KL)·(fpt/fpy − 0.55)`, with KL = 30 for low-relaxation and 7 for other strand;
  - alternatively, ≈ 1.2 ksi per stage for low-relaxation strand.
- Creep coefficient: `ψ(t, ti) = 1.9·ks·khc·kf·ktd·ti^(−0.118)`, where:
  - ks = 1.45 − 0.13(V/S) ≥ 1.0;
  - khc = 1.56 − 0.008H;
  - kf = 5/(1 + f'ci);
  - ktd = t/(12(100 − 4f'ci)/(f'ci + 20) + t), simplified in later editions.
- Shrinkage strain: `εsh = ks·khs·kf·ktd·0.48×10⁻³`, with khs = 2.00 − 0.014H.
- **For PT members:** the PT-specific use of these provisions, and the lump-sum option for non-segmental PT, is set out in AASHTO §5.9.3.4 and §5.9.3.5; it was not retrieved.
- A Caltrans-funded study (Shing & Kottari, SSRP-11/02) found long-term losses in **PT box girders are smaller than in pretensioned members**. It judged the existing AASHTO methods not adequate for PT girders and proposed alternatives [S]: [Caltrans BDP 5.2 (2022)](https://dot.ca.gov/-/media/dot-media/programs/engineering/documents/bridge-design-practices/202210bdpchapter52posttensionedconcretegirdera11y.pdf); [FHWA PT Box Girder Design Manual record](https://rosap.ntl.bts.gov/view/dot/42888).

**4.5 EC2 combined time-dependent loss, Eq. 5.46**
- Eq. 5.46 combines the shrinkage strain, 0.8·Δσpr and a creep term over a section-property denominator with (1 + 0.8φ) [S]. Both χ (the ageing coefficient) and the relaxation reduction factor are taken as **0.8** [S].
  - Sources: [Blueprints – EN 1992-1-1:2004 formula 5.46](https://blueprints.readthedocs.io/en/stable/API%20reference/codes/eurocode/en_1992_1_1_2004/chapter_5_structural_analysis/formula_5_46/); [SOFiSTiK verification DCE-EN23](https://docs.sofistik.com/2024/en/verification/_static/verification/pdf/dce-en23.pdf); [ACEE 2019-040](https://reference-global.com/download/article/10.21307/acee-2019-040.pdf).
- Equation [K]:
  ```
  Δσp,c+s+r = [ εcs·Ep + 0.8·Δσpr + (Ep/Ecm)·φ(t,t0)·σc,QP ]
              / [ 1 + (Ep/Ecm)·(Ap/Ac)·(1 + (Ac/Ic)·zcp²)·(1 + 0.8·φ(t,t0)) ]
  ΔPc+s+r = Ap·Δσp,c+s+r
  ```
  - εcs is the total shrinkage strain, εcd + εca (§3.1.4 and Annex B).
  - σc,QP is the concrete stress at the tendons under the quasi-permanent combination plus initial prestress.
  - zcp is the eccentricity of the tendons.
  - Use average values along a length for unbonded tendons, and local values for bonded tendons.
- SOFiSTiK verification sheets give benchmark numbers for checking an implementation [S]: [SOFiSTiK DCE-EN22](https://docs.sofistik.com/2024/en/verification/_static/verification/pdf/dce-en22.pdf); [SOFiSTiK DCE-EN23](https://docs.sofistik.com/2024/en/verification/_static/verification/pdf/dce-en23.pdf).

**4.6 EC2 relaxation (§3.3.2, Eqs. 3.28–3.30; Annex D)**
- EN 1992-1-1 relaxation losses depend on the time after prestressing, the applied stress and ρ1000, using Eqs. 3.28–3.30 [S]: [Dlubal KB 001529](https://www.dlubal.com/en/support-and-learning/support/knowledge-base/001529).
- Equations [K], where μ = σpi/fpk and t is in hours:
  - **Class 1** (wire/strand, ordinary relaxation), ρ1000 = 8 %, Eq. 3.28: `Δσpr/σpi = 5.39·ρ1000·e^(6.7μ)·(t/1000)^(0.75(1−μ))·10⁻⁵`.
  - **Class 2** (wire/strand, low relaxation), **ρ1000 = 2.5 %**, Eq. 3.29: `Δσpr/σpi = 0.66·ρ1000·e^(9.1μ)·(t/1000)^(0.75(1−μ))·10⁻⁵`.
  - **Class 3** (hot-rolled and processed bars), ρ1000 = 4 %, Eq. 3.30: `Δσpr/σpi = 1.98·ρ1000·e^(8μ)·(t/1000)^(0.75(1−μ))·10⁻⁵`.
- Long-term (final) relaxation is evaluated at t = 500,000 h (≈57 years). Annex D gives an "equivalent time" method for steps such as heat curing.
- Class 2 results computed from Eq. 3.29 with ρ1000 = 2.5 % [C]:

| μ = σpi/fpk | Δσpr/σpi at t = 500,000 h | Δσpr/σpi at t = 1000 h |
|---|---|---|
| 0.60 | 2.50 % | 0.39 % |
| 0.70 | 3.90 % | 0.96 % |
| 0.75 | 4.87 % | 1.52 % |
| 0.80 | 6.08 % | 2.39 % |

**4.7 fib Model Code 2010 [K]**
- Creep: φ(t, t0) = φbc(t, t0) + φdc(t, t0), the basic and drying components.
- Shrinkage: εcs(t, ts) = εcbs(t) + εcds(t, ts), the basic and drying components.
- The formulation depends on cement class and on fcm, RH and notional size h0 = 2Ac/u.
- This model is the basis of the creep and shrinkage models in EN 1992-1-1:2023 Annex B.
- Not retrieved in this session.

**4.8 EN 1992-1-1:2023 (second-generation EC2)**
- No clause-level source was found on how the 2023 edition changed friction or relaxation. A German DIN draft amendment, **E DIN EN 1992-1-1/A1:2026-06** (EN 1992-1-1:2023/prA1:2026, published 2026-05-15), revises the clauses on shrinkage, elastic strain and **prestressing-steel relaxation**, and Annex C on material requirements [S]: [DIN draft TOC](https://www.din.de/de/mitwirken/normenausschuesse/nabau/entwuerfe/wdc-beuth:din21:402199268/toc-3696737/download).

### Inferences
- **Unbonded vs bonded:** unbonded tendons see the *average* concrete strain between anchors, so average σc is used in CR (Zia fcpa; EC2 note on average values).
- **Relaxation coupling:** both codes reduce relaxation for concurrent creep and shrinkage (Zia J term; EC2 factor 0.8; AASHTO split into R1/R2). A calculator should not add the raw ρ1000-based relaxation to creep and shrinkage without this reduction.
- **Possible consistency issue in EC2 Eq. 3.29 [C]:** at t = 1000 h and μ = 0.70, the equation gives 0.96 %, not ρ1000 = 2.5 %. It gives ≈ 2.4 % only at μ = 0.80.
  - ρ1000 is defined at 0.7 of the *actual* tensile strength fp, whereas μ uses fpk.
  - The researcher's view is that this reflects the equation's calibration rather than a transcription error. The calculator's unit tests should use the published equation, not the expectation "2.5 % at 1000 h".
  - Verify this against the code text and Annex D.
- **Magnitudes:**
  - In unbonded slabs with average P/A ≈ 1–2 MPa, creep (≈ 1.6·7·1.5 ≈ 17 MPa) plus shrinkage (≈ 20–30 MPa) plus relaxation (≈ 15–25 MPa) gives about 55–75 MPa (8–11 ksi). The commonly quoted ~100 MPa (~15 ksi) long-term lump sum for unbonded slabs is therefore conservative-to-typical.
  - Bonded beams with higher σc at the tendon level (5–10 MPa) see larger creep loss, typically 100–200 MPa long-term.

### Gaps
- The **PTI lump-sum value** of ~15 ksi (100 MPa) for unbonded slabs was **not confirmed** by any retrieved source. Searches returned only the ACI 423.10R lump-sum chapter heading and the §8.2 slab example title.
- The historical **AASHTO Standard Specs Table 9.16.2.2** and **AASHTO LRFD Table 5.9.5.3-1** lump-sum values (e.g. for PT box girders) were not retrieved.
- The full Zia C-factor table, and the C values for stress-relieved steel, are from memory and need verification.
- The fib MC2010 equations, and the second-generation EC2 relaxation and creep clause numbers and changes, were not retrieved.
- The FHWA-HIF-15-016 loss chapter was not accessible (host blocked).

---

## 5. Typical total loss magnitudes and effective prestress (fse)

### Takeaway
Losses are typically:
- **Friction:** 5–20 % (tendon geometry and length).
- **Anchor set:** local, 5–10 % near the anchor.
- **Elastic shortening:** 1–3 %.
- **Long-term:** 7–15 % of jacking stress.

PT slabs with 0.8fpu jacking (1488 MPa / 216 ksi) commonly end with **fse ≈ 1200 MPa (≈ 175 ksi)** after all losses. Bonded beams typically end with fse ≈ 0.55–0.65 fpu. These magnitudes are practice-based and were **not confirmed by retrieved sources** in this session.

### Cited Findings
- Relaxation of low-relaxation steel is ~1–3 ksi [S]: [PTI EDC-130](https://post-tensioning.org/Portals/13/Files/PDFs/Education/140204-4-PTI%20EDC-130-Prestress%20Losses-27.pdf).
- PT girder long-term losses are lower than pretensioned [S]: [Caltrans BDP 5.2](https://dot.ca.gov/-/media/dot-media/programs/engineering/documents/bridge-design-practices/202210bdpchapter52posttensionedconcretegirdera11y.pdf).
- ADAPT T904 example: a lump-sum stress loss of **30 ksi (14 %)** was assumed in an example. The snippet is truncated, so the context is uncertain [S]: [ADAPT T904](https://www.scribd.com/doc/229174877/ADAPT-T904-Stress-Losses).
- PTI's worked jacking example: ½-in 270-ksi low-relaxation strand, Fjack = 0.153 × 0.8 × 270 = **33.04 kips** (≈147 kN) [S]: [PTI FAQ no. 6](https://www.post-tensioning.org/Portals/13/Files/pdfs/Education/FAQ%20no.%206.pdf).
- Worked friction case in §2 [C]: 7.8 % friction over 30 m with θ = 0.2 rad (EC2 μ = 0.19), plus 9 % local anchor-set loss at the anchor.

### Inferences
- **Typical slab check:** σjack = 1488 MPa.
  - Average after friction and set ≈ 1350–1400 MPa.
  - Minus ES ≈ 10 MPa and long-term ≈ 100 MPa.
  - Gives fse ≈ 1240–1290 MPa, consistent with designers using fse ≈ 1200 MPa (175 ksi) as a conservative effective stress.
- **Calculator output:** report σ(x) after each stage:
  1. jack;
  2. friction;
  3. set;
  4. elastic shortening;
  5. long-term.
  Also report a length-averaged fse, which unbonded design needs.

### Gaps
- No primary source was retrieved for a "typical total loss" table (e.g. PTI Manual, or Lin & Burns-type tables).
- The 175 ksi effective stress is industry lore, not verified here.

---

## 6. Stressing limits: ACI 318-19, AASHTO, EC2

### Takeaway
- **ACI 318-19:** min(0.94fpy, 0.80fpu, manufacturer's maximum) during jacking; 0.70fpu at PT anchorages and couplers immediately after transfer.
- **AASHTO:** 0.90fpy short-term before seating; 0.70fpu at anchorages and 0.74fpu elsewhere after seating; 0.80fpy at service.
- **EC2:** σp,max = min(0.8fpk, 0.9fp0.1k); σpm0 = min(0.75fpk, 0.85fp0.1k) immediately after tensioning or transfer.

For Y1860S7 strand with fp0.1k = 1640 MPa: σp,max = **1476 MPa** and σpm0 ≤ **1394 MPa** [C].

### Cited Findings
- **ACI 318-19 Table 20.3.2.5.1 [K; partly S]:**
  - During stressing: min(0.94 fpy, 0.80 fpu, maximum recommended by the manufacturer of the steel or anchorages).
  - Pretensioned members immediately after transfer: 0.82 fpy ≤ 0.74 fpu [S].
  - PT members at anchorages and couplers immediately after force transfer: **0.70 fpu** [S].
  - Source: [Scribd prestressed concrete text excerpt](https://www.scribd.com/document/413815698/Prestressed-Concrete-pdf) (snippet only).
- **AASHTO LRFD Table 5.9.2.2-1 (PT) [K; 0.70/0.74 partly S]:**
  - Prior to seating, short-term fpbt may be allowed: 0.90 fpy.
  - At anchorages and couplers immediately after anchor set: 0.70 fpu.
  - Elsewhere along the length, away from anchorages and couplers, immediately after anchor set: 0.74 fpu.
  - At service limit state after all losses: 0.80 fpy.
  - Sources: [Scribd excerpt](https://www.scribd.com/document/413815698/Prestressed-Concrete-pdf); [Caltrans Prestress Manual App. D](https://preview-dot-drp.dot.ca.gov/-/media/dot-media/programs/engineering/documents/structureconstruction/ps/ps-appendixd-a11y.pdf).
- **EC2 [K]** (source: [EN 1992-1-1:2004](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1992.1.1.2004.pdf)):
  - **§5.10.2.1:** σp,max = min(k1·fpk, k2·fp0.1k), with recommended k1 = 0.8 and k2 = 0.9. Overstressing to k3·fp0.1k (recommended k3 = 0.95) is permitted if the jack force can be measured to ±5 % of the final value.
  - **§5.10.3(2):** σpm0(x) = min(k7·fpk, k8·fp0.1k), with recommended k7 = 0.75 and k8 = 0.85.
  - National Annexes may change k1, k2, k3, k7 and k8.

### Inferences
- For 270-ksi low-relaxation strand, fpy = 0.90fpu, so 0.94fpy = 0.846fpu and the **0.80fpu (216 ksi / 1490 MPa) jacking limit governs** under ACI.
- After anchor set, AASHTO's 0.74fpu (≈ 200 ksi) limit applies at the peak stress, which occurs at x = L_set (§2). A calculator should check this point explicitly.

### Gaps
- The verbatim tables of ACI 318-19 and AASHTO were not accessed.
- National Annex values (e.g. Turkey TS EN 1992-1-1 NA, if relevant to the project) were not researched.

---

## 7. Elongation calculation, field tolerances, long tendons and lift-off tests

### Takeaway
Calculated elongation is Δ = ∫σ(x)dx/Ep, approximately Pavg·L/(Aps·Ep), minus the seating effect where applicable. Field verification requires comparing **measured elongation with calculated** and **gauge pressure with required force**. Differences above **7 % (PT)** or 5 % (pretensioned) must be investigated under ACI 318-19 §26.10.2 [S].

### Cited Findings
- **ACI 318-19 §26.10.2(e)–(f) [S]:**
  - Prestressing force is verified two ways: measured elongation versus calculated (using a test or manufacturer's Ep), and jacking force from a calibrated gauge.
  - Differences above **7 % for PT** (5 % for pretensioned) must be ascertained and corrected unless the licensed design professional approves.
  - The tolerance is larger for PT because of friction.
  - Sources: [STRUCTURE magazine – Best practices for PT elongation records](https://www.structuremag.org/article/best-practices-for-post-tensioning-elongation-records/); [ASCC – Guidance for Concrete Contractors, Apr 2025](https://ascconline.org/Home/News/ID/531/April-2025-Guidance-for-Concrete-Contractors38-in-a-Series).
- The 7 % is **not** an acceptance of 93 % of the design force [S]: [PTI reprint 2024V1 Kang](https://www.post-tensioning.org/Portals/13/Files/PDFs/Publications/Reprints/2024%20May/2024V1_Kang.pdf).
- **Short tendons:** the PTI Post-Tensioning Manual (7th ed.) recommends adding **¼ in (6 mm)** to the theoretical elongation for strands shorter than 40 ft (12 m). For short tendons, rely more on verified jacking force [S]: [STRUCTURE magazine](https://www.structuremag.org/article/best-practices-for-post-tensioning-elongation-records/).
- The jacking force check uses calibrated equipment: hydraulic pressure gauge, load cell or dynamometer [S]: [PTI FAQ no. 6](https://www.post-tensioning.org/Portals/13/Files/pdfs/Education/FAQ%20no.%206.pdf); see also [PTI Technical Note 16](https://www.post-tensioning.org/Portals/13/Files/Pdfs/Education/Technical%20Note%2016.pdf).
- **Long tendons:** Caltrans raises μ with frame length (0.15 → 0.20 → 0.25 for up to 600 / 900 / 1200 ft) [S]: [Caltrans App. D](https://preview-dot-drp.dot.ca.gov/-/media/dot-media/programs/engineering/documents/structureconstruction/ps/ps-appendixd-a11y.pdf). High measured friction losses should be checked during stressing [S]: [UT Austin CTR 1264-2](https://library.ctr.utexas.edu/digitized/TexasArchive/phase2/1264-2.pdf).

**Elongation formulas for a calculator [K/C]:**
- Single segment with constant α and K: `Pavg = P0·(1 − e^(−(μα + KL)))/(μα + KL)`, and `Δ = Pavg·L/(Aps·Ep)`.
- Multi-segment: Δ = Σ Pavg,i·Li/(Aps·Ep). Add jack-internal length and grip length as required by the stressing contractor. For anchor set, subtract Δset from the measured "seated" elongation, or compare before seating.
- Worked case [C]: L = 30 m, σ0 = 1476 MPa, μ(θ + kL) = 0.0808 gives σavg = 1418 MPa and **Δ ≈ 218 mm**.
- **Both-end stressing:** compute the elongation at each end from that end to the point of minimum stress.
- **Elongation from an initial stress:** measurement usually starts at an initial (snug) stress, ~10–20 % of jacking. The elongation below it is added by extrapolation, the linear-proportion method.

### Inferences
- **Using the 7 % check to back-calculate friction:** if the measured elongation is short by more than 7 % while the gauge force is correct, friction (μ or K) is higher than assumed. Re-solve μ from the measured elongation, e.g. by iterating μ until Δcalc = Δmeas, then reassess fse.
- **Lift-off test:** after seating, re-apply the jack until the wedges or anchor just lift off. The lift-off pressure gives the actual force *behind* the anchor, which includes seating loss, and checks the anchor-set assumption.

### Gaps
- EN 13670 (Execution of concrete structures) elongation tolerances were not retrieved. From memory they are on the order of ±15 % for a single tendon and ±5–7 % for the sum per section; unverified.
- PTI or Eurocode procedures for lift-off tests (acceptance criteria, how often) were not retrieved.
- PTI guidance on the maximum single-end versus double-end monostrand tendon length was not found.
