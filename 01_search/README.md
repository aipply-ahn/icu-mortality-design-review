# 01_search

| File | Content | Source in the project |
|---|---|---|
| `search_strategy_table_S1.csv` | Executed search expressions and yields (Supplementary Table S1) | `paper/src/supplement_jamia.tex` |
| `search_log_update_2026-09-25.md` | Log of the update search: exact queries, execution time, per-source counts | `results/derived/prompt85_review/search_rerun/search_log.md` |
| `search_reconciliation.md` | How identified, duplicate and screened counts were reconciled, with known problems | `results/derived/prompt84_review/search_reconciliation.md` |
| `prisma_flow.csv` | PRISMA counts | Additional File 1, sheet PRISMA_flow |
| `prisma_unified_flow.json` | PRISMA counts with the record IDs behind each full-text exclusion and non-retrieval | `results/derived/prompt87b_review/unified_flow.json` |
| `retrieved_records.csv` | Every record that entered screening, with bibliographic metadata only | `results/derived/corpus.json`, `pubmed_supplement_screening_audit.csv`, `search_completeness_extension_candidates.csv`, `prompt86b_review/screening/screening_ledger.csv` |
| `pubmed_supplementary_query_stored.txt` | Stored text of the supplementary PubMed query (see the reconciliation note on its date clause) | `search/supplementary_20260914/pubmed_query.txt` |
| `CENSUS_search_design_KO.md` | Search design notes (Korean, author working document) | `planning/CENSUS.md` |
| `scripts/` | Search scripts: `census_epmc.py`, `census_pubmed.py`, `census_openalex.py`, `census_merge.py` (initial run), `search_rerun_prompt85.py` (update), `unified_search_87b.py` (PRISMA counts), `common.py` | `tools/` |

`retrieved_records.csv` has one row per record and search set (21,644 rows). The sets overlap by design: 283 supplementary PubMed records also appear in the initial registry (`dedup_status` MATCH_*, or ABSENT although present in the registry; see `search_reconciliation.md`), and 5 of the 8 citation records were already among the database records. The PRISMA count of 21,356 screened records follows from the arithmetic in `prisma_unified_flow.json`.

The scripts were written to run inside the project folder (`results/raw`, `results/derived`). The OpenAlex API key is read from the environment variable `OPENALEX_API_KEY`; the contact e-mail for the APIs is read from `LITERATURE_REVIEW_EMAIL` (placeholder default).
