"""Coding rule revision v6 (author decision 2026-11-24 on 의견요청25 v6; review text kept as
screening_ft/adjudication/versions/의견요청25_v6외부검토_v6.txt). Reading A' accepted with three corrections:
(1) single_time_point is judged from the whole report's data construction, model and evaluation: one task on a fixed
admission-relative input time point or window producing one mortality risk per evaluated unit at that time; the words
'one record per stay' are not required, and neither the absence of reported repetition nor one output node is enough;
(2) the end of the input window is not automatically the prediction time: a printed prediction time and one constructed
from the window end are recorded apart; (3) an admission-relative window does not make admission the record clock time.
Prediction design, prediction schedule, records per stay and record clock time are separate facts.
Reading A (v4) is superseded for these items; Reading B is kept. The original rule texts (items/ehr_items_v2.json,
runs/v2/field_rules_decided.json) are not edited: this module gives the v6 general rules and the revised field rules used
from now on (general rule 12 replaced by 12a-12e; field rules of the seven structure items replaced)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN

RULE12_V6 = """12 (v6). Prediction structure and data unit are separate facts.
12a Design and schedule. A task is single_time_point with schedule one_time when the whole report (data construction,
model and evaluation descriptions read together) shows one prediction task built on a fixed admission-relative input time
point or window (e.g. 'first 24 hours of ICU admission', 'at admission', 'worst values on day 1') that produces one
mortality risk, probability or class for each evaluated unit (stay, admission or patient) at that time, with performance
computed on those units. The words 'one record per ICU stay' are not required. The absence of reported repeated
prediction alone does not establish it, and neither does a single output node (the same model can be run at several
times): the construction of the evaluated task must be shown. Distinguish by each task's actual structure: repeated
prediction evaluated within a task (repeated); separate evaluations at different fixed times (separate tasks, each judged
on its own); records placed relative to death or discharge (end_anchored); scores updated over time but summarised to one
per-patient value such as the maximum (not single_time_point; unclassified unless repeated evaluation is shown). When the
input window is given but the evaluated structure is not shown, code unclassified (status unclear).
12b Prediction time. The end of the input window is the end of the information used, not automatically the prediction
time. A printed prediction time is recorded as printed (e.g. 'at 24 h after ICU admission (printed)'). When the time is
fixed only by the data construction of a single_time_point task under 12a, record it as '<time> (constructed from the end
of the input window; not printed)' with kind judged, status reported. Whole-stay inputs or inputs ending at discharge do
not give a prospective prediction time: not_reported or unclear as the text allows.
12c Records per stay (training and evaluation records) and patient overlap are data-unit facts. One record per stay or
admission is coded only when the report states it or its construction shows it (e.g. one input sequence or matrix per
stay with one label each; a split of stays with one row each). A single_time_point design does not by itself establish
one record per stay; matching counts or cohort totals alone do not establish a unit. For evaluation records of a
single_time_point task give 'one per evaluated unit at the fixed time (by design)', naming the unit (stay, admission,
patient) only as the report names the evaluated unit; whether one patient's several stays appear is coded only from the
report.
12d Record clock time. The time origin (task.time_origin, e.g. ICU admission) is not the clock time of the records. An
admission-relative input window does not by itself make admission the record clock time. Code admission as what fixes the
record clock time only when the report states, or its construction shows (12c), that each training or evaluation record
is placed at a time counted from admission; otherwise not_reported, with the window in the rationale.
12e A well-known public research database named by the report (MIMIC-II/III/IV, eICU-CRD, HiRID, AmsterdamUMCdb, SICdb,
PIC, Zigong) is classified public_database (kind judged) without a further statement; an institutional or unnamed source
needs the report's words."""

