"""Design review after the v5 external review (2026-11-24; author paste kept as
screening_ft/adjudication/versions/의견요청25_v5외부검토_v5.txt). Test of a candidate reading, NOT applied to the coding.

Problem: general rule 12 and the task.design field rule tie single_time_point to the one-record-per-stay premise; Reading A
(v4) said a fixed input window alone does not establish that premise, so re-verification moved many 'first 24 h -> one
mortality prediction' studies to unclassified. The v5 review: whether a study is a single-time-point prediction (a design
question, judged from the whole report: data construction, input window, how the output is produced, any repeated
prediction) is separate from whether there is exactly one record per ICU stay (a data-unit question, needs explicit
statement or sufficient structural evidence).

Candidate reading A' (design only) is given to both AIs, each blind to the existing coding and to each other, with the whole
report. Per task they answer the structural questions and classify the design under A'; the record-per-stay question is
answered separately. Scope: every report whose design changed away from single_time_point in re-verification, plus every
report whose current design includes unclassified or is not reported. Output runs/v2/design_review.jsonl (calls
design_review_calls.jsonl). final_items.jsonl is not touched. Usage: CODING_ITEMS=v2 design_review.py [--workers N] [FT ...]"""
import collections, concurrent.futures as cf, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'design_review_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
READ_A2 = """CANDIDATE READING A' (for the design question only; it replaces the one-record-per-stay premise of general rule 12
for task.design and nothing else):
- single_time_point: the whole report shows (i) a fixed input window or time point counted from admission (e.g. 'first 24 h
  of ICU admission', 'at admission', 'day 1 worst values'), (ii) one mortality risk / probability / class produced per
  patient or per stay for that task (e.g. 'classify each admission', 'predict for each patient', one score per stay, a
  per-patient output layer over the whole window), and (iii) no repeated prediction, risk updating over time, sliding
  windows or sampling of records at several times reported for that task. The words 'one record per ICU stay' are NOT
  required; the structure may be shown by the data construction, the model input/output description, the cohort and
  label definitions, tables or figures, read together.
- repeated: several mortality predictions per stay are evaluated within the task (outputs pooled into one stay-level
  maximum do not count as repeated evaluation).
- end_anchored: records are stated to be placed relative to the end of the stay, death or discharge.
- unclassified: the input window is stated but the report leaves open whether one output per patient/stay is produced or
  whether predictions are repeated (e.g. time-step outputs with unclear evaluation, unclear sample construction), or the
  pieces conflict.
- not_reported: nothing on the prediction structure.
Separately, ONE RECORD PER STAY (data unit; not a condition for single_time_point): explicit (the report says one row /
sample / record per stay or admission), structural (shown by construction, e.g. a split of stays with one row each,
sample counts equal to stay counts, one input matrix per stay), not_established (window and outputs only, or patients
with several stays not addressed). Also note whether several stays of the same patient may appear (yes / no / not stated)."""
PROMPT = """You are reviewing the prediction design of one report for a methodological systematic review of machine-learning
models that predict mortality of intensive care unit (ICU) patients from structured EHR data. Below is the whole report:
body paragraphs, tables (cell by cell), figures (printed elements) and supplementary text, each piece with its ID.

{reading}

GENERAL RULES THAT STILL APPLY: quote only printed text; cite piece IDs; never state an absence the report does not state;
a task is one outcome predicted at one prediction time with one history (different prediction times or histories make
separate tasks).

TASK. Search the whole report (methods, results, every table and figure, supplement). For each mortality prediction task
answer: the input window (printed phrase); how outputs are produced per patient/stay (one_per_stay_shown /
several_per_stay_evaluated / not_determinable) with the printed evidence; whether repeated prediction, risk updating or
multi-time sampling is reported (yes / no / unclear) with evidence; the design under reading A'; one record per stay
(explicit / structural / not_established) with evidence; several stays per patient possible (yes / no / not_stated). Give
counter-evidence where pieces point the other way.

REPORT
{input}"""
SCH = FRM.obj(dict(tasks={'type': 'array', 'items': FRM.obj(dict(
    task=S, input_window=S,
    outputs_per_stay={'type': 'string', 'enum': ['one_per_stay_shown', 'several_per_stay_evaluated', 'not_determinable']},
    outputs_evidence=S,
    repeated_reported={'type': 'string', 'enum': ['yes', 'no', 'unclear']}, repeated_evidence=S,
    design={'type': 'string', 'enum': ['single_time_point', 'repeated', 'end_anchored', 'unclassified', 'not_reported']},
    one_record_per_stay={'type': 'string', 'enum': ['explicit', 'structural', 'not_established']}, record_evidence=S,
    several_stays_per_patient={'type': 'string', 'enum': ['yes', 'no', 'not_stated']},
    evidence_ids={'type': 'array', 'items': S}, counter_evidence=S, rationale=S))}))


