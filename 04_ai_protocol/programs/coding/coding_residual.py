"""Residual cases after the field decisions (2026-11-21; author: '프롬프트.txt는 반영하고 처리' = external review of
의견요청25_코딩필드규칙_미합의_v2.md: rules stay fixed, no new rule round; settle what the fixed rules settle, separate
input gaps (content referred to but missing from the input) from the report's own non-reporting, and send to the author
only cases where the printed text itself admits two readings, each as field x task x issue with both readings, the exact
passages, the rule and why the rule cannot decide).
For each case of author_queue.jsonl (inputs kept as author_queue_before_residual.jsonl / final_items_before_residual.jsonl):
Codex reads the whole coding input of the report (as the coders did), the fixed rule, the codings so far (blind X/Y,
and the earlier final for re-checked rows) and every problem named by the checkers, and returns
  kind = settled       the rule and the printed text give one coding (written, fixing the named problems)
         input_gap     content the report refers to (table, figure, supplementary item, value) would settle the item but
                       is not in the input; coding from what is in the input, the missing content named exactly
         two_readings  the printed text itself conflicts or admits two readings that both follow the rule; conservative
                       coding (unclear / inconsistency present), both readings with IDs, why the rule cannot decide
Claude checks the coding and the kind (one revision); a case still not accepted is written by Claude with every
problem named so far and checked by Codex (one revision). Accepted settled / input_gap -> final (input_gap also listed in
input_gaps.jsonl for the source check); accepted two_readings and not accepted -> author_queue.jsonl.
Output (runs/v2/): residual_calls.jsonl, residual_applied.jsonl, input_gaps.jsonl, final_items.jsonl, author_queue.jsonl.
Usage: coding_residual.py [--workers N]"""
import collections, concurrent.futures as cf, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_consensus as CS, coding_field_rules as FRM, coding_render as CR
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'residual_calls.jsonl'); FRM._cache = None
S = FRM.S
REMIND = """Reminders from the author's review (readings of the existing rules, not new rules): keep every value the printed
text gives even when another part is missing (e.g. keep printed performance rows and add an entry naming results that are
referred to but not in the input, rather than turning the whole item unclear); a processing step's scope only as far as
the printed text establishes it, never wider; where tasks or cohorts differ, give their values separately (task named in
the value) so that one task's settled value does not hide another's uncertainty; the place of death only from the outcome
definition, and 'all deaths within N days' is not in-hospital death unless the report says so."""
TASK = FRM.HEAD + """
FIXED RULE FOR THIS ITEM (settled by the author; do not change it)
{rule}

{remind}

TASK: earlier codings of this item for this report were not accepted under the rule (problems named below). Read the
whole input of the report and decide which case this is:
- settled: the rule and the printed text give one coding. Write it, fixing the named problems.
- input_gap: the report refers to content (a table, figure, supplementary item or value) that would settle the item, but
  that content is not in the input (caption only, '[file not included]', supplementary figure not transcribed, text cut
  by the input length limit). Write the coding from what is in the input (keep what is printed; unclear only for what
  depends on the missing content) and name the missing content exactly in missing.
- two_readings: the printed text itself conflicts or admits two readings that both follow the rule. Write the
  conservative coding (unclear, or inconsistency present where the text conflicts), give both readings with the exact
  IDs that support each, and say in why_rule_cannot_decide why the rule does not settle it.
Cite only IDs of the input. missing / readings / why_rule_cannot_decide are '' or [] when they do not apply.

CODINGS SO FAR
{codings}

PROBLEMS NAMED BY THE CHECKERS
{problems}

INPUT OF THE REPORT
{input}"""
CHK = FRM.HEAD + """
FIXED RULE FOR THIS ITEM (settled by the author)
{rule}

{remind}

TASK: a coder classified this case as {kind} and wrote the coding below. Answer ok only if (1) the coding follows the
rule and the coding rules, states nothing the input does not support and misses nothing it clearly states, and (2) the
classification is right: settled when the rule and the printed text give one coding; input_gap only when the named
content is referred to by the report and absent from the input; two_readings only when both readings are supported by
the printed text and follow the rule, so that the rule cannot decide. Otherwise problem, naming it in one sentence.

CODING
{final}
{extra}

INPUT OF THE REPORT
{input}"""


def schema(group):
    item = RUN.schema(group)['properties']['items']['items']
    rd = FRM.obj(dict(reading=S, ids={'type': 'array', 'items': S}))
    return FRM.obj(dict(kind={'type': 'string', 'enum': ['settled', 'input_gap', 'two_readings']}, coding=item, missing=S,
                        readings={'type': 'array', 'items': rd}, why_rule_cannot_decide=S))


def problems(q):
    out = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ('X_problem', 'Y_problem', 'problem', 'why') and isinstance(v, str) and v.strip():
                    out.append(v.strip())
                elif k not in ('final', 'claude', 'codex', 'd_claude', 'd_codex', 'final_before_recheck', 'field_rule'): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk({k: q.get(k) for k in ('field_apply', 'field_decide', 'how')})
    return '\n'.join('- ' + p for p in dict.fromkeys(out)) or '- (none recorded)'


