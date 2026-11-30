"""Author decisions on the cases of 의견요청25 v3 (2026-11-21; author: '프롬프트.txt는 반영하고 처리' = external review of
v3, kept as screening_ft/adjudication/versions/의견요청25_v3외부검토_v3.txt). The review gives a coding direction for most
of the 59 cases (numbered as in v3, section 5) and one principle for all: the rules stay fixed; when the printed text
does not establish a value, unclear or not_reported is a normal final coding (a finished decision, not an open case);
keep apart (a) a problem the text establishes, (b) a risk the text neither excludes nor establishes, (c) non-reporting.
FT0818: the re-trained MIMIC-III model with 5-fold CV is not an independent external validation; its final rows of
validation.external_detail and use.clinical_stage are re-written under the same direction.
For each case (and the FT0818 rows): Claude writes the final coding from the whole input, the fixed rule and the author's
direction; Codex checks that it follows the direction, the rule and the input (one revision). The direction is the
author's decision: a coding still not accepted keeps the last draft and the checker's objection (how
'author_v3_unconfirmed'), listed for the record. Cases are matched by (report, item); run after any re-coding.
Output: runs/v2/author_v3_applied.jsonl, final_items.jsonl / author_queue.jsonl updated (before: *_before_author_v3.jsonl);
calls runs/v2/author_v3_calls.jsonl. Usage: coding_author_v3.py [--workers N]"""
import collections, concurrent.futures as cf, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_consensus as CS, coding_field_rules as FRM, coding_render as CR, coding_residual as CRS
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'author_v3_calls.jsonl'); FRM._cache = None
PRINCIPLE = """Author's principle for these cases (external review of v3; the rules are not changed): when the printed text
does not establish a value, unclear (the text touches it but does not fix it) or not_reported (the text says nothing
about it) is a normal final coding. Keep apart a problem the text establishes (e.g. input after the prediction time, test
data used in fitting, patient overlap shown), a risk the text neither excludes nor establishes, and non-reporting; never
upgrade the second into the first. Do not establish a unit (patient, stay, admission) from matching counts, resampling or
cohort totals alone. Where tasks, models, cohorts or splits differ, give separate values (named in the value). Keep the
printed details that a category does not capture in the value text."""
# (report, item) -> author's direction (v3 case numbers in brackets)
DIR = {
 ('FT0286', 'processing.post_prediction_information'): "[13] not_reported: 'diagnoses recorded during the current ICU admission' alone does not establish that diagnoses of the whole admission (after the prediction time) were used.",
 ('FT0562', 'processing.post_prediction_information'): "[14] Separate values per task: the 0-hour model is reported 'not done' as far as the text establishes it; the 24-, 48- and 72-hour models are each not_reported unless the text gives evidence for that model.",
 ('FT0009', 'processing.post_prediction_information'): "[15] reported with inconsistency present: the study predicts from the first 48 hours, but the feature description in the interpretation figure uses means over the total stay. Keep both printed statements; do not reinterpret 'total' as 48 hours; code the relation to the established prediction time.",
 ('FT0338', 'processing.post_prediction_information'): "[16] reported (used) unless the input shows that the SOFA score of the nomogram was computed at ICU admission: the nomogram predicts at ICU admission and the SOFA score is described as computed over the first 24 hours after admission.",
 ('FT0019', 'processing.post_prediction_information'): "[17] unclear: whether the labels made from all clinical notes included notes written after the prediction time is not established.",
 ('FT0818', 'validation.split_unit'): "[3] Code each split separately: the patient-level split of the final 3,360-patient ECU cohort is established; the MIMIC-III split unit is coded separately (not established unless printed). Map the 45,000 / 3,360 / fixed 504-test populations to the splits only as printed.",
 ('FT0023', 'validation.split_unit'): "[5] unclear: calling 1,626 samples that mix SMOTE-synthesised and original records 'patients' does not establish a patient-level split.",
 ('FT0570', 'validation.split_unit'): "[6] Separate values: the original training/test split and the internal cross-validation after SMOTE; do not assume they share a unit.",
 ('FT0328', 'processing.fit_scope'): "[7] Keep the actual source printed: SMOTE used real data described as the test set. Preserve this detail in the value even if no category fits it; do not lose it.",
 ('FT0554', 'processing.fit_scope'): "[8] Min-max scaling only for the APRICOT models for which the text gives evidence; do not extend the scope to other models.",
 ('FT1060', 'processing.fit_scope'): "[9] Keep model-internal subsampling and feature-stability bootstrap apart from the preparation of the final inputs; do not count them all as preprocessing.",
 ('FT0264', 'processing.fit_scope'): "[11] Accept the explicit statement that training/test isolation applies to all preprocessing, but say for each processing step whether its own scope is established.",
 ('FT0570', 'processing.fit_scope'): "[12] Distinguish 'applied to the training set' from 'statistics fitted on the training set'; give SMOTE, MICE and standardisation each separately.",
 ('FT0574', 'task.schedule'): "[19] Separate the single prediction at 48 hours from repeated prediction over the whole stay; keep the 12-48 hour sensitivity analysis with its own prediction times and evaluation set-up.",
 ('FT0748', 'task.schedule'): "[20] Dynamic model: repeated prediction every 3 hours. Static comparison models: keep their 24-, 48- and 72-hour evaluation times.",
 ('FT0018', 'predictors.channels'): "[23] Variables such as WBC that the text does not link to the inputs of the mortality prediction are not coded as inputs.",
 ('FT0035', 'task.evaluation_records'): "[26] Equal numbers of patients and records alone do not establish a patient or stay unit.",
 ('FT0035', 'task.training_records'): "[29] Equal numbers of patients and records alone do not establish a patient or stay unit.",
 ('FT0265', 'task.training_records'): "[31] Code repeated predictions and hourly death labels as training records only if the text shows they were the training targets; keep them apart from a mere inference schedule.",
 ('FT0395', 'outcome.event_scope'): "[32] unclear: ICU death vs in-hospital death is not established.",
 ('FT0522', 'outcome.event_scope'): "[33] unclear (place not stated): the place of death is not established.",
 ('FT0748', 'outcome.event_scope'): "[34] icu_death: the definition 'probability that a patient dies inside the ICU at time t' is direct; record the bracketed '(in hospital mortality)' naming as an inconsistency, not as a second outcome.",
 ('FT0256', 'use.clinical_stage'): "[35] external validation: a real-time ICU simulation was run, but the implementation of a clinical tool or interface in use is not established ('outputs to a clinical interface' may be design or simulated behaviour).",
 ('FT0940', 'use.clinical_stage'): "[36] unclear: external validation is claimed but no results are given and it is also described as planned; not counted as a completed external validation.",
 ('FT1123', 'validation.tuning_separation'): "[38] unclear: whether the cross-validation used for variable selection and the one for the final performance estimate were the same split is not established.",
 ('FT0747', 'model.algorithms'): "[39] Only the models this study trained; keep StackNet's internal models, comparison models and results of other studies apart.",
 ('FT0997', 'model.algorithms'): "[40] The surrogate XGBoost is recorded as an explanatory surrogate (trained on the original model's predictions, for explanation), not as an independent mortality-prediction model.",
 ('FT0004', 'reporting.supplement_not_provided'): "[41] Supplementary Table S11 counts as provided if its content is in the input; supplementary figures are checked against the obtained files.",
 ('FT0038', 'validation.patient_overlap'): "[42] not_reported: a division of 134,946 ICU stays does not establish that patient overlap was prevented.",
 ('FT0243', 'validation.external_detail'): "[44] Separate per validation: for Japan, SCRIPT and GOSSIS say whether a separate training/validation was done or the existing model was evaluated directly, as printed.",
 ('FT0403', 'task.risk_set'): "[45] The minimum 4-hour and maximum 30-day stay conditions depend on the future length of stay; the 'Unique Only' exclusion of repeat stays is coded without inferring a time relation.",
 ('FT0516', 'participants.eligibility'): "[49] Keep the admission-record merge condition apart from the patient / stay exclusion criteria.",
 ('FT0533', 'outcome.label_reference'): "[51] unclear unless the death reference time of the hourly decompensation prediction is established.",
 ('FT0919', 'predictors.count'): "[55] Distinguish the 41 original variables / features from the 40 constructed features; read the special-character numbers of Table 1 from the transcribed table.",
 ('FT1024', 'processing.missing_indicator'): "[59] Accept that the static data had no missing values, but keep this apart from an explicit statement that no missing-indicator variables entered the model.",
 ('FT0818', 'validation.external_detail'): "[3, FT0818] The MIMIC-III model was trained anew with 5-fold cross-validation on MIMIC-III; this is not an independent external validation of the developed model, whatever the report calls it.",
 ('FT0818', 'use.clinical_stage'): "[3, FT0818] The MIMIC-III model was trained anew with 5-fold cross-validation on MIMIC-III; this is not an independent external validation of the developed model, whatever the report calls it.",
}
NODIR = "No case-specific direction: settle by the fixed rule under the principle above."
TASK = FRM.HEAD + """
FIXED RULE FOR THIS ITEM
{rule}

{remind}

{principle}

AUTHOR'S DIRECTION FOR THIS CASE
{direction}

TASK: write the final coding of this item for this report, following the author's direction, the fixed rule and the
coding rules, from the whole input. Cite only IDs of the input; quote only text printed in the cited IDs.

CODINGS SO FAR AND OBJECTIONS
{codings}
{problems}

INPUT OF THE REPORT
{input}"""
CHK = FRM.HEAD + """
FIXED RULE FOR THIS ITEM
{rule}

{principle}

AUTHOR'S DIRECTION FOR THIS CASE
{direction}

TASK: answer ok only if the coding below follows the author's direction and the rule, states nothing the input does not
support (quotes printed in the cited IDs) and misses nothing the input clearly states. Otherwise problem, in one sentence.

CODING
{final}

INPUT OF THE REPORT
{input}"""


