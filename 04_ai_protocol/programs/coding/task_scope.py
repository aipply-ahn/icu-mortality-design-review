"""Task scope against the experiment-level eligibility decision (의견요청25 v10 review, 2026-11-26, items 1 and 6).
Eligibility (v2.1, protocol v3.3) was judged per experiment: a study is included when at least one experiment meets every
criterion. The coding listed every mortality task of an included study, so tasks and cohorts of experiments that failed a
criterion (e.g. single-condition or paediatric cohorts, waveform-only inputs, non-ICU settings) entered the counts.
Targets: the included studies whose full-text decision has at least one experiment failing population, setting_time,
outcome or input (model failures are non-ML comparators inside an eligible experiment and results failures have no
results; both stay). For each study both AIs read the full-text experiment list with its criterion judgements and the
report, and classify every unit label used in the coding (task, dataset, task | model | dataset, perf-row task | split) as
eligible (belongs only to eligible experiments), ineligible (only to failed experiments), mixed (covers both) or unclear.
A label is dropped from the analysis only when both say ineligible; anything else stays.
Output runs/v2/task_scope.jsonl (one row per study) and runs/v2/task_scope_drop.json {paper_id: [labels]}."""
import collections, concurrent.futures as cf, csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'task_scope_calls.jsonl'); FRM._cache = None
FT = os.path.join(HERE, '..', 'screening_ft', 'final_run')
KEEP_FAIL = {'model', 'results'}
S = {'type': 'string'}
PROMPT = """A systematic review includes a study when at least one of its prediction EXPERIMENTS meets every eligibility criterion
(general or mixed adult ICU cohort; ML model predicting death from patient-level EHR data recorded during ICU care;
peer-reviewed original research). Experiments that failed a criterion (e.g. a cohort restricted to one disease such as
pneumonia or sepsis, a paediatric-only cohort, waveform- or image-only inputs, a non-ICU setting) are outside the review.
The data coding of this study used the unit labels listed below (tasks, datasets/cohorts, evaluation units).
For EVERY label decide which experiments it refers to:
- eligible: only experiments that met every criterion;
- ineligible: only experiments that failed a criterion (name them);
- mixed: covers both (e.g. 'all tasks', a label spanning an eligible and an ineligible cohort);
- unclear: cannot be told from the report.
Read the report where a label is ambiguous. Return one entry per label, with the label copied exactly.

FULL-TEXT EXPERIMENTS (criterion judgements from the eligibility assessment)
{exps}

UNIT LABELS
{labels}

REPORT
{input}"""


def experiments():
    inc = {r['paper_id'] for r in csv.DictReader(open(os.path.join(FT, 'selection_record.csv'))) if r['final_decision'] == 'INCLUDE'}; E = {}
    for l in open(os.path.join(FT, 'ft_results.jsonl')):
        r = json.loads(l)
        if r['paper_id'] not in inc: continue
        last = None
        for st in r['steps']:
            for w in ('A', 'B'):
                x = st.get(w)
                if isinstance(x, dict) and x.get('experiments'): last = x
        out = []
        for e in last['experiments']:
            cr = e.get('criteria', {}); fail = {k: v.get('interpretation', '') for k, v in cr.items() if isinstance(v, dict) and v.get('status') == 'FAILED'}
            out.append(dict(id=e['id'], description=e.get('description', ''), failed=fail))
        E[r['paper_id']] = out
    return E


def labels(fid, A, P):
    s = []
    for r in A.get(fid, []):
        for v in (r.get('task_values') or r.get('values') or []):
            u = (v.get('unit') or '').strip()
            if u and u not in s: s.append(u)
    for r in P.get(fid, []):
        u = f"{r['task']} | {r['dataset_or_split']}"
        if u not in s: s.append(u)
    return s


def one(fid, exps, labs):
    ex = '\n'.join(f"{e['id']}: {e['description']}\n   " + ('FAILED ' + '; '.join(f'{k}: {v}' for k, v in e['failed'].items()) if e['failed'] else 'met every criterion') for e in exps)
    p = PROMPT.format(exps=ex, labels='\n'.join(f'- {u}' for u in labs), input=CR.render(fid))
    SCH = FRM.obj(dict(labels={'type': 'array', 'items': FRM.obj(dict(label=S, scope={'type': 'string', 'enum': ['eligible', 'ineligible', 'mixed', 'unclear']},
                                                                      experiments={'type': 'array', 'items': S}, reason=S))}))
    res = {w: FRM.ask(w, p, SCH, f'{fid}@scope') for w in ('claude', 'codex')}
    if not all(res.values()): return dict(paper_id=fid, outcome='failed')
    sc = {w: {x['label'].strip(): x['scope'] for x in res[w]['labels']} for w in res}
    drop = [u for u in labs if sc['claude'].get(u) == 'ineligible' and sc['codex'].get(u) == 'ineligible']
    disagree = [u for u in labs if 'ineligible' in (sc['claude'].get(u), sc['codex'].get(u)) and u not in drop]
    missing = [u for u in labs if u not in sc['claude'] or u not in sc['codex']]
    return dict(paper_id=fid, outcome='ok', n_labels=len(labs), drop=drop, one_says_ineligible=disagree, missing=missing, claude=res['claude'], codex=res['codex'])


def main():
    E = experiments()
    T = [f for f, ex in E.items() if any(set(e['failed']) - KEEP_FAIL for e in ex)]
    A = collections.defaultdict(list); P = collections.defaultdict(list)
    for l in open(os.path.join(OUT, 'analysis_items.jsonl')):
        r = json.loads(l)
        if r['paper_id'] in T: A[r['paper_id']].append(r)
    for l in open(os.path.join(OUT, 'perf_rows_analysis.jsonl')):
        r = json.loads(l)
        if r['paper_id'] in T: P[r['paper_id']].append(r)
    if '--ids' in sys.argv: T = [t for t in T if t in sys.argv[sys.argv.index('--ids') + 1].split(',')]
    print('studies', len(T), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda f: one(f, E[f], labels(f, A, P)), T))
    with open(os.path.join(OUT, 'task_scope.jsonl'), 'w') as fo:
        for o in res: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    json.dump({o['paper_id']: o['drop'] for o in res if o.get('drop')}, open(os.path.join(OUT, 'task_scope_drop.json'), 'w'), ensure_ascii=False, indent=0)
    print(dict(collections.Counter(o['outcome'] for o in res)), 'studies with drops', sum(bool(o.get('drop')) for o in res),
          'labels dropped', sum(len(o.get('drop', [])) for o in res), 'one-side', sum(len(o.get('one_says_ineligible', [])) for o in res), flush=True)


if __name__ == '__main__':
    main()
