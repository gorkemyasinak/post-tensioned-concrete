# ptconcrete compared with CSI SAFE (post-tensioning)

Source: *SAFE - Post-Tensioned Concrete Design Manual*, Computers & Structures, Inc.,
ISO SAF112816M5 Rev. 0, November 2016 (647 pages). Part I (Chapters 1-5) describes the method;
Part II has one chapter per design code. Read on 2026-11-30: Part I completely, and the load
combination and serviceability sections of Chapter 20 (ACI 318-14) and Chapter 10 (Eurocode 2-2004).

Section numbers below refer to that manual. Only what the manual states is attributed to SAFE.

## What could and could not be compared

* **Method: compared** (this document).
* **Numerical results: not possible with this manual.** It contains no worked example and no
  result tables. SAFE's numerical examples (PT-SL-001 for each code) are in the separate *SAFE
  Verification* manual, which was not available; SAFE is not installed on the computer used.
  To compare numbers, either that verification manual or the output of a SAFE model is needed.
* Meanwhile published results of another program were used (ADAPT-PT/RC 20 verification manual):
  the balancing loads agree to the printed precision (V16), and the complete two-span T-beam
  example agrees within 1 % in moments, secondary moments and stresses (V18).

## Scope

| | SAFE | ptconcrete |
|---|---|---|
| Structure | Slabs, beams and foundations as a 3-D finite element model; tendons anywhere, in any plan direction (1.2) | One continuous member: a beam or one slab design strip, in elevation |
| Tendons | Any number of tendon objects, each with its own strands, profile and jacking (2.1, 2.5) | One resultant tendon over the whole member |
| Design output | Required mild reinforcement in flexure, beam shear and torsion, punching shear check and reinforcement (1.4, Part II) | None: stress checks and ultimate *demand* only |
| Codes | 16 codes, including ACI 318-08/-11/-14, Eurocode 2-2004 and **TS 3233-1979** (Chapter 17) | ACI 318-19, EN 1992-1-1:2004 |
| Automatic tendon layout | Yes, by dead load balancing and a precompression level (4.2, Chapter 5) | No; the balanced percentage of the dead load is reported |

## Prestress losses

| | SAFE | ptconcrete |
|---|---|---|
| Ways to give losses | Percentage of force, fixed stress, or "detailed" (3.1) | Detailed only |
| Friction | P(x) = P<sub>0</sub> e<sup>-(μα + Kx)</sup>, computed from μ and K (Eqn. 3.1) | The same formula, and the EC2 form e<sup>-μ(θ + kx)</sup>; the convention is an explicit input |
| Anchor set | Iterative; stress assumed to vary **linearly** from the jacking point (3.2.2) | Area under the actual exponential friction diagram; tendons shorter than the influence length are handled (V01, V12) |
| Elastic shortening | **Value entered by the user**, applied uniformly along the tendon (3.2.3) | Computed: (N-1)/2N times the concrete stress at tendon level, N = stressing groups |
| Creep, shrinkage, relaxation | **Values entered by the user**, summed and applied uniformly (3.3, Eqn. 3.7) | Lump sum, or EN 1992-1-1 Eq. 5.46 with the relaxation equations |
| Stressing from both ends | Described (3.1) | Envelope of the two diagrams |

## Prestress as a load

| | SAFE | ptconcrete |
|---|---|---|
| How the tendon loads the structure | Finite element load, integrated over the actual parabola; the manual stresses that no approximate equivalent loading is used (4.1) | Imposed curvature M<sub>1</sub>/EI per beam element. Equivalent to the tendon's equivalent loads; checked against them in V13, V15, V17 |
| Primary moment | M<sub>p</sub> = P e' (Eqn. 4.3) | M<sub>1</sub> = -P e, sagging positive |
| Secondary moment | Separate "hyperstatic" load case: total PT minus primary (4.4, 20.2.4) | Returned directly by the solver |
| Section changes | Handled by the finite element model | A section per span, tops or soffits flush; the moment P x shift of centroid at the change is included (V17, V19). No change within a span |

## Load combinations and checks, ACI 318

SAFE's chapter is for ACI 318-14; ptconcrete uses ACI 318-19. The limits below are the same in both
editions.

