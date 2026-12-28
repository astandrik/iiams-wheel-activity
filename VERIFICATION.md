# Verification scope

Reference run on 28 December 2026. Decimal data comparisons use exact representations or an explicitly scaled integer grid. Percentages are rounded for display. See [the manuscript source](article/paper.tex) and [published PDF digest](paper.sha256).

| Evidence | Result |
|---|---|
| Registry and calendar | 516 all-study registry IDs, 181 named males in scope, 5 residual slots, 1,860 positions, 1,435 linked rows, 1,408 usable scores |
| Curve reconstruction | Two arms, two renderings, two tolerances, eight rational calibrations |
| Extremes | 16 upper shares in eight scenarios. One coupling per scenario attains both coordinates. Not one coupling for the four primary maxima across both date conventions. |
| Completion | 144 single-window threshold or impossibility checks, 36 common certificates. Both minimum delay and predecessor evaluated when feasible. |
| Mark and score perturbations | 28 label-count tests, 80 evaluations under score tolerances. Four open thresholds checked with certificates. |
| Independent implementation | The first OpenResearch implementation checked the initial flow and perturbed sums. A second reader recovered the original panel and the pinned PDF from public sources, then checked the thresholds without using the new solver. Both used the same observations. |
| Exact loss set | 2,401 effective date vectors after coordinate pruning. 25 admissible at both maxima, giving seven possible reverse loss amounts. |
| Small instances | 41,600 fixed-calendar tests against integer transport enumeration. Additional tests cover 509 positive prefix witnesses in the mass criterion, 138 half-threshold reductions, 7,071 strict-containment selections, 300 conditional-mean replacements and 210 ordered-list cases. |
| Negative controls | Five corruptions of numerical certificates, the first disallowed extension of m485 in the saved plan, eight mutations of imported Lean types and four mutations of the all-optima certificates |
| Formal fragment | 34 axiom inventories, 23 explicit imported signatures, fresh Lean kernel replay. Allowed axioms propext, Classical.choice and Quot.sound. No oracle, placeholder or admitted proof used in this fragment. |
| Clean source replay | All five derived evidence tables, ten analysis output files, eight compact CSV files, six TeX fragments, six vector PDF and six SVG graphics, and the typeset article match byte for byte under the tested toolchain. |

## Audit added for C.1

| Check | Evidence and limitations |
|---|---|
| Different targets | 450 comparisons in three series of 150 against exhaustive small transportation and date checks. Two series use the same base instances. The test is in [referee5.py](src/referee5.py). |
| Ordered dates | 287,496 ordered gain cross-products, including zero-gain edges. The test also checks 3,200 generated instances in a restricted exchange regime. 932 were feasible. See [referee7.py](src/referee7.py). |
| All interior dates | The search over integer counts and the closed formula agree on 187,928 triples. 107,587 positive and 80,341 negative. This checks elimination of counts. Necessity for arbitrary couplings is a separate proof. |
| Boundary certificates | [Ten rational examples](certificates/band.json), 681 knot multisets with an endpoint. Upper prices are feasible dual bounds. They need not be tight. The 26 and 28 examples each use 275 classes. The one-fifth transfer at 27 was checked separately. |
| Sensitivity | [One particular optimizer](src/frozen.py) and [all optimizers](certificates/universal.json) differ. [Joint minima](certificates/joint.json) include three objectives for each date policy. An independent verifier prices every edge, checks the optimal solutions against the original totals and verifies strict gaps of 986 and 2,211 in the sum objectives. |
| Unknown extension identities | [Two explicit plans](certificates/identities.json) and a bound using cancellation between the windows. With at most nine named controls the doubled sum of half-target margins is at most −471. Ten controls and seven additional treated days attain both strict tests, as do eleven controls without treated extensions. Both examples were also checked in R. |
| Observation opportunity | Reinstating short-span readings under a 14-day rule adds one complete AL history at 700 and one TR8 history at 816. The observed return IDs remain unchanged for both definitions in both arms. The check is enabled by the original inputs. |

The full proof of Theorem 7A is in the manuscript. [Band.lean](formal/Band.lean) proves integer arithmetic after scaling, including budget inequalities, restoration and the excluded band. [OrderWindow.lean](formal/OrderWindow.lean) checks cross-products and several local claims. The general exchanges, construction, bit complexity and statistical interpretation are outside Lean. A [signature file](formal/Contracts.lean) makes the tested statements explicit.

## Reading the numerical storage

The units for the denominator are not animals. A TR8 row has mass 18, a control column mass 13. Total mass is 1,404. Dividing scaled sums by 1,404 gives weighted days. The U column is marked gain, V unmarked gain, P their sum. Z is the signed net difference and L the total opposite difference. At an optimum P may be unique without the same being true of Z or L. The saved 153 is the gap between P and the global lower bound on Z in the original extended-date 700 window.

In [cases.csv](results/cases.csv) the first word in the case label indicates the convention. The second specifies the dip rule, the last distinguishes documented returns from eligible completions. The values in [faces.json](results/faces.json) include allowed ranges per row and the sparse common assignment. In [thresholds.csv](results/thresholds.csv), an empty boundary means the criterion is unattainable even with the full cap. The field maxima_together concerns the chosen histories at the joint threshold, with those particular marks and dates fixed. The variable named shift selects the lower-bound convention for named flagged records. In [common.json](results/common.json), dates, marks and a shared table are saved for each joint delay witness. A positive status in a completion is hypothetical.

## Limits of the tests

Success on the finite grids does not establish an asymptotic theorem. The proofs are in the paper. Reproducing a conditional calibration does not certify the inclusion mechanism of the original study. No new animals, independent biological replication, randomized comparison of return histories, human peer review or clinical recommendation are claimed.
