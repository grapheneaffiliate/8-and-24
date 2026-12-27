# Why eight and twenty-four?

**Timothy McGirl** · 27 December 2026 · Preprint 1.0.0 · Lean 4.37.1

[Paper (PDF)](https://zenodo.org/records/25690056/files/Why824.pdf?download=1) · [Proof (ZIP)](https://zenodo.org/records/25690056/files/why-8-and-24-v1.0.0.zip?download=1) · [Zenodo](https://doi.org/10.5281/zenodo.25690056) · [Formal statement](Lean/Sharpness/Cutoff.lean#L67) · [Proof guide](THEOREMS.md)

## The theorem

A theta transformation allows **every multiple of eight**. Which dimensions survive the additional modular equations, and how many coefficients can the tests use?

Let $d$ and $\ell$ be positive integers with $\ell\le\lfloor d/24\rfloor+1$. The [two phase equations](Lean/Sharpness/ThetaPhase.lean#L77) with $u\ne0$ and the [four families of coefficient identities](Lean/Sharpness/FourRows.lean#L17) at $k=\lfloor d/2\rfloor$ with $Y_0=1$ have simultaneous complex solutions if and only if

$$
(d,\ell)=(8,1)\quad\text{or}\quad(d,\ell)=(24,2).
$$

Dimension sixteen illustrates why the second test matters. Its only allowed length is one. Two identities then require $960P_1+8=0$ and $-504P_1=0$. No complex number satisfies both.

The paper proves both directions and displays the two [rational witnesses](scripts/witnesses.json). The argument at higher weights multiplies by the modular discriminant. This shifts two coefficient lists by one place and leaves two new constant terms to determine.

## Read the proof

| Question | Formal entry point |
| --- | --- |
| Why multiples of eight? | [ThetaPhase.orbit_iff](Lean/Sharpness/ThetaPhase.lean#L81) |
| How do the four identities reduce? | [reduce_four](Lean/Sharpness/FourRows.lean#L32) and [summation_iff_single](Lean/Sharpness/ModularTests.lean#L129) |
| Why does the rank calculation cover infinitely many weights? | [full_except](Lean/Sharpness/JetShift.lean#L111) and [normalized_iff](Lean/Sharpness/JetWitness.lean#L64) |
| Why is the length determined as well? | [exact_cutoff](Lean/Sharpness/Cutoff.lean#L35) |
| What is the direct obstruction in dimension sixteen? | [conflict16](Lean/Sharpness/Cutoff.lean#L55) |

## Reproduce the verification

From a clean extraction or checkout, run

```sh
python3 -IBS verify.py
```

Use Linux with Python 3.10 or newer, Git, Lean 4.37.1 including Lake and `leanchecker`, a TeX Live installation with pdfLaTeX, Latin Modern and the packages in [the manuscript](paper/Why824.tex), and Poppler's `pdftotext`. Install the [specified Lean toolchain](lean-toolchain) before starting. The script uses only the Python standard library. It downloads the nine pinned dependencies and the Mathlib cache, so allow network access and several gigabytes of temporary space outside the checkout.

The command creates a fresh home and build directory, checks the inventory, computes the witnesses and determinants exactly, builds the paper twice, runs `lake build`, inspects all 120 public theorem reports, tests eight invalid Lean proofs, and replays the 18 project modules and the transitive imports of `Sharpness.Cutoff`. Each stage is mandatory. An exit code of zero means every check passed. The log records the available CPU, memory limits, tool versions, elapsed time and PDF digest. `CHECK_JOBS` controls build parallelism and defaults to two.

See the [source checksums](SOURCE.sha256), [proof and trust boundaries](THEOREMS.md) and [citation metadata](CITATION.cff). The PDF digest can vary between TeX distributions. The verifier compares two builds on the same installation.

## Relationship to the packing result

This is a standalone exposition of the algebraic theorem also included in the proof archive for [*Sharpness of the Cohn–Elkies bound in dimensions at least three*](https://doi.org/10.5281/zenodo.25682963). It reuses the original Lean modules. It assumes no optimal packing, lattice or Fourier optimizer. Obtaining the equations from geometric hypotheses requires additional arguments in the separate classification paper.

## Citation

Timothy McGirl. *Why eight and twenty-four?* Version 1.0.0, 2026. [doi:10.5281/zenodo.25690056](https://doi.org/10.5281/zenodo.25690056).

AI-assisted preprint. No claim of external peer review or historical priority. All rights reserved in original material to the extent protected by law. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
