# Reconciliation (reconcile621.py)

## Performance rows

| role | round | result | use | rows |
|---|---|---|---|---|
| external | first pass | failed | Fig 4C pair row, not a Fig 4A/B maximum | 79 |
| external | first pass | verified | Fig 4C pair row, not a Fig 4A/B maximum | 313 |
| internal | first pass | failed | Fig 4C pair row, not a Fig 4A/B maximum | 39 |
| internal | first pass | failed | not used (other candidate) | 153 |
| internal | first pass | verified | Fig 4C pair row, not a Fig 4A/B maximum | 114 |
| internal | first pass | verified | not used (other candidate) | 283 |
| internal | first pass | verified | used in Fig 4A/B | 2131 |
| internal | replacement round | failed | not used (other candidate) | 211 |
| internal | replacement round | verified | not used (other candidate) | 17 |
| internal | replacement round | verified | used in Fig 4A/B | 50 |

Judged 3390 rows (3390 distinct): first pass 3112, replacement rounds 278; internal 2998, external 392. Rows used in Fig 4A/B: 2181 (not judged 0, failed 0).

## Value categories

{
 "round3_value_uses": 1819,
 "round3_status": {
  "not used by a panel": 490,
  "agreed in round 3": 1014,
  "still differ in at least one panel": 193,
  "same figure labels (all panels)": 122
 },
 "evaluations_all_panels": {
  "round3": 621,
  "classified": 9894,
  "differ": 244,
  "not classified": 1846
 },
 "unique_value_use_x_classifier": {
  "round3": 541,
  "classified": 8239,
  "differ": 219,
  "not classified": 1830
 },
 "note": "value_category_source counts evaluations: per_group is called once per panel component and classifier, so a value use read by several components (e.g. later-event selection for 3A, minimum and maximum stay) is counted once per component."
}

## Figure 3: coders differ

| item | design | n | with differ | differ only | leading categories (n; bound) |
|---|---|---|---|---|---|
| task.risk_set (risk) | single_time_point | 388 | 11 | 2 | Alive and in the ICU at the prediction time 140 (<= 142); Another rule 70 (<= 72) |
| task.risk_set (risk) | repeated | 60 | 6 | 1 | Alive and in the ICU at the prediction time 39 (<= 40); Selected by information after the prediction time 23 (<= 24) |
| task.risk_set (risk) | end_anchored | 64 | 14 | 5 | Selected relative to the end of the stay 42 (<= 47); Selected by information after the prediction time 22 (<= 27) |
| task.later_event_selection (later) | single_time_point | 388 | 9 | 3 | Selected by information after the prediction time 131 (<= 134) |
| task.later_event_selection (later) | repeated | 60 | 3 | 1 | Selected by information after the prediction time 38 (<= 39) |
| task.later_event_selection (later) | end_anchored | 64 | 5 | 1 | Selected by information after the prediction time 44 (<= 45) |
| task.later_event_selection (min_stay) | single_time_point | 388 | 5 | 3 | minimum ICU stay >=24 h 18 (<= 21); minimum ICU stay >=48 h 12 (<= 15) |
| task.later_event_selection (min_stay) | repeated | 60 | 2 | 1 | minimum ICU stay >=48 h 6 (<= 7); minimum ICU stay >=12 h 3 (<= 4) |
| task.later_event_selection (min_stay) | end_anchored | 64 | 3 | 2 | minimum ICU stay >=24 h 4 (<= 6); minimum ICU stay >=17 h 2 (<= 4) |
| task.later_event_selection (max_stay) | single_time_point | 388 | 5 | 4 | maximum ICU stay <=240 h 5 (<= 9); maximum ICU stay <=72 h 4 (<= 8) |
| task.later_event_selection (max_stay) | repeated | 60 | 2 | 2 | maximum ICU stay <=720 h 5 (<= 7); maximum ICU stay <=1440 h 2 (<= 4) |
| task.later_event_selection (max_stay) | end_anchored | 64 | 3 | 3 | maximum ICU stay <=500 h 2 (<= 5); maximum ICU stay <=336 h 2 (<= 5) |
| task.prediction_time (ptime_item) | single_time_point | 388 | 27 | 18 | 24 h after ICU admission 201 (<= 219); 48 h after ICU admission 124 (<= 142) |
| task.prediction_time (ptime_item) | end_anchored | 64 | 10 | 7 | Another stated placement 11 (<= 18); At the end of the ICU stay (0 h) 8 (<= 15) |
| task.schedule (<lambda>) | repeated | 60 | 1 | 1 | every 1 h 23 (<= 24); At events or continuously 13 (<= 14) |
| task.end_gap (<lambda>) | end_anchored | 64 | 2 | 0 | At the end of the ICU stay (0 h) 17 (<= 17); Another stated placement 14 (<= 14) |
| task.history (hist) | single_time_point | 388 | 18 | 3 | 24 h 224 (<= 227); 48 h 139 (<= 142) |
| task.history (hist) | repeated | 60 | 3 | 1 | Everything since ICU admission 23 (<= 24); 24 h 11 (<= 12) |
| task.history (hist) | end_anchored | 64 | 4 | 1 | Everything since ICU admission 28 (<= 29); 24 h 17 (<= 18) |
| outcome.event_scope (death) | single_time_point | 388 | 4 | 1 | Before hospital discharge 238 (<= 239); Before ICU discharge 106 (<= 107) |
| outcome.horizon (horizon) | single_time_point | 388 | 1 | 0 | Within 48 h of the prediction 13 (<= 13); Within 72 h of the prediction 13 (<= 13) |
| outcome.horizon (horizon) | repeated | 60 | 2 | 0 | Within 24 h of the prediction 21 (<= 21); Within 48 h of the prediction 7 (<= 7) |
| outcome.horizon (horizon) | end_anchored | 64 | 1 | 0 | Within 1 h of the prediction 4 (<= 4); Within 24 h of the prediction 4 (<= 4) |
| task.evaluation_records (evalrec) | single_time_point | 388 | 4 | 0 | One record per ICU stay 379 (<= 379); Another stated selection 31 (<= 31) |
| task.evaluation_records (evalrec) | repeated | 60 | 8 | 2 | Every prediction time 20 (<= 22); Selected prediction times 12 (<= 14) |
| task.evaluation_records (evalrec) | end_anchored | 64 | 8 | 8 | Only the record before the end of the stay 48 (<= 56); Decedents placed before death, survivors otherwise 7 (<= 15) |
| task.training_records (train_end) | single_time_point | 388 | 1 | 1 | Records selected relative to the end of the ICU stay 3 (<= 4) |
| task.training_records (train_end) | end_anchored | 64 | 4 | 4 | Records selected relative to the end of the ICU stay 51 (<= 55); Decedents placed before death, survivors otherwise 6 (<= 10) |
| task.record_clock_time (clock) | single_time_point | 388 | 10 | 10 | ICU admission 215 (<= 225); Another stated anchor 10 (<= 20) |
| task.record_clock_time (clock) | repeated | 60 | 3 | 2 | Every available time point 15 (<= 17); ICU admission 13 (<= 15) |
