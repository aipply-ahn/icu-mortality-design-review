# icu-mortality-design-review

Data, code and review records for the manuscript

> Ahn H. Design before algorithm: a methodological systematic review of experimental designs for ICU mortality prediction from longitudinal electronic health record data. Submitted to the Journal of the American Medical Informatics Association (JAMIA).

Hongryul Ahn, University of Suwon.

The repository lets a reader follow each step of the review: retrieved records, screening decisions, included studies, coded prediction tasks with their source quotations, and the numbers in the figures and tables. It also gives the prompts and model versions used for screening, coding and verification, and the code of the MIMIC-IV analysis.

## Contents

| Folder | What it holds |
|---|---|
| `01_search/` | Search expressions (Supplementary Table S1), search logs, the list of retrieved records (bibliographic metadata only), PRISMA counts and the search scripts |
| `02_screening/` | Title/abstract decision for every record, full-text candidates, full-text exclusions with reasons, reports not retrieved, screening criteria and scripts |
| `03_extraction/` | Additional File 1 (the coded data: 183 studies, 335 tasks, evidence quotations), the codebook and coding rules, and a crosswalk between study numbers and screening record IDs |
| `04_ai_protocol/` | How language models were used: `workflow.md`, `model_manifest.csv`, the prompts of each verification pass, review-round records and author decisions |
| `05_review_analysis/` | A script that recomputes 118 reported numbers from Additional File 1 alone |
| `06_mimic_analysis/` | Code of the MIMIC-IV 2.2 time-of-day analysis and its aggregate outputs (no patient-level data) |

Each folder has its own README.

## From the manuscript to the files

| Manuscript item | Source in this repository |
|---|---|
| Figure 1 (design framework) | Schematic; no data |
| Figure 2 (PRISMA flow) | `01_search/prisma_flow.csv`, `02_screening/fulltext_exclusions.csv`, `02_screening/not_retrieved.csv`; record-level decisions in `02_screening/` |
| Figure 3 (design decisions by prediction setting) | Additional File 1, sheet Tasks, columns 6A-6F, by Design; sheet End_anchored |
| Figure 4 (AUROC by setting and between algorithms) | Sheets Tasks (largest AUROC of the task), AUROC_records and AUROC_pairs |
| Figure 5 (reporting) | Sheet Reporting; study-level items in sheet Studies |
| Figure 6 (clock time as hidden outcome information, MIMIC-IV) | `06_mimic_analysis/` |
| Table 1 (reference designs and most common values) | Sheet Tasks; the shares are computed in the project by `tools/table1_observed.py` (not included, see `05_review_analysis/README.md`) |
| Supplementary Figure S1 (terms) | Schematic; no data |
| Supplementary Figure S2 (designs by period, trend test) | Sheets Tasks and Studies |
| Supplementary Figure S3 (task characteristics) | Sheet Tasks, columns A-J |
| Supplementary Figure S4 (time of day in ICU data) | `06_mimic_analysis/` |
| Supplementary Table S1 (search) | `01_search/search_strategy_table_S1.csv` |
| Supplementary Table S2 (codebook) | `03_extraction/` (codebook files and the Columns sheet) |
| Supplementary Table S3 (review protocol and verification) | `04_ai_protocol/workflow.md`, `04_ai_protocol/model_manifest.csv` |
| Supplementary Table S4 (AUROC sensitivity analyses) | Sheet AUROC_pairs |

The sheet Reproduce of Additional File 1 describes each calculation. `05_review_analysis/reproduce_from_additional_file_1.py` checks the reported values against the workbook; its labels use the numbering of the working manuscript (see the mapping in `05_review_analysis/README.md`).

## Use of language models

All reports were read with the assistance of large language models (OpenAI Codex and Anthropic Claude) under a written codebook. The author checked all coded values against the sources. `04_ai_protocol/model_manifest.csv` lists, for each step, the interface, model and version as far as the project files record them; steps without a record are marked "not recorded". No independent second human reviewer took part.

## What is not included, and why

- **Article texts.** PDFs, full texts, extracted text files and abstracts of the screened and included articles are not redistributed (copyright). The record lists hold bibliographic metadata, the decision and a short reason. The Evidence and End_anchored sheets and the review-round files contain short verbatim quotations used as evidence for coded values.
- **MIMIC data.** No MIMIC-IV or MIMIC-III data and no patient-level derived data are included. Access to MIMIC-IV requires credentialed PhysioNet access and a signed data use agreement. Only aggregate outputs (AUROCs, shares by hour, counts of stays) are given.
- **Credentials.** The search scripts read API keys from environment variables; none are stored here.

## Licence

Code: MIT licence (`LICENSE`). Data tables, coded data and documentation: CC BY 4.0. Quotations from the included articles remain under the copyright of their publishers and are reproduced as short excerpts for verification.

## Citation

If you use these materials, please cite the article (citation to be added on publication):

```
Ahn H. Design before algorithm: a methodological systematic review of experimental designs for
ICU mortality prediction from longitudinal electronic health record data. [Journal, year, DOI to be added]
```

## Contact

Hongryul Ahn, University of Suwon.
