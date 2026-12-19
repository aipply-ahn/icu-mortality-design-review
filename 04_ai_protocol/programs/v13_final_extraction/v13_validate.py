"""Validation steps 4-5 of the rule-v13 fact-extraction pipeline (user approval 2026-12-14; external review archived as
screening_ft/adjudication/versions/프롬프트_v32_검증승인_20261214.txt).

Aim: not agreement between two AI systems, but whether facts read from the report are correct and whether the design and the
aggregated values follow from them mechanically. Manuscript numbers stay V0 until the whole data set is final.

Samples (sample.json, drawn once with a fixed seed before any call; never redrawn):
  step 4  the 45 studies of the v12 trial (68 temporal disagreement cases, incl. FT1266)
  step 5  30 previously agreed studies not used for the rule revisions, stratified by the existing design:
          start-anchored 8, within-stay 8, end-anchored 8 (each 2 multi-design + 3 multi-task + 3 single-task when available),
          unclassified 6 (3 without and 3 with a classified task). Every coded task of a sampled study is validated.
Stages per step (one call per study and model; claude-opus-5-5 and gpt-6.2-sol, effort high):
  extract    blind: rule v13 documentation, the coded task list (ID and label only), the labels of the study's coded values
             and eligible AUROC rows, the whole report. No earlier judgment, no other model's answer. The model fills one v13
             record per task evaluation (extract_schema_v13.json) and assigns each label to its task. No design is asked.
  audit      both models again, each with both extractions shown as READER X / READER Y (order fixed by hash): check every
             field against the report, list each field that is wrong with its error type, and give the reference records.
  reconcile  tasks whose two reference records still give different key facts: each model sees both references and decides
             again; still different -> author (판독요청_v13검증_<date>.html).
  compare    (no calls) mechanical checks, extraction accuracy per model, design by code from the reference records,
             comparison with the earlier coding (V1, before AI resolution), the v12 trial, the author decisions and the AUROC
             linkage of the pipeline (V0 and V1), error types: fact extraction, classification rule, data linkage.
Logs (append only): coding_v1/v13_validation/calls.jsonl; per-stage results are rebuilt from it.
Usage: CODING_ITEMS=v2 python -I v13_validate.py sample | extract STEP | audit STEP | reconcile STEP | compare STEP  [--workers N] [FT...]"""
import collections, concurrent.futures as cf, copy, datetime, hashlib, json, os, random, re, subprocess, sys, threading
os.environ['NUMBERS621_NO_RESOLVE'] = '1'          # earlier coding = before the AI resolution of 2026-12-13
os.environ.setdefault('CODING_ITEMS', 'v2')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import differ_resolve as D
import schema_design_v13 as SD, design_rules_v12 as DR, supp_design_v13_math as X, supp_design_v12_content as V, v12_trial as VT
M, RUN, CR = D.M, D.RUN, D.CR

OUT = os.path.join(M.CV, 'v13_validation'); os.makedirs(os.path.join(OUT, 'raw'), exist_ok=True); RUN.RAW = os.path.join(OUT, 'raw')
STEP7 = len(sys.argv) > 2 and sys.argv[1] in ('extract', 'audit', 'reconcile', 'adjudicate', 'compare') and sys.argv[2] == '7'
# step 7 (all 621 included studies, rules frozen in freeze_step7.txt) logs to its own file so steps 4-5 stay reproducible
CALLS = os.path.join(OUT, 'calls_step7.jsonl' if STEP7 or os.environ.get('V13_STEP') == '7' else 'calls.jsonl'); SAMPLE = os.path.join(OUT, 'sample.json')
MODELS = {'claude': dict(model='claude-opus-5-5', effort='high'), 'codex': dict(model='gpt-6.2-sol', effort='high')}
RUN.SCREENERS.update({w: dict(v) for w, v in MODELS.items()})
LOCK = threading.Lock(); NOW = lambda: datetime.datetime.now().isoformat(timespec='seconds')
SEED = 20261214
_REND = {}


def render(f):
    if f not in _REND: _REND[f] = CR.render(f)
    return _REND[f]


# ================================================================== sample
def study_info(f):
    T = M.ALLT[f]
    des = sorted({x['design'] for x in T if x['design']})
    return dict(n_tasks=len(T), designs=des, n_unclassified=sum(1 for x in T if not x['design']))


def excluded():
    ex = {}
    for c in json.load(open(D.CASES))['cases']: ex.setdefault(c['paper_id'], 'disagreement case (differ_resolve)')
    for c in json.load(open(os.path.join(M.CV, 'v12_trial', 'results.json')))['cases']: ex[c['paper_id']] = 'v12 trial (step 4)'
    vd = os.path.join(M.ROOT, 'results/derived/search_v3/screening_ft/adjudication/versions')
    for fn in sorted(os.listdir(vd)):
        if re.search(r'2026121[0-4]', fn):
            for f in set(re.findall(r'FT\d{4}', open(os.path.join(vd, fn), errors='ignore').read())): ex.setdefault(f, f'named in rule review material ({fn})')
    rv = os.path.join(M.ROOT, 'results/derived/hp_reviews/v26_rules')
    for dp, _, fs in os.walk(rv):
        for fn in fs:
            if fn.endswith(('.md', '.json', '.jsonl', '.txt')):
                for f in set(re.findall(r'FT\d{4}', open(os.path.join(dp, fn), errors='ignore').read())): ex.setdefault(f, 'named in the four-AI rule review')
    for f in M.STUDIES:
        o = M.BY[f].get('task.design') or {}
        if any('differ' in (t['value'] or '').lower() for t in o.get('task_values') or []): ex.setdefault(f, 'task design coded as coders differ')
    return ex


