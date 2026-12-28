# Joint bounds for late-life days and returns to wheel activity in mice

Research software for Anton Standrik, *Late-life days and returns to wheel activity in mice on time-restricted feeding*.

[Preprint on alphaXiv](https://www.alphaxiv.org/abs/2612.iiams-wheel-activity) · [Article DOI](https://doi.org/10.83249/2dve-6p73) · [Software v1.0.0](https://doi.org/10.5281/zenodo.25713658) · [Reproduction](REPRODUCE.md) · [Attribution and AI disclosure](NOTICE.md)

How much of the positive difference in late-life days could come from mice whose wheel activity fell and then returned to their personal reference? The two feeding groups have different sizes. A mouse has one history and one end date, even when its weight is divided among comparison partners. This repository computes sharp bounds using the same comparison across two age windows.

![Maximum share of positive days by date and score convention](article/figs/overview.svg)

## Check the result

Use Python 3.11 or newer with assertions enabled. The following commands work from a clean checkout or the extracted release. The first runs the complete standard-library check. The others isolate the mathematical example, the two sets of sensitivity certificates and the uncertainty about the names of the records.

~~~sh
python3 -B replay.py --manifest
python3 -B src/size_band.py
python3 -B src/check_universal.py
python3 -B src/identities.py
~~~

No download or third-party solver is required for these checks. See [REPRODUCE.md](REPRODUCE.md) for reconstruction from the original published files, base R, Lean and figure checks. [The source inventory](SOURCES.md) records the data versions and measurement limitations.

## Interpreting the numbers

* The panel includes all 78 assigned positions in the eight-hour feeding group and 108 in the ad libitum group. The primary return pattern occurs in four of 67 complete histories before day 700 and five of 53 before day 816. With named end dates fixed, at most 23.88% and 29.49% of gross positive days respectively can lie on those rows. Both bounds are attained together.
* For recorded dates a favorable original optimizer can cross half in both windows when the score radius exceeds 0.021449690. One edit that works across **every** original optimizer requires at least 0.324428684. These are deterministic sensitivity limits, not estimates of measurement error.
* Theorem 7A concerns a different mathematical design with nondecreasing marks, one common interval and equal weights within each group. At target 3/5 with ten controls, an example requiring all control dates to be interior exists with 26 or 28 treated rows, but none exists with 27. The recorded mouse marks do not follow that switching model.

No biological mechanism, individual causal effect or human dietary recommendation follows from these comparisons. [Verification scope](VERIFICATION.md) separates proofs in the manuscript, partial Lean formalization and finite checks.

## Credit and rights

Anton Standrik posed and directed the study, checked the proofs, results, code and figures, and takes responsibility. OpenAI GPT-6 in Codex and two GPT-6.3 Astra sessions in OpenResearch contributed substantially to mathematics, source audit, programming, analysis, checks, figures, writing and revision. See [NOTICE.md](NOTICE.md) for their roles.

The [MIT license](LICENSE) covers the original software. The adapted source data and numerical curve extracts carry [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) attribution. The MIT license does not relicense the manuscript, dataset or original article. Please cite the specific software DOI for the computation.
