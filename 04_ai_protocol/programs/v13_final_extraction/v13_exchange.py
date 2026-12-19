"""Stage 5 of the v13 validation (after extract -> audit -> reconcile -> adjudicate): exchange of the adjudication reasons.
An item the two adjudicators decided differently (or where one answered 'neither') is shown again to both models with both
judges' choices, locations, quotes and reasons (judges anonymous 'P'/'Q', candidates '1'/'2' in the adjudication order). Each
model gives a final choice. The item is settled when both final choices name the same candidate; the rest goes to the author.
Added 2026-12-16 after step 7: in the adjudication each model chose its own candidate for 86-89% of the task items.
Items and candidates are those of adjudicate_items_step<STEP>.json (unchanged); calls are logged with stage 'exchange'.
Usage: CODING_ITEMS=v2 V13_STEP=7 python -I v13_exchange.py STEP [FT...] [--workers N]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v13_validate as Q
import v13_adjudicate as AJ

HEAD = """Two judges adjudicated the DISPUTED ITEMS below for the rule-v13 fact records of the REPORT (a study in a methodological
systematic review of machine-learning models that predict ICU mortality from structured EHR data). For each item they saw the
same two candidates and decided differently. Each judge's choice, location ID, quote and reason is shown.

- Check both judges' quotes in the report and read further where needed. Give your final choice for each item.
- Change from a judge's choice when the other judge's quote shows it is wrong; keep it when the other quote does not support
  the other reading (wrong task, wrong location, a plausible but unstated fact, or a quote that does not say what the reason
  claims). Neither judge's position counts as evidence by itself.
- A value the report does not support is wrong even when plausible; a fact the report states is not 'unknown'. Unknown stays
  unknown when the report is silent. Evidence about another task does not count.
- For a task item, choose the candidate whose whole record set for that task fits the report better; name the decisive
  difference. Answer 'neither' only when both candidates are wrong on a point that matters, and give the correct value.
- Give the location ID and an exact quote (5-40 words) that decides the item.
- Do not name or judge a temporal design; the program derives it from the facts.

"""


def items(step, fs=None):
    """{study: [item with 'judges']} for items the adjudication left open (both answers present or one missing)."""
    IT = AJ.frozen_items(step); _, rest = AJ.settled(step); out = {}
    S45 = {f for st in ('4', '5') for f in json.load(open(os.path.join(Q.OUT, f'results_step{st}.json')))['reference']}
    for f, its in IT.items():
        if fs is not None and f not in fs: continue
        if f in S45: continue                     # studies of steps 4-5 keep the reference settled there (v13_compare.carried)
        a, b = Q._order(f); sel = []
        for it in its:
            r = rest.get(it['item_id'])
            if r is None: continue
            j = [r[a], r[b]]                      # judge P = first model of the study order, Q = second (the models are not named)
            sel.append(dict(it, judges={nm: dict(choice=x['choice'], correct_value_if_neither=x.get('correct_value_if_neither', ''),
                                                 location_id=x['location_id'], quote=x['quote'], reason=x['reason'])
                                        for nm, x in zip(('judge_P', 'judge_Q'), j)}))
        if sel: out[f] = sel
    return out


def prompt(f, its):
    a, b = Q._order(f); shown = []
    for it in its:
        d = {k: v for k, v in it.items() if k not in ('cand', 'stage', 'judges')}
        d['candidate_1'] = it['cand'][a]; d['candidate_2'] = it['cand'][b]
        if it['kind'] == 'field': d['note'] = 'value = the key fact as the program reads it from the record (list = anchor, offset hours, ...)'
        d.update(it['judges']); shown.append(d)
    head = HEAD + Q.v13_block() + '\n' + Q.EXAMPLES + '\n' + Q.fmt_material(f) + '\nDISPUTED ITEMS\n' + json.dumps(shown, ensure_ascii=False) + '\n\nREPORT\n'
    recs = [r for it in its if it['kind'] == 'task' for w in Q.MODELS for r in it['cand'][w]]
    return head + Q.report_for(f, [recs], head)


def frozen(step):
    fn = os.path.join(Q.OUT, f'exchange_items_step{step}.json')
    if not os.path.exists(fn): json.dump(items(step), open(fn, 'w'), ensure_ascii=False, indent=1)
    return json.load(open(fn))


def make(step):
    IT = frozen(step)
    def mk(f):
        its = IT.get(f) or []
        if not its: return []
        return [(w, prompt(f, its), AJ.schema(its), lambda f_, r, its=its: AJ.valid(f_, r, its)) for w in Q.MODELS]
    return mk


def settled(step):
    """{item_id: dict(model, reasons, location)} for items both final choices name the same candidate."""
    fn = os.path.join(Q.OUT, f'exchange_items_step{step}.json')
    if not os.path.exists(fn): return {}
    IT = json.load(open(fn)); X = Q.latest('exchange'); ok = {}
    for f in IT:
        if (f, 'claude') not in X or (f, 'codex') not in X: continue
        a, b = Q._order(f); m = {'1': a, '2': b}
        da = {d['item_id']: d for d in X[f, 'claude']['decisions']}; db = {d['item_id']: d for d in X[f, 'codex']['decisions']}
        for i in set(da) & set(db):
            ca, cb = da[i]['choice'], db[i]['choice']
            if ca == cb and ca != 'neither':
                ok[i] = dict(model=m[ca], reasons=[da[i]['reason'], db[i]['reason']], location=[da[i]['location_id'], db[i]['location_id']], stage='exchange')
    return ok


if __name__ == '__main__':
    step = sys.argv[1]; W = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 4
    Q.run_stage('exchange', step, W, make(step))
