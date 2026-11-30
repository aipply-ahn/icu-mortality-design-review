"""Re-coding of the reports whose coding input changed (2026-11-21; author: '구조화 전문의 표 셀로 대체'). v4 did not
transcribe tables labelled with roman numerals and tables printed as images in publisher XML; coding_render.py now adds
them from the structured full text (see its doc). The reports whose input changed (runs/v2/recode_reports.json) are
coded again from scratch with the same pipeline and the rules fixed so far (no new rule round):
  1 coding        coding_run.py (Claude + Codex, all groups; answers reused only for an identical prompt)
  2 compare       coding_compare (written to runs/v2/recode/compare_r1.jsonl)
  3 consensus     coding_consensus, blind X/Y (runs/v2/recode/items_r2.jsonl)
  4 field rules   open cases: the fixed rule of the item (field_rules_decided.json: agreed + decided rules) applied as in
                  coding_field_decide.settle_case (judge each coding; else rewrite under the rule and check)
  5 re-check      final rows of the five key fields re-checked under the decided rule (coding_field_decide.recheck)
  6 mechanical    task.time_of_day_discussed 'no' -> not_reported
  7 residual      still open: coding_residual.settle (settled / input_gap / two_readings; swapped writer once)
Then the rows of these reports replace their rows in final_items.jsonl and author_queue.jsonl (before: runs/v2/
before_recode/). LLM calls of stages 4-7: runs/v2/recode_calls.jsonl. Stops after stage 1 if any coding call has no
answer for the current input (re-run later; answers are reused).
A second batch (2026-11-21, objects recovered from page images, object_recover.py) runs with --tag r2: reports
runs/v2/recode_reports_r2.json, work dir runs/v2/recode_r2, backups runs/v2/before_recode_r2, calls recode_r2_calls.jsonl,
log recode_r2_applied.jsonl. The merge always starts from the backup of the same tag.
Usage: coding_recode.py [--workers N] [--tag r2]"""
import collections, concurrent.futures as cf, hashlib, json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_compare as CMP, coding_consensus as CS, coding_render as CR
import coding_field_rules as FRM, coding_field_decide as FD, coding_residual as CRS
TAG = sys.argv[sys.argv.index('--tag') + 1] if '--tag' in sys.argv else ''
SFX = '_' + TAG if TAG else ''
OUT = RUN.OUT; TMP = os.path.join(OUT, 'recode' + SFX); BK = os.path.join(OUT, 'before_recode' + SFX)
FRM.CALLS = os.path.join(OUT, f'recode{SFX}_calls.jsonl'); FRM._cache = None
NORULE = '(no field rule: the item definition and the general rules apply)'


def coding_complete(ids):
    ok = set()
    for l in open(os.path.join(OUT, 'calls.jsonl')):
        r = json.loads(l)
        if r.get('answer'): ok.add((r['paper_id'], r['group'], r['assessor'], r['prompt_sha256']))
    miss = 0
    for fid in ids:
        rep = CR.render(fid)
        for g in RUN.ITEMS['groups']:
            ps = hashlib.sha256(RUN.prompt_for(g, rep).encode()).hexdigest()
            miss += sum((fid, g, w, ps) not in ok for w in ('claude', 'codex'))
    return miss


