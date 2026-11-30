"""Internal hold-out vs printed random split (author decision on 의견요청25 v7, 2026-11-25, item 4). validation.route codes a
held-out set split from the same database as random_split, also when the split method is unstated ('random_split (internal
hold-out; method not stated)'). For the analysis the two are counted apart. Mechanical pass over every report with a
random_split entry: the route / split-unit evidence (or, failing that, the whole report) is searched for a printed random-split
word (random, randomly, randomised, shuffled; not 'random forest / effect / search / seed'). Clear cases: printed word in the
cited evidence and no 'method not stated' qualifier -> random_stated; no such word anywhere and the qualifier present ->
method_not_stated. Other reports, plus a sample of 15 from each clear group as a check of the mechanical rule, go to both AIs
(whole report): for each internal hold-out evaluation, is a random (incl. stratified random) split method printed for that set?
Report level: random_stated if at least one mortality evaluation's held-out set has a printed random split, else
method_not_stated (or grouped_nonrandom when the split is stated as by hospital / time / other non-random grouping that the
route coding left as random_split). Disagreement -> method_not_stated (conservative) with holdout_flag. Output
runs/v2/route_holdout.jsonl; --apply sets 'holdout_method' (+ 'holdout_flag') on each validation.route row of final_items.jsonl."""
import collections, concurrent.futures as cf, json, os, random, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS, v7_summary as V
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'route_holdout_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
RND = re.compile(r'\brandom(ly|i[sz]ed|i[sz]ation)?\b(?!\s*(forest|effect|search|survival|variable|seed))|shuffl', re.I)
PROMPT = """A systematic review of ICU mortality-prediction reports coded the validation route of each mortality-performance
evaluation. A held-out set split from the same database was coded random_split even when the split method is not printed.
For each internal held-out (or train/validation/test split) mortality evaluation in the coding below, read the WHOLE report and
say whether the report prints a random split method for that held-out set ('randomly split', 'random sample', 'stratified
random', 'shuffled', a random seed for the split): random_stated; or not (only proportions / 'divided into training and test
sets'): method_not_stated; or the split is stated to follow a non-random grouping (hospital, period, centre) that is not
random: grouped_nonrandom. 'Random forest', random search or random seeds of models do not count. Quote printed text exactly; cite IDs.

ROUTE CODING
{route}

SPLIT UNIT CODING
{split}

REPORT
{input}"""


def mech(f, now):
    r = now[(f, 'validation.route')]; vals = [v.get('value', '') for v in r['final'].get('values') or [] if 'random_split' in v.get('value', '')]
    T = FRM.texts(f); ids = set(r['final'].get('evidence_ids') or []) | set((now[(f, 'validation.split_unit')]['final'] or {}).get('evidence_ids') or [])
    ev = ' '.join(T.get(x, '') for x in ids); ns = 'not stated' in ' '.join(vals).lower()
    if RND.search(ev) and not ns: return 'random_stated'
    if not RND.search(' '.join(T.values())) and ns: return 'method_not_stated'
    return None


def one(f, now):
    p = PROMPT.format(route=CS.show(now[(f, 'validation.route')]['final']), split=CS.show(now[(f, 'validation.split_unit')]['final']), input=CR.render(f))
    SCH = FRM.obj(dict(evaluations={'type': 'array', 'items': FRM.obj(dict(evaluation=S, method={'type': 'string', 'enum': ['random_stated', 'method_not_stated', 'grouped_nonrandom']}, quote=S, evidence_ids={'type': 'array', 'items': S}))},
                       report_level={'type': 'string', 'enum': ['random_stated', 'method_not_stated', 'grouped_nonrandom']}))
    res = {w: FRM.ask(w, p, SCH, f'{f}@route-holdout') for w in ('claude', 'codex')}
    if not all(res.values()): return dict(paper_id=f, outcome='failed')
    a, b = res['claude']['report_level'], res['codex']['report_level']
    return dict(paper_id=f, claude=res['claude'], codex=res['codex'], holdout_method=a if a == b else 'method_not_stated', outcome='agreed' if a == b else 'disagree')


def main():
    now = V.load('final_items.jsonl')
    if '--apply' in sys.argv:
        b = os.path.join(OUT, 'final_items_before_route_holdout.jsonl')
        if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'final_items.jsonl'), b)
        rows = [json.loads(l) for l in open(b)]; R = {(r['paper_id'], r['item']): r for r in rows}; n = collections.Counter()
        for o in map(json.loads, open(os.path.join(OUT, 'route_holdout.jsonl'))):
            r = R[(o['paper_id'], 'validation.route')]; r['holdout_method'] = o['holdout_method']; n[(o['source'], o['holdout_method'], o['outcome'])] += 1
            if o['outcome'] in ('disagree', 'failed'): r['holdout_flag'] = o['outcome']
        with open(os.path.join(OUT, 'final_items.jsonl'), 'w') as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print('applied', {str(k): v for k, v in n.items()}); return
    fs = sorted(f for (f, i), r in now.items() if i == 'validation.route' and r['final'] and r['final'].get('status') == 'reported'
                and any('random_split' in v.get('value', '') for v in r['final'].get('values') or []))
    m = {f: mech(f, now) for f in fs}
    random.seed(7); samp = set()
    for g in ('random_stated', 'method_not_stated'): xs = sorted(f for f in fs if m[f] == g); samp |= set(random.sample(xs, min(15, len(xs))))
    ai = sorted(f for f in fs if m[f] is None or f in samp)
    print('reports', len(fs), 'mechanical', dict(collections.Counter(m.values())), 'to AI', len(ai), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: A = dict(zip(ai, ex.map(lambda f: one(f, now), ai)))
    out = []
    for f in fs:
        if f in A and m[f] is None: out.append(dict(A[f], source='ai'))
        elif f in A: out.append(dict(A[f], source='mech_sample', mechanical=m[f], holdout_method=m[f], outcome='agreed' if A[f].get('holdout_method') == m[f] and A[f]['outcome'] == 'agreed' else 'mech_check_differs'))
        else: out.append(dict(paper_id=f, source='mechanical', holdout_method=m[f], outcome='agreed'))
    with open(os.path.join(OUT, 'route_holdout.jsonl'), 'w') as fo:
        for o in out: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(dict(collections.Counter((o['source'], o['holdout_method'], o['outcome']) for o in out)), flush=True)


if __name__ == '__main__':
    main()