def write(q, rule, direction):
    inp = CR.render(q['paper_id']); T = FRM.texts(q['paper_id']); kw = dict(FRM.kw(q['item']), rule=rule)
    cod = '\n'.join(f"{k}: {CS.show(v)}" for k, v in (('Claude', q.get('claude')), ('Codex', q.get('codex')), ('current final', q.get('final'))) if v)
    pr = CRS.problems(q) if q.get('field_decide') or q.get('field_apply') else ''
    sch = RUN.schema(q['group'])['properties']['items']['items']; tag = f"{q['paper_id']}@authv3-{q['item']}"
    last = None
    for rnd in ('', '-rev'):
        fin = FRM.ask('claude', TASK.format(remind=CRS.REMIND, principle=PRINCIPLE, direction=direction, codings=cod or '(none)', problems=pr, input=inp, **kw), sch, tag + rnd)
        if not fin: return dict(outcome='write failed')
        fin['item'] = q['item']
        bad = [i for i in fin['evidence_ids'] if i not in T]
        if bad: fin['evidence_ids'] = [i for i in fin['evidence_ids'] if i in T]; fin['invalid_evidence_ids'] = bad
        c = FRM.ask('codex', CHK.format(principle=PRINCIPLE, direction=direction, final=CS.show(fin), input=inp, **kw), FRM.CHECK, tag + rnd + '-check')
        if not c: return dict(outcome='check failed', final=fin)
        if c['verdict'] == 'ok': return dict(outcome='author_v3', final=fin)
        pr += f"\n- a checker found a problem in an earlier draft ({CS.show(fin)}): {c['problem']}"; last = (fin, c['problem'])
    return dict(outcome='author_v3_unconfirmed', final=last[0], objection=last[1])


