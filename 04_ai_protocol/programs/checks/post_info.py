"""Round 11 item 1 (author decision 2026-12-10, 프롬프트_v11_결정검토의견.txt): the design is the temporal construction of the
evaluated input window; information known only at or after the end of the stay (total length of stay, discharge diagnoses,
'during hospitalization' event indicators, a measurement or image selected at the end, the discharge note, post-discharge
information) is recorded on its own axis, 'post-prediction input', and does not by itself make a task end-anchored.
The v10 subtype end_dependent_other is withdrawn. Every task that v10 coded end_dependent_other, or that sits in a study in
which either AI of end_subtype.py named end_dependent_other, or that round 11 item 5 restored with an end-anchored subtype
still open (FT0830, FT0048), is read again: both AIs read the whole report and give, per task, (1) the window of the measured
clinical input once the post-prediction items are set aside and (2) the post-prediction items it contains.
Same window from both AIs -> the task's design (admission_fixed_window -> single_time_point; end_relative_window ->
end_anchored fixed_history; whole_stay -> end_anchored whole_stay; repeated -> repeated; not_stated -> unclassified
(missing)); different -> 'unclassified (coders differ: ...)'. Post-prediction input: both list items -> flagged with the
items both name (or all named when they name different items); one only -> 'coders differ'.
Calls: runs/v2/post_info_calls.jsonl; output: paper/src/generated621/post_info.json; --apply rewrites the task.design values
in runs/v2/final_items.jsonl (old value kept in 'v11_post_info').
Usage: CODING_ITEMS=v2 python -I post_info.py [--apply]"""
import collections, concurrent.futures as cf, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = '/data2/project/ahnbi_c2/paper_EHR_survival_review'
CV = os.path.join(ROOT, 'results/derived/search_v3/coding_v1'); R2 = os.path.join(CV, 'runs/v2')
OUTD = os.path.join(ROOT, 'paper/src/generated621')
sys.path.insert(0, CV)
import coding_field_rules as FRM, coding_render as CR, analysis_export as AE
FRM.CALLS = os.path.join(R2, 'post_info_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
WIN = ['admission_fixed_window', 'end_relative_window', 'whole_stay', 'repeated', 'not_stated']
PI = ['total_length_of_stay', 'discharge_diagnoses_or_codes', 'during_stay_event_indicators', 'measurement_or_image_at_end',
      'discharge_note', 'post_discharge_information', 'other_end_information']
PIL = {'total_length_of_stay': 'total length of stay', 'discharge_diagnoses_or_codes': 'discharge diagnoses',
       'during_stay_event_indicators': 'events during the stay', 'measurement_or_image_at_end': 'measurement or image at the end',
       'discharge_note': 'discharge note', 'post_discharge_information': 'post-discharge information', 'other_end_information': 'other end information'}
P = """A systematic review of ICU mortality-prediction studies classifies each evaluated prediction task by the temporal
construction of its INPUT WINDOW. Information that becomes known only at or after the end of the stay is recorded
separately as POST-PREDICTION INPUT and does not by itself decide the window. Post-prediction items are: total length of
stay; discharge diagnoses or codes; indicators of events 'during the hospitalization/ICU stay'; a measurement or image
selected at the end (e.g. 'the last chest radiograph during the ICU stay', a value 'at ICU discharge'); the discharge note;
post-discharge information.

For EACH task below give:
1. base_window - the construction of the measured clinical input once the post-prediction items are set aside:
   - admission_fixed_window: one fixed window or time point relative to ICU or hospital admission (e.g. first 24 h, values at
     admission). An admission window plus one end-selected measurement or image is admission_fixed_window.
   - end_relative_window: a fixed-length window, or the last observation, placed relative to death or discharge, used as the
     input (e.g. the 24 h before discharge, the final day of life).
   - whole_stay: the measured data are taken or summarised over the stay from admission to its observed end, built once.
   - repeated: input windows formed at several times during the stay, each evaluated.
   - not_stated: the report does not give the window of the measured input.
   If the input has NO measured component other than end information, classify the end information itself: a summary over
   the stay (e.g. diagnoses coded over the admission, the discharge summary) -> whole_stay; one value at the end ->
   end_relative_window.
2. post_info - the post-prediction items contained in that task's evaluated input (empty list if none):
   total_length_of_stay, discharge_diagnoses_or_codes, during_stay_event_indicators, measurement_or_image_at_end,
   discharge_note, post_discharge_information, other_end_information.
3. quote - a short quote or section reference for both answers.
Decide from what the report states or its described data construction; do not infer from the dataset name.

TASKS (coded; number them as given)
{tasks}

REPORT
{input}"""
OUTF = os.path.join(OUTD, 'post_info.json')
DROP = json.load(open(os.path.join(R2, 'task_scope_drop.json')))
ES = json.load(open(os.path.join(OUTD, 'end_subtype.json')))
EXTRA = {'FT0048', 'FT0830'}


def first(t):
    low = t.lower(); h = [(low.find(c), c) for c in AE.DESIGN if c in low]
    return min(h)[1] if h else None


def scope():
    rows = [json.loads(l) for l in open(os.path.join(R2, 'final_items.jsonl'))]; out = {}
    es = {f for f, v in ES.items() if 'end_dependent_other' in set(v['claude']['subtypes']) | set(v['codex']['subtypes'])}
    for r in rows:
        if r['item'] != 'task.design': continue
        f = r['paper_id']; d = set(DROP.get(f, []))
        vals = [(i, v) for i, v in enumerate((r['final'] or {}).get('values') or []) if (v.get('unit') or '').strip() not in d]
        ea = [(i, v) for i, v in vals if AE.task_class('task.design', v) == 'established' and first(v['value']) == 'end_anchored']
        if not ea: continue
        if f in es or f in EXTRA or any('end_dependent_other' in v['value'] for _, v in ea): out[f] = ea
    return out


def one(f, ea):
    tasks = '\n'.join(f"{k + 1}. {(v.get('unit') or '').strip()} :: {v['value'][:400]}" for k, (_, v) in enumerate(ea))
    item = FRM.obj(dict(task={'type': 'integer'}, base_window={'type': 'string', 'enum': WIN}, post_info={'type': 'array', 'items': {'type': 'string', 'enum': PI}}, quote=S))
    SCH = FRM.obj(dict(tasks={'type': 'array', 'items': item}))
    res = {w: FRM.ask(w, P.format(tasks=tasks, input=CR.render(f)), SCH, f'{f}@postinfo') for w in ('claude', 'codex')}
    if not all(res.values()): return f, None
    out = []
    for k, (i, v) in enumerate(ea):
        a = {w: next((t for t in res[w]['tasks'] if t['task'] == k + 1), None) for w in res}
        if not all(a.values()): out.append(dict(study=f, index=i, unit=v.get('unit'), old=v['value'], window='differ', post_info='differ', missing_answer=True, claude=a['claude'], codex=a['codex'])); continue
        wa, wb = a['claude']['base_window'], a['codex']['base_window']
        pa, pb = set(a['claude']['post_info']), set(a['codex']['post_info'])
        pi = sorted(pa & pb) or sorted(pa | pb) if pa and pb else ([] if not pa and not pb else 'differ')
        out.append(dict(study=f, index=i, unit=v.get('unit'), old=v['value'], window=wa if wa == wb else 'differ', post_info=pi, claude=a['claude'], codex=a['codex']))
    return f, out


HEAD = re.compile(r'^(\[[^\]]*\]\s*)?(.*?)(end_anchored(\s*\[[^\]]*\])?)\s*(\((explicit|structural)\))?\s*:?\s*', re.S)


def window_open(old, f):
    """The window is re-decided for v10 end_dependent_other tasks, end-anchored tasks without a subtype, and FT0830 (subtype
    disagreement left by item 5); fixed_history / whole_stay tasks settled earlier keep their design."""
    return 'end_dependent_other' in old or f == 'FT0830' or not re.search(r'\[(fixed_history|whole_stay)', old)


def new_value(t):
    old = t['old']; m = HEAD.match(old); lab = (m.group(1) or '') + (m.group(2) or ''); basis = m.group(5) or '(structural)'
    rest = old[m.end():]; endm = re.search(r'end:\s*([^\];]+)', m.group(4) or ''); end = endm.group(1).strip() if endm else 'not stated'
    pi = t['post_info']
    tag = '' if not pi else ' [post-prediction input: coders differ]' if pi == 'differ' else ' [post-prediction input: ' + ', '.join(PIL[p] for p in pi) + ']'
    w = t['window']
    if not window_open(t['old'], t.get('study')):   # subtype settled before round 11: keep the design, add the post-prediction tag
        return f"{lab}{m.group(3)}{tag} {basis}: {rest}" if tag else old
    if w == 'differ':
        return f"{lab}unclassified (coders differ: input window {t['claude']['base_window'] if t.get('claude') else '?'} (Claude) vs {t['codex']['base_window'] if t.get('codex') else '?'} (Codex)){tag}: {rest}"
    head = {'admission_fixed_window': 'single_time_point', 'end_relative_window': f'end_anchored [fixed_history; end: {end}]',
            'whole_stay': f'end_anchored [whole_stay; end: {end}]', 'repeated': 'repeated',
            'not_stated': 'unclassified (missing: window of the measured input once post-prediction items are set aside)'}[w]
    return f"{lab}{head}{tag} {basis}: {rest}"


def main(apply):
    sc = scope(); print('studies', len(sc), 'tasks', sum(map(len, sc.values())), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: R = dict(ex.map(lambda kv: one(*kv), sc.items()))
    failed = [f for f, v in R.items() if v is None]
    json.dump({f: v for f, v in R.items() if v}, open(OUTF, 'w'), ensure_ascii=False, indent=1)
    allt = [t for v in R.values() if v for t in v]
    print('window', collections.Counter(t['window'] for t in allt))
    print('post_info', collections.Counter('differ' if t.get('post_info') == 'differ' else bool(t.get('post_info')) for t in allt))
    print('failed', failed, flush=True)
    if not apply: return
    assert not failed
    rows = [json.loads(l) for l in open(os.path.join(R2, 'final_items.jsonl'))]
    for r in rows:
        if r['item'] != 'task.design' or r['paper_id'] not in R: continue
        vals = r['final']['values']; r['v11_post_info'] = []
        for t in R[r['paper_id']]:
            nv = new_value(t); r['v11_post_info'].append(dict(index=t['index'], old=vals[t['index']]['value'], new=nv))
            vals[t['index']] = dict(vals[t['index']], value=nv)
        est = [v for v in vals if AE.task_class('task.design', v) == 'established']
        if len(est) < len(vals): r['final']['status'] = 'unclear'
    with open(os.path.join(R2, 'final_items.jsonl'), 'w') as fo:
        for r in rows: fo.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('applied', sum(1 for r in rows if r.get('v11_post_info')))


if __name__ == '__main__':
    main('--apply' in sys.argv)
