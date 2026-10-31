# Model evidence from local session logs

The project folder records model names only in some places (Codex log headers). The rest of `model_manifest.csv` relies on the local session logs of the two tools, read on 31 October 2026. These logs are not published because they contain the full conversations, including source text. This note gives what they show.

## Claude Code (`~/.claude/projects/<this project>/`)

- 353 session and subagent transcripts, dated 22 to 31 October 2026. Earlier transcripts are not retained.
- Every assistant message carries the model `claude-opus-5-5` (32,601 messages; 6 messages are `<synthetic>`, written by the tool itself).
- Claude Code versions 2.1.308, 2.1.309 and 2.1.310.
- 14 non-interactive sessions (entrypoint `sdk-cli`) start with the prompt of the overnight automation (`This is authorized overnight Additional File 1 review...`): these are the Claude reviewer runs of `dual_review_automation/`.
- 14 subagent runs write `verify_result_*.json` (cross-check readers), 107 subagent runs are round reviewers and 148 are round adjudicators (`review_rounds/claude_subagent_prompts/index.csv`).

## Codex CLI (`~/.codex/sessions/`)

- 322 sessions whose working directory is this project, all on 23 and 24 October 2026.
- All record the model `gpt-6.1-sol`; 321 record CLI version 0.163.0 and one 0.164.0.
- Codex sessions before 23 October are not in the local log for this project. The manuscript revision loop of 24 September 2026 recorded its Codex model in its own logs (`manuscript_revision_loop_2026-09-24/cycles/*/codex_log_header.txt`: Codex CLI 0.156.1, `gpt-6-astra`, reasoning effort medium).

## Not recorded

- Model, version and interface of the September title/abstract screening and of the first full-text coding.
- The prompt of the independent Codex extraction pass of 23 October.