def main():
    w = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 8
    for n in ('final_items', 'author_queue'):
        b = os.path.join(OUT, f'{n}_before_author_v3.jsonl')
        if not os.path.exists(b): shutil.copy(os.path.join(OUT, n + '.jsonl'), b)
    rows = [json.loads(l) for l in open(os.path.join(OUT, 'final_items_before_author_v3.jsonl'))]; R = {(r['paper_id'], r['item']): r for r in rows}
    aq = [json.loads(l) for l in open(os.path.join(OUT, 'author_queue_before_author_v3.jsonl'))]
    rules = json.load(open(os.path.join(OUT, 'field_rules_decided.json')))['rules']
    keys = list(dict.fromkeys([(x['paper_id'], x['item']) for x in aq] + list(DIR)))
    Q = [R[k] for k in keys if k in R]
    with cf.ThreadPoolExecutor(w) as ex:
        res = list(ex.map(lambda q: write(q, rules.get(q['item']) or '(no field rule: the item definition and the general rules apply)',
                                          DIR.get((q['paper_id'], q['item']), NODIR)), Q))
    log, left = [], []
    for q, o in zip(Q, res):
        k = (q['paper_id'], q['item'])
        if o.get('final'):
            R[k]['final_before_author_v3'] = R[k]['final']; R[k]['final'] = o['final']; R[k]['how'] = o['outcome']
        else: left.append(dict(q, author_v3=o))
        log.append(dict(paper_id=k[0], item=k[1], direction=DIR.get(k, NODIR), **o))
    for name, data in (('final_items', rows), ('author_queue', left), ('author_v3_applied', log)):
        with open(os.path.join(OUT, name + '.jsonl'), 'w') as f:
            for x in data: f.write(json.dumps(x, ensure_ascii=False) + '\n')
    print('author v3', dict(collections.Counter(x['outcome'] for x in log)), 'left', len(left), 'final open', sum(1 for r in rows if r['final'] is None), flush=True)


if __name__ == '__main__':
    main()
