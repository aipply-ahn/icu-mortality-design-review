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
 "round3_value_uses": 1188,
 "round3_status": {
  "not used by a panel": 252,
  "agreed in round 3": 662,
  "still differ in at least one panel": 203,
  "same figure labels (all panels)": 71
 },
 "evaluations_all_panels": {
  "classified": 9063,
  "round3": 541,
  "differ": 262,
  "not classified": 1717
 },
 "unique_value_use_x_classifier": {
  "classified": 7761,
  "round3": 453,
  "differ": 229,
  "not classified": 1701
 },
 "note": "value_category_source counts evaluations: per_group is called once per panel component and classifier, so a value use read by several components (e.g. later-event selection for 3A, minimum and maximum stay) is counted once per component."
}

## Figure 3: coders differ

| item | design | n | with differ | differ only | leading categories (n; bound) |
|---|---|---|---|---|---|
| task.risk_set (risk) | single_time_point | 372 | 11 | 4 | Alive and in the ICU at the prediction time 140 (<= 144); Selected by information after the prediction time 58 (<= 62) |
| task.risk_set (risk) | repeated | 54 | 2 | 0 | Alive and in the ICU at the prediction time 37 (<= 37); Selected by information after the prediction time 20 (<= 20) |
| task.risk_set (risk) | end_anchored | 40 | 7 | 2 | Selected relative to the end of the stay 36 (<= 38); Selected by information after the prediction time 16 (<= 18) |
| task.later_event_selection (later) | single_time_point | 372 | 11 | 5 | Selected by information after the prediction time 130 (<= 135) |
| task.later_event_selection (later) | repeated | 54 | 3 | 1 | Selected by information after the prediction time 34 (<= 35) |
| task.later_event_selection (later) | end_anchored | 40 | 6 | 1 | Selected by information after the prediction time 33 (<= 34) |
| task.later_event_selection (min_stay) | single_time_point | 372 | 6 | 4 | minimum ICU stay >=24 h 19 (<= 23); minimum ICU stay >=48 h 15 (<= 19) |
| task.later_event_selection (min_stay) | repeated | 54 | 1 | 0 | minimum ICU stay >=48 h 4 (<= 4); minimum ICU stay >=4 h 4 (<= 4) |
| task.later_event_selection (min_stay) | end_anchored | 40 | 3 | 2 | minimum ICU stay >=24 h 3 (<= 5); minimum ICU stay >=17 h 2 (<= 4) |
| task.later_event_selection (max_stay) | single_time_point | 372 | 6 | 5 | maximum ICU stay <=240 h 5 (<= 10); maximum ICU stay <=72 h 4 (<= 9) |
| task.later_event_selection (max_stay) | repeated | 54 | 1 | 1 | maximum ICU stay <=720 h 5 (<= 6); maximum ICU stay <=1440 h 2 (<= 3) |
| task.later_event_selection (max_stay) | end_anchored | 40 | 3 | 3 | maximum ICU stay <=500 h 2 (<= 5); maximum ICU stay <=12 h 1 (<= 4) |
| task.prediction_time (ptime_item) | single_time_point | 372 | 36 | 27 | 24 h after ICU admission 197 (<= 224); 48 h after ICU admission 116 (<= 143) |
| task.prediction_time (ptime_item) | end_anchored | 40 | 7 | 3 | Another stated placement 11 (<= 14); 4 h before the end of the ICU stay 7 (<= 10) |
| task.schedule (<lambda>) | repeated | 54 | 3 | 2 | every 1 h 23 (<= 25); At events or continuously 8 (<= 10) |
| task.end_gap (<lambda>) | end_anchored | 40 | 2 | 0 | At the end of the ICU stay (0 h) 15 (<= 15); Another stated placement 9 (<= 9) |
| task.history (hist) | single_time_point | 372 | 13 | 4 | 24 h 218 (<= 222); 48 h 133 (<= 137) |
| task.history (hist) | repeated | 54 | 1 | 0 | Everything since ICU admission 23 (<= 23); 24 h 11 (<= 11) |
| task.history (hist) | end_anchored | 40 | 3 | 1 | 24 h 13 (<= 14); 48 h 9 (<= 10) |
| outcome.event_scope (death) | single_time_point | 372 | 10 | 4 | Before hospital discharge 222 (<= 226); Before ICU discharge 106 (<= 110) |
| outcome.horizon (horizon) | repeated | 54 | 1 | 0 | Within 24 h of the prediction 22 (<= 22); Within 48 h of the prediction 7 (<= 7) |
| outcome.horizon (horizon) | end_anchored | 40 | 1 | 0 | Within 1 h of the prediction 4 (<= 4); Within 24 h of the prediction 4 (<= 4) |
| task.evaluation_records (evalrec) | single_time_point | 372 | 4 | 0 | One record per ICU stay 366 (<= 366); Another stated selection 26 (<= 26) |
| task.evaluation_records (evalrec) | repeated | 54 | 9 | 1 | Every prediction time 20 (<= 21); Selected prediction times 10 (<= 11) |
| task.evaluation_records (evalrec) | end_anchored | 40 | 5 | 5 | Only the record before the end of the stay 29 (<= 34); Decedents placed before death, survivors otherwise 5 (<= 10) |
| task.training_records (train_end) | end_anchored | 40 | 3 | 3 | Records selected relative to the end of the ICU stay 31 (<= 34); Decedents placed before death, survivors otherwise 4 (<= 7) |
| task.record_clock_time (clock) | single_time_point | 372 | 25 | 23 | A fixed clock time 120 (<= 143); ICU admission 79 (<= 102) |
| task.record_clock_time (clock) | repeated | 54 | 3 | 1 | Every available time point 16 (<= 17); ICU admission 14 (<= 15) |