| | SAFE (Chapter 20) | ptconcrete |
|---|---|---|
| Transfer | 1.0D + 1.0PT, PT without long-term losses (20.2.1) | Self weight + PT at transfer (after friction, anchor set and elastic shortening) |
| Service | 1.0D + 1.0L + 1.0PT, all losses (20.2.2) | Dead + live + PT, all losses; live load as the envelope of all span patterns |
| Sustained | 1.0D + **0.5L** + 1.0PT (20.2.3) | Dead + ψ<sub>2</sub>·live + PT; ψ<sub>2</sub> is an input, default **0.3** |
| Transfer limits | 0.60 f'<sub>ci</sub>, 3√f'<sub>ci</sub> psi (20.6.1) | The same (0.25√f'<sub>ci</sub> MPa) |
| Ends of simply supported members | 6√f'<sub>ci</sub> is listed but, as the manual states, **not checked** (20.6.1) | Used within the `end_zone` length given by the user (0.70 f'<sub>ci</sub>, 0.50√f'<sub>ci</sub>) |
| Service compression | 0.60 f'<sub>c</sub> total, 0.45 f'<sub>c</sub> sustained (20.6.2, 20.6.3) | The same |
| Service tension | Class U 7.5√f'<sub>c</sub>, two-way slabs 6√f'<sub>c</sub>, Class T up to 12√f'<sub>c</sub>, Class C (20.5, 20.6.2) | Class U and two-way slab limits only |
| Tendon stress | min(0.94 f<sub>py</sub>, 0.80 f<sub>pu</sub>) at jacking, 0.70 f<sub>pu</sub> at anchors after transfer (20.6.4) | The same |
| Strength | All combinations of ACI 5.3.1 with roof, snow, wind and earthquake; 0.75 x pattern live; PT replaced by the hyperstatic part for flexure, full PT for shear (20.2.4) | 1.2D + 1.6L + 1.0 M<sub>2</sub> only, as demand |

Two differences matter when results are compared:

1. **Sustained live load.** SAFE takes 50 % of the live load, ptconcrete 30 % by default. ACI 318
   does not fix this fraction; set `psi2 = 0.5` to reproduce SAFE.
2. **Dead load at transfer.** SAFE's transfer combination contains every load pattern of type
   "dead"; ptconcrete uses the self weight only, which is what acts when the tendons are stressed.
   A SAFE model with superimposed dead load in the dead pattern shows less tension at transfer.

## Load combinations and checks, Eurocode 2

| | SAFE (Chapter 10) | ptconcrete |
|---|---|---|
| Transfer | 0.60 f<sub>ck</sub>(t) compression; tension up to f<sub>ctm</sub>(t), otherwise cracked section (10.6.1) | The same; the tension value is advisory |
| Service compression | 0.6 f<sub>ck</sub> under the characteristic combination (10.6.2) | 0.6 f<sub>ck</sub> characteristic and 0.45 f<sub>ck</sub> quasi-permanent |
| Service tension | Hypothetical tensile stresses of TR43: 1.35 f<sub>ctm</sub> or 1.65 f<sub>ctm</sub> depending on crack width and bond (10.6.2) | f<sub>ctm</sub> as an advisory value; no crack-width related limit |
| Tendon stress | σ<sub>p,max</sub> = min(0.8 f<sub>pk</sub>, 0.9 f<sub>p0.1k</sub>), σ<sub>pm0</sub> = min(0.75 f<sub>pk</sub>, 0.85 f<sub>p0.1k</sub>) (10.3) | The same |
| Ultimate | EN 1990 Eq. 6.10 or 6.10a/b, γ<sub>G</sub> = 1.35, γ<sub>Q</sub> = 1.5, PT 1.0 (10.2.3) | Eq. 6.10 with the same factors, as demand |

## What this suggests for ptconcrete

In order of usefulness for agreeing with SAFE on a real project:

1. Cantilevers and a tendon force per span (added tendons) - also needed to run the published
   slab examples.
2. A change of section within a span (drop panels, haunches); a section per span is available.
3. Flexural capacity with the hyperstatic moment, then shear - the largest gap to a design program.
4. Class T for beams and the TR43 hypothetical tensile stresses for Eurocode 2.
5. More strength combinations (at least 1.4D).
