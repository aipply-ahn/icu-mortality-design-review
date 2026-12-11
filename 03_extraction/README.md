# 03_extraction

| File | Content |
|---|---|
| `Additional_File_1_studies_and_tasks.xlsx` | Additional File 1: studies, tasks, coded values and categories, reporting items, exclusions, AUROC rows and pairs, the selection flow, all 48,438 coded fields with evidence locations; sheets `Columns` (definitions) and `Reproduce` (how each result is recomputed) |
| `codebook_items_v2.json` | The 78 coded items (Supplementary Table S3) |
| `category_checks/` | Category assignments and their checks: `value_cats.json` (answer category of each coded value), `value_source_check.jsonl` (values re-read with the report), `value_classify_unresolved.json`, `mixed_scope_check.json` (shared eligibility labels), `end_record_check.json` (end-anchored evaluation and training records), `end_subtype.json` (end-anchored input subtype and the end used, both models), `outcome_conditioned.json` (outcome-conditioned record selection), `post_info.json` (round 11: input window and post-prediction input of the re-read end-anchored tasks, both models), `task_group.json` (round 11: analysis prediction tasks, both models' partitions and their common refinement), `unclassified_audit.json` (round 12: counterexample audit of the studies without a classified task: both models' independent searches, quotation checks, the other model's checks), `reconcile621.md/json` (how row and decision counts reconcile; for every Figure 3 category the confirmed count and the largest count it could reach if every value the models classified differently fell in it) |

Coded values cite numbered pieces of the transcribed reports (e.g. P0026, T03-R01C07); the transcriptions themselves are not published.
