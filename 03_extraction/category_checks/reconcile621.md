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
 "round3_value_uses": 1664,
 "round3_status": {
  "not used by a panel": 325,
  "agreed in round 3": 923,
  "still differ in at least one panel": 230,
  "same figure labels (all panels)": 186
 },
 "evaluations_all_panels": {
  "round3": 831,
  "classified": 9487,
  "differ": 269,
  "not classified": 1832
 },
 "unique_value_use_x_classifier": {
  "round3": 716,
  "classified": 7937,
  "differ": 246,
  "not classified": 1819
 },
 "note": "value_category_source counts evaluations: per_group is called once per panel component and classifier, so a value use read by several components (e.g. later-event selection for 3A, minimum and maximum stay) is counted once per component."
}

## Figure 3: coders differ

| item | design | n | with differ | differ only | leading categories (n; bound) |
|---|---|---|---|---|---|
| task.risk_set (risk) | single_time_point | 377 | 12 | 1 | Alive and in the ICU at the prediction time 137 (<= 138); Selected by information after the prediction time 93 (<= 94) |
| task.risk_set (risk) | repeated | 59 | 8 | 2 | Alive and in the ICU at the prediction time 37 (<= 39); Selected by information after the prediction time 23 (<= 25) |
| task.risk_set (risk) | end_anchored | 73 | 3 | 1 | Selected relative to the end of the stay 48 (<= 49); Another rule 28 (<= 29) |
| task.later_event_selection (later) | single_time_point | 377 | 6 | 2 | Selected by information after the prediction time 128 (<= 130) |
| task.later_event_selection (later) | repeated | 59 | 4 | 1 | Selected by information after the prediction time 36 (<= 37) |
| task.later_event_selection (later) | end_anchored | 73 | 8 | 4 | Selected by information after the prediction time 43 (<= 47) |
| task.later_event_selection (min_stay) | single_time_point | 377 | 3 | 2 | minimum ICU stay >=24 h 20 (<= 22); minimum ICU stay >=48 h 13 (<= 15) |
| task.later_event_selection (min_stay) | repeated | 59 | 2 | 1 | minimum ICU stay >=48 h 5 (<= 6); minimum ICU stay >=12 h 3 (<= 4) |
| task.later_event_selection (min_stay) | end_anchored | 73 | 2 | 1 | minimum ICU stay >=24 h 5 (<= 6); minimum ICU stay >=17 h 2 (<= 3) |
| task.later_event_selection (max_stay) | single_time_point | 377 | 3 | 3 | maximum ICU stay <=240 h 5 (<= 8); maximum ICU stay <=72 h 4 (<= 7) |
| task.later_event_selection (max_stay) | repeated | 59 | 2 | 2 | maximum ICU stay <=720 h 5 (<= 7); maximum ICU stay <=1440 h 2 (<= 4) |
| task.later_event_selection (max_stay) | end_anchored | 73 | 2 | 2 | maximum ICU stay <=500 h 2 (<= 4); maximum ICU stay <=336 h 2 (<= 4) |
| task.prediction_time (ptime_item) | single_time_point | 377 | 32 | 21 | 24 h after ICU admission 195 (<= 216); 48 h after ICU admission 120 (<= 141) |
| task.prediction_time (ptime_item) | end_anchored | 73 | 10 | 8 | Another stated placement 13 (<= 21); At the end of the ICU stay (0 h) 8 (<= 16) |
| task.schedule (<lambda>) | repeated | 59 | 4 | 2 | every 1 h 23 (<= 25); At events or continuously 12 (<= 14) |
| task.end_gap (<lambda>) | end_anchored | 73 | 3 | 1 | Another stated placement 16 (<= 17); At the end of the ICU stay (0 h) 15 (<= 16) |
| task.history (hist) | single_time_point | 377 | 18 | 3 | 24 h 219 (<= 222); 48 h 135 (<= 138) |
| task.history (hist) | repeated | 59 | 2 | 1 | Everything since ICU admission 22 (<= 23); 24 h 11 (<= 12) |
| task.history (hist) | end_anchored | 73 | 3 | 2 | Everything since ICU admission 25 (<= 27); 24 h 20 (<= 22) |
| outcome.event_scope (death) | single_time_point | 377 | 1 | 0 | Before hospital discharge 227 (<= 227); Before ICU discharge 105 (<= 105) |
| outcome.event_scope (death) | repeated | 59 | 1 | 1 | Before ICU discharge 27 (<= 28); Before hospital discharge 20 (<= 21) |
| outcome.event_scope (death) | end_anchored | 73 | 1 | 0 | Before hospital discharge 37 (<= 37); Before ICU discharge 25 (<= 25) |
| outcome.horizon (horizon) | single_time_point | 377 | 1 | 0 | Within 48 h of the prediction 13 (<= 13); Within 72 h of the prediction 13 (<= 13) |
| outcome.horizon (horizon) | repeated | 59 | 3 | 0 | Within 24 h of the prediction 21 (<= 21); Within 48 h of the prediction 7 (<= 7) |
| outcome.horizon (horizon) | end_anchored | 73 | 1 | 0 | Within 1 h of the prediction 4 (<= 4); Within 24 h of the prediction 4 (<= 4) |
| task.evaluation_records (evalrec) | single_time_point | 377 | 3 | 0 | One record per ICU stay 374 (<= 374); Another stated selection 28 (<= 28) |
| task.evaluation_records (evalrec) | repeated | 59 | 7 | 2 | Every prediction time 22 (<= 24); Selected prediction times 11 (<= 13) |
| task.evaluation_records (evalrec) | end_anchored | 73 | 9 | 9 | Only the record before the end of the stay 52 (<= 61); Decedents placed before death, survivors otherwise 7 (<= 16) |
| task.training_records (train_end) | single_time_point | 377 | 1 | 1 | Records selected relative to the end of the ICU stay 3 (<= 4) |
| task.training_records (train_end) | end_anchored | 73 | 5 | 5 | Records selected relative to the end of the ICU stay 56 (<= 61); Decedents placed before death, survivors otherwise 6 (<= 11) |
| task.record_clock_time (clock) | single_time_point | 377 | 43 | 39 | A fixed clock time 108 (<= 147); ICU admission 84 (<= 123) |
| task.record_clock_time (clock) | repeated | 59 | 2 | 1 | Every available time point 17 (<= 18); ICU admission 11 (<= 12) |
| task.record_clock_time (clock) | end_anchored | 73 | 1 | 1 | The end of the ICU stay 48 (<= 49); ICU admission 4 (<= 5) |
