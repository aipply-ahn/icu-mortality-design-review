"""Repeated prediction vs separate fixed-time tasks (author decision on 의견요청25 v7, 2026-11-25, item 1). Targets: reports whose
design lost 'repeated' (before re-verification or under Reading A, not now), reports with a repeated / event-triggered /
landmark schedule but no repeated design, reports whose current single_time_point rests on separate fixed-time evaluations,
and the reports named by the review (FT0365, FT0748, FT1137; FT0015, FT0157, FT0275, FT0433, FT0962, FT1266 for per-task
coding). Both AIs read the whole report under rule 12a-v7 and give, per task, the prediction-generation structure and the
task.design coding. One round, no consensus loop: same status and category set -> agreed (the coding of the AI whose hash
turn it is becomes final); otherwise author list (design_flag='repeated_check: <...>' and the current coding kept, analysis
status pending). Output runs/v2/repeated_check.jsonl; --apply writes final_items.jsonl (before: final_items_before_repeated_check.jsonl)."""
import collections, concurrent.futures as cf, hashlib, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS, rules_v6 as R6, rules_v7 as R7, reverify as RV, v7_summary as V
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'repeated_check_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
NAMED = {'FT0365', 'FT0748', 'FT1137', 'FT0015', 'FT0157', 'FT0275', 'FT0433', 'FT0962', 'FT1266'}
PAT = re.compile(r'separate(ly)? (fixed|evaluat|task|single)|landmark|hour-specific|day-specific|each evaluated|several fixed|different fixed|multiple fixed|fixed (admission-relative )?times', re.I)
PROMPT = """A systematic review of ICU mortality-prediction reports codes the prediction design of each task (task.design).
Read the WHOLE report (methods, model description, data construction, results, tables, figures, supplement) and determine,
for each mortality-prediction task, how the model actually generates its predictions:
- dynamic_one_model: one model updates the risk over the stay and is evaluated at several times or over all times -> repeated
- separate_fixed_tasks: separate tasks (separate models, or separately constructed datasets with one input window each) for
  different fixed times -> each is single_time_point
- single_fixed: one fixed admission-relative input time point or window, one risk per evaluated unit -> single_time_point
- operational_repeat_summarised: computed repeatedly but evaluated as one per-patient summary -> unclassified
- end_anchored: records placed relative to death or discharge -> end_anchored
- not_shown: the report does not show the structure -> unclassified (status unclear)
Time-specific performance tables alone do not decide between dynamic_one_model and separate_fixed_tasks: look for how the
model is trained and applied (one model applied at successive times vs a model / dataset per time). Code each task on its
own; an unclassified task does not remove another task's design. Cite IDs; quote only printed text, copied exactly.

GENERAL RULE 12 (v6 with the v7 clarification)
{rule12}

FIELD RULE (task.design)
{field}

CURRENT CODING (for reference only; it may be wrong)
{current}

REPORT
{input}"""


def targets(st):
    D = {k: V.report_level(S, 'task.design') for k, S in st.items()}; Sc = {k: V.report_level(S, 'task.schedule') for k, S in st.items()}
    now = st['c']; out = set(NAMED)
    for f in D['c']:
        rep_now = 'repeated' in D['c'][f][1]
        if not rep_now and ('repeated' in D['a'][f][1] or 'repeated' in D['b'][f][1]): out.add(f)
        if not rep_now and any(Sc[k][f][1] & {'fixed_repeated', 'event_triggered', 'selected_landmarks'} for k in 'abc'): out.add(f)
        if 'single_time_point' in D['c'][f][1] and PAT.search((now[(f, 'task.design')]['final'] or {}).get('rationale') or ''): out.add(f)
    return sorted(out)


def key(a): return (a.get('status'), frozenset(V.cats('task.design', a)))


def one(f, now):
    r = now[(f, 'task.design')]
    p = PROMPT.format(rule12=R6.RULE12_V6 + '\n' + R7.RULE12A_V7, field=R6.FIELD_V6['task.design'], current=CS.show(r['final']), input=CR.render(f))
    SCH = FRM.obj(dict(tasks={'type': 'array', 'items': FRM.obj(dict(task=S, structure={'type': 'string', 'enum': ['dynamic_one_model', 'separate_fixed_tasks', 'single_fixed', 'operational_repeat_summarised', 'end_anchored', 'not_shown']},
                                                                      evidence=S, evidence_ids={'type': 'array', 'items': S}))}, coding=RV.item_schema(['task.design'])))
    res = {w: FRM.ask(w, p, SCH, f'{f}@repeated-check') for w in ('claude', 'codex')}
    if not all(res.values()): return dict(paper_id=f, outcome='failed')
    k = {w: key(res[w]['coding']) for w in res}
    cur = key(r['final'])
    w = ('claude', 'codex')[int(hashlib.sha256(f.encode()).hexdigest(), 16) % 2]
    oc = ('same_as_current' if k['claude'] == cur else 'changed') if k['claude'] == k['codex'] else 'disagree'
    return dict(paper_id=f, outcome=oc, current=[cur[0], sorted(cur[1])], cats={x: [k[x][0], sorted(k[x][1])] for x in k},
                claude=res['claude'], codex=res['codex'], final=dict(res[w]['coding'], item='task.design', by=w) if oc != 'disagree' else None)


def main():
    if '--apply' in sys.argv:
        b = os.path.join(OUT, 'final_items_before_repeated_check.jsonl')
        if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'final_items.jsonl'), b)
        rows = [json.loads(l) for l in open(b)]; R = {(r['paper_id'], r['item']): r for r in rows}; n = collections.Counter()
        for o in map(json.loads, open(os.path.join(OUT, 'repeated_check.jsonl'))):
            r = R[(o['paper_id'], 'task.design')]; n[o['outcome']] += 1
            if o['outcome'] in ('changed', 'same_as_current'):
                T = FRM.texts(o['paper_id']); fin = o['final']; fin['evidence_ids'] = [e for e in fin.get('evidence_ids', []) if e in T]
                r['final_before_repeated_check'] = r['final']; r['final'] = fin; r['how'] = (r.get('how') or '') + '+repcheck'
                for k in ('v6_flag', 'design_flag', 'reverify_flag'): r.pop(k, None)
            else: r['design_flag'] = 'repeated_check_' + o['outcome']
        with open(os.path.join(OUT, 'final_items.jsonl'), 'w') as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print('applied', dict(n)); return
    st = {k: V.load(p) for k, p in [('a', 'final_items_before_reverify.jsonl'), ('b', 'final_items_before_v6.jsonl'), ('c', 'final_items.jsonl')]}
    fs = targets(st); print('reports', len(fs), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda f: one(f, st['c']), fs))
    with open(os.path.join(OUT, 'repeated_check.jsonl'), 'w') as fo:
        for o in res: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(dict(collections.Counter(o['outcome'] for o in res)), flush=True)
    print('structures', dict(collections.Counter(t['structure'] for o in res if o.get('claude') for w in ('claude', 'codex') for t in o[w]['tasks'])), flush=True)


if __name__ == '__main__':
    main()
