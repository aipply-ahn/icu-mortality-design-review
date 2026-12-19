# 05_review_analysis/v3

Final extraction under rule v13 (data version V3, frozen 2026-12-20; Supplementary Table S2, step 11). Two models
(claude-opus-5-5, gpt-6.2-sol) extracted the temporal facts F01-F14 of every evaluation with quotations; the program
`04_ai_protocol/programs/v13_final_extraction/schema_design_v13.py` derived each design. The manuscript numbers use these tables.

| File | Content |
|---|---|
| `tasks_v3.jsonl.gz` | One object per task: status, design, designs of its evaluations, number of evaluations, sensitivity variant |
| `evaluations_v3.jsonl.gz` | One object per evaluation: design, structure, flags, prediction time, records per stay, history, open fields, how it was settled |
| `auroc_v3.jsonl.gz` | Every coded AUROC row with its task linkage and its design in V1 and V3 |
| `summary_v3.json`, `integrity_v3.json`, `freeze_v3.txt` | Counts, integrity checks and the freeze record |