def cats(r):
    return sorted({re.split(r'[ (]', str(v.get('value')), 1)[0] for v in ((r or {}).get('final') or {}).get('values', [])})


def scope():
    B = {r['paper_id']: r for r in map(json.loads, open(os.path.join(OUT, 'final_items_before_reverify.jsonl'))) if r['item'] == 'task.design'}
    A = {r['paper_id']: r for r in map(json.loads, open(os.path.join(OUT, 'final_items.jsonl'))) if r['item'] == 'task.design'}
    grp = {}
    for f in sorted(A):
        lost = 'single_time_point' in cats(B[f]) and cats(A[f]) != cats(B[f])
        unc = 'unclassified' in cats(A[f]) or (A[f]['final'] or {}).get('status') != 'reported'
        if lost or unc: grp[f] = 'changed_from_single' if lost else 'unclassified_before_and_after' if cats(B[f]) == cats(A[f]) else 'other_change'
    return grp, B, A


def one(f, grp, B, A):
    p = PROMPT.format(reading=READ_A2, input=CR.render(f)); res = {}
    for who in ('claude', 'codex'):
        res[who] = FRM.ask(who, p, SCH, f'{f}@design-review')
    d = {w: sorted({t['design'] for t in (x or {}).get('tasks', [])}) for w, x in res.items()}
    rec = {w: sorted({t['one_record_per_stay'] for t in (x or {}).get('tasks', [])}) for w, x in res.items()}
    ok = all(res.values())
    return dict(paper_id=f, group=grp[f], before=cats(B[f]), before_status=(B[f]['final'] or {}).get('status'),
                after=cats(A[f]), after_status=(A[f]['final'] or {}).get('status'), how_before=B[f].get('how'),
                claude=res['claude'], codex=res['codex'], design_claude=d['claude'], design_codex=d['codex'],
                record_claude=rec['claude'], record_codex=rec['codex'],
                agree=ok and d['claude'] == d['codex'], outcome='failed' if not ok else 'agree' if d['claude'] == d['codex'] else 'disagree')


def main():
    w = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 8
    ids = {a for a in sys.argv[1:] if a.startswith('FT')}
    grp, B, A = scope()
    fs = [f for f in grp if not ids or f in ids]
    print('reports', len(fs), dict(collections.Counter(grp[f] for f in fs)), flush=True)
    with cf.ThreadPoolExecutor(w) as ex: res = list(ex.map(lambda f: one(f, grp, B, A), fs))
    with open(os.path.join(OUT, 'design_review.jsonl'), 'w') as fo:
        for r in res: fo.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('outcome', dict(collections.Counter(r['outcome'] for r in res)), flush=True)
    for g in sorted(set(grp[f] for f in fs)):
        xs = [r for r in res if r['group'] == g and r['agree']]
        print(g, 'agreed designs', dict(collections.Counter('+'.join(r['design_claude']) for r in xs)), flush=True)


if __name__ == '__main__':
    main()