def sample():
    if os.path.exists(SAMPLE): sys.exit(f'{SAMPLE} exists; the sample is drawn once and never redrawn')
    step4 = sorted({c['paper_id'] for c in json.load(open(os.path.join(M.CV, 'v12_trial', 'results.json')))['cases']})
    ex = excluded(); rnd = random.Random(SEED)
    info = {f: study_info(f) for f in M.STUDIES}
    elig = sorted(f for f in M.STUDIES if f not in ex)
    taken, strata, pools = set(), {}, {}
    def draw(pool, n, label):
        pool = sorted(set(pool) - taken); pools[label] = len(pool)
        got = rnd.sample(pool, min(n, len(pool))); taken.update(got); return got
    for d in ('end_anchored', 'repeated', 'single_time_point'):
        has = [f for f in elig if d in info[f]['designs']]
        md = draw([f for f in has if len(info[f]['designs']) > 1], 2, f'{d}: multi-design')
        mt = draw([f for f in has if len(info[f]['designs']) == 1 and info[f]['n_tasks'] > 1], 3, f'{d}: multi-task')
        st_ = draw([f for f in has if info[f]['n_tasks'] == 1], 3, f'{d}: single-task')
        got = md + mt + st_
        if len(got) < 8: got += draw(has, 8 - len(got), f'{d}: fill')
        strata[d] = got
    none = draw([f for f in elig if not info[f]['designs']], 3, 'unclassified: no classified task')
    mixed = draw([f for f in elig if info[f]['designs'] and info[f]['n_unclassified']], 3, 'unclassified: classified and unclassified tasks')
    strata['unclassified'] = none + mixed
    step5 = sorted(f for v in strata.values() for f in v)
    json.dump(dict(date=NOW(), seed=SEED, step4=step4, step5=step5, step5_strata=strata, pool_sizes=pools, n_eligible=len(elig),
                   excluded=ex, info={f: info[f] for f in step4 + step5}), open(SAMPLE, 'w'), ensure_ascii=False, indent=1)
    print('step4', len(step4), '| step5', len(step5), {k: len(v) for k, v in strata.items()}, '| eligible pool', len(elig), '| excluded', len(ex))
    for k, v in strata.items(): print(k, [(f, info[f]['n_tasks'], info[f]['designs']) for f in v])


def studies(step):
    S = json.load(open(SAMPLE)); fs = sorted(M.ALLT) if step == '7' else S['step4'] if step == '4' else S['step5']
    only = [a for a in sys.argv[3:] if a.startswith('FT')]
    return [f for f in fs if not only or f in only]


# ================================================================== study material: tasks, labels, AUROC rows
def tasks(f):
    """Coded tasks of the earlier coding: ID and label only (no design)."""
    tv = (M.BY[f].get('task.design') or {}).get('task_values') or []
    assert len(tv) == len(M.ALLT[f]), f
    return [dict(task_id=x['tid'], label=(t.get('unit') or '').strip() or '(no label)') for x, t in zip(M.ALLT[f], tv)]


TEMP_ITEMS = ('task.prediction_time', 'task.history', 'task.risk_set', 'task.later_event_selection', 'task.evaluation_records', 'task.training_records',
              'task.end_gap', 'task.record_clock_time', 'task.schedule', 'outcome.event_scope')
_ROWS = None


_ROWS_LOCK = __import__('threading').Lock()


def auroc_rows():
    """Eligible AUROC rows of Figure 4 (ladder621.rows_ok, V1 dedup) as {study: [(idx, row)]}."""
    global _ROWS
    with _ROWS_LOCK:  # built once under a lock: worker threads used to fill the shared dict twice (duplicate R ids)
        if _ROWS is None:
            import ladder621
            rows = collections.defaultdict(list)
            for i, x, fam, v in ladder621.rows_ok(): rows[x['paper_id']].append((i, x))
            _ROWS = rows
    return _ROWS


def labels(f):
    """Labels to assign: L* = distinct labels of the study's coded values of the temporal items; R<idx> = eligible AUROC rows."""
    seen, out = {}, []
    for o in M.A:
        if o['paper_id'] != f or o['item'] not in TEMP_ITEMS: continue
        for t in (o.get('task_values') or []) + (o.get('values') or []):
            u = (t.get('unit') or '').strip()
            if u and u not in seen: seen[u] = f'L{len(seen) + 1:02d}'; out.append(dict(label_id=seen[u], kind='coded value label', label=u))
    for i, x in auroc_rows().get(f, []):
        out.append(dict(label_id=f'R{i}', kind='AUROC row', label=x['task'], model=x['model'], auroc=x['estimate'] or x['value'], location=x['evidence_id'],
                        split=x['dataset_or_split']))
    return out


def fmt_material(f):
    T = tasks(f); L = labels(f)
    s = 'CODED TASKS (earlier coding; ID and label only)\n' + '\n'.join(f"  {t['task_id']} | {t['label']}" for t in T) + '\n\nLABELS TO ASSIGN\n'
    for l in L:
        if l['kind'] == 'AUROC row': s += f"  {l['label_id']} | AUROC row | task label: {l['label']} | model: {l['model']} | AUROC {l['auroc']} | location {l['location']} | {l['split']}\n"
        else: s += f"  {l['label_id']} | coded value label | {l['label']}\n"
    s = s if L else s + '  (none)\n'
    return s + benchmark_block(f)


