"""Verify the performance rows used in the paired internal-vs-external analysis (v8 review, item 6: verify only rows used in
an analysis, numbers together with their links to task, model, dataset and validation route). Pairs: same report, task and
model; AUROC / AUC / c-statistic point estimates of the main analysis without subgroup; at least one internal and one
external row. Both AIs read the whole report and judge every row: value_ok, task_ok, model_ok, dataset_ok, route_ok (the
dataset's role and route as printed: internal = held-out / cross-validation / bootstrap of the development database;
external = other database, site or period), metric_ok, own_result; and per pair key whether the internal and external
results are comparable (same outcome, prediction time / input window and metric definition). A row is verified when both AIs
mark every check true; a pair is usable when all its rows are verified and both AIs call it comparable. Output
runs/v2/perf_pair_verify.jsonl (rows) and perf_pairs.jsonl (pair keys); the performance rows file is not changed."""
import collections, concurrent.futures as cf, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR
OUT = RUN.OUT; FRM.CALLS = os.path.join(OUT, 'perf_pair_verify_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}; B = {'type': 'boolean'}
AU = lambda m: bool(re.search(r'auroc|\bauc\b|roc|c-?statistic|c-?index', m, re.I)) and not re.search(r'pr|precision', m, re.I)
P = """Verify performance rows extracted from this ICU mortality-prediction report. Each row: task, model, dataset / split
with its role (internal or external), metric, value (CI), cited evidence ID. Judge every row from the printed text (the cited
piece with its headers and caption, and the rest of the report): value_ok (value and CI printed at the cited piece),
task_ok, model_ok, dataset_ok, route_ok (internal = held-out set, cross-validation or bootstrap within the development
database; external = another database, site or period: is the role right for this dataset as the report describes it?),
metric_ok, own_result (false if another study's result). problem: '' or one sentence.
Then for each pair key (same task and model, internal vs external): comparable = the internal and external results use the
same outcome definition, prediction time / input window and metric definition (true / false), with a reason.

ROWS
{rows}

PAIR KEYS
{keys}

REPORT
{input}"""


def pairs():
    xs = [json.loads(l) for l in open(os.path.join(OUT, 'perf_rows_analysis.jsonl'))]
    g = collections.defaultdict(lambda: collections.defaultdict(list))
    for i, x in enumerate(xs):
        if x.get('dup_drop') or not AU(x['metric']) or x['subgroup'] or x['analysis'] != 'main' or x['metric_kind'] != 'estimate': continue
        g[(x['paper_id'], x['task'], x['model'])][x['dataset_role']].append((i, x))
    return {k: v for k, v in g.items() if v.get('internal') and v.get('external')}


def one(f, keys, G):
    rows = [(i, x) for k in keys for role in ('internal', 'external') for i, x in G[k][role]]
    rt = '\n'.join(f"R{i} task={x['task']} | model={x['model']} | dataset={x['dataset_or_split']} ({x['dataset_role']}) | metric={x['metric']} | value={x['value']} {x['ci']} | evidence={x['evidence_id']}" for i, x in rows)
    kt = '\n'.join(f"K{n} task={k[1]} | model={k[2]}" for n, k in enumerate(keys))
    SCH = FRM.obj(dict(rows={'type': 'array', 'items': FRM.obj(dict(id=S, value_ok=B, task_ok=B, model_ok=B, dataset_ok=B, route_ok=B, metric_ok=B, own_result=B, problem=S))},
                       keys={'type': 'array', 'items': FRM.obj(dict(id=S, comparable=B, reason=S))}))
    res = {w: FRM.ask(w, P.format(rows=rt, keys=kt, input=CR.render(f)), SCH, f'{f}@perf-pair') for w in ('claude', 'codex')}
    CH = ('value_ok', 'task_ok', 'model_ok', 'dataset_ok', 'route_ok', 'metric_ok', 'own_result')
    rv = {w: {r['id'].lstrip('R'): r for r in (res[w] or {}).get('rows', [])} for w in res}
    kv = {w: {r['id'].lstrip('K'): r for r in (res[w] or {}).get('keys', [])} for w in res}
    out_r, out_k = [], []
    for i, x in rows:
        j = {w: rv[w].get(str(i)) for w in res}
        ok = all(j.values()) and all(j[w][c] for w in j for c in CH)
        out_r.append(dict(idx=i, paper_id=f, task=x['task'], model=x['model'], role=x['dataset_role'], value=x['value'], verified=ok,
                          problems={w: (j[w] or {}).get('problem') for w in j}, failed=not all(j.values())))
    vr = {o['idx']: o['verified'] for o in out_r}
    for n, k in enumerate(keys):
        c = {w: kv[w].get(str(n)) for w in res}
        comp = all(c.values()) and all(c[w]['comparable'] for w in c)
        allv = all(vr[i] for role in ('internal', 'external') for i, _ in G[k][role])
        out_k.append(dict(paper_id=f, task=k[1], model=k[2], comparable=comp, rows_verified=allv, usable=comp and allv, reasons={w: (c[w] or {}).get('reason') for w in c}))
    return out_r, out_k


def main():
    G = pairs(); by = collections.defaultdict(list)
    for k in G: by[k[0]].append(k)
    print('reports', len(by), 'pair keys', len(G), 'rows', sum(len(v['internal']) + len(v['external']) for v in G.values()), flush=True)
    with cf.ThreadPoolExecutor(6) as ex: res = list(ex.map(lambda f: one(f, by[f], G), sorted(by)))
    R = [y for a, _ in res for y in a]; K = [y for _, b in res for y in b]
    with open(os.path.join(OUT, 'perf_pair_verify.jsonl'), 'w') as fo:
        for o in R: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    with open(os.path.join(OUT, 'perf_pairs.jsonl'), 'w') as fo:
        for o in K: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    print('rows verified', sum(o['verified'] for o in R), '/', len(R), 'failed calls rows', sum(o['failed'] for o in R))
    print('pairs comparable', sum(o['comparable'] for o in K), 'usable', sum(o['usable'] for o in K), '/', len(K), 'reports with usable pair', len({o['paper_id'] for o in K if o['usable']}))


if __name__ == '__main__':
    main()
