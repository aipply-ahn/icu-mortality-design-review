"""Coding rule revision v10 (author decision 2026-12-09; author text kept as screening_ft/adjudication/versions/프롬프트_v10_설계재분류의견.txt,
root copy 프롬프트/프롬프트_20261209b.txt). Keeps the three designs of v9 and the input-window principle. Changes:
- end_anchored covers every evaluated input that can be constructed only with knowledge of the observed end of the stay, with
  three subtypes (fixed_history, whole_stay, end_dependent_other); the end used (ICU stay or hospital stay) is stated;
- outcome-conditioned placement (decedents relative to death, survivors by another rule) is end_anchored, flagged;
- 'last measurement' is classified by its reference point; a single random-time window for all patients, calendar-day or
  non-terminal-event windows stay 'other structure';
- repeated / single_time_point clarified for updates without a stated window form and for admission-fixed prediction times."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rules_v6 as R6, rules_v9 as R9

RULE12A_V10 = """12a-v10 Design (author decision 2026-12-09; replaces 12a-v9). The prediction design is classified by the temporal construction
of the input samples used in the actual analysis and evaluation: where on the time axis of the stay each input window is placed,
how it is formed, and what must be known to build it. The mortality outcome and its horizon, the number of model outputs, the
model architecture and the details of the evaluation records do not decide the design; they are coded in their own items.
(i) single_time_point (schedule one_time): each stay, admission or patient contributes an input built from ONE fixed window or
time point defined relative to a start event such as ICU or hospital admission (e.g. 'first 24 h of the ICU stay', 'values at
admission'). Different outcomes or horizons from the same fixed window are separate tasks of this design. A sequence model that
reads the fixed window once is single_time_point. When the report fixes the prediction time relative to admission (e.g. 'at
24 h after ICU admission') and its data construction shows that the input is the data up to that time, code
single_time_point (structural) even if the span of every variable is not printed. Missing detail about the evaluation records
does not leave the design unclassified.
(ii) repeated: input windows are formed at several times during the stay and used in the evaluated analysis (sliding, or all
data up to each time), with predictions generated at those times, including when they are summarised to one per-patient value
for evaluation. When the report shows that the evaluated risk predictions were recomputed at several times as new data
arrived (e.g. 'updated hourly', 'updated whenever new data are recorded') this is repeated even if the window form or length
is not stated (record those as not_reported in task.history_start). Windows generated only to augment training while the
evaluation uses one fixed admission-relative window do not make the task repeated. 'Last measurement up to each prediction
time' is repeated.
(iii) end_anchored: the evaluated input can be constructed only with knowledge of the observed END of the stay (death, ICU
discharge or hospital discharge). Write the head as 'end_anchored [<subtype>; end: ICU stay|hospital stay] (explicit|structural): ...'
with one subtype:
  fixed_history: an input window of fixed length placed relative to the end (e.g. the 24 h ending 6 h before death or
  discharge); several end-relative windows are still fixed_history;
  whole_stay: the input covers or summarises the stay from admission (or the start of the data) to its observed end, built
  once per stay (e.g. all measurements during the ICU stay, mean or maximum over the stay, the complete series to discharge or
  death); this requires (a) that it is the input of the evaluated mortality task, not only of pre-training or representation
  learning, (b) that it is built once at the end, not updated at several times during the stay (that is repeated), and (c)
  that it runs to the observed end of the ICU or hospital stay (a fixed cap such as 'up to 336 h' is whole_stay only when the
  report says it covers the stay; otherwise it is a fixed admission-relative window); an input running from admission to a
  point placed a stated lead time before the end (e.g. admission to 6 h before death) is whole_stay, with the lead time stated;
  end_dependent_other: a fixed admission-relative window combined with information known only at or after the end (e.g. total
  length of stay, discharge diagnoses, post-discharge medications; state which), or a last-observation snapshot taken at the
  end (the last value before discharge or death).
Outcome-conditioned placement: when the input of patients who died is placed relative to death and that of survivors by
another rule (random time, admission, sampled reference point), code end_anchored with the subtype of the decedents' window
and write 'outcome-conditioned' in the value; this is not 'other structure'.
(iv) A window given only as 'N hours of data' must be placed (first N hours after admission -> single_time_point; the N hours
before each of several prediction times -> repeated; the N hours before the end -> end_anchored fixed_history). When the
placement remains open, code 'unclassified (missing: placement of the N-hour window)'. 'Last measurement' or 'latest value'
without a stated reference point is 'unclassified (missing: reference point of the last measurement)'; the last value within
the first N hours is single_time_point.
(v) 'unclassified (other structure: <construction>)' with status unclear only for placements none of (i)-(iii) describes: e.g.
a single window at a random time during the stay for every patient (not outcome-conditioned), windows anchored to a calendar
day or to a non-terminal event (e.g. sample collection), or inputs whose construction depends on the outcome in a way other
than end placement.
(vi) When the report does not give the time span or placement of the input at all, 'unclassified (missing: <what is missing>)'
with status unclear (not_reported only when nothing about the design is stated).
(vii) Basis: '(explicit)' when the report states the window and its placement in words, '(structural)' when established only
from the data construction read as a whole; cite the pieces. Do not infer a window from the dataset name or a benchmark alone.
(viii) Task inventory: code every eligible mortality prediction task the report evaluates as its own value (different fixed
windows, input sets, designs or outcomes are different tasks; algorithms on the same input and outcome are one task). Never
drop a clearly classified task because another task of the same report is unclear.
Schedule follows the design: a single_time_point task has schedule one_time; an end_anchored task is one_time unless several
records per stay are evaluated."""

FIELD_DESIGN_V10 = ("Apply the task-unit rule first and keep every eligible mortality task (rule 12a-v10 viii). Code the design under "
    "rule 12a-v10 from the temporal construction of the evaluated input: 'single_time_point (explicit|structural): <window>' ; "
    "'repeated (explicit|structural): <how windows are formed or updated>' ; 'end_anchored [fixed_history|whole_stay|"
    "end_dependent_other; end: ICU stay|hospital stay] (explicit|structural): <placement>' (add 'outcome-conditioned' when decedents "
    "and survivors are placed by different rules). When the time placement of the input is not given, 'unclassified (missing: "
    "<what is missing>)'; when it is given but fits none of the three, 'unclassified (other structure: <construction>)'; both "
    "with status unclear; not_reported only when the design is wholly unstated.")


def general_rules():
    out = []
    for r in R9.general_rules():
        if R9.RULE12A_V9 in r: r = r.replace(R9.RULE12A_V9, RULE12A_V10)
        out.append(r)
    assert any(RULE12A_V10 in r for r in out)
    return out


def field_rules(): return dict(R9.field_rules(), **{'task.design': FIELD_DESIGN_V10})