FIELD_V6 = {
    'task.design': "Apply the existing task-unit rule first: different prediction times or histories make separate tasks. Code single_time_point under general rule 12a (stated, or shown by the whole report's construction, model and evaluation; one record per stay is not required). Code repeated only when several mortality predictions per stay are evaluated within that task; multiple input observations, operational time steps or outputs pooled into one stay-level maximum do not establish this. Code end_anchored only when records are stated to be placed relative to the end of the stay, death or discharge; input coverage, discharge features, outcome reference points and the end of another clinical condition do not establish that placement. Where the evaluated structure is unresolved, code unclassified with status unclear; use not_reported when the design is wholly unstated.",
    'task.schedule': "Code one_time (status reported, kind judged) when the report says predictions are made once per stay or patient, or when the task is single_time_point under general rule 12a; cite the construction. fixed_repeated, event_triggered and selected_landmarks need printed intervals, triggers or times. A count or split of patients or stays, a restriction to one stay per patient, a single output node or a generic algorithm description does not by itself establish one_time. When the schedule is not shown, status is not_reported (unclear when the text addresses it ambiguously). Schedule is a property of the task: a dataset on which the same named task is evaluated takes that task's value unless its records are built differently.",
    'task.prediction_time': "Record stated output occasions or schedules wherever they appear, including event-triggered outputs and study claims that a score is determined at a specified occasion; preserve evaluation landmarks and end-relative lead times without declaring the earliest evaluated time the first output. Under general rule 12b mark each value as printed or constructed: a printed time as printed; for a single_time_point task under 12a whose time is fixed only by the data construction, '<time> (constructed from the end of the input window; not printed)'. Input windows, measurement times, follow-up and cohort lengths alone, without a single_time_point task under 12a, give not_reported; use unclear when output timing is addressed but cannot be fixed. Assess input availability and contradictions separately.",
    'task.record_clock_time': "Code the clock-setting category only from statements or constructions linked to the sampled training or evaluation records (general rules 12c, 12d); predictor timing, the time origin and an admission-relative input window alone do not establish it. Explicit sampling at every timestep establishes 'every available time point', and selection tied to death or discharge establishes 'the end of the stay'; admission is the anchor only when records are stated or shown to be placed at a time counted from admission. When the category is established, status is reported despite missing finer details; when only related timing is given, status is not_reported with that timing in the rationale.",
    'task.training_records': "Code training records from statements defining the training examples or from a construction that shows their mapping to stays (general rule 12c). A single_time_point design, counts, split units, input histories and evaluation times alone do not establish one record per stay: when only related facts are given, use not_reported; use unclear when the training-record construction itself is stated ambiguously. When the record mapping is established, use reported and enter any unstated timing separately as not_reported. For graph classification, use the entity represented by the classified node, as established by the described graph construction.",
    'task.evaluation_records': "For single_time_point tasks under general rule 12a give 'one per evaluated unit at the fixed time (by design)', kind judged, naming the unit only as the report names the evaluated unit (12c); apply this separately to each task. Otherwise extract only the evaluation-record selection established by the text or by record construction explicitly linked to performance evaluation; patient counts, split or bootstrap units, input history and prediction schedule alone do not establish records scored per stay. Timestep-level evaluation does not by itself establish that every prediction was pooled. When the core selection is established, use reported and enter unstated timing or detail as not_reported. When only related information is given, use not_reported; use unclear when the text addresses evaluation-record selection but leaves it ambiguous.",
    'task.history_start': "Apply the evidence, linking, status and task rules to the history actually used; for a single_time_point task under general rule 12a the history is the admission-relative input window (start = that admission). Apply a collection boundary only to inputs stated to use that collection. Historical feature meanings, individual predictor timestamps, score-application times and prediction clocks do not establish a history start; unwindowed static background features need no separate entry. Use not_reported when only related facts are given. If an admission boundary is stated but ICU versus hospital admission remains unresolved, use unclear with value 'not stated' and quote the wording. Retain different starts for temporal input streams; when one is established, record other unspecified temporal-stream starts as not_reported details. Use 'a fixed time before the prediction time' only when the duration is linked to that prediction; derive durations from printed windows with formulas. Different histories make different tasks, including when implemented as model variants.",
}


def general_rules():
    """v2 general rules with rule 12 replaced by RULE12_V6."""
    out = []
    for r in RUN.ITEMS['general_rules']:
        out.append(RULE12_V6 if r.startswith('Established by data construction') else r)
    assert RULE12_V6 in out
    return out


def field_rules():
    r = json.load(open(os.path.join(RUN.OUT, 'field_rules_decided.json')))['rules']
    return dict(r, **FIELD_V6)