BENCH = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'benchmark_protocols.json')))['benchmarks']


def benchmark_block(f):
    """Confirmed public benchmark protocols (R05) named in the report; empty when none is named."""
    txt = render(f); hit = [b for b in BENCH if re.search(b['pattern'], txt, re.I | re.S)]
    if not hit: return ''
    return '\nBENCHMARK PROTOCOLS NAMED IN THE REPORT (R05 protocol-documented; apply when the report uses the benchmark without change)\n' + \
        ''.join(f"- {b['name']}: {b['scope']} Source: {b['source']}\n" for b in hit)


# ================================================================== v13 documentation for the prompt
def plain(s): return VT.plain(s).replace('\\le ', '<= ').replace('\\leq', '<=').replace('\\ge ', '>= ').replace('\\max', 'max').replace('\\{', '{').replace('\\}', '}') \
    .replace('\\in', 'in').replace('\\mathbf{1}', '1').replace('\\ell', 'l').replace('\\mathcal{W}', 'W').replace('\\mathcal{C}', 'C').replace('\\tau', 'tau') \
    .replace('\\delta', 'delta').replace('\\lfloor', 'floor(').replace('\\rfloor', ')').replace('\\subseteq', 'subset of').replace('\\cdot', '*').replace('\\ldots', '...').replace('\\,', ' ')


DOC_FIELDS = open(os.path.join(HERE, 'SCHEMA_v13.md')).read().split('## Fields', 1)[1].split('## From the record', 1)[0].strip()


def v13_block():
    L = ['RULE v13 OF THE REVIEW: TEMPORAL STRUCTURE OF AN EVALUATED TASK', '', 'NOTATION AND FORMAL DEFINITIONS']
    for a, b in X.MATH: L.append(f'- {plain(a)}: {plain(b)}')
    L += ['', 'SIX REPRESENTATIVE STRUCTURES (for orientation; you record operations, not these labels)']
    for r in X.REP: L.append('- ' + ' | '.join(plain(str(x)) for x in r))
    L += ['', 'RULES R01-R19']
    for r, t, _ in V.RULES: L.append(f'- {r}: {plain(t)}')
    L += ['', 'FACT FIELDS F01-F14 (supplementary table)']
    for r in X.FIELDS: L.append('- ' + ' | '.join(plain(str(x)) for x in r))
    L += ['', 'SCHEMA KEYS AND ALLOWED VALUES', DOC_FIELDS]
    return '\n'.join(L) + '\n'


EXAMPLES = """HOW COMMON PHRASES ARE RECORDED (examples, not facts of this report)
- "data of the first 24 h of the ICU stay, one prediction per stay": F03 fixed_offset, anchor S, offset 24; window start {S, 0}, end {S, 24};
  F08b all; F04 reported_prediction_time only if a time of prediction is printed.
- "values at ICU admission": F03 fixed_offset, anchor S, offset 0; window {S, 0} to {S, 0} (or the stated pre-admission range, e.g. {S, -24} to {S, 0}).
- "models for 6, 12 and 24 h, trained and evaluated separately": one task or evaluation per landmark, each fixed_offset from S; independent_experiments true.
- "hourly predictions over the stay using all data so far": F03 periodic_update, anchor S, offset (first prediction), interval 1; window {S, 0} to {t, 0};
  F08b all if every prediction is evaluated, coverage_not_stated if updates are evaluated but which ones is not stated, unknown if not stated at all.
- "a random time during the stay, 4-h window": F03 random_sampling, sampling_range from {S, 0} to {T, 0}; window {t, -4} to {t, 0}.
- "the last 24 h before death or discharge": F03 fixed_offset, anchor T, offset 0; window {T, -24} to {T, 0}.
- "data up to 12 h before discharge": F03 fixed_offset, anchor T, offset -12; window {S, 0} to {T, -12}.
- "the last midnight at least 12 h before discharge": F03 fixed_clock, anchor T, offset -12, clock_time 00:00, clock_period_hours 24.
- "whole stay up to discharge, one vector per stay": F03 whole_period; window {S, 0} to {T, 0}.
- decedents placed before death, survivors at a random time: F03 outcome_conditioned {applies: yes, decedents: ..., survivors: ...}.
- "patients with ICU stay >= 48 h" when predicting at 24 h: F11 {quantity icu_los, operator >=, value_hours 48, anchor S, scope ...}.
- length of stay, discharge diagnoses or a last value used as input: F12 end_dependent_inputs with availability at_end / after_end / unknown.
- maximum predicted risk over the stay as the patient score: F09 max (a 'last prediction' choice is an F08b selection, not F09).
- F12 post_prediction_processing lists only processing of the inputs that uses values from after the record time (e.g. imputation
  with later values, normalization or smoothing over the whole stay). A sampling range, an eligibility condition or an outcome
  window is not processing: record it in F03 / F07, F11 or F10.
- F12 concerns what the evaluated record contains at its record time. Later data used only to fit the model (labels or targets
  built from whole-stay codes, smoothing or EM over training trajectories, a topic model fitted on the whole corpus) is not an
  input of the evaluated record: leave it out of F12 and say so in the note. Inputs of the evaluated record whose timing is not
  stated are 'unknown', not 'at_end'.
- a public benchmark used without change (see BENCHMARK PROTOCOLS when listed): its documented record scope is protocol
  evidence; "the entire record" of a benchmark is the benchmark's record, not the whole stay.
- one task has one ID: a task that matches a CODED TASK keeps that ID (also when the coded label is vague); a NEW task is one
  that matches no coded task. Never give the same task a coded ID and a NEW ID.
- keep three intervals apart: how often the model makes or updates a prediction (F03 interval_hours), which of those records
  are evaluated (F08b), and the grid on which results are reported. "Updated every hour, performance reported every 4 h" is
  F03 interval 1 with F08b subset_regular; do not set the update interval from the reporting grid.
- keep the patient split apart from the choice of records within a patient: a random split of patients or stays into training
  and test sets is not subset_random. F08a / F08b 'all' means every eligible generated record of the training / test partition
  (with one record per stay, that record), not every patient of the cohort; subset_random is a random draw of time records.
"""
# step-5 review note (2026-12-15): the three lines before the last two and the benchmark block were added after the step-5 review;
# the last two lines were added after the second review of steps 4-5 (2026-12-15). Steps 4 and 5
# were run before them (freeze_step5.txt); step 7 runs with them (freeze_step7.txt).
# pilot note (2026-12-14): the F12 line above was added after the FT1266 pilot call, where one reader put a sampling range in
# post_prediction_processing; the pilot answers are kept in calls.jsonl and the study is extracted again with this prompt.

