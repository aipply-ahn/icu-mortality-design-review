# Full-text assessment protocol v3.3, final (frozen 2026-11-13; text identical to draft 1)

Approved by external opinion 21 (adjudication/external_opinion21_20261113.txt) after the 65-report test
(screening_ft/final_test). Used for the final run of all 1,272 reports (screening_ft/final_run); not changed afterwards.

v3.3 = v3.2 final with the changes in section 7 (external opinion 20). Sections 1-6 below are the v3.2 text; where
section 7 differs, section 7 applies. The final run assesses all 1,272 reports from the independent assessment with
one fixed protocol; rounds 4 and 5 are kept as the development record.

---
(v3.2 text)

Draft 2 = draft 1 with the three changes of external opinion 19: the combined effect of all open challenges in
ft_relevance; `selection_conclusion_holds` with cannot_tell, recomputed and checked by the program; the structure check
of the two readings (CHECKED_NUMBERS_ONLY).

Changes from v3.1 (frozen 2026-11-12, used in round 4). The eligibility definition (v2.1) is unchanged. All round-4
records are kept.

## 1. Flow per report

1. **Input check (program, before any assessment).** The structured text must pass the source audit: body present,
   cited tables present, no garbled text layer (fx_audit_v5*). Failures go to source repair (section 3) first.
2. **Independent assessment** (ft_round1): two systems, same criteria and text; neither sees the other's decision.
3. **Evidence challenge** (ft_challenge), once.
4. **Consensus rounds k = 1..3** (ft_consensus): answer challenges (ACCEPT / REJECT / PARTIAL / UNRESOLVED), withdraw or
   maintain own answered challenges, reassess, raise new challenges.
5. **End-of-round closing check (program + ft_relevance)**, after the challenge step and after each consensus round:
   - a. Source problems raised (`source_problems`, could_change_decision = yes) -> stop the rounds; program check
     (section 3). Confirmed and repaired -> restart from step 2 on the new text. Not confirmed -> record, give both
     systems the check result as SOURCE CHECK, continue.
   - b. Challenges with impact "evidence" never hold a report open (recorded as CLOSED_NOT_DECISIVE).
   - c. Same decision (INCLUDE/INCLUDE, or EXCLUDE/EXCLUDE with the same code) and no open challenge on a
     decision-carrying claim -> close (RESOLVED / RESOLVED_WITH_CORRECTION).
   - d. Same decision, but open challenges with impact decision or criterion -> **ft_relevance** by both systems
     independently, with the full report. Each system answers (i) for each open challenge separately and (ii) for all
     open challenges accepted together (combined effect: for INCLUDE an experiment that still meets every criterion;
     for EXCLUDE a FAILED criterion in every experiment that none of the challenges touches, and the code then given),
     and gives `selection_conclusion_holds` = yes / no / cannot_tell. The program does not trust that summary: it
     recomputes it from every separate answer and the combined answer (yes only if all are decision_changes = no and
     code_changes = no or not_applicable; no if any is yes; otherwise cannot_tell), checks that every "no" names
     existing evidence, and asks once again when the summary disagrees. The report closes as RESOLVED_NOT_DECISIVE only
     if both systems' recomputed answers are yes; the challenges are kept for data extraction. Otherwise -> next
     consensus round (after round 3 -> author).
   - e. EXCLUDE/EXCLUDE with different codes -> ft_relevance as in d with the two codes shown; the code is set only if
     both systems give the same code under the combined effect; otherwise the next round; after round 3 the decision
     stands and only the code goes to the author (CODE_UNRESOLVED).
   - f. Different decisions -> next consensus round.
6. **After round 3**: only real selection disagreements remain -> author (CONSENSUS_DISAGREE), or material outside the
   report is needed -> author material (ADDITIONAL_EVIDENCE_NEEDED) and re-consensus (ft_reconsensus).

## 2. What no longer goes to the author

| Round-4 category | v3.2 handling |
|---|---|
| UNRESOLVED with the same decision and code, only evidence-impact challenges open | closed by rule 5b |
| UNRESOLVED with the same decision, decision/criterion-impact challenges open | ft_relevance (5d) |
| UNRESOLVED, both EXCLUDE, different codes | code only (5e) |
| SOURCE_CHECK_NEEDED | blocks read twice independently with the same numbers are CHECKED_TWO_READINGS (fx_status_v5) only when, for tables, each number is in the same row and column in both readings (fx_struct_v5); tables with the same numbers but unconfirmed placement, and figures (only the caption is compared), are CHECKED_NUMBERS_ONLY and still count as unchecked for a decision-carrying claim (a figure quote found in the caption excepted); these go to source repair, not to the author |
| VALIDATION_FAILED | program issue: validator fixed (no placeholder experiment; challenge types written exactly), step re-run |
| Quality-check flags (decisive RULE_MISAPPLIED / INSUFFICIENT challenges withdrawn) | kept in the record and reported; not routed (both systems accepted the withdrawal with reasons) |
| Damaged or missing text | source repair, then a new independent assessment |

## 3. Source repair route

1. Collect source problems: from `source_problems` (v3.2), and for round 4 from the records (missing body, missing
   tables or figures, garbled text, truncated text) plus the mechanical audit of all reports.
