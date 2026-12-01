# ptconcrete - Theory manual

This chapter explains **how** every result is computed, so that each number in the report can
be traced and reproduced by hand. Section numbers are referenced from the code docstrings.
Verification cases (V01...) that test each step are listed in the margin notes.

## 1. Tendon geometry from CGS heights

Each span is split at its low point x<sub>L</sub> = `low_at`·L. Each half is either

* **one parabola** (inflection distance = 0): horizontal tangent at the low point,
  y(x) = y<sub>low</sub> + c·(x − x<sub>L</sub>)², c = (y<sub>support</sub> − y<sub>low</sub>)/(x<sub>support</sub> − x<sub>L</sub>)²; or
* **two parabolas** (reversed parabola): horizontal tangent at the support (high point) and at
  the low point, joined at the inflection point x<sub>i</sub> with a common tangent.

**Inflection height.** Let the high point be (x<sub>0</sub>, y<sub>0</sub>) and the low point (x<sub>1</sub>, y<sub>1</sub>),
D = x<sub>1</sub> − x<sub>0</sub>, and the inflection at x<sub>i</sub> = x<sub>0</sub> + λD. Parabola 1: y = y<sub>0</sub> + a(x − x<sub>0</sub>)²,
slope at x<sub>i</sub> = 2aλD. Parabola 2: y = y<sub>1</sub> + b(x − x<sub>1</sub>)², slope at x<sub>i</sub> = −2b(1 − λ)D.
Equal heights and equal slopes give a·λ² D² − b(1 − λ)² D² = y<sub>1</sub> − y<sub>0</sub> and aλ = −b(1 − λ),
hence aλD² = y<sub>1</sub> − y<sub>0</sub> and

  **y<sub>i</sub> = y<sub>0</sub> + λ (y<sub>1</sub> − y<sub>0</sub>)**  - the inflection point lies on the chord.

Each segment is stored as y = y<sub>0</sub> + s<sub>0</sub>(x − x<sub>0</sub>) + c(x − x<sub>0</sub>)², with constant curvature y'' = 2c.

**Flat top over supports.** With a support width w, a reversed-parabola side starts at the
support face x<sub>face</sub> = x<sub>support</sub> ± w/2 instead of the centreline; a straight horizontal segment
(y'' = 0) spans between the faces. Because the tendon is horizontal at the face, the
inflection-on-chord rule above applies unchanged with the high point at the face, and
D = |x<sub>L</sub> − x<sub>face</sub>|. Total angular deviation of one such half: 2·atan(2|y<sub>1</sub> − y<sub>0</sub>|/D) (V14).

**Cumulative angle.** The angular deviation used for friction is the sum of absolute angle
changes, θ(x) = Σ |atan s<sub>end</sub> − atan s<sub>start</sub>| over the segments passed, plus the angle of any
kink (slope discontinuity, e.g. where two simple parabolas meet over a support).

**Eccentricity.** e(x) = y<sub>b</sub> − CGS(x), positive below the centroid.

## 2. Friction (V01, V02, V04)

| Convention | Formula | Wobble |
|---|---|---|
| EC2 Eq. 5.45 | σ(x) = σ<sub>max</sub> · e<sup>−μ(θ + k·x)</sup> | k [rad/m] multiplied by μ |
| ACI / AASHTO / PTI | σ(x) = σ<sub>j</sub> · e<sup>−(μ·α + K·x)</sup> | K [1/m] not multiplied by μ |

The two are equivalent when K = μ·k. Using an EC2 k as an ACI K overstates the wobble loss by
about 1/μ (≈ 5×); V04 quantifies this (1361.5 vs 1134.7 MPa at the dead end of the B1 tendon).
x is measured from the live end along the horizontal projection.

## 3. Anchor set (V01, V02, V12)

At lock-off the wedges draw in by Δ<sub>set</sub>. Near the anchor the strand shortens and friction
reverses, so the stress diagram after seating is the **mirror image** of the friction diagram
about the horizontal line σ* = σ(L<sub>set</sub>):

  σ<sub>after</sub>(x) = 2σ* − σ(x) for x < L<sub>set</sub>, unchanged beyond.

