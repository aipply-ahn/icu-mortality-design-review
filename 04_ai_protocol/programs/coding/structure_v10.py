"""Round 10 re-review of the prediction design under rule 12a-v10 (author decision 2026-12-09, 프롬프트_20261209b; rules_v10.py):
end_anchored with subtypes (fixed_history / whole_stay / end_dependent_other), outcome-conditioned placement as end_anchored,
task inventory kept through reconciliation (a reconciled coding must map every task of both blind codings; a task that
disappears without a mapping is rejected mechanically), and the checker rejects only for the task list or design content.
Derived from structure_v9.py. Same procedure as structure_v6.py for
the seven prediction-structure items (task.design, task.schedule, task.prediction_time, task.history_start,
task.training_records, task.evaluation_records, task.record_clock_time):
1. both AIs code the seven items blind (whole report, v9 rules, search log), without the existing coding;
2. items on which the two codings agree mechanically are agreed;
3. otherwise a writer (alternating by report) reconciles from the whole report and the other AI checks it, including
   counter-evidence; a rejected item is revised once and checked again; still rejected -> unresolved.
Scope (--scope file): reports with an 'other structure' design value and reports whose v9 design stayed unresolved. Output
runs/v2/structure_v10.jsonl. --apply (before: final_items_before_v10.jsonl): agreed / reconciled replace the coding
(final_before_v10 kept, how += '+v10'); unresolved keep the current coding with v10_flag.
Usage: CODING_ITEMS=v2 structure_v10.py --scope FILE [--workers N] [FT ...] | structure_v10.py --apply"""
import collections, concurrent.futures as cf, hashlib, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS
import coding_residual as CRS, coding_author_v3 as A3, coding_author_v4 as A4, rules_v10 as R6, reverify as RV
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'structure_v10_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
ITEMS = ['task.design', 'task.schedule', 'task.prediction_time', 'task.history_start', 'task.training_records',
         'task.evaluation_records', 'task.record_clock_time']
INTRO = """You are coding a report for a methodological systematic review of machine-learning models that predict mortality of
intensive care unit (ICU) patients from structured EHR data. Below are the coding rules, the items, and the whole report:
body paragraphs, tables (cell by cell), figures (printed elements) and supplementary text, each piece with its ID.

GENERAL RULES (v10; rule 12a-v10 classifies the design by the temporal construction of the evaluated input, with end_anchored subtypes; schedule, records per stay and record clock time stay apart)
{rules}

FIELD RULES (fixed; apply them, do not make new rules)
{field_rules}
{remind}
{principle}
{read_b}

ITEMS
{items}
"""
BLIND = INTRO + """
TASK. Search the whole report systematically (methods: data, cohort, preprocessing, task and label definitions, model
input/output, validation; results; every table and figure with notes and captions; supplementary text). In search_log
list every piece (ID) that bears on any item with a short note, including pieces that contradict others. Then code each
item from everything found: one value per task / dataset where they differ, linked to the right unit; cite IDs; quote only
printed text; mark prediction times printed vs constructed (rule 12b). Use not_reported only after the whole report was
searched; unclear when the printed text addresses the item but leaves it open. Code every item exactly once.

REPORT
{input}"""
WRITE = INTRO + """
TASK (reconcile). Two coders coded the items below independently from the whole report. Their codings differ (CODING A,
CODING B). Neither is right by default, and earlier codings play no part. For each item, read the whole report, weigh the
evidence and counter-evidence of both, and give the coding the report supports under the rules (A, B, a combination, or
something else the report supports). Say in rationale which printed pieces decide it.
TASK INVENTORY (task.design and every item coded per task): first list in task_map every task unit of CODING A and of CODING B
and give its fate: 'kept' (present in your coding, give target_unit), 'same_as' (the same task as another listed unit, merged
into target_unit), or 'not_a_mortality_task' (no mortality outcome is evaluated for it). Do not judge eligibility of
cohorts, inputs or experiments here: experiment scope is decided in a later step, so keep every evaluated mortality task.
Never drop a task because another task of the report is unclear, and keep clearly classified tasks even when some other task
stays unclassified.

{pairs}

REPORT
{input}"""
CHECK = INTRO + """
TASK (check). For each item below, two independent codings and a reconciled coding are given. Read the whole report, including
text no coder cites, and judge the reconciled coding: accept (complete, accurate, correctly linked, rules applied as written)
or reject (say what is wrong in one or two sentences, citing IDs). Reject only for the task list (a task missing, wrongly
merged or wrongly split) or for design-relevant content (category, subtype, placement, basis, evidence or linkage to the
task). Side issues that do not change these (e.g. a remark about an inconsistency elsewhere in the report, wording, a horizon
printed differently in a caption) are not grounds for rejection: accept and give them in note.
Eligibility of cohorts, inputs or experiments is decided in a later step and is not judged here: every evaluated
mortality task stays in the list.

{pairs}

REPORT
{input}"""


