"""Round 10 step 1 (author approval 2026-12-09, 프롬프트_20261209b): clear the stale analysis_status 'pending' left on fields that the
v9 re-review settled (agreed / reconciled) -- a data-state error of the v9 apply, no new AI judgment.
Checks: (1) the field's current final equals the v9 final (so the settled decision is what is in place); (2) after
analysis_export, only these fields change class; (3) every other field's export is unchanged.
Before: runs/v2/final_items_before_stalefix.jsonl. Usage: CODING_ITEMS=v2 python -I fix_stale_v9.py"""
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import structure_v9 as S9
OUT = S9.OUT
def main():
    p = os.path.join(OUT, 'final_items.jsonl'); b = os.path.join(OUT, 'final_items_before_stalefix.jsonl')
    if not os.path.exists(b): shutil.copy(p, b)
    rows = [json.loads(l) for l in open(b)]
    V = {(o['paper_id'], o['item']): o for o in map(json.loads, open(os.path.join(OUT, 'structure_v9.jsonl')))}
    fixed = []; skipped = []
    for r in rows:
        o = V.get((r['paper_id'], r['item']))
        if not o or o['outcome'] not in ('agreed', 'reconciled') or r.get('analysis_status') != 'pending' or r.get('v9_flag'): continue
        if S9.sig(r['final']) != S9.sig(o['final']): skipped.append((r['paper_id'], r['item'])); continue   # check 1
        r['analysis_status_before_stalefix'] = r.pop('analysis_status'); r['stalefix'] = 'v9 settled; stale pending cleared (round10)'
        fixed.append((r['paper_id'], r['item']))
    with open(p, 'w') as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    json.dump(dict(fixed=fixed, skipped_final_differs=skipped), open(os.path.join(HERE, 'v10', 'stalefix.json'), 'w'), indent=1)
    print('fixed', len(fixed), 'studies', len({f for f, _ in fixed}), 'skipped (final differs from v9)', skipped)
if __name__ == '__main__': main()
