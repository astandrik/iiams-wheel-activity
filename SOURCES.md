# Sources, provenance and limits

Reproduction sources, 28 December 2026. The full study archives and publisher PDF are not bundled. See [NOTICE.md](NOTICE.md) for attribution, adaptations, AI disclosure and licensing.

## Primary study

- S. E. Iiams et al., [Nature Aging 6, 1227–1243 (2026)](https://doi.org/10.1038/s43587-026-01129-8), [PubMed 42230994](https://pubmed.ncbi.nlm.nih.gov/42230994/). The original report supplies the 12% difference in male median lifespan, the 78 and 108 starting assignments per sex, the curve sizes, monitoring rules and stated reasons for excluding records. We did not re-estimate their confirmatory effect.
- N. Skinner and S. Iiams, [Figshare, version 1](https://doi.org/10.6084/m9.figshare.31894711.v1), released 3 April 2026. [Version metadata](https://api.figshare.com/v2/articles/31894711/versions/1). Four of 15 deposited files are the pinned inputs. This revision downloaded all four again and verified their IDs, sizes, metadata MD5s, SHA-256 digests and exact bytes against the archived copies. The second reviewer separately retrieved the registry and healthspan files. [Names, file IDs, byte lengths and SHA-256](evidence/inputs.json).
- [Publisher PDF](https://www.nature.com/articles/s43587-026-01129-8.pdf) and [public PMC archive copy](https://pmc-oa-opendata.s3.amazonaws.com/PMC13303084.1/PMC13303084.1.pdf). Direct publisher access was unreliable. We independently downloaded the PMC copy in this pass. It matched the previously archived bytes and the second reviewer obtained the same file. The script accepts precisely the 7,881,467-byte version with hash `d2ec18af7b3201b0aefe7daf97563d600e38432ef92d6a43f38b09ebb3e821e1`. Other PDFs, including a visually similar rendering, may have different object numbers or coordinate precision.

| Required local input | Public source | Use |
|---|---|---|
| mouse_data.csv | [63305308](https://ndownloader.figshare.com/files/63305308) | Verify age difference and registry keys |
| healthspan_index.csv | [63305287](https://ndownloader.figshare.com/files/63305287) | Ten retrospectively selected grid positions per linked male |
| Iiams_2026_public_code.Rmd | [63305293](https://ndownloader.figshare.com/files/63305293) | Read-only audit of the 14-day rule, nearest-date assignment, three-week averaging and scaling. The R Markdown is never executed by the replay. |
| feeder_record_processed.csv | [63305278](https://ndownloader.figshare.com/files/63305278) | Ancillary source held for provenance. Not used to impute activity or replace end dates. |
| nature.pdf | [PMC 13303084.1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13303084.1/PMC13303084.1.pdf) | Conditional reconstruction of the two male curve renderings |

The version endpoint returned an empty license field. The [DataCite registration for this exact version](https://api.datacite.org/dois/10.6084/m9.figshare.31894711.v1) specifies CC BY 4.0. The original article identifies the same terms. Source-derived material is credited accordingly in [NOTICE.md](NOTICE.md).

## Reading the extract

The original master grid has one label every 21 days. The public R Markdown describes a nearest-date step and scaling. We could not locate the helper definition for add_data_to_master. Lines 1680–1681 name five columns for the index export, whereas the released CSV has 21. We use the actual released values. No claim is made to recover them from the unavailable hourly source. Our within-row rank tests use only `wheel_average`. Assuming a positive global location-scale transformation, comparative ranks survive scaling. A reference inferred from a future frailty measure is not used. The exposure of the raw wheel signal to a particular clock interval cannot be verified without the hourly source. The original study reports that lower wheel activity could trigger physical assessment.

- [panel.csv](evidence/panel.csv) contains ID, assignment, source record number, uncapped registry age, eligibility for the sensitivity extension, and ten wheel scores. A gap has no registry age. All record numbers count the header as one and use logical CSV records.
- [link-ledger.csv](evidence/link-ledger.csv) records all 1,860 slots. The classes are 1,408 observed, 22 masked with too little follow-up, 5 linked but blank, 375 with no row at that age, and 50 positions belonging to the five unlinked nominal animals. [partial.csv](evidence/partial.csv) preserves the 22 masking decisions.
- [vertices.csv](evidence/vertices.csv) stores numerical steps extracted from PDF objects 8139 and 4975 in billionths of a native unit. [curve-check.csv](evidence/curve-check.csv) gives eight exact rational calibrations. The two renderings do not add independent animals. These are inferred flags under an empirical step-curve model. They are not authoritative censoring labels.