def kw(fid=None):
    return dict(rules='\n'.join(f'- {r}' for r in R6.general_rules()),
                field_rules='\n'.join(f'- {i}: {R6.field_rules().get(i)}' for i in ITEMS),
                remind=CRS.REMIND, principle=A3.PRINCIPLE, read_b=A4.READ_B,
                items='\n'.join(f'- {i}: {RUN.ITEMS["items"][i]}' for i in ITEMS))


def sig(a):
    """mechanical signature: status + normalised value texts (unit + category head + quoted text)."""
    if not a: return None
    vs = sorted(re.sub(r'[^a-z0-9]+', '', f"{v.get('unit', '')}|{v.get('value', '')}".lower()) for v in a.get('values') or [])
    return (a['status'], tuple(vs))


def items_of(x, items):
    # a model sometimes returns one item twice (classified values and unclear values as separate entries); the v6/v9 version
    # kept only the last entry and so dropped tasks. Merge the entries: values in order, evidence ids united, status 'unclear'
    # when the entries' statuses differ and one is 'unclear', else the first reported status.
    out = {}
    for y in (x or {}).get('items', []):
        i = y.get('item')
        if i not in items: continue
        if i not in out: out[i] = dict(y, values=list(y.get('values') or []), evidence_ids=list(y.get('evidence_ids') or [])); continue
        o = out[i]; o['values'] += list(y.get('values') or [])
        o['evidence_ids'] += [e for e in y.get('evidence_ids') or [] if e not in o['evidence_ids']]
        st = {o.get('status'), y.get('status')}
        if len(st) > 1: o['status'] = 'unclear' if 'unclear' in st else ('reported' if 'reported' in st else o.get('status'))
        if y.get('rationale'): o['rationale'] = ((o.get('rationale') or '') + ' | ' + y['rationale']).strip(' |')
        o['merged_entries'] = o.get('merged_entries', 1) + 1
    return out