HEAD_X = """You are one of two independent readers in a methodological systematic review of machine-learning models that predict
mortality of intensive care unit (ICU) patients from structured electronic health record data. Read the REPORT and fill one fact
record per evaluation of each evaluated task, following the rule-v13 fact schema below. You record what the report states about
time: the start and end events, the operation that places the records, the observation windows, the selection of training and
evaluation records, the aggregation, the outcome window, eligibility, input availability. You do NOT choose a temporal design;
the design is computed from your record by code.

Instructions
1. Unknown stays unknown. When the report does not state a fact, use not_reported / unclear / null and evidence_type
   insufficient. Never fill a value from what is usual, from another task or from another study. A value may be derived from
   what the report states (e.g. "first 24 h" gives the window S to S+24); then evidence_type is structural or protocol.
2. Evidence. Every recorded fact needs F13 evidence: a short exact quote copied verbatim from the report (5-40 words, no
   paraphrase, no ellipsis) and its location ID as printed (e.g. P0015, T03-R08C01), without brackets. The quote must be
   about THIS task or about the whole study, never about another task.
3. F14 for every field F01-F12: evidence_type (explicit, structural, protocol, insufficient) and status (yes = stated and
   recorded; no = the report states it does not apply; not_reported; unclear; not_applicable). Do not use not_assessed or
   coders_differ.
4. Tasks and evaluations. CODED TASKS lists the tasks of the earlier coding of this study (ID and label only; the earlier
   coding may be wrong or incomplete). In task_review give every listed task a status. Give one record per evaluation of
   each evaluated task: task_id = the listed ID, evaluation_id = task ID + '-E1' ('-E2', ... only when the same task is
   evaluated on records placed differently, e.g. two evaluation rules). An evaluated task of the report that is missing from
   the list gets task_id NEW1, NEW2, ... (also listed in new_tasks). A listed task that is not an evaluated task of this
   report, or duplicates another, gets no record. The result field states what the report gives for the evaluation.
5. Labels. Assign every label of LABELS TO ASSIGN to the task(s) it refers to (scope one_task / several_tasks / all_tasks /
   none / cannot_tell). For an AUROC row, use its location in the report to decide whose result the number is.
6. Times in hours. Offsets are negative before the anchor (24 h before the end: anchor T, offset -24). S = start event,
   T = observed end of the stay (death or discharge), t = record (prediction) time.
7. Answer every task and every label exactly once.

"""


def prompt_extract(f):
    return HEAD_X + v13_block() + '\n' + EXAMPLES + '\n' + fmt_material(f) + '\nREPORT\n' + render(f)


# ================================================================== schemas
SCH13 = json.load(open(SD.SCHEMA_PATH))
_DROP = ('$schema', '$id', 'title', '$defs', 'description', 'minLength', 'minimum', 'pattern', 'default', 'examples', '$comment')


def _deref(s):
    while '$ref' in s:
        r = SCH13
        for p in s['$ref'].lstrip('#/').split('/'): r = r[p]
        s = {**r, **{k: v for k, v in s.items() if k != '$ref'}}
    return s


def _nullable(s):
    if 'anyOf' in s:
        if not any(x.get('type') == 'null' for x in s['anyOf']): s['anyOf'].append({'type': 'null'})
        return s
    t = s.get('type')
    if t in ('object', 'array'): return {'anyOf': [s, {'type': 'null'}]}
    if isinstance(t, list):
        if 'null' not in t: s['type'] = t + ['null']
    elif t: s['type'] = [t, 'null']
    if 'enum' in s and None not in s['enum']: s['enum'] = s['enum'] + [None]
    return s


def strict(s):
    """Strict structured-output form of the v13 schema: refs inlined, every property required, optional ones nullable."""
    s = {k: v for k, v in _deref(s).items() if k not in _DROP}
    if 'anyOf' in s: s['anyOf'] = [strict(x) for x in s['anyOf']]
    if 'enum' in s and 'type' not in s:
        s['type'] = ['string', 'null'] if None in s['enum'] else 'string'
    if 'properties' in s or 'patternProperties' in s:
        P = dict(s.get('properties', {}))
        if 'patternProperties' in s:
            sub = next(iter(s.pop('patternProperties').values()))
            for k in s.get('required', []): P.setdefault(k, sub)
        req = set(s.get('required', [])); NP = {}
        for k, v in P.items():
            sv = strict(v); NP[k] = sv if k in req else _nullable(sv)
        s.update(type='object', properties=NP, required=list(NP), additionalProperties=False)
    if s.get('type') == 'array' and 'items' in s: s['items'] = strict(s['items'])
    return s


