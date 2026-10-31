# 04_ai_protocol

Start with `workflow.md` (what was done, in order) and `model_manifest.csv` (interface, model and version of each step, with the file that shows it).

| Folder or file | Content |
|---|---|
| `workflow.md` | Screening, extraction and verification as done, with pointers to the files |
| `model_manifest.csv` | Model and version per step; "not recorded" where the project files do not show it |
| `model_evidence_from_local_logs.md` | What the local Claude Code and Codex CLI session logs (not published) show about models and versions |
| `independent_extraction/cross_check_readers/` | Prompts of the 14 reader runs (`reader_prompts/`), their outputs (`auditor_results/`), the compiled decisions (`audit_overrides.json`) and the scripts that compile and apply them |
| `independent_extraction/codex_independent_pass/` | Scripts and validation files of the separate Codex extraction pass |
| `review_rounds/` | Review rounds 01-28, stages 2-6 and author decisions: briefs (the reviewer prompts), proposals, adjudications, integration notes; `claude_subagent_prompts/` (prompts of the Claude reviewers and adjudicators with model and version); `open_items_ledger.json`; scripts `run_gpt_packed.py`, `run_gpt.sh`, `new_round.py`, `brief_template.md`, `second_pass_round.py` |
| `dual_review_automation/` | Overnight Claude/Codex automation of 23 October 2026: controller script `run_af1_dual_review.py` (its prompts are in the code), validator, controller log, and for each cycle the exact prompts, exit codes, Codex log headers (model and version), Claude final messages and integration decisions |
| `manuscript_revision_loop_2026-09-24/` | Reviewer/implementer loop used to revise the manuscript (not the coded data): controller, mission text, implementation prompts and Codex log headers |

Most files written during the review are in Korean, the working language of the author. Paths inside the files refer to the original project folder (`/data2/project/ahnbi_c2/paper_EHR_survival_review`) and to temporary folders; they are kept as recorded.

Not included: the AI reviewers' full reports of the automation (`report.json`, `evidence.md`, `ambiguous_values.md`, corrected workbooks) and the raw Codex outputs and logs of the review rounds, because they repeat long passages of the source articles; the source text files the reviewers read.
