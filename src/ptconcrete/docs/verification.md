# ptconcrete - Verification

This chapter explains how ptconcrete is verified. The table and case details that follow it are
**generated live** by running the verification suite, so the results shown are always those of
the program version that produced this document.

## Philosophy

A calculation is only as trustworthy as the evidence that it reproduces known answers. Each
verification case compares one or more computed quantities with an expected value whose
origin is stated explicitly:

| Reference type | Meaning | Typical tolerance |
|---|---|---|
| **closed-form** | Exact analytical solution (e.g. M<sub>2</sub> = 1.5Pe) | numerical round-off only |
| **hand calculation** | Independent hand or spreadsheet calculation; any simplification (e.g. a linearised friction diagram) is stated in the case notes | chosen to cover exactly the stated simplification |
| **internal consistency** | Two independent formulations inside ptconcrete must agree | 0.5 % of the peak value |
| **published** | A number printed in a public, citable document (software verification manual, design example) | as stated by the source |

Tolerances are never widened to make a case pass without a written reason in the case notes.

## What is verified - and what is not

* **Verified:** tendon geometry, friction (both conventions), anchor set (long and short
  tendons), elongation, elastic shortening factor, EC2 relaxation equation, ACI f<sub>ps</sub>
  formulas, tendon stress limits (as implemented), load balancing, primary and secondary
  moments (closed forms and an independent equivalent-load formulation), and members with a
  different section per span, including the prestress moment at the change of section (V17, V19);
  flexural strength with bonded and unbonded tendons and bars (rectangular and T-sections, both
  codes), one-way shear strength, minimum reinforcement values, factored actions and the
  cracking moment (V20-V24, hand calculations written out in each case); the required bar area
  and links (V25: closed-form hand values and a re-analysis with the required reinforcement);
  the bars for the tension at transfer, A<sub>cf</sub> with the orthogonal strip and f<sub>ctm,fl</sub> in the
  EC2 cracking rule (V27).
* **Verified against a published hand calculation** (StructurePoint flat plate example, ACI
  318-14 equivalent frame method): column, torsional and equivalent column stiffness, the
  slab-beam factors and the moments of a three-span frame at the centrelines and faces of the
  supports, within 0.5 % (V26: 16 values).
* **Verified against published third-party results** (ADAPT-PT/RC 20 verification manual):
  the equivalent (balancing) loads of reversed parabolas, to the printed precision (V16: four
  spans, 20 values); and a complete two-span T-beam on columns - moments from loads, prestress
  and secondary moments, service stresses - within 1 % (V18: 26 values). The case notes of V18
  explain where the remaining difference comes from.
* **Not yet verified against published third-party results:** prestress losses along a real
  tendon, the strength checks (V20-V25 are hand calculations, not printed examples), and anything
  from other programs. Planned cases (CSI SAFE PT-SL-001, the ADAPT-PT slab
  examples, code_aster, FHWA, ADAPT-FELT, SOFiSTiK, and cross-checks against ADAPT-Builder /
  RAM Concept / SAFE models) are listed at the end with what each still needs.
* **Code values** (limits, factors) are verified only in the sense that the program applies the
  value it is meant to apply. Whether that value matches the licensed code text is a separate
  question, tracked in the User manual → Code value register.

## Benchmark origin

Cases V01-V08 use the benchmark set B1-B12 of the research report in this repository
(`reports/Post-tensioned concrete design and verification.md`, section "Numerical benchmark
cases"). Those benchmarks were calculated independently of this program during the research
phase and recomputed when the report was written.

## How to run

```bash
ptconcrete verify               # summary; failing comparisons are printed in detail
ptconcrete verify -v            # every comparison
ptconcrete verify --markdown docs/VERIFICATION_RESULTS.md
pytest                          # the same cases run as unit tests
```

## How to add a case

1. Write a function in `src/ptconcrete/verification/cases.py` returning a `CaseResult` with
   the reference, the reference type, the input description and one `Comparison` per checked
   quantity (expected value, computed value, unit, absolute tolerance).
2. Add it to `CASES`. It then appears automatically in `ptconcrete verify`, in pytest and in
   every HTML report.
3. Explain any simplification and the tolerance choice in `notes`.
