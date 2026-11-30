# Reconciliation (reconcile621.py)

## Performance rows

| role | round | result | use | rows |
|---|---|---|---|---|
| external | first pass | failed | Fig 4C pair row, not a Fig 4A/B maximum | 79 |
| external | first pass | verified | Fig 4C pair row, not a Fig 4A/B maximum | 313 |
| internal | first pass | failed | Fig 4C pair row, not a Fig 4A/B maximum | 39 |
| internal | first pass | failed | not used (other candidate) | 153 |
| internal | first pass | verified | Fig 4C pair row, not a Fig 4A/B maximum | 94 |
| internal | first pass | verified | used in Fig 4A/B | 2434 |
| internal | replacement round | failed | not used (other candidate) | 211 |
| internal | replacement round | verified | not used (other candidate) | 15 |
| internal | replacement round | verified | used in Fig 4A/B | 52 |

Judged 3390 rows (3390 distinct): first pass 3112, replacement rounds 278; internal 2998, external 392. Rows used in Fig 4A/B: 2486 (not judged 0, failed 0).

## Value categories

{
 "round3_value_uses": 689,
 "round3_status": {
  "still differ in at least one panel": 169,
  "agreed in round 3": 415,
  "same figure labels (all panels)": 60,
  "not used by a panel": 45
 },
 "evaluations_all_panels": {
  "classified": 8585,
  "round3": 610,
  "differ": 223,
  "not classified": 1679
 },
 "unique_value_use_x_classifier": {
  "classified": 7474,
  "round3": 503,
  "differ": 191,
  "not classified": 1663
 },
 "note": "value_category_source counts evaluations: per_group is called once per panel component and classifier, so a value use read by several components (e.g. later-event selection for 3A, minimum and maximum stay) is counted once per component."
}

## Figure 3: coders differ

| item | design | n | with differ | differ only | leading categories (n; bound) |
|---|---|---|---|---|---|
| task.risk_set (risk) | single_time_point | 364 | 14 | 5 | Alive and in the ICU at the prediction time 138 (<= 143); Selected by information after the prediction time 59 (<= 64) |
| task.risk_set (risk) | repeated | 50 | 3 | 0 | Alive and in the ICU at the prediction time 33 (<= 33); Selected by information after the prediction time 20 (<= 20) |
| task.risk_set (risk) | end_anchored | 34 | 2 | 0 | Selected relative to the end of the stay 31 (<= 31); Another rule 19 (<= 19) |
| task.later_event_selection (later) | single_time_point | 364 | 5 | 1 | Selected by information after the prediction time 127 (<= 128) |
| task.later_event_selection (later) | repeated | 50 | 1 | 0 | Selected by information after the prediction time 32 (<= 32) |
| task.later_event_selection (later) | end_anchored | 34 | 5 | 0 | Selected by information after the prediction time 29 (<= 29) |
| task.later_event_selection (min_stay) | single_time_point | 364 | 3 | 2 | minimum ICU stay >=24 h 17 (<= 19); minimum ICU stay >=48 h 12 (<= 14) |
| task.later_event_selection (min_stay) | repeated | 50 | 1 | 0 | minimum ICU stay >=48 h 4 (<= 4); minimum ICU stay >=12 h 3 (<= 3) |
| task.later_event_selection (min_stay) | end_anchored | 34 | 3 | 2 | minimum ICU stay >=17 h 2 (<= 4); minimum ICU stay >=15 h 1 (<= 3) |
| task.later_event_selection (max_stay) | single_time_point | 364 | 3 | 2 | maximum ICU stay <=240 h 4 (<= 6); maximum ICU stay <=72 h 4 (<= 6) |
| task.later_event_selection (max_stay) | repeated | 50 | 1 | 1 | maximum ICU stay <=720 h 5 (<= 6); maximum ICU stay <=1440 h 2 (<= 3) |
| task.later_event_selection (max_stay) | end_anchored | 34 | 3 | 3 | maximum ICU stay <=500 h 2 (<= 5); maximum ICU stay <=336 h 1 (<= 4) |
| task.prediction_time (ptime_item) | single_time_point | 364 | 33 | 24 | 24 h after ICU admission 192 (<= 216); 48 h after ICU admission 115 (<= 139) |
| task.prediction_time (ptime_item) | end_anchored | 34 | 4 | 2 | Another stated placement 10 (<= 12); 4 h before the end of the ICU stay 6 (<= 8) |
| task.schedule (<lambda>) | repeated | 50 | 1 | 1 | every 1 h 19 (<= 20); At events or continuously 7 (<= 8) |
| task.end_gap (<lambda>) | end_anchored | 34 | 4 | 0 | At the end of the ICU stay (0 h) 14 (<= 14); Another stated placement 9 (<= 9) |
| task.history (hist) | single_time_point | 364 | 18 | 4 | 24 h 212 (<= 216); 48 h 130 (<= 134) |
| task.history (hist) | repeated | 50 | 1 | 1 | Everything since ICU admission 20 (<= 21); 24 h 9 (<= 10) |
| task.history (hist) | end_anchored | 34 | 1 | 1 | 24 h 12 (<= 13); 48 h 8 (<= 9) |
| outcome.event_scope (death) | single_time_point | 364 | 2 | 0 | Before hospital discharge 219 (<= 219); Before ICU discharge 103 (<= 103) |
| outcome.horizon (horizon) | single_time_point | 364 | 2 | 1 | Within 48 h of the prediction 12 (<= 13); Within 72 h of the prediction 12 (<= 13) |
| outcome.horizon (horizon) | end_anchored | 34 | 1 | 1 | Within 1 h of the prediction 4 (<= 5); Within 24 h of the prediction 3 (<= 4) |
| task.evaluation_records (evalrec) | single_time_point | 364 | 12 | 3 | One record per ICU stay 355 (<= 358); Another stated selection 22 (<= 25) |
| task.evaluation_records (evalrec) | repeated | 50 | 8 | 3 | Every prediction time 24 (<= 27); Another stated selection 8 (<= 11) |
| task.evaluation_records (evalrec) | end_anchored | 34 | 4 | 4 | Only the record before the end of the stay 23 (<= 27); Decedents placed before death, survivors otherwise 5 (<= 9) |
| task.training_records (train_end) | end_anchored | 34 | 4 | 4 | Records selected relative to the end of the ICU stay 24 (<= 28); Decedents placed before death, survivors otherwise 4 (<= 8) |
| task.record_clock_time (clock) | single_time_point | 364 | 16 | 15 | A fixed clock time 163 (<= 178); ICU admission 55 (<= 70) |
| task.record_clock_time (clock) | repeated | 50 | 3 | 1 | ICU admission 13 (<= 14); Every available time point 13 (<= 14) |