def run_report(fid):
    inp = CR.render(fid); T = FRM.texts(fid); K = dict(kw(), input=inp)
    ISCH = RV.item_schema(ITEMS)
    BS = FRM.obj(dict(search_log={'type': 'array', 'items': FRM.obj(dict(id=S, note=S))}, items={'type': 'array', 'items': ISCH}))
    b = {w: FRM.ask(w, BLIND.format(**K), BS, f'{fid}@v10-blind') for w in ('claude', 'codex')}
    if not all(b.values()): return [dict(paper_id=fid, item=i, outcome='failed', step='blind') for i in ITEMS]
    A, B = items_of(b['claude'], ITEMS), items_of(b['codex'], ITEMS)
    out = {}; diff = []
    for i in ITEMS:
        if i not in A or i not in B: out[i] = dict(outcome='failed', step='blind: item missing'); continue
        if sig(A[i]) == sig(B[i]): out[i] = dict(outcome='agreed', final=A[i])
        else: diff.append(i)
    if diff:
        writer = ('claude', 'codex')[int(hashlib.sha256(fid.encode()).hexdigest(), 16) % 2]; checker = 'codex' if writer == 'claude' else 'claude'
        pairs = '\n\n'.join(f"[{i}]\nCODING A: {CS.show(A[i])}\nCODING B: {CS.show(B[i])}" for i in diff)
        TM = FRM.obj(dict(source={'type': 'string', 'enum': ['A', 'B']}, unit=S, fate={'type': 'string', 'enum': ['kept', 'same_as', 'not_a_mortality_task']}, target_unit=S, reason=S))
        WS = FRM.obj(dict(task_map={'type': 'array', 'items': TM}, items={'type': 'array', 'items': ISCH}))
        KS = FRM.obj(dict(items={'type': 'array', 'items': FRM.obj(dict(item={'type': 'string', 'enum': diff}, verdict={'type': 'string', 'enum': ['accept', 'reject']}, problem=S, note=S))}))
        w = FRM.ask(writer, WRITE.format(pairs=pairs, **K), WS, f'{fid}@v10-write')
        W = items_of(w, diff); hist = collections.defaultdict(list); todo = [i for i in diff if i in W]
        tmap = {'w': (w or {}).get('task_map') or []}
        for i in diff:
            if i not in W: out[i] = dict(outcome='failed', step='write: item missing')
        for rnd in ('', '-rev'):
            if not todo: break
            cp = '\n\n'.join(f"[{i}]\nCODING A: {CS.show(A[i])}\nCODING B: {CS.show(B[i])}\nRECONCILED: {CS.show(W[i])}" for i in todo)
            k = FRM.ask(checker, CHECK.format(pairs=cp, **K), KS, f'{fid}@v10-check{rnd}')
            kv = {y['item']: y for y in (k or {}).get('items', [])}; rej = []
            miss = [i for i in todo if i not in kv]
            if miss and k:   # checker answered but left items out: ask again for those items only
                mp = '\n\n'.join(f"[{i}]\nCODING A: {CS.show(A[i])}\nCODING B: {CS.show(B[i])}\nRECONCILED: {CS.show(W[i])}" for i in miss)
                k2 = FRM.ask(checker, CHECK.format(pairs=mp, **K), KS, f'{fid}@v10-check{rnd}-miss')
                kv.update({y['item']: y for y in (k2 or {}).get('items', []) if y['item'] in miss})
            if 'task.design' in todo:   # mechanical inventory check: every blind task.design unit mapped, kept/same_as targets present
                bl = [('A', v.get('unit') or '') for v in A['task.design'].get('values') or []] + [('B', v.get('unit') or '') for v in B['task.design'].get('values') or []]
                tm = tmap.get('r' if rnd else 'w') or tmap['w']; nrm = lambda x: re.sub(r'[^a-z0-9]+', '', (x or '').lower())
                mapped = {(t.get('source'), nrm(t.get('unit'))) for t in tm}
                wu = {nrm(v.get('unit')) for v in W['task.design'].get('values') or []}
                miss_map = [u for s_, u in bl if (s_, nrm(u)) not in mapped and nrm(u)]
                hd = lambda x: nrm((x or '').split(' | ')[0])   # task part of a unit label, without model / dataset qualifiers
                wh = {hd(v.get('unit')) for v in W['task.design'].get('values') or []}
                bad_t = [t.get('target_unit') for t in tm if t.get('fate') in ('kept', 'same_as') and nrm(t.get('target_unit')) not in wu
                         and not hd(t.get('target_unit')).startswith('alltasks') and not hd(t.get('target_unit')).startswith('allother')
                         and not all(hd(p_) in wh for p_ in re.split(r';\s*', (t.get('target_unit') or '').split(' | ')[0]) if p_.strip())
                         and len(W['task.design'].get('values') or []) > 1]
                if (miss_map or bad_t) and len(bl) > 1:
                    kv['task.design'] = dict(item='task.design', verdict='reject', problem='task inventory: ' + (f'blind task units not mapped: {miss_map[:6]}' if miss_map else '') + (f'; mapped targets missing from the reconciled coding: {bad_t[:6]}' if bad_t else ''), auto=True)
            for i in todo:
                v = kv.get(i)
                if not v: out[i] = dict(outcome='failed', step='check: item missing', proposed=W[i]); continue
                hist[i].append(v)
                if v['verdict'] == 'accept': out[i] = dict(outcome='reconciled', final=W[i], writer=writer, checks=hist[i])
                elif rnd: out[i] = dict(outcome='unresolved', proposed=W[i], writer=writer, checks=hist[i])
                else: rej.append(i)
            if not rej: break
            rp = '\n\n'.join(f"[{i}]\nCODING A: {CS.show(A[i])}\nCODING B: {CS.show(B[i])}\nYOUR RECONCILED CODING: {CS.show(W[i])}\nCHECKER: {kv[i]['problem']}" for i in rej)
            rv = FRM.ask(writer, WRITE.format(pairs=rp + '\n\nRevise the reconciled coding of these items in the light of the checker\'s objection (keep it if the report supports it, and say why).', **K), WS, f'{fid}@v10-revise')
            RVd = items_of(rv, rej); tmap['r'] = (rv or {}).get('task_map') or tmap['w']
            for i in rej:
                if i not in RVd: out[i] = dict(outcome='unresolved', proposed=W[i], writer=writer, checks=hist[i], note='revision failed')
            W.update(RVd); todo = [i for i in rej if i in RVd]
    res = []
    for i in ITEMS:
        o = out[i]
        if o.get('final'):
            f = dict(o['final'], item=i); bad = [e for e in f.get('evidence_ids', []) if e not in T]
            if bad: f['evidence_ids'] = [e for e in f['evidence_ids'] if e in T]; f['invalid_evidence_ids'] = bad
            o['final'] = f
        res.append(dict(paper_id=fid, item=i, blind_claude=A.get(i), blind_codex=B.get(i), task_map=tmap if i == 'task.design' and diff else None, **o))
    return res


