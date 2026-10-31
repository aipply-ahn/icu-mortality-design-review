# Continuous revision runtime control

User authorization: continue sequential Hermes review → prompt → Codex implementation → archive/verify rounds until the user asks to stop OR verified readiness reaches at least 90/100 with all scientific hard gates satisfied. It exits visibly on infrastructure errors or when no authorized useful work remains; never represent an exited process as still active.

Controller: tools/run_continuous_review.py
Mission: planning/CONTINUOUS_REVIEW_MISSION.md
Live status: planning/continuous_review/status.json
Per-cycle logs: planning/continuous_review/cycle_*/hermes.log and codex.log
Reviewer's decision: planning/continuous_review/reviewer_decision.json
Initial existing Codex tool session: proc_65d77f17c28e (launcher PID 3423569)
Controller tool session: proc_258192df67d5 (launcher PID 3755355)

The controller waits for the initial Codex round to exit before starting Hermes review; it never writes concurrently with that initial round. Each subsequent cycle is sequential and protected by a project lock. Hermes reviewer invocation/model connectivity and controller stage/stop/process-exit tests were exercised before launch.

To stop on user request, write planning/continuous_review/STOP and verify status/process exit. This cancels an active controller-owned child within the check interval. If status is waiting_for_existing_round, also terminate the initial Codex session via process_manage so it does not continue writing. Do not kill unrelated Codex processes. Inspect live status/PIDs instead of assuming stored PIDs remain valid.

No CLI push-notification promise: logs and artifacts persist locally. Check actual status before answering progress questions. Do not launch a second controller or manually overwrite the active prompt while this loop owns the project.
