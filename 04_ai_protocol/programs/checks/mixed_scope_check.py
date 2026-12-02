"""Design groups that rest only on mixed or unjudged eligibility labels (v12 review, 2026-11-30, item 4).
task_scope.py dropped a unit label only when both AIs judged it ineligible; labels judged 'mixed' (shared by an eligible and
an ineligible experiment), unclear or split stayed in the design analyses. For every study x design group in which no task
of that design has a label judged eligible by both AIs, both AIs read the experiment list (eligibility judgements) and the
report and answer:
  eligible_has_design: at least one experiment that met every criterion has a task of this design;
  per coded characteristic of the group (prediction time, history, evaluation records, death definition, who is included):
  'same' (the eligible experiment has this value; any ineligible experiment sharing the label has the same), 'differs'
  (the coded value comes from, or also describes, an ineligible experiment with a different value), 'not_applicable'.
numbers621.py removes the study from the design group when both say eligible_has_design = false, and removes a coded value
from the group when both say 'differs'.
Calls: runs/v2/mixed_scope_check_calls.jsonl; output paper/src/generated621/mixed_scope_check.json.
Usage: CODING_ITEMS=v2 python -I mixed_scope_check.py"""
import collections, concurrent.futures as cf, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['NUMBERS621_NO_MS'] = '1'   # targets from the groups before this check's own drops (v9 fix, 2026-12-02)
import numbers621 as M
sys.path.insert(0, M.CV)
import coding_field_rules as FRM, coding_render as CR, task_scope as TS
FRM.CALLS = os.path.join(M.R2, 'mixed_scope_check_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
ITEMS = ('task.prediction_time', 'task.history', 'task.evaluation_records', 'outcome.event_scope', 'task.risk_set')
P = """A systematic review includes a study when at least one of its prediction EXPERIMENTS meets every eligibility criterion
(general or mixed adult ICU cohort; ML model predicting death from patient-level EHR data recorded during ICU care).
Results and design features of experiments that failed a criterion are outside the review. The coding of this study placed
it in the design group '{design}' through the tasks below, whose labels are shared by eligible and ineligible experiments
or could not be assigned.

Answer from the experiment list and the report:
1. eligible_has_design: does at least one experiment that met every criterion have a task of this design ({gloss})?
2. For each coded value V below: 'same' if the value describes an eligible experiment and any ineligible experiment that
   shares the label has the same value; 'differs' if the value comes from, or also describes, an ineligible experiment with
   a different value; 'not_applicable' if the value is not about this design group. Give a short reason.

FULL-TEXT EXPERIMENTS (criterion judgements from the eligibility assessment)
{exps}

TASKS OF THIS DESIGN (coded)
{tasks}

CODED VALUES
{vals}

REPORT
{input}"""
GL = {'single_time_point': 'one prediction per ICU stay at a fixed time from admission', 'repeated': 'predictions repeated during the stay',
      'end_anchored': 'the record placed relative to the end of the stay, death or discharge'}
OUTF = os.path.join(M.OUTD, 'mixed_scope_check.json')


def targets():
    T = {o['paper_id']: o for o in map(json.loads, open(os.path.join(M.R2, 'task_scope.jsonl')))}
    def elig(f, lab):
        s = [x['scope'] for w in ('claude', 'codex') for x in (T[f].get(w) or {}).get('labels', []) if x['label'].strip() == lab.strip()]
        return len(s) == 2 and all(v == 'eligible' for v in s)
    out = []
    for f in T:
        for d in M.G[f]:
            labs = [t for t in M.est(M.BY[f].get('task.design')) if M.first_cat(t['value'], M.DES) == d]
            if not any(elig(f, t.get('unit') or '') for t in labs): out.append((f, d))
    return out


def one(f, d, exps):
    tasks = '\n'.join(f"- {t.get('unit')}: {t['value'][:200]}" for t in M.est(M.BY[f].get('task.design')) if M.first_cat(t['value'], M.DES) == d)
    vals = []
    for it in ITEMS:
        for t in M.est(M.BY[f].get(it)):
            if d in M.groups_of(f, t.get('unit')): vals.append((it, t.get('unit') or '', t['value']))
    vt = '\n'.join(f"V{i} {it} [{u}]: {v[:300]}" for i, (it, u, v) in enumerate(vals)) or '(none)'
    ex = '\n'.join(f"{e['id']}: {e['description']}\n   " + ('FAILED ' + '; '.join(f'{k}: {v}' for k, v in e['failed'].items()) if set(e['failed']) - TS.KEEP_FAIL else 'met every criterion') for e in exps)
    SCH = FRM.obj(dict(eligible_has_design={'type': 'boolean'}, reason=S,
                       values={'type': 'array', 'items': FRM.obj(dict(id=S, judgement={'type': 'string', 'enum': ['same', 'differs', 'not_applicable']}, reason=S))}))
    res = {w: FRM.ask(w, P.format(design=d, gloss=GL[d], exps=ex, tasks=tasks, vals=vt, input=CR.render(f)), SCH, f'{f}@{d}@mixscope') for w in ('claude', 'codex')}
    if not all(res.values()): return None
    rv = {w: {r['id'].lstrip('V'): r['judgement'] for r in res[w]['values']} for w in res}
    drop_vals = [dict(item=it, unit=u, value=v) for i, (it, u, v) in enumerate(vals) if rv['claude'].get(str(i)) == rv['codex'].get(str(i)) == 'differs']
    return dict(paper_id=f, design=d, drop_group=not res['claude']['eligible_has_design'] and not res['codex']['eligible_has_design'],
                agree_group=res['claude']['eligible_has_design'] == res['codex']['eligible_has_design'], drop_values=drop_vals,
                n_values=len(vals), claude=res['claude'], codex=res['codex'])


def main():
    T = targets(); E = TS.experiments()
    print('study x design groups', len(T), 'studies', len({f for f, d in T}), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: R = list(ex.map(lambda x: one(x[0], x[1], E[x[0]]), T))
    ok = [r for r in R if r]
    json.dump(ok, open(OUTF, 'w'), ensure_ascii=False, indent=1)
    print('done', len(ok), 'of', len(T), '| groups dropped', sum(r['drop_group'] for r in ok), '| groups judged differently', sum(not r['agree_group'] for r in ok),
          '| values dropped', sum(len(r['drop_values']) for r in ok), 'of', sum(r['n_values'] for r in ok), flush=True)


if __name__ == '__main__':
    main()