The shortening must equal the wedge set:

  (1/E<sub>p</sub>) ∫<sub>0</sub><sup>L<sub>set</sub></sup> [σ(x) − σ<sub>after</sub>(x)] dx = Δ<sub>set</sub>  ⇒  2 ∫<sub>0</sub><sup>L<sub>set</sub></sup> [σ(x) − σ(L<sub>set</sub>)] dx = E<sub>p</sub> Δ<sub>set</sub>

**Algorithm.** The left side, F(x), is monotonically increasing in x. It is evaluated on the
sampled friction diagram with the trapezoidal rule; the bracketing interval is found and
refined by bisection (80 iterations) assuming a linear diagram inside the interval. This
works for any non-increasing diagram (exponential, kinked, multi-segment).

**Closed form (linear diagram, gradient p):** L<sub>set</sub> = √(E<sub>p</sub>Δ<sub>set</sub>/p), loss at anchor = 2pL<sub>set</sub>.

**Short tendon** (F(L) < E<sub>p</sub>Δ<sub>set</sub>): the whole diagram is mirrored about σ(L) and shifted
down uniformly by c = [E<sub>p</sub>Δ<sub>set</sub> − F(L)]/L. For a linear diagram this gives
σ<sub>A</sub> = σ<sub>0</sub> − (E<sub>p</sub>Δ<sub>set</sub>/L + pL) (V12).

**Important consequence.** When L<sub>set</sub> is shorter than the tendon, the highest stress after
seating is at x = L<sub>set</sub>, not at the anchor. The EC2 σ<sub>pm0</sub> check is therefore made at
the maximum along the tendon.

**Stressing from both ends.** Friction + anchor set is computed from each end; the final
diagram is the envelope (maximum) of the two. Elongations are integrated on each side of the
point where the two friction diagrams cross.

## 4. Elongation (V03)

  Δ = (1/E<sub>p</sub>) ∫ σ<sub>friction</sub>(x) dx  (before seating, over the length stressed from that end)

Site records are compared with this value (ACI 318-19 26.10.2: investigate differences above 7 %).

## 5. Elastic shortening (V07)

  Δσ<sub>ES</sub> = (N − 1)/(2N) · (E<sub>p</sub>/E<sub>ci</sub>) · σ<sub>c</sub>

N = `groups`. σ<sub>c</sub> is the concrete compressive stress at the tendon level under prestress
(after anchor set) and self weight, **averaged along the member**:
σ<sub>c</sub>(x) = P(x)/A − M(x)·e(x)/I with M = M<sub>1</sub> + M<sub>2</sub> + M<sub>sw</sub> (sagging +, e below centroid +).
The resulting uniform loss gives σ<sub>transfer</sub>(x).

## 6. Long-term losses (V06)

* **Lump sum:** Δσ<sub>LT</sub> = `loss`, uniform along the tendon.
* **EC2 Eq. 5.46:**

  Δσ<sub>p,c+s+r</sub> = [ε<sub>cs</sub>E<sub>p</sub> + 0.8Δσ<sub>pr</sub> + (E<sub>p</sub>/E<sub>cm</sub>)φσ<sub>c,QP</sub>] / [1 + (E<sub>p</sub>/E<sub>cm</sub>)(A<sub>p</sub>/A<sub>c</sub>)(1 + A<sub>c</sub>z<sub>cp</sub>²/I<sub>c</sub>)(1 + 0.8φ)]

  with σ<sub>c,QP</sub> the average concrete stress at the tendon under prestress at transfer + self
  weight + SDL + ψ<sub>2</sub>·live (all spans loaded), z<sub>cp</sub> the root-mean-square eccentricity and
  Δσ<sub>pr</sub> from EC2 Eq. 3.29 (Class 2) at the average transfer stress:

  Δσ<sub>pr</sub>/σ<sub>pi</sub> = 0.66 ρ<sub>1000</sub> e<sup>9.1μ</sup> (t/1000)<sup>0.75(1−μ)</sup> × 10<sup>−5</sup>, μ = σ<sub>pi</sub>/f<sub>pk</sub>

  Note: this equation gives 0.96 % (not ρ<sub>1000</sub> = 2.5 %) at μ = 0.70 and t = 1000 h. The program
  follows the published equation (V06).

