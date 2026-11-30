"""Repeated generation vs summary evaluation (author decision on 의견요청25 v8, 2026-11-25, item 1; rule 12a-v8 in rules_v7.py).
Only the cases concerned, no re-coding of other reports: reports where repeated_check.py found an
'operational_repeat_summarised' task, plus reports whose design values code a task unclassified because repeated scores were
summarised (maximum / summary / worst / aggregated). Both AIs read the whole report and, per task, say whether one model
generates mortality predictions repeatedly, how performance was evaluated, and give task.design under 12a-v8 and the
evaluation summary for task.evaluation_records. One round: same status and category set -> design replaced (AI of the hash
turn) and, where both say the evaluation used a per-patient summary, an evaluation_records entry is added; otherwise
design_flag='opsum_disagree' (analysis pending). Output runs/v2/opsum_check.jsonl; --apply (before: final_items_before_opsum.jsonl)."""
import collections, concurrent.futures as cf, hashlib, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS, rules_v6 as R6, rules_v7 as R7, reverify as RV, v7_summary as V
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'opsum_check_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
PROMPT = """A systematic review of ICU mortality-prediction reports separates how a model GENERATES predictions (task.design) from
how its performance was EVALUATED (task.evaluation_records). Read the WHOLE report. For each mortality-prediction task:
- generation: repeated (one model produces mortality risks repeatedly over the stay: hourly, at events, continuously),
  once (one risk per stay at a fixed time), end_anchored, not_shown;
- evaluation: each_prediction, selected_times, per_patient_summary (e.g. maximum or last score, any alert), one_per_stay, other, not_shown;
- for per_patient_summary, the summary used (printed wording).
Then give task.design under the rules (category head first: single_time_point, repeated, end_anchored, unclassified) with IDs.
Quote only printed text, copied exactly.

RULES
{rules}

FIELD RULE (task.design)
{field}

CURRENT task.design
{design}
CURRENT task.evaluation_records
{evals}

REPORT
{input}"""
EXTRA = {'FT0114', 'FT0496', 'FT0598', 'FT0807', 'FT0817', 'FT0818'}


def targets(now):
    s = set(EXTRA)
    for (f, i), r in now.items():
        if i == 'task.design':
            for v in r['final'].get('values') or []:
                t = v.get('value', '')
                if 'unclassified' in t.lower() and re.search(r'summar|maximum|highest|max\b|worst|operational|aggregat', t, re.I): s.add(f)
    return sorted(s)


def key(a): return (a.get('status'), frozenset(V.cats('task.design', a)))


def one(f, now):
    p = PROMPT.format(rules=R6.RULE12_V6 + '\n' + R7.RULE12A_V7 + '\n' + R7.RULE12A_V8_III, field=R7.FIELD_DESIGN_V8,
                      design=CS.show(now[(f, 'task.design')]['final']), evals=CS.show(now[(f, 'task.evaluation_records')]['final']), input=CR.render(f))
    SCH = FRM.obj(dict(tasks={'type': 'array', 'items': FRM.obj(dict(task=S, generation={'type': 'string', 'enum': ['repeated', 'once', 'end_anchored', 'not_shown']},
                                                                      evaluation={'type': 'string', 'enum': ['each_prediction', 'selected_times', 'per_patient_summary', 'one_per_stay', 'other', 'not_shown']},
                                                                      summary=S, evidence_ids={'type': 'array', 'items': S}))}, coding=RV.item_schema(['task.design'])))
    res = {w: FRM.ask(w, p, SCH, f'{f}@opsum') for w in ('claude', 'codex')}
    if not all(res.values()): return dict(paper_id=f, outcome='failed')
    k = {w: key(res[w]['coding']) for w in res}; cur = key(now[(f, 'task.design')]['final'])
    w = ('claude', 'codex')[int(hashlib.sha256(f.encode()).hexdigest(), 16) % 2]
    oc = ('same' if k['claude'] == cur else 'changed') if k['claude'] == k['codex'] else 'disagree'
    summ = [t for t in res[w]['tasks'] if t['generation'] == 'repeated' and t['evaluation'] == 'per_patient_summary']
    both_summ = summ and any(t['generation'] == 'repeated' and t['evaluation'] == 'per_patient_summary' for t in res['codex' if w == 'claude' else 'claude']['tasks'])
    return dict(paper_id=f, outcome=oc, current=[cur[0], sorted(cur[1])], cats={x: [k[x][0], sorted(k[x][1])] for x in k}, claude=res['claude'], codex=res['codex'],
                final=dict(res[w]['coding'], item='task.design', by=w) if oc != 'disagree' else None, summary_eval=[dict(task=t['task'], summary=t['summary']) for t in summ] if both_summ else [])


def main():
    if '--apply' in sys.argv:
        b = os.path.join(OUT, 'final_items_before_opsum.jsonl')
        if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'final_items.jsonl'), b)
        rows = [json.loads(l) for l in open(b)]; R = {(r['paper_id'], r['item']): r for r in rows}; n = collections.Counter()
        for o in map(json.loads, open(os.path.join(OUT, 'opsum_check.jsonl'))):
            r = R[(o['paper_id'], 'task.design')]; n[o['outcome']] += 1
            if o['outcome'] in ('same', 'changed'):
                T = FRM.texts(o['paper_id']); fin = o['final']; fin['evidence_ids'] = [e for e in fin.get('evidence_ids', []) if e in T]
                r['final_before_opsum'] = r['final']; r['final'] = fin; r['how'] = (r.get('how') or '') + '+opsum'
                for k in ('v6_flag', 'design_flag', 'reverify_flag', 'analysis_status', 'author_issue'): r.pop(k, None)
                if o['summary_eval']:
                    e = R[(o['paper_id'], 'task.evaluation_records')]; ef = e['final']
                    add = [dict(unit=s['task'], value=f"one per patient: summary of repeated predictions ({s['summary']})", kind='judged') for s in o['summary_eval']]
                    e['final_before_opsum'] = json.loads(json.dumps(ef)); ef['values'] = (ef.get('values') or []) + add
                    if ef.get('status') != 'reported': ef['status'] = 'reported'
                    e['how'] = (e.get('how') or '') + '+opsum_eval'; n['eval_summary_added'] += 1
            else: r['design_flag'] = 'opsum_' + o['outcome']; r['analysis_status'] = 'pending'
        with open(os.path.join(OUT, 'final_items.jsonl'), 'w') as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print('applied', dict(n)); return
    now = V.load('final_items.jsonl'); fs = targets(now); print('reports', len(fs), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda f: one(f, now), fs))
    with open(os.path.join(OUT, 'opsum_check.jsonl'), 'w') as fo:
        for o in res: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(dict(collections.Counter(o['outcome'] for o in res)), 'summary_eval', sum(bool(o.get('summary_eval')) for o in res), flush=True)


if __name__ == '__main__':
    main()