def clean(x, s=None):
    """Drop null optional keys so that the record validates against the v13 schema."""
    s = _deref(SCH13 if s is None else s)
    if 'anyOf' in s and x is not None:
        for b in s['anyOf']:
            b = _deref(b)
            if b.get('type') == 'null': continue
            if isinstance(x, dict) == ('properties' in b): return clean(x, b)
        return x
    if isinstance(x, dict) and ('properties' in s or 'patternProperties' in s):
        req = set(s.get('required', [])); P = s.get('properties', {}); pp = next(iter(s.get('patternProperties', {}).values()), None)
        return {k: clean(v, P.get(k, pp) or {}) for k, v in x.items() if not (v is None and k not in req)}
    if isinstance(x, list) and 'items' in s: return [clean(v, s['items']) for v in x]
    return x


S_ = {'type': 'string'}
def obj(p): return {'type': 'object', 'additionalProperties': False, 'required': list(p), 'properties': p}
def en(v): return {'type': 'string', 'enum': list(v)}
NEW = [f'NEW{i}' for i in range(1, 7)]
TASK_ST = ['evaluated', 'not_evaluated_no_result', 'duplicate_of_other_task', 'not_a_task_of_this_report']
SCOPES = ['one_task', 'several_tasks', 'all_tasks', 'none', 'cannot_tell']


def record_schema(f):
    r = strict(SCH13); r['properties']['study_id'] = en([f]); r['properties']['task_id'] = en([t['task_id'] for t in tasks(f)] + NEW)
    return r


def schema_extract(f):
    tids = [t['task_id'] for t in tasks(f)]; lids = [l['label_id'] for l in labels(f)] or ['none']
    return obj(dict(
        task_review={'type': 'array', 'items': obj(dict(task_id=en(tids), status=en(TASK_ST), note=S_))},
        new_tasks={'type': 'array', 'items': obj(dict(task_id=en(NEW), label=S_, location_id=S_))},
        records={'type': 'array', 'items': record_schema(f)},
        labels={'type': 'array', 'items': obj(dict(label_id=en(lids), scope=en(SCOPES), task_ids={'type': 'array', 'items': en(tids + NEW)}, note=S_))}))


ERR = ['misread', 'omitted', 'unsupported_inference', 'other_task_evidence', 'wrong_task_or_evaluation_id', 'quote_problem', 'too_cautious', 'wrong_label_assignment']
FIELDS = ['F01', 'F02', 'F03', 'F04', 'F05_F06', 'F07', 'F08a', 'F08b', 'F09', 'F10', 'F11', 'F12', 'F13', 'F14', 'result', 'task_review', 'record_set', 'label']


def schema_audit(f):
    b = schema_extract(f)['properties']
    return obj(dict(
        reference_task_review=b['task_review'], reference_new_tasks=b['new_tasks'], reference_records=b['records'], reference_labels=b['labels'],
        errors={'type': 'array', 'items': obj(dict(reader=en(['X', 'Y']), task_id=S_, evaluation_id=S_, field=en(FIELDS), error_type=en(ERR),
                                                   reader_value=S_, correct_value=S_, location_id=S_, note=S_))}))


# ================================================================== validation of an answer
def check_records(f, recs):
    """(clean records, problems). Problems: schema errors, unknown location IDs, quotes not found at their location."""
    rep = render(f); probs = []; out = []
    for r in recs or []:
        c = clean(r); e = SD.validate(c)
        if e: probs.append(dict(task_id=r.get('task_id'), evaluation_id=r.get('evaluation_id'), kind='schema', detail=e[:5]))
        for ev in c.get('F13') or []:
            q = quote_status(rep, ev['location_id'], ev['quote'])
            if q != 'ok': probs.append(dict(task_id=r.get('task_id'), evaluation_id=r.get('evaluation_id'), kind=q, detail=[ev['location_id'], ev['quote'][:200]]))
        for k, v in (c.get('F14') or {}).items():
            if v.get('status') in ('not_assessed', 'coders_differ'): probs.append(dict(task_id=r.get('task_id'), evaluation_id=r.get('evaluation_id'), kind='status_not_allowed', detail=[k, v['status']]))
        out.append(c)
    return out, probs


_NORM = str.maketrans({'ﬁ': 'fi', 'ﬂ': 'fl', '’': "'", '‘': "'", '“': '"', '”': '"', '–': '-', '—': '-', '−': '-', ' ': ' '})
def norm(s): return re.sub(r'\s+', ' ', (s or '').translate(_NORM).replace('ﬁ', 'fi')).strip().lower()


def loc_text(rep, lid):
    lid = lid.strip().strip('[]')
    m = re.search(r'\[' + re.escape(lid) + r'\]([^\n]*(?:\n(?!\s*\[|##)[^\n]*)*)', rep)
    return m.group(1) if m else None


def quote_status(rep, lid, q):
    t = loc_text(rep, lid)
    if t is None: return 'location_not_found'
    nq, nt = norm(q), norm(t)
    if not nq: return 'empty_quote'
    if nq in nt: return 'ok'
    parts = [p for p in re.split(r'\s*(?:\.\.\.|…)\s*', nq) if p]
    if parts and all(p in nt for p in parts): return 'ok'
    if nq in norm(rep): return 'quote_at_other_location'
    return 'quote_not_found'


