# Attribution, use of AI and license scope

Anton Standrik (ORCID [0009-0004-3091-4951](https://orcid.org/0009-0004-3091-4951)) posed the question, set the research direction, personally checked the proofs, results, code and figures, and accepts responsibility for the work.

## Contributions of AI tools

OpenAI GPT-6 in Codex developed mathematical arguments, searched the literature, checked sources, implemented and ran analyses and Lean checks, prepared the figures, and drafted and revised the article and software documentation. It developed the analysis over all original optimizers and the minimum-of-the-sum test.

Two GPT-6.3 Astra sessions in [OpenResearch](https://github.com/alphaXiv/OpenResearch) contributed. The first addressed the initial problem, contributed proofs including the mass criterion and changing-label examples, and obtained witnesses through a separate flow implementation. The second initially read the manuscript without the code or previous review material. It then contributed the two-count condition above half, reconstructed the source panel, and identified the distinction between fixing positive-day totals and fixing individual pairings. Before seeing the integrated calculation it independently derived the all-optima thresholds and the incompatibility of the two worst pairings. Subsequent passes checked revisions. These are AI-assisted checks on the same study. No external human peer review or biological replication is claimed.

## Software and supporting material

* The original software including Python, R and Lean code is released under the [MIT License](LICENSE). Copyright © 2026 Anton Standrik.
* The [figure style helper](article/figs/orx_figstyle.py) is from [alphaXiv OpenResearch](https://github.com/alphaXiv/OpenResearch/blob/67fde0c6ce5432fe41e6c44a3d8cf1a64064b5a6/agent-skills/orx-figures/assets/orx_figstyle.py), copyright © 2026 alphaXiv. Its [MIT license](article/figs/ORX-LICENSE.txt) is retained.
* The manuscript source and its presentation figures are provided for scientific reference and reproduction of the typeset work. The software license does not grant a separate license to the article. Author copyright is retained under the standard alphaXiv hosting terms.
* This repository contains a reduced numerical panel, derived curve coordinates, linkage metadata, comparisons and test certificates. It does not contain the original study PDF, original source code or complete dataset. Third-party rights are preserved.

## Adapted data under CC BY 4.0

[Nathan Skinner and Samantha Iiams, Iiams_2026 Public Dataset, version 1, Figshare (2026)](https://doi.org/10.6084/m9.figshare.31894711.v1). The [registration metadata](https://api.datacite.org/dois/10.6084/m9.figshare.31894711.v1) identifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected male TR8 and control records, linked ten time points by public ID, applied a span filter, retained missing positions, and derived masks and numerical endpoints. The original source files remain available from the authors.

[S. E. Iiams, N. J. Skinner, M. Wight-Carter, V. A. Acosta-Rodríguez, C. B. Green and J. S. Takahashi, Nature Aging 6, 1227–1243 (2026)](https://doi.org/10.1038/s43587-026-01129-8), © The Author(s) 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We extracted numerical coordinates from the two published male survival renderings and calibrated ages under the empirical-staircase model. We did not reproduce the publisher's figures.

The corresponding source-derived data, including values used in evidence, computed tables, certificates and figure inputs, retain CC BY 4.0 terms. Score edits, imputed histories and extended dates in the calculations are hypothetical. No endorsement by the original investigators is implied.
