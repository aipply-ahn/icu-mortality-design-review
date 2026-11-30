"""Verification of the performance rows before the coding is frozen (2026-11-21; external review of 의견요청25 v3: check
duplicates and provenance of the 61,053 rows, sample-verify Codex-only rows from complex tables).
1 mechanical (all rows of perf_rows_final.jsonl):
  duplicate_row       same report and same labels, value, CI and evidence ID more than once
  same_result_twice   same labels, value and CI from different evidence IDs (e.g. text and table)
  label_collision     same labels (task, model, analysis, dataset role, dataset/split, subgroup, metric, threshold) with
                      different values: the labels do not tell the rows apart (a label is missing or a row is mislinked)
  possibly_cited      the evidence piece carries a citation ('[12]', 'et al.', 'reported by') -> perhaps another study's result
2 sample (model): rows drawn at random, stratified: codex_only rows from complex tables (>= 40 cells or >= 2 header rows)
  150, codex_only other 50, claude_only 75, both 75. Each row is judged by the system that did not extract it (both:
  alternating) from the whole object / paragraph it cites and the report's input: value at that place, each label right,
  this study's own result, analysis kind kept (main / comparator / sensitivity / other). Rows of one report go in one call.
Output: runs/v2/perf_verify_flags.jsonl, perf_verify_sample.jsonl, summary printed.
Usage: CODING_ITEMS=v2 perf_verify.py [--workers N] [--no-sample]"""
import collections, concurrent.futures as cf, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR
OUT = RUN.OUT; FRM.CALLS = os.path.join(OUT, 'perf_verify_calls.jsonl'); FRM._cache = None
LAB = ('task', 'model', 'analysis', 'dataset_role', 'dataset_or_split', 'subgroup', 'metric', 'threshold')
N = lambda s: re.sub(r'\s+', ' ', str(s or '')).strip().lower()
CITE = re.compile(r'\[\d+(?:[,–-]\s*\d+)*\]|\bet al\b|\breported by\b|\bprevious(?:ly)? (?:study|studies|work)', re.I)
S = {'type': 'string'}; B = {'type': 'boolean'}
SCH = FRM.obj(dict(rows=dict(type='array', items=FRM.obj(dict(n={'type': 'integer'}, value_ok=B, task_ok=B, model_ok=B, dataset_ok=B, metric_ok=B,
                                                                     subgroup_threshold_ok=B, analysis_ok=B, own_result=B, problem=S)))))
P = FRM.HEAD + """
TASK: verify performance rows extracted from this report. A row says: in this report, for this task, this model (kind
of analysis: main = the study's proposed model(s) in the main evaluation; comparator = a baseline or comparison model;
sensitivity = an ablation, sensitivity, subgroup or tuning variant; other), on this dataset / split, the metric has this
value (CI, threshold, subgroup as given). The row cites one evidence ID (a table cell, a figure element or a paragraph).
For each row judge from the printed text (the cited piece with its column / row headers and caption, and the rest of the
input): value_ok (the value and CI are printed at the cited piece), task_ok, model_ok, dataset_ok (dataset / split and
its role), metric_ok, subgroup_threshold_ok, analysis_ok, own_result (false if the number is another study's result
quoted by this report). problem: '' or one sentence naming what is wrong.

ROWS
{rows}

INPUT OF THE REPORT
{input}"""


def mech(R):
    flags = []; T = {}
    by = collections.defaultdict(list)
    for i, r in enumerate(R): by[r['paper_id']].append(i)
    for fid, ix in by.items():
        try: T = FRM.texts(fid)
        except Exception: T = {}
        k_all = collections.Counter(tuple(N(R[i][k]) for k in LAB + ('value', 'ci', 'evidence_id')) for i in ix)
        k_res = collections.defaultdict(set); k_lab = collections.defaultdict(set)
        for i in ix:
            r = R[i]; lab = tuple(N(r[k]) for k in LAB)
            k_res[lab + (N(r['value']), N(r['ci']))].add(r['evidence_id']); k_lab[lab].add((N(r['value']), N(r['ci'])))
        for i in ix:
            r = R[i]; lab = tuple(N(r[k]) for k in LAB); f = []
            if k_all[lab + (N(r['value']), N(r['ci']), N(r['evidence_id']))] > 1: f.append('duplicate_row')
            if len(k_res[lab + (N(r['value']), N(r['ci']))]) > 1: f.append('same_result_twice')
            if len(k_lab[lab]) > 1: f.append('label_collision')
            if CITE.search(T.get(r['evidence_id'], '') or ''): f.append('possibly_cited')
            if f: flags.append(dict(idx=i, paper_id=fid, flags=f, source=r['source'], evidence_id=r['evidence_id']))
    return flags