def main():
    workers = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 10
    ids = json.load(open(os.path.join(OUT, f'recode_reports{SFX}.json'))); S = set(ids)
    env = dict(os.environ, CODING_ITEMS=RUN.ITEMS['version'])
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'coding_run.py'), *ids, '--workers', str(workers)], env=env, check=True)
    miss = coding_complete(ids)
    print('stage 1 coding: missing calls', miss, flush=True)
    if miss: print('RECODE_INCOMPLETE'); return
    os.makedirs(TMP, exist_ok=True); os.makedirs(BK, exist_ok=True)
    for n in ('final_items', 'author_queue', 'compare_r1', 'items_r2', 'input_gaps'):
        if not os.path.exists(os.path.join(BK, n + '.jsonl')): shutil.copy(os.path.join(OUT, n + '.jsonl'), os.path.join(BK, n + '.jsonl'))
    lk = os.path.join(TMP, 'calls.jsonl')
    if not os.path.exists(lk): os.symlink(os.path.join(OUT, 'calls.jsonl'), lk)
    CMP.OUT = TMP; CS.OUT = TMP
    sys.argv = ['x', *ids, '--workers', str(workers)]
    CMP.main(); CS.main()
    rows = [json.loads(l) for l in open(os.path.join(TMP, 'items_r2.jsonl'))]
    rules = json.load(open(os.path.join(OUT, 'field_rules_decided.json')))['rules']
    log = []
    # 4 field rules on open cases
    Q = [r for r in rows if r['final'] is None and r.get('claude') and r.get('codex') and r['item'] in rules]
    with cf.ThreadPoolExecutor(workers) as ex: res = list(ex.map(lambda q: FD.settle_case(q, rules[q['item']]), Q))
    for q, o in zip(Q, res):
        if o['outcome'] != 'open': q['final'], q['how'] = o['final'], o['outcome']
        else: q['field_decide'] = o
        log.append(dict(paper_id=q['paper_id'], item=q['item'], stage='field_rule', **{a: b for a, b in o.items() if a != 'final'}))
    print('stage 4', dict(collections.Counter(x['outcome'] for x in log)), flush=True)
    # 5 re-check of final rows of the key fields
    rc = [r for r in rows if r['final'] is not None and r['item'] in FD.DEC['recheck_final'] and r['how'] in ('agree_r1', 'consensus_A', 'consensus_B', 'consensus_equivalent', 'consensus_written')
          and (r['final']['status'] == 'reported' or (r['final']['status'] == 'unclear' and r['item'] == 'processing.post_prediction_information'))]
    with cf.ThreadPoolExecutor(workers) as ex: rres = list(ex.map(lambda r: FD.recheck(r, rules[r['item']]), rc))
    for r, o in zip(rc, rres):
        if o['outcome'] == 'field_decide_recheck': r['final_before_recheck'] = r['final']; r['final'], r['how'] = o['final'], o['outcome']
        elif o['outcome'] in ('recheck_open', 'recheck_failed_call'):
            r['final_before_recheck'] = r['final']; r['final'] = None; r['how'] = 'open (' + o['outcome'] + ')'; r['field_decide'] = o
        log.append(dict(paper_id=r['paper_id'], item=r['item'], stage='recheck', **{a: b for a, b in o.items() if a != 'final'}))
    print('stage 5', dict(collections.Counter(x['outcome'] for x in log if x['stage'] == 'recheck')), flush=True)
    # 6 mechanical time of day
    for r in rows:
        f = r['final']
        if r['item'] == 'task.time_of_day_discussed' and f and f['status'] == 'reported' and all(v['value'].strip().lower().startswith('no') for v in f['values']):
            r['final_before_mechanical'] = f; nf = dict(f, status='not_reported', values=[])
            nf['rationale'] = (f.get('rationale') or '') + ' [Earlier value: ' + '; '.join(v['value'] for v in f['values']) + '. Item definition: no discussion -> not_reported (author 2026-11-20).]'
            r['final'] = nf; r['how'] = (r.get('how') or '') + '+mechanical_tod'
    # 7 residual
    R7 = [r for r in rows if r['final'] is None and r.get('claude') and r.get('codex')]
    with cf.ThreadPoolExecutor(workers) as ex: res = list(ex.map(lambda q: CRS.settle(q, rules.get(q['item']) or NORULE), R7))
    idx = [i for i, o in enumerate(res) if o['outcome'] == 'unsettled' and o.get('written')]
    with cf.ThreadPoolExecutor(workers) as ex:
        res2 = list(ex.map(lambda i: CRS.settle(R7[i], rules.get(R7[i]['item']) or NORULE, True, res[i].get('problems', '')), idx))
    for i, o in zip(idx, res2): o['first_pass'] = {a: b for a, b in res[i].items() if a != 'final'}; o['swapped'] = True; res[i] = o
    left = []
    for q, o in zip(R7, res):
        if o['outcome'] in ('settled', 'input_gap'): q['final'], q['how'] = o['final'], 'residual_' + o['outcome']
        else: q['how'] = 'open (residual ' + o['outcome'] + ')'; left.append(dict(q, field_rule=rules.get(q['item']), residual=o))
        log.append(dict(paper_id=q['paper_id'], item=q['item'], stage='residual', **{a: b for a, b in o.items() if a != 'final'}))
    left += [dict(r) for r in rows if r['final'] is None and not (r.get('claude') and r.get('codex'))]
    print('stage 7', dict(collections.Counter(x['outcome'] for x in log if x['stage'] == 'residual')), flush=True)
    # merge
    old = [json.loads(l) for l in open(os.path.join(BK, 'final_items.jsonl'))]
    new = {(r['paper_id'], r['item']): r for r in rows}
    merged = [new.get((r['paper_id'], r['item']), r) if r['paper_id'] in S else r for r in old]
    aq = [json.loads(l) for l in open(os.path.join(BK, 'author_queue.jsonl'))]
    # cases of these reports settled by coding_residual before the re-coding are superseded as well
    aq = [x for x in aq if x['paper_id'] not in S] + left
    for name, data in (('final_items', merged), ('author_queue', aq), (f'recode{SFX}_applied', log)):
        with open(os.path.join(OUT, name + '.jsonl'), 'w') as f:
            for x in data: f.write(json.dumps(x, ensure_ascii=False) + '\n')
    ga = [dict(paper_id=x['paper_id'], item=x['item'], missing=x['written']['missing']) for x in log if x['stage'] == 'residual' and x['outcome'] == 'input_gap']
    gp = os.path.join(OUT, 'input_gaps.jsonl'); g0 = os.path.join(BK, 'input_gaps.jsonl')
    if not os.path.exists(g0): shutil.copy(gp, g0)
    gaps = [x for x in map(json.loads, open(g0)) if x['paper_id'] not in S] + [dict(x, source='recode') for x in ga]
    with open(gp, 'w') as f:
        for x in gaps: f.write(json.dumps(x, ensure_ascii=False) + '\n')
    print('reports', len(S), 'rows', len(rows), 'how', dict(collections.Counter((r.get('how') or '').split(' (')[0].split('+')[0] for r in rows)), flush=True)
    print('RECODE_DONE left for author', len(aq), 'final open', sum(1 for r in merged if r['final'] is None), 'of', len(merged), flush=True)


if __name__ == '__main__':
    main()