## 7. Equivalent (balancing) loads

A tendon with force P and curvature y'' exerts a distributed transverse load on the concrete

  w<sub>up</sub> = P · y''  (upward when the tendon is concave up)

For a simple parabola with sag a over a span L: y'' = 8a/L², so **w = 8Pa/L²** (V09). At a kink the
tendon exerts a concentrated force P·Δ(slope); at an anchorage it exerts P along the tendon
tangent (vertical component P·slope) and, with eccentricity e, an end couple P·e.

The report uses the **effective** force P<sub>eff</sub> averaged over each segment. The per-span
balanced load is the length-weighted w<sub>up</sub> of the two concave-up parabolas meeting at the low
point.

## 8. Primary and secondary moments (V09, V10, V11, V13)

* **Primary moment** M<sub>1</sub>(x) = −P(x)·e(x): the moment of the tendon force about the centroid.
* In a statically determinate member the total prestress moment equals M<sub>1</sub>. In a
  continuous member the supports restrain the deformation the prestress tries to impose and
  develop reactions; their moment is the **secondary (hyperstatic) moment M<sub>2</sub>**, linear
  between supports.

**Imposed-curvature method (used by ptconcrete).** The member is modelled with Euler-Bernoulli
beam elements (2 DOF per node, `elements_per_span` per span). Prestress is applied as a
stress-free imposed curvature κ<sub>0</sub> = M<sub>1</sub>/EI per element. The element load vector is
f = EI·κ<sub>0</sub>·[0, −1, 0, +1] and the element moment is M = EI(κ − κ<sub>0</sub>), which is exactly M<sub>2</sub>
(zero in a determinate beam). Total prestress moment = M<sub>1</sub> + M<sub>2</sub>.

This is mathematically equivalent to applying the equivalent loads of section 7 but avoids
numerical differentiation of the profile and automatically includes kinks, end couples and
the variation of P(x). Cases V13 and V15 confirm the equivalence numerically (two independent
routes; V15 with flat tops over the supports, showing second-order convergence of the
difference to zero). The equivalent loads of a tendon are self-equilibrated: their vertical
resultant is zero (V15).

**Members whose section changes (V17).** The formulation is unchanged if EI and the eccentricity
are taken per element: e(x) is measured from the centroid of the *local* section. For this, all
heights must refer to one datum, and the sections must be placed vertically against each other
(for example tops flush: a deeper section then has its soffit and its centroid lower).
Where the section steps, the centroid moves by Δc and the eccentricity of a continuous tendon
jumps by the same amount, so the primary moment jumps by

ΔM<sub>1</sub> = P·Δc

In the equivalent-load picture this is a concentrated couple P·Δc at every change of section,
in addition to the loads of section 7 (the axial force P travels along the centroidal axis, which
is offset at the step) - the "extended load balancing" of Aalami. The imposed-curvature method
contains it automatically. V17 checks both statements: in a statically determinate stepped member
the prestress moment jumps by exactly P·Δc, and in a continuous one the imposed-curvature result
agrees with the equivalent loads plus the couple; without the couple the two differ by a third of
the peak moment. Three more things change in such a member: the stiffness ratio of the spans
(and with it the secondary moments and the moments from loads), the self weight per span, and the
fibre stresses, which use A, I, y<sub>t</sub> and y<sub>b</sub> of the local section - at a step both sections
have to be checked, each with its own moment and the common force. A section can be given per span
(user manual, *Different section per span*); V19 checks the complete analysis of such a model.

**Classical results reproduced:** two equal spans with a straight tendon at constant e:
M<sub>2</sub> = 1.5Pe at the middle support (V10); two equal spans with a parabolic tendon at the centroid
over all supports: M<sub>2</sub> = Pa at the middle support, although M<sub>1</sub> = 0 there (V11).

**Rotational springs** at supports (column stiffness) are added to the rotational DOF; they
attract part of M<sub>2</sub> into the columns and cause moment jumps at the support.

## 9. Moments from external loads

