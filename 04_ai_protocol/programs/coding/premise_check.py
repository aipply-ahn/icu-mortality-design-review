"""Targeted re-judgement of task.design after structure_v6 (v7 check, 2026-11-25): rows where the current design coding is not
single_time_point and its rationale still rests on the superseded premise ('one record / prediction per stay is not
established'), plus rows left unresolved by structure_v6. Both AIs read the whole report with rule 12a and the current
coding (and, for unresolved rows, the v6 proposal) and answer: does the coding apply a requirement rule 12a does not contain?
what design does the whole report support under 12a (per task)? Outcome: kept (both: no premise problem), replaced (both give
the same category set and say the premise was misapplied; the coding of the AI whose hash turn it is becomes final),
unresolved (otherwise; design_flag). Output runs/v2/premise_check.jsonl; --apply writes final_items.jsonl
(before: final_items_before_premise_check.jsonl)."""
import collections, concurrent.futures as cf, hashlib, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS, rules_v6 as R6, reverify as RV, v7_summary as V
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'premise_check_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
PAT = re.compile(r'one (input |evaluated |)(record|prediction|output|sample)s? (per|for each) (icu |)(stay|admission)|record-construction premise|one record per', re.I)
PROMPT = """A systematic review of ICU mortality-prediction reports codes the prediction design of each task (task.design) under
the rules below. The current coding is given. Under rule 12a, single_time_point does NOT require that one record per stay or
one prediction per stay be stated or established as a data-unit fact (that is coded separately under 12c); it requires that
the whole report (data construction, model, evaluation) shows one task on a fixed admission-relative input time point or
window producing one mortality risk / class per evaluated unit at that time, with performance on those units. Absence of
reported repetition alone, or one output node alone, is not enough. Read the WHOLE report.
1. premise_misapplied: does the current coding (value or rationale) deny or withhold single_time_point because a one record /
   one prediction per stay fact is not established, or for another reason 12a does not contain? (yes / no)
2. coding: the task.design coding the whole report supports under 12a, one value per task (category head first: single_time_point,
   repeated, end_anchored, unclassified), with evidence IDs; quote only printed text.

GENERAL RULE 12 (v6)
{rule12}

FIELD RULE (task.design)
{field}

CURRENT CODING
{current}
{proposal}

REPORT
{input}"""


def targets(now):
    L = V.report_level(now, 'task.design'); out = []
    for f, (s, c) in L.items():
        r = now[(f, 'task.design')]
        if r.get('v6_flag') or ('single_time_point' not in c and PAT.search((r['final'] or {}).get('rationale') or '')): out.append(f)
    return sorted(out)


def one(f, now, v6):
    r = now[(f, 'task.design')]; o = v6.get(f, {})
    prop = f"V6 PROPOSAL (rejected by the checker): {CS.show(o['proposed'])}\nCHECKER: {' | '.join(c.get('problem', '') for c in o.get('checks', []))}" if r.get('v6_flag') and o.get('proposed') else ''
    p = PROMPT.format(rule12=R6.RULE12_V6, field=R6.FIELD_V6['task.design'], current=CS.show(r['final']), proposal=prop, input=CR.render(f))
    SCH = FRM.obj(dict(premise_misapplied={'type': 'string', 'enum': ['yes', 'no']}, reason=S, coding=RV.item_schema(['task.design'])))
    res = {w: FRM.ask(w, p, SCH, f'{f}@premise') for w in ('claude', 'codex')}
    if not all(res.values()): return dict(paper_id=f, outcome='failed')
    cs = {w: frozenset(V.cats('task.design', dict(res[w]['coding'], status=res[w]['coding'].get('status')))) | {res[w]['coding'].get('status')} for w in res}
    pm = [res[w]['premise_misapplied'] for w in ('claude', 'codex')]
    cur = frozenset(V.cats('task.design', r['final'])) | {r['final'].get('status')}
    if not r.get('v6_flag') and pm == ['no', 'no']: oc = 'kept'
    elif cs['claude'] == cs['codex'] and (r.get('v6_flag') or 'yes' in pm): oc = 'kept' if cs['claude'] == cur and not r.get('v6_flag') else 'replaced'
    else: oc = 'unresolved'
    w = ('claude', 'codex')[int(hashlib.sha256(f.encode()).hexdigest(), 16) % 2]
    return dict(paper_id=f, outcome=oc, was_v6_unresolved=bool(r.get('v6_flag')), current=sorted(cur), claude=res['claude'], codex=res['codex'],
                cats={k: sorted(v) for k, v in cs.items()}, final=dict(res[w]['coding'], item='task.design', by=w) if oc == 'replaced' else None)


def main():
    if '--apply' in sys.argv:
        b = os.path.join(OUT, 'final_items_before_premise_check.jsonl')
        if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'final_items.jsonl'), b)
        rows = [json.loads(l) for l in open(b)]; R = {(r['paper_id'], r['item']): r for r in rows}; n = collections.Counter()
        T = None
        for o in map(json.loads, open(os.path.join(OUT, 'premise_check.jsonl'))):
            r = R[(o['paper_id'], 'task.design')]; n[o['outcome']] += 1
            if o['outcome'] == 'replaced':
                T = FRM.texts(o['paper_id']); fin = o['final']; fin['evidence_ids'] = [e for e in fin.get('evidence_ids', []) if e in T]
                r['final_before_premise'] = r['final']; r['final'] = fin; r['how'] = (r.get('how') or '') + '+premise'; r.pop('v6_flag', None)
            elif o['outcome'] in ('unresolved', 'failed'): r['design_flag'] = o['outcome']
        with open(os.path.join(OUT, 'final_items.jsonl'), 'w') as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print('applied', dict(n)); return
    now = V.load('final_items.jsonl'); v6 = {o['paper_id']: o for o in map(json.loads, open(os.path.join(OUT, 'structure_v6.jsonl'))) if o['item'] == 'task.design'}
    fs = targets(now); print('reports', len(fs), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda f: one(f, now, v6), fs))
    with open(os.path.join(OUT, 'premise_check.jsonl'), 'w') as fo:
        for o in res: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(dict(collections.Counter((o['outcome'], o.get('was_v6_unresolved')) for o in res)), flush=True)


if __name__ == '__main__':
    main()
