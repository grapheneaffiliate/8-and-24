# Theorem and verification guide

[Why eight and twenty-four?](README.md) · Timothy McGirl · 27 December 2026 · v1.0.0 · [DOI](https://doi.org/10.5281/zenodo.25690056)

## A. Proved results

The entry point is `Sharpness.JetRank.dimension_and_cutoff` in [Cutoff.lean](Lean/Sharpness/Cutoff.lean#L67). The theorem quantifies over every pair of positive natural numbers $d,\ell$ with $\ell\le\lfloor d/24\rfloor+1$. For those inputs it proves the following equivalence.

* There exist $u,v\in\mathbb C$ satisfying `ThetaPhase.Orbit d u v`, and there exist $X,Y,P$ with $Y_0=1$ satisfying `FourRows (d/2) ℓ X Y P`.
* Either $d=8,\ell=1$ or $d=24,\ell=2$.

In `Orbit` the exponent is the complex number $d/2$ with principal powers. In `FourRows` the weight uses natural-number division. The phase forces $8\mid d$, so truncation of the weight never affects a surviving case. The sequences are functions from natural numbers to complex numbers. Only indices $0,\ldots,\ell-1$ of $X,Y$ and $0,\ldots,\ell$ of $P$ occur. Thus a list solution and an arbitrary extension to sequences give the same test. There is no uniqueness assertion about the sequences or the phase.

| Paper | Lean proof | Check |
| --- | --- | --- |
| Section 1 | [ThetaPhase](Lean/Sharpness/ThetaPhase.lean) | The product of the two phase multipliers is one precisely for dimensions divisible by eight. |
| Sections 2–3 | [FirstIdentity](Lean/Sharpness/FirstIdentity.lean), [FourRows](Lean/Sharpness/FourRows.lean) | The first family forces equality of the tested values. Changing $P_0$ absorbs the common term in the third family. |
| Section 4 | [RamInfinite](Lean/Sharpness/RamInfinite.lean), [RamProduct](Lean/Sharpness/RamProduct.lean), [ModularTests](Lean/Sharpness/ModularTests.lean) | `ramAll` proves all three coefficient identities for every degree. The relations for the first and second derivatives give the reduction. |
| Sections 5–6 | [JetRows](Lean/Sharpness/JetRows.lean), [JetShift](Lean/Sharpness/JetShift.lean), [JetSpan](Lean/Sharpness/JetSpan.lean), [JetDual](Lean/Sharpness/JetDual.lean) | Integer combinations give pivots at the base weights. The shift and two leading coefficients give the induction. |
| Sections 6–7 | [JetWitness](Lean/Sharpness/JetWitness.lean), [Why](Lean/Sharpness/Why.lean), [Cutoff](Lean/Sharpness/Cutoff.lean) | The normalized solutions exist at weights 4 and 12. Zero padding and the short weight-12 obstruction determine the length. |
| Section 8 | [conflict16](Lean/Sharpness/Cutoff.lean#L55) | The conflicting scalar equations are derived directly from the indicated rows. |

The [paper](paper/Why824.tex) presents the derivative step via a polynomial commutator and the finite ranks via determinants. Lean proves the same endpoint using coefficient relations and pivots. The [independent exact checker](scripts/witnesses.py) uses integer divisor sums and rational arithmetic. It compares all four leading minors, the two normalized solutions, and the commutator on the three algebra generators. [Paper checks](scripts/paper.py) tie the displayed tables and matrix to these computations. The checker also tests the selected value of $P_0$ for the reduced system. The original four families leave that coordinate free.

## B. Inputs and trust

The universal statement has only the displayed numerical hypotheses. The phase and row predicates are the left side of the equivalence. All algebraic identities used in the formal proof, including the Ramanujan formulas obtained from Mathlib, are proved within the pinned Lean dependency graph. There are no assumed packing or analytic classification results. The implications involving Gaussian Poisson data in [Why.lean](Lean/Sharpness/Why.lean) have their own explicit hypotheses and are unnecessary for the main theorem.

The project uses [Lean 4.37.1](lean-toolchain) and [nine pinned sources](lake-manifest.json). The verification code [checks the public theorem reports](scripts/proofs.py) against their file, line and fully qualified declaration name and permits only `propext`, `Classical.choice` and `Quot.sound`. It rejects missing reports and disallowed proof placeholders. The kernel checks the project and then the imported declarations from scratch. The Lean implementation, its kernel and the execution environment are trusted. The source manifest detects changes relative to the archived copy and carries no independent signature.

## C. Scope

This algebraic result does not by itself imply any packing-density bound, or state that a geometric optimizer exists or is unique. The connection to packings is studied in the [separate classification preprint](https://doi.org/10.5281/zenodo.25682963). A dimension-two sharpness conclusion and any numerical dimension-sixteen gap lie outside the claim.
