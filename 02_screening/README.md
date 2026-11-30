# 02_screening

Two large language models from different developers (A: Claude, Anthropic; B: GPT, OpenAI, via Codex) assessed every
record independently with the eligibility criteria as their instruction; disagreements were reconsidered for up to three
rounds and the author decided the rest (Supplementary Table S2, steps 1-2).

| File | Content |
|---|---|
| `eligibility_definition_v2.1.md` | Eligibility criteria and exclusion codes, as given to the models |
| `prompts/` | Title/abstract prompts and the frozen full-text protocol v3.3 (`PROTOCOL_v3.3.md`) |
| `title_abstract_decisions.jsonl.gz` | One object per screened record (28,667): each model's decision, code and reason per round, final decision |
| `title_abstract_summary.json` | Models and versions, prompt hashes, agreement, counts |
| `removed_before_retrieval.csv` | Records removed before retrieval (non-English, report not locatable, duplicate report) |
| `full_text_assessments.jsonl.gz` | One object per assessed report (1,272): each model's judgment per experiment and criterion with evidence IDs, the consensus steps and the final decision |
| `full_text_freeze.json` | Hashes of prompts and programs, models, amendments of the frozen full-text run |
| `scripts/` | Screening programs |

Counts: title/abstract excluded 27,269; sent to full text 1,379; set aside without any abstract 19;
removed before retrieval 37; not retrieved 72; assessed 1,270; excluded 649; included 621.
The title/abstract summary was written before one record moved from "no abstract" to "exclude"; `01_search/prisma_flow.json` gives the reconciled counts.
Evidence IDs point to numbered pieces of the transcribed reports, which are not published (copyright).