def apply():
    b = os.path.join(OUT, 'final_items_before_v10.jsonl')
    if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'final_items.jsonl'), b)
    rows = [json.loads(l) for l in open(b)]; R = {(r['paper_id'], r['item']): r for r in rows}
    n = collections.Counter()
    V = [json.loads(l) for l in open(os.path.join(OUT, 'structure_v10.jsonl'))]
    # the task list is set by task.design: when the v10 design is unresolved, the report keeps all its earlier structure items
    # (otherwise the other items would list v9 task units that the kept design does not have)
    keep = {o['paper_id'] for o in V if o['item'] == 'task.design' and o['outcome'] not in ('agreed', 'reconciled')}
    for o in V:
        r = R[(o['paper_id'], o['item'])]
        if o['paper_id'] in keep:
            r['v10_flag'] = 'design_' + ('unresolved' if o['item'] == 'task.design' else 'unresolved_item_kept'); n['kept_design_unresolved'] += 1
        elif o['outcome'] in ('agreed', 'reconciled'):
            ch = sig(o['final']) != sig(r['final'])
            r['final_before_v10'] = r['final']; r['final'] = o['final']; r['how'] = (r.get('how') or '') + '+v10'; r['v10'] = o['outcome'] + ('_changed' if ch else '_same')
            for k in ('reverify_flag', 'v6_flag', 'design_flag', 'v9_flag'): r.pop(k, None)   # superseded by the v10 decision on this item
            if r.get('analysis_status') == 'pending': r['analysis_status_before_v10'] = r.pop('analysis_status')
            n[r['v10']] += 1
        else:
            r['v10_flag'] = o['outcome']; n['flag10_' + o['outcome']] += 1
    with open(os.path.join(OUT, 'final_items.jsonl'), 'w') as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('applied', dict(n), flush=True)


def main():
    if '--apply' in sys.argv: return apply()
    w = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 8
    ids = [a for a in sys.argv[1:] if a.startswith('FT')]
    fids = ids or sorted(set(open(sys.argv[sys.argv.index('--scope') + 1]).read().split()))
    print('reports', len(fids), flush=True)
    with cf.ThreadPoolExecutor(w) as ex: res = [y for x in ex.map(run_report, fids) for y in x]
    p = os.path.join(OUT, 'structure_v10.jsonl' if not ids else 'structure_v10_pilot.jsonl')
    with open(p, 'w') as f:
        for r in res: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    for i in ITEMS:
        print(i, dict(collections.Counter(r['outcome'] for r in res if r['item'] == i)), flush=True)
    print('failed items', sum(r['outcome'] == 'failed' for r in res), flush=True)


if __name__ == '__main__':
    main()
