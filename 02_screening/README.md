# 02_screening

| File | Content |
|---|---|
| `ta_screening_initial_registry.csv` | All 20,652 records of the initial registry (plus 3 verdicts on records outside it): keyword tier, title/abstract verdict and reason. Records without a verdict were not judged one by one and count as excluded at title and abstract. `fulltext_candidate_id` links to the full-text stage |
| `ta_screening_supplementary_pubmed.csv` | 587 records of the supplementary PubMed search: match with earlier records, decision, exclusion code, rationale |
| `search_extension_and_citation_records.csv` | 36 records added by the search-completeness check and citation searching |
| `screening_update_search_2026-09-25.csv` | 397 records new in the update search: title/abstract decision and reason, full-text decision with a short quotation (cut at 300 characters) |
| `screening_update_search_2026-09-25_summary.json` | Counts and reason labels of the update screening |
| `fulltext_candidates_initial.csv` | 217 reports sought in full text from the initial searches, with the full-text eligibility decision |
| `fulltext_exclusions.csv` | 34 reports excluded at full text, with reason, page and finding (Additional File 1, sheet Fulltext_exclusions) |
| `not_retrieved.csv` | 14 reports not retrieved (sheet Not_retrieved) |
| `scripts/REVIEW_GUIDE.md` | Screening criteria and exclusion codes used for the title/abstract judgements (Korean) |
| `scripts/` | `census_screen.py` (keyword tiers), `census_review_batches.py` (batches of 40 for judgement), `census_verdicts_merge.py` (merge of verdicts), `screen_pubmed_supplement_chunk2.py` and `chunk4.py` (supplementary decisions), `build_search_completeness_audit.py`, `update_search_prescreen_decisions_builder.py` |

Source files in the project: `results/derived/verdicts.json`, `screen.json`, `corpus.json`, `pubmed_supplement_screening_audit.csv`, `search_completeness_extension_candidates.csv`, `temporal_mortality_candidate_manifest.csv`, `prompt86b_review/screening/`. Abstracts were removed from all tables.

The title/abstract verdicts of the initial registry used a broad first criterion (any ICU mortality ML study; 979 INCLUDE). The narrower scope of the review (longitudinal records, general or mixed adult ICU) was applied when the full-text candidates were chosen; see `04_ai_protocol/workflow.md`, section 2.
