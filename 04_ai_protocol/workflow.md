# Workflow of screening, extraction and verification

This file describes what was done, in order, and points to the file that shows each step. Model names and versions are listed in `model_manifest.csv`; where the project files do not record them, the manifest says "not recorded".

One author (HA) screened and coded the literature with the help of language models. There was no independent second human reviewer. Every AI output was treated as a proposal until it was checked against the source.

## 1. Search (12 to 14 September 2026; update 25 September 2026)

- Europe PMC (two layers), PubMed and OpenAlex, anchored to public ICU database names, plus a supplementary PubMed search without database names. Expressions and yields: `01_search/search_strategy_table_S1.csv`, `01_search/search_log_update_2026-09-25.md`.
- Scripts: `01_search/scripts/census_*.py` (initial run), `search_rerun_prompt85.py` (update run), `unified_search_87b.py` (PRISMA counts).
- How the PRISMA numbers were reconciled, including two known problems (the stored supplementary query text does not match the records it returned, and the date of that search was not logged): `01_search/search_reconciliation.md`.

## 2. Title and abstract screening

The records were screened in four sets, each with its own decision file in `02_screening/`.

| Set | Records | How | Decisions |
|---|---:|---|---|
| Initial registry (12 September) | 20,652 | Keyword tiers (`census_screen.py`). T1 and T2 records, and 157 T3 records, were judged one by one in batches of 40 (`census_review_batches.py`, criteria in `REVIEW_GUIDE.md`); 6,135 verdicts were merged with `census_verdicts_merge.py`. The remaining T3 and untiered records were not judged one by one and count as excluded at title and abstract. | `ta_screening_initial_registry.csv` |
| Supplementary PubMed (14 September) | 587 | Every title and abstract read; decisions written as explicit ID lists | `ta_screening_supplementary_pubmed.csv` |
| Citation and search-completeness records | 36 (8 from citation searching) | Checked against the registry, read, and included | `search_extension_and_citation_records.csv` |
| Update search (25 September) | 397 new | Title and abstract, then full text where passed or unclear; "AI (Anthropic Claude)" per the summary file | `screening_update_search_2026-09-25.csv` |

The first-stage verdict INCLUDE meant any ICU mortality ML study (979 records). The review was then narrowed to mortality prediction from longitudinal records in a general or mixed adult ICU cohort; the 217 reports sought in full text from the initial searches are listed in `fulltext_candidates_initial.csv` (with 16 more from the update search). The narrowing step between the 979 broad inclusions and the 217 candidates was a classification of each record (population, disease focus, temporal input) that is not exported here as a separate table; the scope labels are in the project file `results/derived/review_scope_taxonomy.csv`.

## 3. Full-text eligibility

- Reports excluded at full text with reason, page and finding: `02_screening/fulltext_exclusions.csv` (34).
- Reports not retrieved: `02_screening/not_retrieved.csv` (14).
- Final counts: `01_search/prisma_flow.csv`.

## 4. Extraction and coding

- Codebook: `03_extraction/EXTRACT_GUIDE.md` (first extraction guide, Korean), the Columns sheet of the workbook, and the rules adopted during verification, `03_extraction/CODING_RULES.md`.
- All 183 included reports and their supplements were read with model assistance; stated values were recorded with verbatim quotations. The author checked the coded values against the sources.
- Final coded data: `03_extraction/Additional_File_1_studies_and_tasks.xlsx` (Studies, Tasks, End_anchored, Reporting, AUROC_records, AUROC_pairs, Evidence and other sheets).

## 5. Verification

Four passes followed the first coding, in this order.

1. **Cross-check readers (23 October, 01:38-02:13 KST).** For fields coded as not stated, candidate passages were re-read by 14 Claude Code reader runs. Prompts: `independent_extraction/cross_check_readers/reader_prompts/`. Outputs: `auditor_results/verify_result_*.json`. Accepted and rejected corrections: `audit_overrides.json`, compiled by `compile_audit_overrides_131.py` and applied by `apply_audit_overrides_131.py`.
2. **Independent second extraction (23 October).** A separate Codex pass harvested candidate passages for all 183 sources and checked a selection in context (`independent_extraction/codex_independent_pass/`). Its own validation file states that its candidates are not final coded answers. The Codex prompt for this pass is not saved in the project.
3. **Review rounds 01-28, stages 2-6 and author decisions (23 to 24 October).** In each round a Claude reviewer and a GPT reviewer (Codex CLI) checked every coded cell of a set of studies against the source text, each from its own brief. Rounds 01-10 covered R1-R183 in blocks of 20; rounds 11-28 re-checked studies whose cells had changed or were still open (`review_rounds/rounds/*/brief_*.md`). A Claude adjudicator re-read the source for each proposal (`adjudicated_*.json`), and the integrator applied the accepted changes (`integration.md`). Questions that needed a rule were decided by the author (`review_rounds/author_decisions/`). The open-item ledger is `review_rounds/open_items_ledger.json`. The scripts that ran the GPT reviewer are `run_gpt_packed.py` and `run_gpt.sh`; the Claude prompts were recovered from the local Claude Code session logs into `review_rounds/claude_subagent_prompts/`.
4. **Overnight dual-review automation (23 October, 03:03-16:27 KST).** `dual_review_automation/run_af1_dual_review.py` started a Claude reviewer and a Codex reviewer every hour and a Codex integrator at half past. The full prompts of every run are in `dual_review_automation/cycles/*/*/prompt.txt`. The run was stopped with a STOP file; `stop_confirmation.json` records that the official review loop (point 3) was not touched. The integrated workbooks of this run were exported as intermediate revisions only. No round integration file refers to it, so its proposals reached the final workbook only where the review rounds re-found and adjudicated them.

## 6. Analysis

- `05_review_analysis/reproduce_from_additional_file_1.py` recomputes 118 numbers reported in the manuscript from the workbook alone.
- The MIMIC-IV analysis (Figure 6, Supplementary time-of-day figure) is in `06_mimic_analysis/`.

## What is not here

- The exact prompts and model versions of the September screening and first coding (not recorded in the project; local Claude Code logs begin on 22 October 2026).
- Article full texts, extracted text files and abstracts (copyright). The workbook's Sources sheet gives the SHA-256 of each source file read.
- The AI reviewers' full reports of the overnight automation (`report.json`, `evidence.md`, `ambiguous_values.md`, corrected workbooks), which repeat long passages of source text.