def complex_ids(fid):
    """Objects with >= 40 cells or >= 2 header rows in the coding input."""
    t = CR.render(fid); cells = collections.Counter(); hdr = collections.defaultdict(set)
    for m in re.finditer(r'\[((?:T|XT|RT)\d+)(?:-V\d+)?-R(\d+)C(\d+)\]', t): cells[m.group(1)] += 1
    for line in t.splitlines():
        if 'header cells:' in line:
            for m in re.finditer(r'\[((?:T|XT|RT)\d+)(?:-V\d+)?-R(\d+)C\d+\]', line): hdr[m.group(1)].add(m.group(2))
    return {o for o in cells if cells[o] >= 40 or len(hdr[o]) >= 2}


def obj_of(eid): return re.match(r'((?:T|XT|RT|F|XF|RF|RS)\d+|SUP\d+\.\w+|P\d+|\w+)', eid).group(1)


def sample(R, seed=20261121):
    rnd = random.Random(seed); cx = {}
    pools = collections.defaultdict(list)
    for i, r in enumerate(R):
        if r['source'] == 'codex_only':
            if r['paper_id'] not in cx: cx[r['paper_id']] = complex_ids(r['paper_id'])
            pools['codex_only_complex' if obj_of(r['evidence_id']) in cx[r['paper_id']] else 'codex_only_other'].append(i)
        else: pools[r['source']].append(i)
    want = dict(codex_only_complex=150, codex_only_other=50, claude_only=75, both=75)
    return {k: rnd.sample(pools[k], min(n, len(pools[k]))) for k, n in want.items()}


def judge(fid, items, R):
    """items: [(stratum, idx)] of one report and one judging system."""
    who = items[0][2]
    rows = '\n'.join(f"{n}. " + json.dumps({k: R[i][k] for k in LAB + ('value', 'ci', 'evidence_id')}, ensure_ascii=False) for n, (s, i, w) in enumerate(items, 1))
    a = FRM.ask(who, P.format(rows=rows, input=CR.render(fid), **FRM.kw('performance.estimate')), SCH, f'{fid}@perfverify-{who}-' + '-'.join(str(i) for s, i, w in items))
    if not a: return [dict(stratum=s, idx=i, judge=w, error='call failed') for s, i, w in items]
    got = {x['n']: x for x in a['rows']}
    return [dict(stratum=s, idx=i, judge=w, paper_id=fid, row={k: R[i][k] for k in LAB + ('value', 'ci', 'evidence_id', 'source')}, **(got.get(n) or {'error': 'row not answered'}))
            for n, (s, i, w) in enumerate(items, 1)]


def main():
    w = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 8
    R = [json.loads(l) for l in open(os.path.join(OUT, 'perf_rows_final.jsonl'))]
    fl = mech(R)
    with open(os.path.join(OUT, 'perf_verify_flags.jsonl'), 'w') as f:
        for x in fl: f.write(json.dumps(x, ensure_ascii=False) + '\n')
    c = collections.Counter(z for x in fl for z in x['flags']); bys = collections.Counter(R[x['idx']]['source'] for x in fl)
    print('rows', len(R), 'flagged', len(fl), dict(c), 'flagged by source', dict(bys), {s: n for s, n in collections.Counter(r['source'] for r in R).items()}, flush=True)
    if '--no-sample' in sys.argv: return
    sm = sample(R); jobs = collections.defaultdict(list); alt = 0
    for st, ix in sm.items():
        for i in ix:
            src = R[i]['source']
            who = 'claude' if src == 'codex_only' else 'codex' if src == 'claude_only' else ('claude', 'codex')[alt % 2]; alt += src == 'both'
            jobs[(R[i]['paper_id'], who)].append((st, i, who))
    batches = [v[k:k + 8] for v in jobs.values() for k in range(0, len(v), 8)]
    with cf.ThreadPoolExecutor(w) as ex: res = [y for x in ex.map(lambda b: judge(R[b[0][1]]['paper_id'], b, R), batches) for y in x]
    with open(os.path.join(OUT, 'perf_verify_sample.jsonl'), 'w') as f:
        for x in res: f.write(json.dumps(x, ensure_ascii=False) + '\n')
    for st in sm:
        xs = [x for x in res if x['stratum'] == st and 'error' not in x]
        if not xs: continue
        bad = lambda k: sum(1 for x in xs if not x.get(k))
        allok = sum(1 for x in xs if all(x.get(k) for k in ('value_ok', 'task_ok', 'model_ok', 'dataset_ok', 'metric_ok', 'subgroup_threshold_ok', 'analysis_ok', 'own_result')))
        print(f"{st}: judged {len(xs)} all-correct {allok} ({allok / len(xs):.0%}) | wrong value {bad('value_ok')} task {bad('task_ok')} model {bad('model_ok')} dataset {bad('dataset_ok')} "
              f"metric {bad('metric_ok')} subgroup/threshold {bad('subgroup_threshold_ok')} analysis {bad('analysis_ok')} not own {bad('own_result')}", flush=True)


if __name__ == '__main__':
    main()
