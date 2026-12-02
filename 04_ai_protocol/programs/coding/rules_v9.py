"""Coding rule revision v9 (author decision 2026-12-02; author text kept as
screening_ft/adjudication/versions/프롬프트_v9_미분류재검토.txt (root copy 프롬프트/프롬프트_20261202.txt)).
The three prediction designs are defined by the temporal construction of the INPUT samples used in the actual analysis and
evaluation (where on the time axis of the stay each input window is placed and how it is formed), not by the number of
model outputs, the mortality outcome or horizon, the model architecture, or the detail of the evaluation records.
Rule 12a (v6) and its clarifications 12a-v7 / 12a-v8 are replaced for the DESIGN question by 12a-v9 below; 12b-12e (prediction
time, records per stay, record clock time, databases) are unchanged, and evaluation / training records stay separate items.
An unclassified design names its cause: 'missing: ...' (the report does not give the time placement of the input) or
'other structure: ...' (the placement is given but fits none of the three designs)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rules_v6 as R6

RULE12A_V9 = """12a-v9 Design (author decision 2026-12-02; replaces the design criteria of 12a, 12a-v7 and 12a-v8). The prediction design
is classified by the temporal construction of the input samples used in the actual analysis and evaluation: where on the time
axis of the stay each input window is placed and how it is formed. The mortality outcome and its horizon, the number of model
outputs, the model architecture and the details of the evaluation records do not decide the design; they are coded in their
own items (task.prediction_time, task.evaluation_records, task.training_records, outcome items).
(i) single_time_point (schedule one_time): each stay, admission or patient contributes an input built from ONE fixed window or
time point defined relative to a start event such as ICU or hospital admission (e.g. 'first 24 h of the ICU stay', 'values at
admission', 'worst values on day 1'). Different outcomes or horizons (death within 24 h, within 48 h, in hospital) predicted
from the same fixed window are separate tasks of this design. A sequence model (LSTM, GRU, Transformer, temporal CNN) that
reads the fixed window once is single_time_point: a longitudinal input is not a moving window. The words 'one prediction
per stay' or 'one record per stay' are NOT required, and missing detail about the evaluation records does not leave the
design unclassified (record that detail as not_reported in task.evaluation_records).
(ii) repeated: input windows are formed at several times during the stay and used in the evaluated analysis: a sliding window
(e.g. the preceding 24 h at every hour) or an expanding window (all data since admission up to each time), with mortality
predictions generated at those times, including when the repeated predictions are summarised to one per-patient value for
evaluation (record that in task.evaluation_records). Windows generated at several times only to augment TRAINING while the
evaluation uses one fixed admission-relative window per stay do not make the task repeated: classify by the evaluated input
and record the training construction in task.training_records. One model evaluated at several times over the stay is
repeated; separate models or datasets built for different fixed windows are separate single_time_point tasks.
(iii) end_anchored: the input window is placed relative to the END of the stay (death, ICU or hospital discharge), e.g. data
ending 12 h before death or discharge; several end-relative windows are still end_anchored.
(iv) A window given only as 'N hours of data' must be placed: the first N hours after admission (fixed -> single_time_point),
the N hours before each of several prediction times (moving -> repeated), or the N hours before the end (end_anchored).
Decide from the whole report (cohort and extraction description, feature tables, pipeline figures, label definitions).
When the placement remains open, code 'unclassified (missing: placement of the N-hour window)' with status unclear.
(v) Inputs that cover the whole stay or run to discharge or death without an end-relative placement (e.g. 'all measurements
during the ICU stay', 'last measurement', mean over the stay) are not a fixed admission-relative window and not an
end-relative one: code 'unclassified (other structure: whole-stay input)' with status unclear. Code other placements that
none of (i)-(iii) describes the same way ('unclassified (other structure: <what the input construction is>)').
(vi) When the report does not give the time span or placement of the input at all, code 'unclassified (missing: <what is
missing, e.g. time span of the input variables>)' with status unclear (not_reported only when nothing about the design is
stated).
(vii) Basis: write '(explicit)' after the category head when the report states the window and its placement in words, and
'(structural)' when the placement is established only from the data construction read as a whole (e.g. extraction steps,
feature tables, the stated cohort start plus a fixed feature period); cite the pieces either way. Do not infer a fixed window
from the dataset name, the benchmark alone or from what similar studies usually do: a named benchmark task counts only when
the report states or cites its window (e.g. 'the in-hospital mortality task of the MIMIC-III benchmark, using the first 48 h').
Schedule follows the design: a single_time_point task has schedule one_time."""

FIELD_DESIGN_V9 = ("Apply the existing task-unit rule first: different fixed input windows or different outcomes/horizons make separate "
    "tasks. Code the design under general rule 12a-v9 from the temporal construction of the evaluated input samples: "
    "'single_time_point (explicit|structural): <window, quoted>' for one fixed admission-relative window or time point per stay; "
    "'repeated (explicit|structural): <how windows are formed>' for sliding or expanding windows at several times in the "
    "evaluated analysis; 'end_anchored (explicit|structural): <placement>' for windows placed relative to death or discharge. "
    "Outcome horizon, number of outputs, model type and evaluation-record detail do not decide the design. When the time "
    "placement of the input is not given, 'unclassified (missing: <what is missing>)' with status unclear; when it is given but "
    "fits none of the three, 'unclassified (other structure: <construction>)' with status unclear; not_reported only when the "
    "design is wholly unstated.")


def general_rules():
    """v6 general rules with the 12a paragraph of rule 12 replaced by 12a-v9 (12b-12e unchanged)."""
    out = []
    for r in R6.general_rules():
        if r == R6.RULE12_V6:
            a = r.index('12a Design and schedule.'); b = r.index('12b Prediction time.')
            r = r[:a] + RULE12A_V9 + '\n' + r[b:]
        out.append(r)
    assert any(RULE12A_V9 in r for r in out)
    return out


def field_rules(): return dict(R6.field_rules(), **{'task.design': FIELD_DESIGN_V9})