def valid_extract(f, res):
    if not res: return 'no answer'
    tids = {t['task_id'] for t in tasks(f)}; lids = {l['label_id'] for l in labels(f)}
    if {t['task_id'] for t in res.get('task_review', [])} != tids: return 'task_review incomplete'
    if lids and {l['label_id'] for l in res.get('labels', [])} != lids: return 'labels incomplete'
    recs, probs = check_records(f, res.get('records'))
    if any(p['kind'] == 'schema' for p in probs): return 'schema: ' + json.dumps([p for p in probs if p['kind'] == 'schema'][:2])[:300]
    ev = {t['task_id'] for t in res['task_review'] if t['status'] == 'evaluated'} | {t['task_id'] for t in res.get('new_tasks', [])}
    have = {r['task_id'] for r in recs}
    if ev - have: return f'no record for evaluated task(s) {sorted(ev - have)}'
    return None


# ================================================================== calls
def load_calls(stage):
    out = {}
    if os.path.exists(CALLS):
        for l in open(CALLS):
            r = json.loads(l)
            if r.get('ok') and r['stage'] == stage: out[r['paper_id'], r['assessor'], r['model'], r['prompt_sha256']] = r
    return out


def call(stage, f, w, p, sch, chk, done):
    model = MODELS[w]['model']; ps = hashlib.sha256(p.encode()).hexdigest()
    if (f, w, model, ps) in done: return done[f, w, model, ps]['response']
    for attempt in (1, 2):
        res, err, meta = RUN.text_call(w, p, sch, f'{f}@v13{stage}')
        bad = err or chk(f, res)
        rec = dict(time=NOW(), stage=stage, paper_id=f, assessor=w, model=model, effort=MODELS[w]['effort'], prompt_sha256=ps, attempt=attempt,
                   ok=not bad, response=res, error=bad, call=meta)
        with LOCK, open(CALLS, 'a') as fo: fo.write(json.dumps(rec, ensure_ascii=False) + '\n')
        print(stage, f, w, 'ok' if not bad else 'FAIL ' + str(bad)[:200], meta.get('seconds'), flush=True)
        if not bad: return res
    return None


def latest(stage, fs=None):
    """{(study, assessor): response} of the newest ok call per study and model for a stage."""
    out = {}
    if os.path.exists(CALLS):
        for l in open(CALLS):
            r = json.loads(l)
            if r.get('ok') and r['stage'] == stage and (fs is None or r['paper_id'] in fs): out[r['paper_id'], r['assessor']] = r['response']
    for f, st in task_id_swap().items():                       # the calls file is never changed; IDs are exchanged on reading
        for w, m in st.get(stage, {}).items():
            if (f, w) in out: out[f, w] = swap_ids(out[f, w], m)
    return out


def task_id_swap():
    """{study: {stage: {model: {ID used in the answer: canonical ID}}}}: coded tasks without a label that a model numbered the other
    way round in one stage (task_id_swap.json; FT1080, review of 2026-12-17). Same evaluation, different number."""
    fn = os.path.join(OUT, 'task_id_swap.json')
    return json.load(open(fn))['swap'] if os.path.exists(fn) else {}


def swap_ids(x, m):
    """Every task ID in an answer (records, labels, review, error list, evaluation IDs) exchanged at once."""
    if isinstance(x, dict):
        return {k: ([m.get(t, t) for t in v] if k == 'task_ids' else m.get(v, v) if k == 'task_id' else
                    next((c + v[len(t):] for t, c in m.items() if v.startswith(t)), v) if k == 'evaluation_id' and isinstance(v, str) else swap_ids(v, m)) for k, v in x.items()}
    return [swap_ids(v, m) for v in x] if isinstance(x, list) else x


def run_stage(stage, step, W, make):
    fs = studies(step); done = load_calls(stage)
    print(f'{stage} step {step}: {len(fs)} studies', flush=True)
    def one(f):
        jobs = make(f)
        if not jobs: return
        with cf.ThreadPoolExecutor(2) as ex: list(ex.map(lambda j: call(stage, f, j[0], j[1], j[2], j[3], done), jobs))
    with cf.ThreadPoolExecutor(W) as ex: list(ex.map(one, fs))


def make_extract(f):
    p = prompt_extract(f); sch = schema_extract(f)
    return [(w, p, sch, valid_extract) for w in MODELS]


# ================================================================== audit
HEAD_A = """You are verifying the fact records of two independent readers (READER X and READER Y) of the REPORT below, in a
methodological systematic review of machine-learning models that predict ICU mortality from structured EHR data. The records
follow the rule-v13 fact schema. Your job is accuracy against the report, not agreement: both readers can be wrong in the same
way, and a fact that both give is still checked against the text.

1. Check every field of every record of both readers, every task status and every label assignment, against the report.
   Look up each quoted location. A value that the report does not support is wrong (unsupported_inference) even when it is
   plausible; a fact the report states but a reader left unknown is wrong (too_cautious); a quote about another task is
   other_task_evidence.
2. List in errors every field of either reader that differs from the correct record: reader, task_id, evaluation_id, field,
   error_type, the reader's value and the correct value in a few words, the location ID that decides it, a short note. A field
   not listed is taken as correct for that reader. Record-set errors (a missing or extra task or evaluation, a wrong task_id
   or evaluation_id) use field record_set or task_review; label assignment errors use field label with task_id = label ID.
3. Give the reference: reference_records (the correct records, complete, in the same schema, with exact quotes),
   reference_task_review, reference_new_tasks and reference_labels. Unknown stays unknown; a reference fact needs evidence in
   the report.
4. Do not judge or name a temporal design; record facts only.

"""


