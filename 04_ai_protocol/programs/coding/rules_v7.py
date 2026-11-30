"""Coding rule clarification v7 (author decision 2026-11-25 on 의견요청25 v7; review text kept as
screening_ft/adjudication/versions/의견요청25_v7외부검토_v7.txt). Rule 12a (v6) is kept and clarified on one point: separate
performance reports at several fixed times do not by themselves make separate single_time_point tasks; the model's actual
prediction-generation structure decides. Other v6 rules unchanged.
v8 (author decision 2026-11-25 on 의견요청25 v8; review kept as versions/의견요청25_v8외부검토_v8.txt): task.design records the
prediction-generation structure; how the predictions were evaluated is recorded in task.evaluation_records. Item (iii) is
revised: a model that generates repeated predictions but is evaluated on one per-patient summary is repeated (generation), with
the summary evaluation in task.evaluation_records."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rules_v6 as R6

RULE12A_V7 = """12a-v7 (clarification of 12a). The model's prediction-generation structure decides the design, not the way
performance is tabulated. (i) One model that updates the risk over the stay (hourly, daily, at events, sliding window) and is
evaluated at several times (e.g. AUROC at 24, 48, 72 h) or over all times is repeated (with time-specific evaluation): the
time-specific tables do not turn it into separate single_time_point tasks. (ii) Separate prediction tasks built for different
fixed input windows or times (a separate model, or a separately constructed dataset with one input window each, evaluated
on its own) are separate single_time_point tasks. (iii) A score computed repeatedly in operation but evaluated as one
per-patient summary (e.g. maximum) is not single_time_point: design unclassified unless repeated evaluation is shown; the
operational repetition belongs to task.schedule. (iv) Within one report, a task that is unclassified does not remove the
design of another task: code each task on its own. When the report does not show whether one model or separate models /
datasets serve the different times, code unclassified (status unclear) for those tasks."""


RULE12A_V8_III = """12a-v8 (replaces item (iii) of 12a-v7). task.design records how the model generates predictions; how they were
evaluated belongs to task.evaluation_records. A model that generates mortality risks repeatedly over the stay (hourly, at
events, continuously updated) is repeated even when performance is computed on one per-patient summary (e.g. the maximum
score, the last score, any alert): record that summary evaluation in task.evaluation_records ('one per patient: maximum of
repeated predictions', etc.). Only a score computed once per stay is single_time_point. When the report does not show
whether predictions are generated repeatedly, code unclassified (status unclear)."""

FIELD_DESIGN_V8 = ("Apply the existing task-unit rule first: different prediction times or histories make separate tasks. task.design "
    "records the prediction-generation structure (general rules 12a, 12a-v7 (i), (ii), (iv), (v) and 12a-v8). Code single_time_point "
    "under 12a. Code repeated when one model generates mortality predictions repeatedly over the stay, whether they are evaluated "
    "at each time, at selected times, or as one per-patient summary (the evaluation goes to task.evaluation_records); multiple "
    "input observations or internal time steps that do not produce mortality outputs do not establish this. Code end_anchored "
    "only when records are stated to be placed relative to the end of the stay, death or discharge. Where the generation "
    "structure is unresolved, code unclassified with status unclear; use not_reported when the design is wholly unstated.")


def general_rules():
    return [r + '\n' + RULE12A_V7 + '\n' + RULE12A_V8_III if r == R6.RULE12_V6 else r for r in R6.general_rules()]


def field_rules(): return dict(R6.field_rules(), **{'task.design': FIELD_DESIGN_V8})
