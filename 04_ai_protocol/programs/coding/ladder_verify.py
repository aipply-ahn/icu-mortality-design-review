"""Verify the performance rows used in the AUROC comparison of Figure 4 (v10 review, 2026-11-26, item 4B: the rows that the
level 1-3 comparison actually uses must be checked like the internal/external pairs).
Rows: runs/v2/ladder_rows.jsonl written by tools/paper621/ladder621.py --rows (the row that represents each algorithm
family in each study x task x internal split cell, plus nothing else).
Which rows: every single-source row (claude_only / codex_only: extracted by one system only) and a random sample of 200 rows
extracted identically by both systems (to estimate the error of agreed rows; seed 7). Rows already judged are skipped.
Both AIs read the whole report and judge every row: value_ok, task_ok, model_ok, dataset_ok, internal_ok (the dataset is a
held-out set, cross-validation or bootstrap of the development data, not an external database, site or period), metric_ok
(AUROC / c-statistic), own_result. A row is verified when both AIs mark every check true. Output appended to
runs/v2/ladder_verify.jsonl; ladder621.py drops rows with verified false and re-selects."""
import collections, concurrent.futures as cf, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR
OUT = RUN.OUT; FRM.CALLS = os.path.join(OUT, 'ladder_verify_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}; B = {'type': 'boolean'}
CH = ('value_ok', 'task_ok', 'model_ok', 'dataset_ok', 'internal_ok', 'metric_ok', 'own_result')
P = """Verify AUROC rows extracted from this ICU mortality-prediction report. Each row: task, model, dataset / split, metric,
value (CI), cited evidence ID. Judge every row from the printed text (the cited piece with its headers and caption, and the
rest of the report): value_ok (this value and CI are printed at the cited piece for this model, task and dataset),
task_ok, model_ok, dataset_ok, internal_ok (the dataset is a held-out set, cross-validation or bootstrap of the development
data; false if it is another database, site or period, or the training data itself), metric_ok (AUROC / AUC / c-statistic),
own_result (false if another study's result). problem: '' or one sentence.

ROWS
{rows}

REPORT
{input}"""


def one(f, rows):
    rt = '\n'.join(f"R{x['idx']} task={x['task']} | model={x['model']} | dataset={x['dataset_or_split']} | metric={x['metric']} | value={x['value']} {x['ci']} | evidence={x['evidence_id']}" for x in rows)
    SCH = FRM.obj(dict(rows={'type': 'array', 'items': FRM.obj(dict(id=S, **{c: B for c in CH}, problem=S))}))
    res = {w: FRM.ask(w, P.format(rows=rt, input=CR.render(f)), SCH, f'{f}@ladder') for w in ('claude', 'codex')}
    rv = {w: {r['id'].lstrip('R'): r for r in (res[w] or {}).get('rows', [])} for w in res}; out = []
    for x in rows:
        j = {w: rv[w].get(str(x['idx'])) for w in res}
        ok = all(j.values()) and all(j[w][c] for w in j for c in CH)
        out.append(dict(idx=x['idx'], paper_id=f, source=x['source'], verified=ok, failed=not all(j.values()),
                        checks={w: {c: (j[w] or {}).get(c) for c in CH} for w in j}, problems={w: (j[w] or {}).get('problem') for w in j}))
    return out


def main():
    rows = [json.loads(l) for l in open(os.path.join(OUT, 'ladder_rows.jsonl'))]
    vf = os.path.join(OUT, 'ladder_verify.jsonl'); done = {json.loads(l)['idx'] for l in open(vf)} if os.path.exists(vf) else set()
    both = sorted(x['idx'] for x in rows if x['source'] == 'both')
    samp = set(random.Random(7).sample(both, min(200, len(both))))
    # v11 review (2026-11-27): every row that represents a family in Fig 4A/B is checked, whatever its source ('--all');
    # failed calls (usage limits) are not written, so the rows are retried on the next run.
    tgt = [x for x in rows if ('--all' in sys.argv or x['source'] != 'both' or x['idx'] in samp) and x['idx'] not in done]
    by = collections.defaultdict(list)
    for x in tgt: by[x['paper_id']].append(x)
    print('rows', len(tgt), 'studies', len(by), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda f: one(f, by[f]), sorted(by)))
    with open(vf, 'a') as fo:
        for o in (o for r in res for o in r):
            if not o['failed']: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    allv = [json.loads(l) for l in open(vf)]
    print(dict(collections.Counter((o['source'] == 'both', o['verified']) for o in allv)), 'failed calls', sum(o['failed'] for o in allv), flush=True)


if __name__ == '__main__':
    main()