def _order(f): return ('claude', 'codex') if int(hashlib.sha256(f.encode()).hexdigest(), 16) % 2 == 0 else ('codex', 'claude')


LIMIT = 1_000_000   # codex exec input limit is 1,048,576 characters


def compact_render(f, cited, keep=40):
    """Report text for a prompt over LIMIT (only FT0284 in step 4: a feature-attribution heat map transcribed cell by cell).
    Cell lines ([obj#rNcM]) of an object with more than `keep` cells are cut to the first `keep` and every cell either reader
    cited; one line states how many cells were left out. Paragraphs, captions and small tables are untouched."""
    lines = render(f).splitlines(); cell = re.compile(r'^\s*\[([^\]#]+)#r\d+c\d+\]'); objs = collections.Counter()
    for l in lines:
        m = cell.match(l)
        if m: objs[m.group(1)] += 1
    out, seen, cut = [], collections.Counter(), collections.Counter()
    for l in lines:
        m = cell.match(l)
        if m and objs[m.group(1)] > keep:
            o = m.group(1); seen[o] += 1; lid = l.strip()[1:].split(']')[0]
            if seen[o] > keep and lid not in cited:
                cut[o] += 1
                if cut[o] == 1: out.append(f'    [{o}] (cells after the first {keep} are not shown here: none was cited by either reader; {objs[o] - keep} cells in total left out or shown below if cited)')
                continue
        out.append(l)
    return '\n'.join(out)


def report_for(f, recs_lists, head):
    full = render(f)
    if len(head) + len(full) <= LIMIT: return full
    cited = {q['location_id'] for recs in recs_lists for x in recs for q in (x.get('F13') or [])}
    return compact_render(f, cited)


def prompt_audit(f, E):
    a, b = _order(f)
    body = {}
    for nm, w in (('X', a), ('Y', b)):
        r = E[f, w]; body[nm] = dict(task_review=r['task_review'], new_tasks=r['new_tasks'], records=[clean(x) for x in r['records']], labels=r['labels'])
    head = (HEAD_A + v13_block() + '\n' + EXAMPLES + '\n' + fmt_material(f) + '\nREADER X\n' + json.dumps(body['X'], ensure_ascii=False) +
            '\n\nREADER Y\n' + json.dumps(body['Y'], ensure_ascii=False) + '\n\nREPORT\n')
    return head + report_for(f, [E[f, a]['records'], E[f, b]['records']], head)


def valid_audit(f, res):
    if not res: return 'no answer'
    v = valid_extract(f, dict(task_review=res.get('reference_task_review'), new_tasks=res.get('reference_new_tasks'),
                              records=res.get('reference_records'), labels=res.get('reference_labels')))
    return v


def make_audit(f, E):
    if (f, 'claude') not in E or (f, 'codex') not in E: print('audit: extraction missing', f, flush=True); return []
    p = prompt_audit(f, E); sch = schema_audit(f)
    return [(w, p, sch, valid_audit) for w in MODELS]


# ================================================================== key facts and comparison
def key(rec):
    """Key facts of one record (the comparison unit): what code derives from it plus the facts it rests on."""
    d = SD.derive(rec); f3 = rec['F03']
    # one value per meaning (author review 2026-12-17, second round; applied to every record):
    # - the range of a periodic or event-driven update is not a sampling range (the first and last update are in F03);
    # - an outcome bound that is absent (null) or marked not_reported is the same fact: the bound is not stated;
    # - a whole-period record at T: the offset is the design cutoff (t_design = T), so null and 0 are one value once t = T is derived.
    rg = f3['sampling_range'] or rec['F07']['range']
    if f3['operation'] in ('periodic_update', 'event_update') and rec['F07']['kind'] != 'random': rg = None
    ob = lambda p: ['not_reported', None] if p is None or p['anchor'] in (None, 'not_reported') else [p['anchor'], p['offset_hours']]
    whole = f3['operation'] == 'whole_period' and f3['anchor'] == 'T' and d['prediction_time'] and tuple(d['prediction_time']) == ('T', 0)
    return dict(design=d['design'], structure=d['structure'], flags=sorted(set(d['flags'])),
                t=list(d['prediction_time']) if d['prediction_time'] else None, history=d['task_level_history'], k=d['k'],
                k_range=list(d['k_range']) if d['k_range'] else None,
                generation=(['fixed_offset', 'S', SD.initial_window(rec), None, None, None] if SD.initial_window(rec) is not None   # rule 2026-12-17: one value per fixed initial window
                            else ['whole_period', 'T', 0, None, None, None] if whole else [f3['operation'], f3['anchor'], f3['offset_hours'], f3['interval_hours'], f3['clock_time'], f3['independent_experiments']]),
                sampling_range=[rg['from']['anchor'], rg['from']['offset_hours'], rg['to']['anchor'], rg['to']['offset_hours']] if rg else None,
                windows=sorted(map(list, {(w['start']['anchor'], w['start']['offset_hours'], w['end']['anchor'], w['end']['offset_hours']) for w in rec['F05_F06']}), key=str),   # distinct ranges (2026-12-20): repeats of one range carry no extra fact
                train=rec['F08a']['kind'], evaluation=rec['F08b']['kind'], aggregation=rec['F09']['kind'],
                outcome=ob(rec['F10']['start']) + ob(rec['F10']['end']) + [rec['F10']['scope']],
                eligibility=sorted({(x['quantity'], x['later_information']) for x in d['selection_later_information']}, key=str),  # distinct pairs (repeats carry no extra fact)
                post_prediction=sorted({x['post_prediction'] for x in d['post_prediction_input']['inputs']} | ({'yes'} if rec['F12']['post_prediction_processing'] else set())),
                start=rec['F01']['kind'], end=rec['F02']['kind'], evidence=d['facts']['evidence'])


