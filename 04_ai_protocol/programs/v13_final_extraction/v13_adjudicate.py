"""Stage 4 of the v13 validation (after extract -> audit -> reconcile): AI adjudication of what is still different.
Each disputed item shows two candidates (anonymous '1'/'2', order fixed per study) with their quotes; each model picks the
candidate the report supports, or 'neither', with a location ID, an exact quote and a reason. An item is settled when both
models pick the same candidate; everything else goes to the author (v13_author_page.py).
Items (built from results_step<STEP>.json of the previous compare run):
  task   f|task           every record of a task whose design-level facts or record set differ (whole task chosen)
  status f|task|status    task status
  label  f|label_id       label / AUROC-row assignment
  field  f|task#n|field   one key fact that does not change the design
Candidates are Opus's and Sol's answers of the latest stage that handled the task (reconcile if sent there, else audit).
Usage: python -I v13_validate.py adjudicate STEP [FT...] [--workers N]   (calls logged in calls.jsonl, stage 'adjudicate')"""
import json, os
import v13_validate as Q

HEAD = """Two verification rounds of the rule-v13 fact records of the REPORT below (a study in a methodological systematic review of
machine-learning models that predict ICU mortality from structured EHR data) still give two different answers for the items
listed under DISPUTED ITEMS. For each item decide from the report which candidate is correct.

- Read the report at the quoted locations and anywhere else that decides the item. Both candidates can be wrong: then answer
  'neither' and give the correct value in a few words.
- A value the report does not support is wrong even when plausible; a fact the report states is not 'unknown'. Unknown stays
  unknown when the report is silent. Evidence about another task does not count.
- For a task item, choose the candidate whose whole record set for that task (evaluations, timing facts, flags) fits the
  report better; name the decisive difference in the reason.
- For a label item, the label is the coded value label or the AUROC row named; scope and task_ids say which tasks it belongs to.
- Give for each item the location ID and an exact quote (5-40 words) of the text that decides it.
- Do not name or judge a temporal design; the program derives it from the facts.

"""


def candidates(f, t, A, RC):
    """{model: [records of task t]} from the latest stage that handled t, and the stage name."""
    sent = (f, 'claude') in RC and (f, 'codex') in RC and any(x['task_id'] == t for x in RC[f, 'claude']['records'])
    src, fld = (RC, 'records') if sent else (A, 'reference_records')
    return {w: [x for x in Q.check_records(f, src[f, w][fld])[0] if x['task_id'] == t] for w in Q.MODELS}, ('reconcile' if sent else 'audit')


def items(f, R, A, RC):
    if f not in R['reference']: return []
    out = []; opens = R['open'].get(f, [])
    task_open = {t for t in opens if not t.endswith(' (status)')}
    for t in sorted(task_open):
        c, st = candidates(f, t, A, RC)
        out.append(dict(item_id=f'{f}|{t}', kind='task', task=t, stage=st, cand={w: [Q.clean(x) for x in c[w]] for w in Q.MODELS}))
    for t in sorted(x.replace(' (status)', '') for x in opens if x.endswith(' (status)')):
        sa = {x['task_id']: x for x in A[f, 'claude']['reference_task_review']}; sb = {x['task_id']: x for x in A[f, 'codex']['reference_task_review']}
        out.append(dict(item_id=f'{f}|{t}|status', kind='status', task=t, cand={'claude': sa.get(t), 'codex': sb.get(t)}))
    L = {l['label_id']: l for l in Q.labels(f)}
    for lid, v in sorted(R['reference'][f]['labels'].items()):
        if v and v[0] == 'open':
            out.append(dict(item_id=f'{f}|{lid}', kind='label', label=L.get(lid), cand={'claude': v[1] and dict(scope=v[1][0], task_ids=v[1][1]), 'codex': v[2] and dict(scope=v[2][0], task_ids=v[2][1])}))
    for x in R.get('field_open', {}).get(f, []):
        if x['task'] in task_open: continue
        c, _ = candidates(f, x['task'], A, RC)
        q = {w: [e for r in c[w] for e in r['F13']][:12] for w in Q.MODELS}
        out.append(dict(item_id=f"{f}|{x['task']}#{x['n']}|{x['field']}", kind='field', task=x['task'], evaluation=x['n'], field=x['field'],
                        cand={'claude': dict(value=x['a'], quotes=q['claude']), 'codex': dict(value=x['b'], quotes=q['codex'])}))
    return out


