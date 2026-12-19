# Reconciliation (reconcile621.py)

## Performance rows

| role | round | result | use | rows |
|---|---|---|---|---|
| external | first pass | failed | Fig 4C pair row, not a Fig 4A/B maximum | 79 |
| external | first pass | verified | Fig 4C pair row, not a Fig 4A/B maximum | 313 |
| internal | first pass | failed | Fig 4C pair row, not a Fig 4A/B maximum | 39 |
| internal | first pass | failed | not used (other candidate) | 153 |
| internal | first pass | verified | Fig 4C pair row, not a Fig 4A/B maximum | 114 |
| internal | first pass | verified | not used (other candidate) | 279 |
| internal | first pass | verified | used in Fig 4A/B | 2135 |
| internal | replacement round | failed | not used (other candidate) | 211 |
| internal | replacement round | verified | not used (other candidate) | 17 |
| internal | replacement round | verified | used in Fig 4A/B | 50 |

Judged 3390 rows (3390 distinct): first pass 3112, replacement rounds 278; internal 2998, external 392. Rows used in Fig 4A/B: 2185 (not judged 0, failed 0).

## Value categories

{
 "round3_value_uses": 1819,
 "round3_status": {
  "not used by a panel": 625,
  "agreed in round 3": 1014,
  "still differ in at least one panel": 58,
  "same figure labels (all panels)": 122
 },
 "evaluations_all_panels": {
  "round3": 621,
  "classified": 10063,
  "differ": 71,
  "not classified": 1846
 },
 "unique_value_use_x_classifier": {
  "round3": 541,
  "classified": 8394,
  "differ": 64,
  "not classified": 1830
 },
 "note": "value_category_source counts evaluations: per_group is called once per panel component and classifier, so a value use read by several components (e.g. later-event selection for 3A, minimum and maximum stay) is counted once per component."
}

## Figure 3: coders differ

| item | design | n | with differ | differ only | leading categories (n; bound) |
|---|---|---|---|---|---|
| task.risk_set (risk) | single_time_point | 388 | 2 | 1 | Alive and in the ICU at the prediction time 141 (<= 142); Another rule 72 (<= 73) |
| task.risk_set (risk) | repeated | 60 | 1 | 0 | Alive and in the ICU at the prediction time 40 (<= 40); Selected by information after the prediction time 24 (<= 24) |
| task.risk_set (risk) | end_anchored | 64 | 2 | 0 | Selected relative to the end of the stay 46 (<= 46); Selected by information after the prediction time 24 (<= 24) |
| task.later_event_selection (later) | single_time_point | 388 | 2 | 0 | Selected by information after the prediction time 133 (<= 133) |
| task.later_event_selection (later) | end_anchored | 64 | 1 | 0 | Selected by information after the prediction time 45 (<= 45) |
| task.later_event_selection (min_stay) | single_time_point | 388 | 2 | 1 | minimum ICU stay >=24 h 19 (<= 20); minimum ICU stay >=48 h 12 (<= 13) |
| task.later_event_selection (min_stay) | end_anchored | 64 | 1 | 0 | minimum ICU stay >=24 h 4 (<= 4); minimum ICU stay >=17 h 2 (<= 2) |
| task.later_event_selection (max_stay) | single_time_point | 388 | 2 | 1 | maximum ICU stay <=240 h 5 (<= 6); maximum ICU stay <=72 h 4 (<= 5) |
| task.later_event_selection (max_stay) | end_anchored | 64 | 1 | 1 | maximum ICU stay <=500 h 2 (<= 3); maximum ICU stay <=336 h 2 (<= 3) |
| task.prediction_time (ptime_item) | single_time_point | 388 | 13 | 12 | 24 h after ICU admission 202 (<= 214); 48 h after ICU admission 127 (<= 139) |
| task.prediction_time (ptime_item) | end_anchored | 64 | 4 | 3 | Another stated placement 12 (<= 15); At the end of the ICU stay (0 h) 10 (<= 13) |
| task.end_gap (<lambda>) | end_anchored | 64 | 1 | 0 | At the end of the ICU stay (0 h) 17 (<= 17); Another stated placement 14 (<= 14) |
| task.history (hist) | single_time_point | 388 | 6 | 2 | 24 h 224 (<= 226); 48 h 139 (<= 141) |
| task.history (hist) | end_anchored | 64 | 1 | 0 | Everything since ICU admission 29 (<= 29); 24 h 17 (<= 17) |
| outcome.event_scope (death) | single_time_point | 388 | 2 | 0 | Before hospital discharge 238 (<= 238); Before ICU discharge 107 (<= 107) |
| outcome.horizon (horizon) | single_time_point | 388 | 1 | 0 | Within 48 h of the prediction 13 (<= 13); Within 72 h of the prediction 13 (<= 13) |
| outcome.horizon (horizon) | repeated | 60 | 2 | 0 | Within 24 h of the prediction 21 (<= 21); Within 48 h of the prediction 7 (<= 7) |
| outcome.horizon (horizon) | end_anchored | 64 | 1 | 0 | Within 1 h of the prediction 4 (<= 4); Within 24 h of the prediction 4 (<= 4) |
| task.evaluation_records (evalrec) | repeated | 60 | 4 | 1 | Every prediction time 21 (<= 22); Selected prediction times 13 (<= 14) |
| task.evaluation_records (evalrec) | end_anchored | 64 | 1 | 1 | Only the record before the end of the stay 55 (<= 56); Decedents placed before death, survivors otherwise 7 (<= 8) |
| task.training_records (train_end) | single_time_point | 388 | 1 | 1 | Records selected relative to the end of the ICU stay 3 (<= 4) |
| task.training_records (train_end) | end_anchored | 64 | 1 | 1 | Records selected relative to the end of the ICU stay 53 (<= 54); Decedents placed before death, survivors otherwise 6 (<= 7) |
| task.record_clock_time (clock) | single_time_point | 388 | 1 | 1 | ICU admission 229 (<= 230); Another stated anchor 15 (<= 16) |
