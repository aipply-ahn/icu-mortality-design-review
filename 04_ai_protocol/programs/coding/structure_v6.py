"""Apply the v6 rules (rules_v6.py) to all 621 reports for the seven prediction-structure items (author decision on
의견요청25 v6, 2026-11-24): task.design, task.schedule, task.prediction_time, task.history_start, task.training_records,
task.evaluation_records, task.record_clock_time.
Neither the existing coding nor the new one wins by default:
1. both AIs code the seven items blind (whole report, v6 general and field rules, search log), without the existing coding;
2. items on which the two codings agree mechanically (same status and same category heads / value text) are agreed;
3. otherwise a writer (alternating by report) sees both codings with their evidence and writes the coding the whole report
   supports (or states that they mean the same); the other AI checks each item against the whole report, including
   counter-evidence; a rejected item is revised once and checked again; still rejected -> unresolved.
Output runs/v2/structure_v6.jsonl (per report x item: blind codings, outcome agreed / reconciled / unresolved / failed,
final). final_items.jsonl is updated only by --apply (before: final_items_before_v6.jsonl): agreed / reconciled replace the
coding (final_before_v6 kept, how += '+v6'); unresolved keep the current coding with v6_flag='unresolved'.
Usage: CODING_ITEMS=v2 structure_v6.py [--workers N] [FT ...] | structure_v6.py --apply"""
import collections, concurrent.futures as cf, hashlib, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS
import coding_residual as CRS, coding_author_v3 as A3, coding_author_v4 as A4, rules_v6 as R6, reverify as RV
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'structure_v6_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
ITEMS = ['task.design', 'task.schedule', 'task.prediction_time', 'task.history_start', 'task.training_records',
         'task.evaluation_records', 'task.record_clock_time']