Self weight (A·γ), superimposed dead and live loads are applied as uniform loads per element.
The **live-load pattern envelope** is obtained by influence superposition: the live load is
applied to each span alone; at every station the maximum moment is the sum of the positive
contributions and the minimum the sum of the negative ones. This equals the envelope of all
2<sup>n</sup> span-loading combinations.

### 9.1 Equivalent frame (V26)

With columns the supports are not free to rotate. Each support gets a rotational spring and the
member is stiffened inside the joint; the analysis itself is unchanged (the same beam elements,
so the imposed-curvature treatment of the prestress in section 8 gives the secondary moments of
the frame, including the moments the prestress puts into the columns). The expressions are those
of the equivalent frame method of ACI 318-14 8.11, which ACI 318-19 8.2.1 still permits for
gravity loads.

**Column.** Gross section, I<sub>c</sub> = c<sub>2</sub>·c<sub>1</sub>³/12, clear length L from the face of the member to
the far end, and a rigid part a between the axis of the member (its centroid) and that face:
a = y<sub>b</sub> for the column below and a = y<sub>t</sub> for the column above. A rotation θ of the joint
gives the flexible part the end rotation θ and the end displacement a·θ, so by beam theory

  K<sub>c</sub> = (4E·I<sub>c</sub>/L)·(1 + 3a/L + 3a²/L²)  (far end fixed),  K<sub>c</sub> = (3E·I<sub>c</sub>/L)·(1 + a/L)²  (far end pinned).

For a 7 in. slab and a storey of 9 ft this gives 4.737·E·I<sub>c</sub>/ℓ<sub>c</sub>, the factor 4.74 of the
design tables.

**Torsional member (ACI two-way slabs).** The strip of slab as wide as the column, with
C = (1 − 0.63x/y)·x³y/3 (x the slab thickness, y = c<sub>1</sub>), and

  K<sub>t</sub> = Σ 9E·C / [ℓ<sub>2</sub>·(1 − c<sub>2</sub>/ℓ<sub>2</sub>)³]

over the arms: two for an interior frame, one for an edge frame. With a beam along the frame
(T-section) K<sub>t</sub> is multiplied by I<sub>sb</sub>/I<sub>s</sub>, the ratio of the moments of inertia of the section
with and without the beam stem. Columns and torsional members act in series:

  1/K<sub>ec</sub> = 1/ΣK<sub>c</sub> + 1/K<sub>t</sub>.

Beams and one-way members frame directly into their columns (K = ΣK<sub>c</sub>). EN 1992-1-1 Annex I
bases the equivalent frame of a flat slab on gross sections without a torsional member, so EC2
models use K = ΣK<sub>c</sub> unless the option is switched on.

**Member inside the joint.** Between the centre of the column and its face the moment of
inertia is that at the face divided by (1 − c<sub>2</sub>/ℓ<sub>2</sub>)². An element that lies partly inside the
joint gets 1/EI<sub>eff</sub> = t/(f·EI) + (1 − t)/EI with t the part of its length inside. Where the
column is as wide as the member (a beam of the width of its column) the joint is rigid.

**Column moments.** The moment the columns take at a joint is the jump of the member moment
across the support, M<sub>right</sub> − M<sub>left</sub>, for each load case; the live load value is the envelope
over the loading patterns and the factored value uses the combinations of 11.1. It is shared
between the lower and the upper column in proportion to K<sub>c</sub>.

**Design sections.** Where a support has columns the checks use the section at the face of the
column: c<sub>1</sub>/2 from the centreline, for ACI not farther than 0.175 ℓ<sub>1</sub> (318-14 8.11.6.1). Every
quantity of a station inside the column - moments, stresses, tendon force and tendon height - is
replaced by its value at the face on the same side, interpolated linearly between the two stations
that enclose the face. A check therefore sees the true section at the face, and never one inside
the joint. The moments of the frame analysis themselves are not changed.

