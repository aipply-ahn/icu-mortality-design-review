"""Source check of every AUROC row that decides a number in Figure 4 (v11 review, 2026-11-27, items 2 and 5).
The review asked that (1) every row used as a representative value in Fig 4A/B be checked against the report whatever the
extraction source (a wrong high value is preferentially picked as a maximum), with the replacement rows checked in turn, and
(2) results from labels kept as 'mixed', 'unclear' or one-side 'ineligible' by task_scope.py be separated: a performance row
belongs to one model and experiment, so the eligible part can be told apart row by row.
Rows: runs/v2/ladder_rows.jsonl (Fig 4A/B; written by tools/paper621/ladder621.py --rows) and the verified rows of the
internal-external pairs (perf_pair_verify.jsonl, Fig 4C; role internal/external).
Both AIs read the whole report (and, for the 112 studies with a failed experiment, the experiment list with its criterion
judgements) and judge each row: value_ok, task_ok, model_ok, dataset_ok, role_ok (the evaluation is internal - held-out,
cross-validation or bootstrap of the development data - or external - another database, site or period - as given),
metric_ok, own_result, eligible_experiment (the result comes from an experiment that met every criterion; always true when
the study has no failed experiment). A row is verified only when both AIs mark every check true.
Failed calls are not written (rows retried next run). Output appended to runs/v2/perf_row_check.jsonl.
Usage: CODING_ITEMS=v2 python -I perf_row_check.py"""
import collections, concurrent.futures as cf, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR
import task_scope as TS
OUT = RUN.OUT; FRM.CALLS = os.path.join(OUT, 'perf_row_check_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}; B = {'type': 'boolean'}
CH = ('value_ok', 'task_ok', 'model_ok', 'dataset_ok', 'role_ok', 'metric_ok', 'own_result', 'eligible_experiment')
P = """Check AUROC rows extracted from this ICU mortality-prediction report. Each row: task, model, dataset / split, evaluation
role (internal or external), metric, value (CI), cited evidence ID. Judge every row from the printed text (the cited piece
with its headers and caption, and the rest of the report):
value_ok: this value (and CI) is printed for this model, task and dataset;
task_ok, model_ok, dataset_ok: the row's task, model and dataset are right;
role_ok: the evaluation role is right (internal = held-out split, cross-validation or bootstrap of the development data;
external = another database, site or period; false if it is the training data itself or the role is wrong);
metric_ok: AUROC / AUC / c-statistic;
own_result: false if another study's result;
eligible_experiment: the result comes from an experiment that is inside the review (see below); false if it comes from an
experiment that failed an eligibility criterion.
problem: '' or one sentence.

ELIGIBILITY. The review includes experiments in a general or mixed adult ICU cohort, with an ML model predicting death from
patient-level EHR data recorded during ICU care. {exps}

ROWS
{rows}

REPORT
{input}"""


def rows_all():
    L = [json.loads(l) for l in open(os.path.join(OUT, 'ladder_rows.jsonl'))]
    xs = None; out = {x['idx']: dict(x, role='internal') for x in L}
    pv = os.path.join(OUT, 'perf_pair_verify.jsonl')
    if os.path.exists(pv):
        xs = [json.loads(l) for l in open(os.path.join(OUT, 'perf_rows_analysis.jsonl'))]
        for l in open(pv):
            v = json.loads(l)
            if v['verified'] and v['idx'] not in out:
                x = xs[v['idx']]
                out[v['idx']] = dict(idx=v['idx'], role=v['role'], **{k: x[k] for k in ('paper_id', 'task', 'model', 'dataset_or_split', 'metric', 'value', 'ci', 'evidence_id', 'source')})
    return list(out.values())


def one(f, rows, exps):
    rt = '\n'.join(f"R{x['idx']} task={x['task']} | model={x['model']} | dataset={x['dataset_or_split']} | role={x['role']} | metric={x['metric']} | value={x['value']} {x['ci']} | evidence={x['evidence_id']}" for x in rows)
    if exps:
        ex = 'The eligibility assessment of this report judged its experiments as follows (results of FAILED experiments are outside the review):\n' + '\n'.join(
            f"{e['id']}: {e['description']}\n   " + ('FAILED ' + '; '.join(f'{k}: {v}' for k, v in e['failed'].items()) if set(e['failed']) - TS.KEEP_FAIL else 'inside the review') for e in exps)
    else:
        ex = 'Every experiment of this report is inside the review, so eligible_experiment is true for its own results.'
    SCH = FRM.obj(dict(rows={'type': 'array', 'items': FRM.obj(dict(id=S, **{c: B for c in CH}, problem=S))}))
    res = {w: FRM.ask(w, P.format(exps=ex, rows=rt, input=CR.render(f)), SCH, f'{f}@rowcheck') for w in ('claude', 'codex')}
    if not all(res.values()): return []
    rv = {w: {r['id'].lstrip('R'): r for r in res[w].get('rows', [])} for w in res}; out = []
    for x in rows:
        j = {w: rv[w].get(str(x['idx'])) for w in res}
        if not all(j.values()): continue
        ok = all(j[w][c] for w in j for c in CH)
        out.append(dict(idx=x['idx'], paper_id=f, role=x['role'], source=x['source'], verified=ok,
                        ineligible=any(not j[w]['eligible_experiment'] for w in j),
                        checks={w: {c: j[w][c] for c in CH} for w in j}, problems={w: j[w].get('problem') for w in j}))
    return out


def main():
    rows = rows_all(); E = TS.experiments()
    E = {f: ex for f, ex in E.items() if any(set(e['failed']) - TS.KEEP_FAIL for e in ex)}
    vf = os.path.join(OUT, 'perf_row_check.jsonl'); done = {json.loads(l)['idx'] for l in open(vf)} if os.path.exists(vf) else set()
    tgt = [x for x in rows if x['idx'] not in done]; by = collections.defaultdict(list)
    for x in tgt: by[x['paper_id']].append(x)
    print('rows', len(tgt), 'studies', len(by), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda f: one(f, by[f], E.get(f)), sorted(by)))
    with open(vf, 'a') as fo:
        for o in (o for r in res for o in r): fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    allv = [json.loads(l) for l in open(vf)]
    print('written', sum(map(len, res)), 'of', len(tgt), '| all:', dict(collections.Counter((o['role'], o['verified']) for o in allv)),
          'ineligible', sum(o['ineligible'] for o in allv), flush=True)


if __name__ == '__main__':
    main()