2. Check against the original file by program: XML tags, PDF text layer, table captions, page images; a reported
   problem is a problem only when the original and the structured text differ.
3. Repair: fix the converter (all reports it affects) or re-transcribe the affected pages; then the usual number check
   and, for page-image transcriptions, an independent second reading (fx_second).
4. Freeze the new text (hash), restart that report from the independent assessment. Earlier assessments are not given
   to the systems.
5. Not a transcription problem: the source file itself is incomplete (e.g. a two-page preview) -> obtain the full
   file; the content is not in the report at all -> ADDITIONAL_EVIDENCE_NEEDED.
6. Repeated repair failure -> technical exception list (not an eligibility question for the author).

## 4. Prompt changes (v3.1 -> v3.2 draft 2)

- ft_assess_common: (i) role of this step (eligibility only; detailed coding later); (ii) no placeholder experiment for
  reports without experiments (`"experiments": []`); (iii) statuses CHECKED_TWO_READINGS and CHECKED_NUMBERS_ONLY explained (draft 2); (iv) missing-material
  rule no longer covers unreadable tables; damaged text goes to `source_problems` (new step 8 and output field).
- ft_challenge: challenge types written exactly as listed; extraction-only corrections are "evidence" impact and do
  not hold up the decision; text damage reported under `source_problems`.
- ft_consensus / ft_reconsensus: same two points; new block SOURCE CHECK ({SOURCE_CHECK}).
- ft_relevance (new): end-of-round selection-relevance review (section 1, 5d-e); draft 2: combined effect (part B),
  overall answer with cannot_tell (part C), exclusion codes shown ({CODES}).
- ft_round1: header only.

## 5. Transcription check levels (fx_status_v5, fx_struct_v5)

| What | Closed automatically when |
|---|---|
| Numbers | both readings give the same numbers (multiset; fx_second) |
| Table | in addition, every row with numbers has the same numbers in the same order and the same row label in both readings, and the header words agree (or the same grid with >= 95% of cells equal) -> CHECKED_TWO_READINGS |
| Figure | only the caption is compared by the second reading -> CHECKED_NUMBERS_ONLY; a quote from the caption counts as checked, content inside the figure does not |
| Paragraph | same numbers and >= 80% word agreement |

Blocks already checked are not read again. A decision-carrying claim that rests only on CHECKED_NUMBERS_ONLY or
unchecked blocks goes to source repair (re-transcription of that table or figure page and a new second reading).

## 6. Round 5 (routes from round4/reclassify_v32.json)

- RESTART_SOURCE_REPAIRED: new independent assessment on the repaired text; round-4 answers are not given, kept for audit.
- RERUN_FORMAT: round-4 steps before the failed step and the valid answer of that step are kept; the failed answer is
  asked again with the v3.2 prompt; the run continues under v3.2.
- RELEVANCE_REVIEW, CODE_ONLY: ft_relevance on the round-4 final assessments (all three rounds already used); closes
  as RESOLVED_NOT_DECISIVE or goes to the author.
- Runner: results/derived/search_v3/screening_ft/screening_ft_v32.py.

## 7. Changes in v3.3 (external opinion 20)

Round-5 records showed reports closed as RESOLVED_NOT_DECISIVE although the code was not settled: FT1180 (both systems
answered code_changes cannot_tell but named a code), FT0424 and FT1238 (one system cannot_tell), FT0801, FT0848 and
FT1221 (codes differed; the code was set by agreement but the state said that decision and code held). The cause was
that code_changes did not say against which code it was asked, and that the program accepted a code_after without a
definite code answer. Two reports (FT0735, FT0851) went to the author as "additional material" with no question.

| Part | v3.2 | v3.3 |
|---|---|---|
| ft_relevance code_changes | "would the exclusion code change" | about the system's own current code, also when the codes differ |
| ft_relevance code_after | required when the combined decision holds | required for EXCLUDE when the combined decision holds; = own code if code_changes no, another code if yes, empty if cannot_tell (program check, one retry) |
| Different codes close when | both decision answers no and the same code_after | in addition: no separate or combined answer cannot_tell, both combined code answers yes/no and consistent |
| State for a code set by agreement | RESOLVED_NOT_DECISIVE | RESOLVED_CODE_CORRECTED |
| RESOLVED_NOT_DECISIVE | relevance closed | only same decision and same code, both recomputed overall answers "yes" |
| UNCERTAIN | missing_evidence when material is outside the report | every UNCLEAR criterion of an experiment without a FAILED criterion is covered by missing_evidence (material outside the report) or open_in_report (the report leaves it open or contradicts itself), each with a question (program check) |
| Both UNCERTAIN | ADDITIONAL_EVIDENCE_NEEDED | ADDITIONAL_EVIDENCE_NEEDED if either names material outside the report; otherwise UNCERTAIN_IN_REPORT (author judgement) |
| Routes | round-5 routes by round-4 result | none: every report from the independent assessment |

A separate checker (screening_ft/final_test/check_closing_v33.py) re-derives every closing state from the stored
answers. Runner: results/derived/search_v3/screening_ft/screening_ft_v33.py.