Not included: sway and punching shear; for EC2 the lower bound of the note to 5.3.2.2(3) (0.65 of
the full fixed end moment). The expressions were compared with the text of ACI 318-14 (8.11.3.1,
8.11.4.1, 8.11.5.1(a), 8.11.5.2, R8.11.5, Eq. 8.10.5.2b, 8.11.6.1, 8.11.6.2); the series expression
for K<sub>ec</sub> is not printed there (R8.11.4 describes the equivalent column in words) and transverse
beams are not modelled. The 0.175 ℓ<sub>1</sub> limit applies at interior supports. V26 reproduces a
published hand calculation by this method (stiffnesses, factors and frame moments within 0.5 %).

## 10. Fibre stresses

With P compression positive, M sagging positive and stresses tension positive:

  σ<sub>top</sub> = −P/A − M·y<sub>t</sub>/I    σ<sub>bot</sub> = −P/A + M·y<sub>b</sub>/I

| State | P | M |
|---|---|---|
| Transfer | P<sub>transfer</sub> | M<sub>1</sub> + M<sub>2</sub> + M<sub>sw</sub> |
| Service (total) | P<sub>eff</sub> | M<sub>1</sub> + M<sub>2</sub> + M<sub>sw</sub> + M<sub>SDL</sub> + live envelope (max and min) |
| Sustained | P<sub>eff</sub> | M<sub>1</sub> + M<sub>2</sub> + M<sub>sw</sub> + M<sub>SDL</sub> + ψ<sub>2</sub>·live envelope |

Gross uncracked section properties are used; for two-way slabs the stresses are averages over
the design strip width.

**Tension at transfer (ACI 318-19 24.5.3.2.1, V27).** Where the tensile stress f<sub>t</sub> at a face
exceeds the transfer limit, bonded reinforcement takes the whole tensile force of the uncracked
section. With f<sub>o</sub> the stress at the opposite face the stress falls linearly to zero at
z<sub>t</sub> = h·f<sub>t</sub>/(f<sub>t</sub> − f<sub>o</sub>) from the tension face, and the force is the integral of the stress
over the width of the section there (for a rectangle N = ½·f<sub>t</sub>·z<sub>t</sub>·b; for a T-section the flange
and the web are integrated separately). A<sub>s</sub> = N / min(0.6 f<sub>y</sub>, 207 MPa).

## 11. Ultimate limit state (V20-V25)

### 11.1 Factored actions

  M<sub>u</sub> = γ<sub>D</sub>(M<sub>sw</sub> + M<sub>SDL</sub>) + γ<sub>L</sub>·M<sub>live,env</sub> + 1.0·M<sub>2</sub>

ACI 318-19: γ<sub>D</sub> = 1.2, γ<sub>L</sub> = 1.6, and 1.4(M<sub>sw</sub> + M<sub>SDL</sub>) where it governs.
EN 1990 Eq. 6.10: γ<sub>G</sub> = 1.35, γ<sub>Q</sub> = 1.5. The secondary moment enters with a factor of 1.0 in
both codes. The primary moment is not part of the demand: it is the tendon force in the section
strength. The shear is formed in the same way; it is obtained from the end moments of every
element, V = dM/dx = (M<sub>j</sub> − M<sub>i</sub>)/ℓ ± qℓ/2, which for the prestress gives the secondary shear
(V24 checks this route against statics).

### 11.2 Flexural strength

At every station the neutral axis depth c follows from the equilibrium of forces,

  f<sub>block</sub>·A<sub>c</sub>(k·c) = A<sub>p</sub>·σ<sub>p</sub>(c) + A<sub>s</sub>·σ<sub>s</sub>(c),

solved by bisection, where A<sub>c</sub>(a) is the area of the section within a depth a of the compression
face (rectangle or T, flange in compression or in tension), and the moment of resistance is the
moment of the two tensile forces about the centroid of that area. The bars are at their own
strain, σ<sub>s</sub> = E<sub>s</sub>·ε<sub>cu</sub>(d − c)/c ≤ f<sub>y</sub>; bars in the compression zone are ignored.

