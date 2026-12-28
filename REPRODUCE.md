# Reproducing the calculations

Software version 1.0.0. Run commands from its root. No network request, installation, OpenResearch access or external solver is needed by the default replay. Do not disable assertions.

## Quick replay

```sh
python3 -B replay.py --manifest
```

Use Python 3.11 or later. The reference run used CPython 3.14.7. This command verifies the distribution hash list, rebuilds the eight affine calibrations from saved numerical vertices, runs the mathematical checks, re-creates all ten result files in a temporary directory and compares their bytes. It also runs a separate flow-based solution and the checks of the fixed denominators and the loss set. It also rebuilds eight compact CSV files and six typeset extracts. It checks the ten boundary examples, the fixed-pairing thresholds and fourteen exact primal and dual certificates. The supplied reduced panel is the starting assumption for this offline pathway. No data are sent anywhere.

## Optional input reconstruction and independent R verification

Obtain the five files listed in [SOURCES.md](SOURCES.md) from their respective sources, retaining the file names in that table. Point RAW at their directory. A different PDF file may require a new extraction, which the digest test will intentionally reject. The source PDF is not needed to read or test the distributed numerical projections.

```sh
python3 -B replay.py --raw "$RAW" --pdf-python "$PDF_PYTHON" --rscript "$RSCRIPT"
```

PDF_PYTHON is an absolute path to a Python interpreter with pypdf. RSCRIPT points to the Rscript executable. The reference environment used pypdf 6.21.4 on Python 3.12.16 and R 4.6.2 with base packages only. R can also be invoked without --raw to verify the numerical model given the panel.

## Typeset and kernel checks

```sh
python3 -B replay.py --paper
python3 -B replay.py --lean-sdk "$LEAN_SDK"
```

The first invocation uses the saved vector figures and Tectonic 0.17.0 with cached LaTeX resources, in an empty build directory and untrusted mode. A byte comparison requires compatible TeX resources and fonts. The runner sets the epoch for deterministic file metadata. Stale auxiliary files, a different font stack or another engine version can change the bytes.

LEAN_SDK must contain bin/lean and bin/leanchecker from Lean 4.37.1. Only Init is imported by [Window.lean](formal/Window.lean). No Mathlib is required. The driver compiles the modules in a temporary directory, checks the post-import signatures and axiom inventories, replays Contracts from a fresh kernel environment and rejects eight damaged contracts. This covers the stated lemmas. The transport construction for arbitrary real weights, the complexity classification, the general row-replacement proof and the data pipeline remain outside the Lean fragment.

## Complete replay used in this review

```sh
python3 -B replay.py --manifest --raw "$RAW" \
  --pdf-python "$PDF_PYTHON" --rscript "$RSCRIPT" \
  --fig-python "$FIG_PYTHON" --paper --lean-sdk "$LEAN_SDK"
```

FIG_PYTHON points to the figure interpreter. The reference run used Python 3.13.18, Matplotlib 3.11.2 and NumPy 2.4.6. The six outputs are rebuilt as both PDF and SVG. After checking the figures the replay compares the rebuilt PDF digest to the release digest. The test works on local copies, leaving the delivered document unchanged.

## What to inspect

- [Source reconstruction](src/extract.py) and [calendar checks](src/calibration.py). No estimation of actual dates from health reports.
- [Ordering and joint support](src/layers.py), [upper shares and completion thresholds](src/study.py). The separate optimum at one cut uses a monotone search over nonnegative integer delays. The common-plan step needs a witness. The implementation stops if the simple constructions do not suffice. It is a certificate procedure for this panel, not a general solver for the NP-complete problem.
- [Label changes](src/fragility.py), [coordinate perturbations](src/perturb.py), [direct witness validator](src/validate.py). A separate OpenResearch calculation checked a stronger fixed-denominator question in [verify_C.py](independent/verify_C.py). Its local copy only changes the input path and header. [fixed.py](src/fixed.py) verifies the fixed-P score obstruction a second way.
- [Reverse differences](src/loss.py) and [all residual date vectors](src/face_rescan.py). The 2,401 vectors are effective dates after clipping at 700 and 862. Many different ages below 700 give identical coordinates.
- [Arithmetic controls](src/families.py), [geometry tests](src/geometry_tests.py), [structural tests](src/extensions.py), [independent R check](src/crosscheck.R).
- [Article source](article/paper.tex), [figure code](article/figs/draw.py), [formal audit](src/lean_check.py). The bibliography is included directly in LaTeX. The preprint is distributed separately. The expected SHA-256 is in [paper.sha256](paper.sha256).


## Additional checks in revision C.1

- [Different targets and ordered lists](src/referee5.py), [ordered dates and exchanges](src/referee7.py), [two-count enumeration and endpoint dual bounds](src/size_band.py). The final script checks each column-knot multiset using rational dual prices and evaluates the 27-row transfer directly.
- [Printed tables](src/from_print.py) are checked using the six TeX fragments and stated premises. The [table builder](src/compact.py) checks the summaries against the full panel. The print-only route assumes that the first thirteen entry radii really are the first thirteen. It cannot verify linkage or exclude omitted records by itself.
- [One frozen table](src/frozen.py) and [all original optimal tables](src/universal.py) ask different questions. The latter minimizes edited marked gain over the original optimal face for each window. [Full-edge price verifier](src/check_universal.py) never calls its solver. It checks eight boundary values, six joint-radius values and four deliberately invalid claims. [Uncertain extension identities](src/identities.py) verifies two further plans by summation.
- [R](src/crosscheck.R) reads temporary projections produced by replay.py, reconstructs the permitted cells independently and checks the plans and prices, including both sides of the four all-optima thresholds. The Python-only replay checks these thresholds as well as the two minima of sums.
- [Additional Lean statements](formal/OrderWindow.lean), [band arithmetic](formal/Band.lean) and [explicit signatures](formal/Contracts.lean) make the formal scope inspectable. No assertion of a fully mechanized proof is made.

The replay is designed to leave all delivered files unchanged. Code paths marked with a write option in the original generation scripts are for building a separate copy. They are unnecessary for verification.