def extra_of(r):
    s = ''
    if r.get('missing'): s += '\nmissing (named by the coder): ' + r['missing']
    for k, z in enumerate(r.get('readings') or [], 1): s += f"\nreading {k}: {z['reading']} (IDs {', '.join(z['ids'])})"
    if r.get('why_rule_cannot_decide'): s += '\nwhy the rule cannot decide: ' + r['why_rule_cannot_decide']
    return s


def settle(q, rule, swap=False, prior=''):
    x, y, _ = FRM.xy(q); T = FRM.texts(q['paper_id']); inp = CR.render(q['paper_id'])
    cod = f"X: {CS.show(x)}\nY: {CS.show(y)}"
    if q.get('final_before_recheck'): cod += f"\nEarlier final (re-checked under the rule and not accepted): {CS.show(q['final_before_recheck'])}"
    kw = dict(FRM.kw(q['item']), rule=rule, remind=REMIND)
    sch = schema(q['group']); tag = f"{q['paper_id']}@resid{'-sw' if swap else ''}-{q['item']}"
    pr = problems(q) + prior
    W, C = ('claude', 'codex') if swap else ('codex', 'claude')
    for rnd in ('', '-rev'):
        r = FRM.ask(W, TASK.format(codings=cod, problems=pr, input=inp, **kw), sch, tag + rnd)
        if not r: return dict(outcome='unsettled', why='write failed')
        fin = r['coding']; fin['item'] = q['item']
        bad = [i for i in fin['evidence_ids'] if i not in T]
        if bad: fin['evidence_ids'] = [i for i in fin['evidence_ids'] if i in T]; fin['invalid_evidence_ids'] = bad
        c = FRM.ask(C, CHK.format(kind=r['kind'], final=CS.show(fin), extra=extra_of(r), input=inp, **kw), FRM.CHECK, tag + rnd + '-check')
        if not c: return dict(outcome='unsettled', why='check failed', written=r)
        if c['verdict'] == 'ok': return dict(outcome=r['kind'], final=fin, written=r)
        pr += f"\n- a checker found a problem in an earlier draft classified {r['kind']} ({CS.show(fin)}{extra_of(r)}): {c['problem']}"
        last = (r, c)
    return dict(outcome='unsettled', why=last[1]['problem'], written=last[0], problems=pr[len(problems(q)):])


def main():
    workers = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 8
    for n in ('final_items', 'author_queue'):
        b = os.path.join(OUT, f'{n}_before_residual.jsonl')
        if not os.path.exists(b): shutil.copy(os.path.join(OUT, n + '.jsonl'), b)
    rows = [json.loads(l) for l in open(os.path.join(OUT, 'final_items_before_residual.jsonl'))]; R = {(r['paper_id'], r['item']): r for r in rows}
    Q = [json.loads(l) for l in open(os.path.join(OUT, 'author_queue_before_residual.jsonl'))]
    rules = json.load(open(os.path.join(OUT, 'field_rules_decided.json')))['rules']
    with cf.ThreadPoolExecutor(workers) as ex: res = list(ex.map(lambda q: settle(q, rules.get(q['item']) or '(no field rule: the item definition and the general rules apply)'), Q))
    # cases still unsettled: the other system writes (with every problem named so far) and the first one checks
    idx = [i for i, o in enumerate(res) if o['outcome'] == 'unsettled' and o.get('written')]
    with cf.ThreadPoolExecutor(workers) as ex:
        res2 = list(ex.map(lambda i: settle(Q[i], rules.get(Q[i]['item']) or '(no field rule: the item definition and the general rules apply)', True, res[i].get('problems', '')), idx))
    for i, o in zip(idx, res2): o['first_pass'] = {a: b for a, b in res[i].items() if a != 'final'}; o['swapped'] = True; res[i] = o
    log, left, gaps = [], [], []
    for q, o in zip(Q, res):
        k = (q['paper_id'], q['item'])
        if o['outcome'] in ('settled', 'input_gap'):
            R[k]['final'] = o['final']; R[k]['how'] = 'residual_' + o['outcome']
            if o['outcome'] == 'input_gap': gaps.append(dict(paper_id=k[0], item=k[1], missing=o['written']['missing'], final=o['final']))
        else:
            R[k]['final'] = None; R[k]['how'] = 'open (residual ' + o['outcome'] + ')'
            left.append(dict(q, residual=o))
        log.append(dict(paper_id=k[0], item=k[1], **{a: b for a, b in o.items() if a != 'final'}))
    for name, data in (('final_items', rows), ('author_queue', left), ('residual_applied', log), ('input_gaps', gaps)):
        with open(os.path.join(OUT, name + '.jsonl'), 'w') as f:
            for x in data: f.write(json.dumps(x, ensure_ascii=False) + '\n')
    print('residual', dict(collections.Counter(x['outcome'] for x in log)), flush=True)
    print('left for author', len(left), 'input gaps', len(gaps), 'final open', sum(1 for r in rows if r['final'] is None), 'of', len(rows), flush=True)


if __name__ == '__main__':
    main()