| | ACI 318-19 | EN 1992-1-1 |
|---|---|---|
| Block | 0.85 f'c over a = β<sub>1</sub>c, ε<sub>cu</sub> = 0.003 | η f<sub>cd</sub> over λx, ε<sub>cu3</sub> = 0.0035 (to C50/60) |
| Bonded tendon | f<sub>ps</sub> of Eq. 20.3.2.3.1 | E<sub>p</sub>[σ<sub>p,eff</sub>/E<sub>p</sub> + ε<sub>cu3</sub>(d<sub>p</sub> − x)/x] ≤ f<sub>pd</sub> |
| Unbonded tendon | f<sub>ps</sub> of Table 20.3.2.4.1 (ℓ<sub>n</sub>/h from the clear span) | σ<sub>p,eff</sub> + 100 MPa ≤ f<sub>pd</sub> |
| Design value | φM<sub>n</sub>, φ from ε<sub>t</sub> of the outermost tension layer | M<sub>Rd</sub> with f<sub>cd</sub>, f<sub>pd</sub>, f<sub>yd</sub> |

For the bonded EC2 tendon the decompression strain of the concrete at the tendon level is
neglected (safe side). Where the tendon lies in the compression zone, or f<sub>se</sub> < 0.5 f<sub>pu</sub>, the
ACI expressions do not apply and f<sub>ps</sub> = f<sub>se</sub> is used.

### 11.3 Cracking moment and minimum reinforcement

A section with a tendon force P at eccentricity e, subjected to a moment M (everything except
the primary moment, so including M<sub>2</sub>, like M<sub>u</sub>), reaches the tensile strength f at the extreme
fibre when

  M<sub>cr</sub> = Z·(f + P/A) + P·e  (sagging, bottom fibre),  M<sub>cr</sub> = Z·(f + P/A) − P·e  (hogging, top fibre),

with Z the section modulus of that fibre and e positive below the centroid. f is f<sub>r</sub> = 0.62√f'c
(ACI) or f<sub>ctm,fl</sub> = max{(1.6 − h/1000)·f<sub>ctm</sub>; f<sub>ctm</sub>} (EC2, 3.1.8: the flexural tensile
strength, larger than f<sub>ctm</sub> for members shallower than 600 mm). The strength is compared with 1.2 M<sub>cr</sub> (ACI, bonded tendons) or
1.15 M<sub>cr</sub> (EC2, unbonded tendons) at the governing station of each region.

Minimum bonded reinforcement by area: A<sub>ct</sub> (ACI) is the part of the gross section between the
tension face and the centroid. For two-way slabs N<sub>c</sub> is the resultant of the tensile stresses of
the service stress diagram at the station of largest bottom tension, N<sub>c</sub> = ½·f<sub>t</sub>·h<sub>t</sub>·b with
h<sub>t</sub> = h·f<sub>t</sub>/(f<sub>t</sub> − f<sub>top</sub>). For EC2, b<sub>t</sub> is the web width when the flange is in compression
and the mean width of the part above the centroid when it is in tension.

### 11.4 One-way shear

The effective depth d is that of the centroid of the tendon (if it lies in the tension half of
the section) and the tension bars; ACI takes at least 0.8h. The moment used with the shear in
ACI Table 22.5.6.2 is the larger factored moment of the envelope at that station, which gives the
smaller V<sub>c</sub>. For EC2, where V<sub>Ed</sub> exceeds V<sub>Rd,c</sub> the links carry the whole shear with the
flattest strut (cot θ ≤ 2.5) that does not crush: cot θ + tan θ = α<sub>cw</sub>b<sub>w</sub>zν<sub>1</sub>f<sub>cd</sub>/V<sub>Ed</sub>.
Stations inside the support zones (support half-width plus h/2 for ACI, plus d for EC2) are not
checked. The vertical component of the tendon force is not deducted.

### 11.5 Required reinforcement (V25)

The strength checks use the bars and links of the input. In addition the program works out what
would be needed, at every station:

* **Bars.** The area A<sub>s</sub> with which the design strength of 11.2 equals the factored moment,
  for the bottom face with the sagging moment and for the top face with the hogging moment. It is
  found by bisection on the strength function itself, so the tendon stress, the neutral axis and
  (ACI) φ are those of the section *with* that area. The upper bound of the search is doubled from
  100 mm² until the strength is enough; if that takes more than 4 % of the gross section the
  station is reported as not attainable with bars. The result is zero where the tendons alone are
  enough.