KEYS = ['design', 'structure', 'flags', 't', 'history', 'k', 'k_range', 'generation', 'sampling_range', 'windows', 'train', 'evaluation', 'aggregation',
        'outcome', 'eligibility', 'post_prediction', 'start', 'end', 'evidence']
DESIGN_KEYS = ('design', 'structure')


def by_eval(recs):
    """{(task_id, n): record}, evaluations numbered in order within a task (IDs are free text)."""
    out, n = {}, collections.Counter()
    for r in recs:
        n[r['task_id']] += 1; out[r['task_id'], n[r['task_id']]] = r
    return out


def compare_sets(A, B):
    """Per evaluation present in both: list of differing key components; plus evaluations present in one only."""
    a, b = by_eval(A), by_eval(B); diffs = {}
    for k in sorted(set(a) | set(b)):
        if k not in a or k not in b: diffs[k] = ['record_set']; continue
        ka, kb = key(a[k]), key(b[k]); diffs[k] = [c for c in KEYS if ka[c] != kb[c]]
    return diffs


def lab_map(res): return {l['label_id']: (l['scope'], tuple(sorted(l['task_ids']))) for l in res.get('labels') or res.get('reference_labels') or []}


# ================================================================== reconcile
HEAD_R = """Two verifiers checked the fact records of two readers of the REPORT below against the report and each gave reference
records (rule-v13 fact schema). For the tasks listed under OPEN TASKS their reference records still differ in key facts. Read
the report again and give the correct records for these tasks only (every evaluation of each open task), with exact quotes.
Check every disputed fact against the text; the verifiers may both be wrong. Unknown stays unknown. Do not name a design.

"""


def prompt_reconcile(f, open_tasks, R1):
    a, b = _order(f); body = {}
    for nm, w in (('1', a), ('2', b)):
        r = R1[f, w]
        body[nm] = dict(records=[clean(x) for x in r['reference_records'] if x['task_id'] in open_tasks],
                        errors_listed=[e for e in r['errors'] if e['task_id'] in open_tasks])
    return (HEAD_R + v13_block() + '\n' + EXAMPLES + '\nOPEN TASKS: ' + ', '.join(sorted(open_tasks)) + '\n\n' + fmt_material(f) +
            '\nVERIFIER 1\n' + json.dumps(body['1'], ensure_ascii=False) + '\n\nVERIFIER 2\n' + json.dumps(body['2'], ensure_ascii=False) + '\n\nREPORT\n' +
            report_for(f, [body['1']['records'], body['2']['records']], HEAD_R + v13_block() + EXAMPLES + fmt_material(f) + json.dumps(body, ensure_ascii=False)))


def schema_reconcile(f, open_tasks):
    r = record_schema(f); r['properties']['task_id'] = en(sorted(open_tasks))
    return obj(dict(records={'type': 'array', 'items': r}, note=S_))


def open_tasks_after_audit(f, R1):
    ra, rb = R1[f, 'claude'], R1[f, 'codex']
    A, _ = check_records(f, ra['reference_records']); B, _ = check_records(f, rb['reference_records'])
    d = compare_sets(A, B)
    ts = {k[0] for k, v in d.items() if v}
    st_a = {t['task_id']: t['status'] for t in ra['reference_task_review']}; st_b = {t['task_id']: t['status'] for t in rb['reference_task_review']}
    ts |= {t for t in set(st_a) | set(st_b) if st_a.get(t) != st_b.get(t) and 'evaluated' in (st_a.get(t), st_b.get(t))}
    return ts


def make_reconcile(f, R1):
    if (f, 'claude') not in R1 or (f, 'codex') not in R1: print('reconcile: audit missing', f, flush=True); return []
    ts = open_tasks_after_audit(f, R1)
    if not ts: return []
    p = prompt_reconcile(f, ts, R1); sch = schema_reconcile(f, ts)
    def chk(f_, res):
        if not res: return 'no answer'
        recs, probs = check_records(f_, res.get('records'))
        if any(x['kind'] == 'schema' for x in probs): return 'schema'
        return None
    return [(w, p, sch, chk) for w in MODELS]


# ================================================================== main
if __name__ == '__main__':
    cmd = sys.argv[1]; W = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 4
    if cmd == 'sample': sample()
    elif cmd == 'extract': run_stage('extract', sys.argv[2], W, make_extract)
    elif cmd == 'audit':
        E = latest('extract'); run_stage('audit', sys.argv[2], W, lambda f: make_audit(f, E))
    elif cmd == 'reconcile':
        R1 = latest('audit'); run_stage('reconcile', sys.argv[2], W, lambda f: make_reconcile(f, R1))
    elif cmd == 'prompt':   # inspect: prompt size and material of one study
        f = sys.argv[2]; p = prompt_extract(f); print(len(p), 'chars'); print(fmt_material(f)); print(json.dumps(schema_extract(f))[:400])
    elif cmd == 'adjudicate':
        import v13_adjudicate; run_stage('adjudicate', sys.argv[2], W, v13_adjudicate.make(sys.argv[2]))
    elif cmd == 'compare':
        import v13_compare; v13_compare.main(sys.argv[2])
