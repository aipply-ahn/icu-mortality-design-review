# 04_ai_protocol

How the two language models were used (Supplementary Table S2). Every step used two models from different developers,
working independently: A = Claude (Anthropic) through `claude -p`, B = GPT (OpenAI) through `codex exec`; each call was
isolated (no tools, no memory, no web access) and returned JSON under a fixed schema.

| Step | What is done | Rule |
|---|---|---|
| 1. Title and abstract screening | Both models judged every record against the eligibility criteria. | Disagreements reconsidered for up to three rounds; remaining disagreements decided by the author. Records without any abstract (19) were set aside before screening. |
| 2. Full-text assessment | Both models judged each prediction experiment of the report. | A report is included when at least one experiment meets every criterion; disagreements as in step 1. |
| 3. Transcription | Every included report, with tables, figures and supplementary text, was transcribed into numbered pieces. | Codings cite pieces; quotations are checked mechanically against the source. |
| 4. Coding | Both models coded the 78 items (Supplementary Table S3) from the whole input. | Value as printed, status and cited pieces; never filled from general knowledge. |
| 5. Reconciliation | Codings that differed were reconciled by one model and checked against the whole report by the other. | Codings still in conflict after one revision are unresolved and excluded from the analysis of that field (114 fields in 84 studies). |
| 6. Second pass | The prediction-structure items of all 621 reports were re-coded blind to the earlier coding. | Differences resolved as in step 5. |
| 7. Experiment scope | Coded tasks and cohorts were assigned to the experiments of the report by both models. | Removed when both assigned them only to experiments failing a criterion; labels covering both kept for design items. Where a design group rested only on such labels (67 groups, 64 studies), both models checked whether an eligible experiment had that design and where each coded value came from: one study left a design group and 14 of 573 values were removed. |
| 8. Answer categories | Coded values of Figure 3 and Table 1 were classified into fixed categories by both models; values that differed were classified again, and then again after reading the whole report. | Values still in different categories are shown as not classified (dotted bars in Figure 3). For the 34 end-anchored studies, the evaluation and training records were classified again from the whole report with the number of records per stay and their placement relative to the end judged separately; one record per stay counts as placed before the end only when the report states or its data extraction fixes it; the two models still differed for the evaluation records of 4 studies and the training records of 4. Outcome-conditioned record selection (decedents' records placed before death, survivors' by another rule) was identified among the 13 end-anchored studies not judged as one record or only records before the end, from both models' quotations, and the quoted passages were confirmed in the report: 5 studies for the evaluation records, 4 of them also for the training records (in one, mortality is one of nine predicted conditions and the same sampling rule applies to it; in another, survivors' reference times were matched to the decedents' time since admission). Each end-anchored study has one evaluation-record category and at most one training-record category, in the order outcome-conditioned selection, models differ, number and placement of records. A value counted in no category may belong to any; the counts in Figure 3 are therefore confirmed counts, and the largest count each category could reach is given in the repository. |
| 9. Performance rows | Every AUROC row used in Figure 4 was checked by both models against the report: value, task, model, dataset, evaluation role, metric, own result and eligibility of the experiment. | A row counts only when both models pass every check; a failed row is replaced by the family's next value, which is checked in turn until no new row is selected. 3,390 rows were judged (3,112 in the first pass, 278 in the replacement rounds; 2,998 internal, 392 external); all 2,486 rows used in Figure 4A/B passed both models' checks (a check by two AI systems, not an independent human verification). |
| 10. Author | Remaining screening disagreements; adjudication questions on unresolved fields. | The author sets the coding rules and decides; all model outputs and decisions are kept. |

| File | Content |
|---|---|
| `model_manifest.csv` | For each output file: step, assessor, model and version, reasoning effort, number of answers (from the call records) |
| `model_outputs/*.jsonl.gz` | Every successful answer of the coding and checking steps: tag (study@item or step), assessor, model, SHA-256 of the prompt, answer. The prompts contained the transcribed report and are not published; the hash identifies the exact prompt. |
| `programs/coding/` | The coding programs (`coding_run.py` holds the call wrapper and the coding prompt; each step's program holds its prompt) |
| `programs/checks/` | The category and record checks of the analysis (value categories, shared labels, end-anchored records, outcome-conditioned selection) |

Screening outputs are in `02_screening/`. Agreement between the two models is agreement between two AI systems, not a
reliability coefficient between human assessors. The author set the coding rules and decided the remaining disagreements.