* **Critical sections.** One per span for the bottom bars (stations of the span with a sagging
  factored moment) and one per support for the top bars (stations nearest to that support with a
  hogging factored moment): the largest area of the region and the station where it occurs. The
  required area of the region is the largest of this value, the area for the cracking rule of
  11.3 (strength = 1.2 or 1.15 M<sub>cr</sub> at the governing station, where that rule applies) and
  the minimum reinforcement by area. The ACI allowance to waive the cracking rule where the
  strength is twice the required strength is not used in this figure.
* **Resultant.** At every station the resultant is the largest of the three: the area for
  strength at that station, and the cracking-rule area and the minimum area of its region (both
  constant over the stations of the region). The rule that gives the largest value governs; with
  equal values strength is named before the cracking rule and that before the minimum. The
  bars for the tension at transfer are a fourth requirement, evaluated at every station. The
  minimum is reported with the ratio it comes from (0.4 % of A<sub>ct</sub>, 0.075 % of A<sub>cf</sub>,
  max(0.26 f<sub>ctm</sub>/f<sub>yk</sub>, 0.13 %) of b<sub>t</sub>·d; the N<sub>c</sub> rule of ACI Table 8.6.2.3 has no
  ratio), and the table adds ρ = A<sub>s</sub>/(b<sub>w</sub>·d) for comparison between regions. A minimum
  that applies at a support without a hogging moment (the end support of a slab) appears in the
  table and as a point on the diagram.
* **Links.** ACI: A<sub>v</sub>/s = (V<sub>u</sub>/φ − V<sub>c</sub>)/(f<sub>yt</sub>·d), zero where φV<sub>c</sub> ≥ V<sub>u</sub>; not
  attainable where V<sub>s</sub> would exceed 0.66√f'c·b<sub>w</sub>·d (22.5.1.2). EC2: where V<sub>Ed</sub> > V<sub>Rd,c</sub>,
  A<sub>sw</sub>/s = V<sub>Ed</sub>/(z·f<sub>ywd</sub>·cot θ) with the strut of 11.4, otherwise zero; not attainable where
  V<sub>Ed</sub> exceeds V<sub>Rd,max</sub> with cot θ = 1. Inside a support zone the value of the critical
  section (the first station outside the zone) is kept. The minimum links of beams are a separate
  curve: ACI where V<sub>u</sub> > 0.5φV<sub>c</sub>, EC2 everywhere.

These are areas at the bar centroid of the input. They say nothing about bar diameter, spacing,
curtailment or anchorage, and for EC2 the additional tensile force in the longitudinal
reinforcement caused by the inclined struts (6.2.3(7), the shift rule of 9.2.1.3) is not added.

## 12. Numerical accuracy

* Moments from uniform loads and imposed curvature are exact at the nodes for prismatic
  Euler-Bernoulli elements (the exact solutions are polynomials within the element space).
  V09-V11 reproduce closed forms to better than 0.01 kN·m.
* The imposed curvature is evaluated at element mid-points; with 120 elements per span the
  error in M<sub>2</sub> is far below 0.1 %.
* Anchor set: trapezoidal integration plus bisection; V12 reproduces the closed form to 1e-6.

## 13. References

* EN 1992-1-1:2004 Eurocode 2, Design of concrete structures - General rules (CEN).
* ACI 318-14 Building Code Requirements for Structural Concrete, 8.11 Equivalent frame method.
* StructurePoint (2023), Two-Way Flat Plate Concrete Floor System Analysis and Design
  (ACI 318-14) - the worked example of V26.
* ACI 318-19 Building Code Requirements for Structural Concrete (ACI).
* ACI 423.10R-16 Guide to Estimating Prestress Loss (ACI).
* T.Y. Lin (1963), Load-balancing method for design and analysis of prestressed concrete
  structures, ACI Journal 60(6).
* Concrete Society TR43 (2005/2025), Post-tensioned concrete floors - design handbook.
* FHWA-HIF-15-016 (2016), Post-Tensioned Box Girder Design Manual.
* Research report in this repository: `reports/Post-tensioned concrete design and verification.md`.
