# icu-mortality-design-review

Data, code and review records for the manuscript

> Ahn H. Temporal design of mortality prediction datasets and their alignment with intended clinical use: a systematic
> methodological review of machine learning studies using longitudinal ICU electronic health records. Submitted to the Journal of the American Medical Informatics Association (JAMIA).

Hongryul Ahn, University of Suwon.

The repository lets a reader follow each step of the review: the search and its records, every screening decision, the
coded data of the 621 included studies, every answer of the language models used for coding and checking, and the
numbers in the figures and tables. It also gives the code of the MIMIC-IV analysis.

**Version.** This version (December 2026) replaces the materials of October 31, 2026, which described an earlier selection
during the development of the codebook. The selection was rebuilt from one search expression (80,660 records
identified, 621 studies included) and all reports were coded again; earlier counts do not apply. The earlier
files remain in the git history.

## Contents

| Folder | What it holds |
|---|---|
| `01_search/` | Search expressions (Supplementary Table S1), the deduplicated records (bibliographic metadata only), publication-type rules, selection-flow counts and scripts |
| `02_screening/` | Eligibility criteria, prompts, every title/abstract and full-text decision of both models with the final decision |
| `03_extraction/` | Additional File 1 (coded data), the codebook and the category checks |
| `04_ai_protocol/` | How the models were used, the model manifest, every model answer of the coding and checking steps, and the programs |
| `05_review_analysis/` | A script that recomputes the reported numbers from Additional File 1 alone, and the analysis code |
| `06_mimic_analysis/` | Code of the MIMIC-IV 2.2 time-of-day analysis and its aggregate outputs (no patient-level data) |

## From the manuscript to the files

| Manuscript item | Source |
|---|---|
| Figure 1 (PRISMA flow) | `01_search/prisma_flow.json`; Additional File 1 sheets PRISMA_flow, Fulltext_exclusions, Not_retrieved, Set_aside_records |
| Figure 2A (six structures and their variants) | Schematic |
| Figure 2B (studies, tasks, structures and variants by design) | Sheets Studies, Tasks (Design group, Structure, Variant), Task_entries; variant rule in `05_review_analysis/analysis_code/variants_v3.py` (other specified and not stated kept apart) |
| Figure 3 (design choices by design) | Sheets Figure3_studies and Task_values; category checks in `03_extraction/category_checks/` |
| Figure 4 (AUROC) | Sheets AUROC_records, AUROC_pairs, AUROC_pair_keys |
| Figure 5 (reporting of temporal design and of machine learning development and evaluation) | Sheet TRIPOD_AI_reporting (rows listed in `analysis_code/fig5_split621.py`); sheet Reporting (main design items of the Results text) |
| Figure 6 (MIMIC-IV) | `06_mimic_analysis/` |
| Table 1 (machine learning development and evaluation practices) | Sheet Table1_ML (rules in `analysis_code/table_ml621.py`) |
| Table 2 (specifications for the intended use) | Text table; no data |
| Supplementary Table S1 (search) | `01_search/search_strategy.csv` |
| Supplementary Table S2 (selection, coding and checking steps) | `04_ai_protocol/README.md`, `model_manifest.csv` |
| Supplementary Table S3 (codebook) | `03_extraction/codebook_items_v2.json` |
| Supplementary Table S5 (AUROC sensitivity) | Sheet AUROC_records (columns marked S5); `05_review_analysis/` |
| Supplementary Table S6 (relation of the design questions to CHARMS, TRIPOD+AI and PROBAST+AI) | Text table; no data |
| Supplementary Figure S4 (all TRIPOD+AI items) | Sheet TRIPOD_AI_reporting |
| Supplementary Table S7 (structure and variant counts) | Sheet Tasks (Structure, Variant); final extraction in sheet V3_evaluations and `05_review_analysis/v3/` |

The sheet Reproduce of Additional File 1 describes each calculation; `05_review_analysis/reproduce_from_additional_file_1.py`
checks the reported values against the workbook (86,418 model answers are in `04_ai_protocol/model_outputs/`).

## What is not included, and why

- **Article texts.** PDFs, full texts, the transcribed report text and abstracts are not redistributed (copyright). Record
  lists hold bibliographic metadata and decisions. Model answers and coded values contain short quotations as evidence.
- **Model inputs.** Prompts contained the transcribed reports; the programs that build them and the SHA-256 of every prompt are given instead.
- **MIMIC data.** No MIMIC-IV or MIMIC-III data and no patient-level derived data. Only aggregate outputs are given.
- **Credentials.** No API keys, tokens or e-mail addresses are stored here.

## License

Code: MIT license (`LICENSE`). Data tables, coded data and documentation: CC BY 4.0. Quotations from the included articles
remain under the copyright of their publishers and are reproduced as short excerpts for verification.