INTRO = """You are coding a report for a methodological systematic review of machine-learning models that predict mortality of
intensive care unit (ICU) patients from structured EHR data. Below are the coding rules, the items, and the whole report:
body paragraphs, tables (cell by cell), figures (printed elements) and supplementary text, each piece with its ID.

GENERAL RULES (v6; rule 12 keeps prediction design, schedule, records per stay and record clock time apart)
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

{pairs}

REPORT
{input}"""
CHECK = INTRO + """
TASK (check). For each item below, two independent codings and a reconciled coding are given. Read the whole report, including
text no coder cites, and judge the reconciled coding: accept (complete, accurate, correctly linked, rules applied as written)
or reject (say what is wrong in one or two sentences, citing IDs).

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
    return {y['item']: y for y in (x or {}).get('items', []) if y.get('item') in items}


def run_report(fid):
    inp = CR.render(fid); T = FRM.texts(fid); K = dict(kw(), input=inp)
    ISCH = RV.item_schema(ITEMS)
    BS = FRM.obj(dict(search_log={'type': 'array', 'items': FRM.obj(dict(id=S, note=S))}, items={'type': 'array', 'items': ISCH}))
    b = {w: FRM.ask(w, BLIND.format(**K), BS, f'{fid}@v6-blind') for w in ('claude', 'codex')}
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
        WS = FRM.obj(dict(items={'type': 'array', 'items': ISCH}))
        KS = FRM.obj(dict(items={'type': 'array', 'items': FRM.obj(dict(item={'type': 'string', 'enum': diff}, verdict={'type': 'string', 'enum': ['accept', 'reject']}, problem=S))}))
        w = FRM.ask(writer, WRITE.format(pairs=pairs, **K), WS, f'{fid}@v6-write')
        W = items_of(w, diff); hist = collections.defaultdict(list); todo = [i for i in diff if i in W]
        for i in diff:
            if i not in W: out[i] = dict(outcome='failed', step='write: item missing')
        for rnd in ('', '-rev'):
            if not todo: break
            cp = '\n\n'.join(f"[{i}]\nCODING A: {CS.show(A[i])}\nCODING B: {CS.show(B[i])}\nRECONCILED: {CS.show(W[i])}" for i in todo)
            k = FRM.ask(checker, CHECK.format(pairs=cp, **K), KS, f'{fid}@v6-check{rnd}')
            kv = {y['item']: y for y in (k or {}).get('items', [])}; rej = []
            miss = [i for i in todo if i not in kv]
            if miss and k:   # checker answered but left items out: ask again for those items only
                mp = '\n\n'.join(f"[{i}]\nCODING A: {CS.show(A[i])}\nCODING B: {CS.show(B[i])}\nRECONCILED: {CS.show(W[i])}" for i in miss)
                k2 = FRM.ask(checker, CHECK.format(pairs=mp, **K), KS, f'{fid}@v6-check{rnd}-miss')
                kv.update({y['item']: y for y in (k2 or {}).get('items', []) if y['item'] in miss})
            for i in todo:
                v = kv.get(i)
                if not v: out[i] = dict(outcome='failed', step='check: item missing', proposed=W[i]); continue
                hist[i].append(v)
                if v['verdict'] == 'accept': out[i] = dict(outcome='reconciled', final=W[i], writer=writer, checks=hist[i])
                elif rnd: out[i] = dict(outcome='unresolved', proposed=W[i], writer=writer, checks=hist[i])
                else: rej.append(i)
            if not rej: break
            rp = '\n\n'.join(f"[{i}]\nCODING A: {CS.show(A[i])}\nCODING B: {CS.show(B[i])}\nYOUR RECONCILED CODING: {CS.show(W[i])}\nCHECKER: {kv[i]['problem']}" for i in rej)
            rv = FRM.ask(writer, WRITE.format(pairs=rp + '\n\nRevise the reconciled coding of these items in the light of the checker\'s objection (keep it if the report supports it, and say why).', **K), WS, f'{fid}@v6-revise')
            RVd = items_of(rv, rej)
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
        res.append(dict(paper_id=fid, item=i, blind_claude=A.get(i), blind_codex=B.get(i), **o))
    return res


def apply():
    b = os.path.join(OUT, 'final_items_before_v6.jsonl')
    if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'final_items.jsonl'), b)
    rows = [json.loads(l) for l in open(b)]; R = {(r['paper_id'], r['item']): r for r in rows}
    n = collections.Counter()
    for o in map(json.loads, open(os.path.join(OUT, 'structure_v6.jsonl'))):
        r = R[(o['paper_id'], o['item'])]
        if o['outcome'] in ('agreed', 'reconciled'):
            ch = sig(o['final']) != sig(r['final'])
            r['final_before_v6'] = r['final']; r['final'] = o['final']; r['how'] = (r.get('how') or '') + '+v6'; r['v6'] = o['outcome'] + ('_changed' if ch else '_same')
            r.pop('reverify_flag', None)   # superseded by the v6 decision on this item
            n[r['v6']] += 1
        else:
            r['v6_flag'] = o['outcome']; n['flag_' + o['outcome']] += 1
    with open(os.path.join(OUT, 'final_items.jsonl'), 'w') as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('applied', dict(n), flush=True)


def main():
    if '--apply' in sys.argv: return apply()
    w = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 8
    ids = [a for a in sys.argv[1:] if a.startswith('FT')]
    fids = ids or sorted({json.loads(l)['paper_id'] for l in open(os.path.join(OUT, 'final_items.jsonl'))})
    print('reports', len(fids), flush=True)
    with cf.ThreadPoolExecutor(w) as ex: res = [y for x in ex.map(run_report, fids) for y in x]
    p = os.path.join(OUT, 'structure_v6.jsonl' if not ids else 'structure_v6_pilot.jsonl')
    with open(p, 'w') as f:
        for r in res: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    for i in ITEMS:
        print(i, dict(collections.Counter(r['outcome'] for r in res if r['item'] == i)), flush=True)
    print('failed items', sum(r['outcome'] == 'failed' for r in res), flush=True)


if __name__ == '__main__':
    main()