def prompt(f, its):
    a, b = Q._order(f); shown = []
    for it in its:
        d = {k: v for k, v in it.items() if k not in ('cand', 'stage')}
        d['candidate_1'] = it['cand'][a]; d['candidate_2'] = it['cand'][b]
        if it['kind'] == 'field': d['note'] = 'value = the key fact as the program reads it from the record (list = anchor, offset hours, ...)'
        shown.append(d)
    head = HEAD + Q.v13_block() + '\n' + Q.EXAMPLES + '\n' + Q.fmt_material(f) + '\nDISPUTED ITEMS\n' + json.dumps(shown, ensure_ascii=False) + '\n\nREPORT\n'
    recs = [r for it in its if it['kind'] == 'task' for w in Q.MODELS for r in it['cand'][w]]
    return head + Q.report_for(f, [recs], head)


def schema(its):
    return Q.obj(dict(decisions={'type': 'array', 'items': Q.obj(dict(item_id=Q.en([i['item_id'] for i in its]), choice=Q.en(['1', '2', 'neither']),
                                                                       correct_value_if_neither=Q.S_, location_id=Q.S_, quote=Q.S_, reason=Q.S_))}))


def valid(f, res, its=None):
    if not res: return 'no answer'
    ids = {i['item_id'] for i in its} if its is not None else None
    got = [d['item_id'] for d in res.get('decisions', [])]
    if ids is not None and set(got) != ids: return f'items missing {len(ids - set(got))}'
    return None


def frozen_items(step):
    """Items per study, built once from the compare run before adjudication and kept in adjudicate_items_step<STEP>.json
    (later compare runs change results_step<STEP>.json; the prompts must not change)."""
    fn = os.path.join(Q.OUT, f'adjudicate_items_step{step}.json')
    if not os.path.exists(fn):
        R = json.load(open(os.path.join(Q.OUT, f'results_step{step}.json'))); A, RC = Q.latest('audit'), Q.latest('reconcile')
        json.dump({f: items(f, R, A, RC) for f in R['reference']}, open(fn, 'w'), ensure_ascii=False, indent=1)
    return json.load(open(fn))


def make(step):
    IT = frozen_items(step)
    def mk(f):
        its = IT.get(f) or []
        if not its: return []
        return [(w, prompt(f, its), schema(its), lambda f_, r, its=its: valid(f_, r, its)) for w in Q.MODELS]
    return mk


def settled(step):
    """{item_id: dict(model=chosen model ('claude'/'codex'), kind, reasons)} for items where both models chose the same candidate;
    plus {item_id: (choice_claude, choice_codex)} of the rest."""
    IT = frozen_items(step) if os.path.exists(os.path.join(Q.OUT, f'adjudicate_items_step{step}.json')) else {}
    AJ = Q.latest('adjudicate'); ok, rest = {}, {}
    for f in IT:
        if (f, 'claude') not in AJ or (f, 'codex') not in AJ: continue
        a, b = Q._order(f); m = {'1': a, '2': b}
        da = {d['item_id']: d for d in AJ[f, 'claude']['decisions']}; db = {d['item_id']: d for d in AJ[f, 'codex']['decisions']}
        for i in set(da) & set(db):
            ca, cb = da[i]['choice'], db[i]['choice']
            if ca == cb and ca != 'neither': ok[i] = dict(model=m[ca], reasons=[da[i]['reason'], db[i]['reason']], location=[da[i]['location_id'], db[i]['location_id']])
            else: rest[i] = dict(claude=da[i], codex=db[i], order=[a, b])
    return ok, rest
