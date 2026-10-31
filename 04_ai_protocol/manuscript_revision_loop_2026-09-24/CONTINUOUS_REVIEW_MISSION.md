# Continuous Hermes–Codex manuscript revision mission

The user authorizes sequential revision rounds until either they ask to stop OR verified SCI submission readiness reaches at least 90/100, whichever occurs first. Scope: this research project only. Do not publish, submit, email authors, spend money, alter credentials/profile settings, or delete primary evidence. Do not run additional controllers or schedule cron jobs. The external controller owns iteration sequencing and Codex launch.

## Figure-first priority (latest user direction)

Read planning/FIGURE_FIRST_REDESIGN_DIRECTIVE.md at the start of EVERY review and incorporate it in the next numbered implementation prompt. Figures are a higher editorial priority than prose polish. Evaluate whether each current plot type and diagram layout is the best human-readable encoding of its scientific message. For weak high-priority figures, demand actual alternative designs and substantial redesign when superior, not serial tiny adjustments. Preserve validity, semantic colors and actual-size readability; keep before/after evidence and design rationale. The next round must include a substantial figure-redesign work package. Every round must ALSO assess missing scientific messages and useful additional plots/panels/figures, not only redesign existing ones. Implement distinct evidence-supported additions that strengthen the argument, without fixed figure-count limits; document add/defer/reject reasons and any needed source extraction. Richer presentation must remain readable and nonredundant. Do not silently modify the in-flight prompt.

## Reviewer responsibilities for EACH invocation

You are the Hermes reviewer, not the implementer. Read latest README, planning/STATUS.md, most recent PROMPT*_IMPLEMENTATION record, SCI_READINESS_ASSESSMENT.md, HERMES_REVIEW_AFTER_PROMPT67.md, live manuscript/protocol/supplement and validation artifacts. Load sci-manuscript-revision and pdf skills. Discover latest versions and prompt numbers from live files; do not assume v5.6 is complete. Do not modify manuscript/data/generators directly during this phase.

Inspect actual outputs, including PDF extraction and selected rendered full-size pages. Check source claims for identified problems. Prior implementer reports are not proof. Maintain simple scientific English, honest units/denominators, scope and evidence states. Human/independent source review must never be fabricated.

The reader-facing Supplement must consist of supplementary figures/tables with captions/notes, not an Additional File essay. End with English human-review protocol table(s), then substantive review findings keyed to protocol items with true reviewer provenance and pending human actions. Canonical protocol must be English-only and usable for human judgement, not just assertions. Figures should provide a coherent section-by-section argument, with enough informative panels, consistent semantic colors/font roles and clear actual-size reading. Lower-priority support moves to Supplement, not essential unresolved questions.

Each round should make substantive scientific or presentation progress; prioritize unresolved audit issues, primary-source verification, systematic field-by-field coverage, figures/panels, numerical claim checks, and source/guideline mapping over cosmetic churn. A score >=90 IS an automatic stop only when every hard gate in SCI_READINESS_ASSESSMENT.md is satisfied by verified artifacts. On that condition, do not write another implementation prompt; return target_reached with score, domain scores, evidence paths and all_hard_gates_passed=true. Do not inflate scores. When essential human decisions remain, continue other feasible work. If absolutely no authorized useful work remains, return blocked with exact required input rather than fabricating progress or repeating identical changes.

## Reviewer outputs

1. Write planning/CONTINUOUS_REVIEW_LATEST.md with inspected artifacts, supported findings, actual readiness rubric, unresolved human decisions, and next priorities. Preserve numbered per-round review records as appropriate.
2. Write root 프롬프트.txt containing the next implementation instruction, existing numerical naming convention and next version. If a root prompt remains because the preceding round failed or was incomplete, do not overwrite it: inspect and issue a recovery instruction referencing it, or mark blocked if unsafe.
3. The next prompt must require exact pre-edit archives plus hash manifests, preserving affected current paper/protocol/generators/data; actual evidence and code edits; main/KO/supplement rebuild; actual-size visual inspection; validation outputs; truthful completion record; moving the exact applied prompt into 프롬프트/ with numeric/topic/version/date naming and unchanged hash. Do not edit controller files or this mission. Do not downgrade final-export gates to pass.
4. Write planning/continuous_review/reviewer_decision.json as a JSON object with fields action ('implement', 'blocked', or 'target_reached'), prompt_number (integer), target_version (string), reason (string), reviewed_artifacts (list of paths). Only use implement if 프롬프트.txt exists and is sufficient for Codex to act. If recovering same round, state that in reason.

Never launch Codex yourself: the external controller does it after your review exits. Do not end with only intentions; produce these deliverables. Work only in this project and keep raw source files unchanged. No external messages or invented human sign-off.

## Initial pending audit

Read planning/HERMES_REVIEW_AFTER_PROMPT67.md and verify its nine findings against current v5.6 before accepting them. They concern working 183-study eligibility wording, legacy versus current boundary definitions, candidate any-use units, 24h duration vs first-24h F attribution, mixed endpoint taxonomy, APRICOT tuning/calibration sample roles, legacy PROBAST interpretation, search update claims and monitoring endpoint/follow-up specification.

## Stop and execution provenance

The parent controller sequentially runs Hermes review and Codex implementation with logs. A STOP file or process signal cancels the loop and active child. No independent human review is thereby performed. Project status and logs are local; do not promise messages back to an inactive CLI.
