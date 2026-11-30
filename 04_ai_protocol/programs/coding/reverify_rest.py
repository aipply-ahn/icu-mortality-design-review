"""Complete the independent re-verification for the three V fields (author decision on 의견요청25 v6, 2026-11-24: apply the
same procedure to every report so that interpretations are applied consistently): processing.fit_scope, validation.route,
processing.post_prediction_information rows not covered by reverify.py (which took all non-supported rows plus samples).
Same procedure and prompts as reverify.py (blind coding -> comparison -> check by the other AI -> one revision -> unresolved),
with the v6 general rules (rules_v6.py; Reading A superseded, Reading B kept). The existing coding is the current
final_items.jsonl. Output runs/v2/reverify_rest.jsonl (calls reverify_rest_calls.jsonl); --apply writes final_items.jsonl
(before: final_items_before_reverify_rest.jsonl; how += '+reverify', reverify_flag='unresolved' as in reverify.py).
Usage: CODING_ITEMS=v2 reverify_rest.py [--workers N] [FT ...] | reverify_rest.py --apply"""
import collections, concurrent.futures as cf, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, reverify as RV, rules_v6 as R6, coding_residual as CRS, coding_author_v3 as A3, coding_author_v4 as A4
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'reverify_rest_calls.jsonl'); FRM._cache = None
ITEMS = RV.V_ITEMS


def intro_kw(items, rules):
    return dict(rules='\n'.join(f'- {r}' for r in R6.general_rules()),
                field_rules='\n'.join(f'- {i}: {rules.get(i) or "(no field rule: the item definition and the general rules apply)"}' for i in items),
                remind=CRS.REMIND, principle=A3.PRINCIPLE, readings=A4.READ_B, items='\n'.join(f'- {i}: {RUN.ITEMS["items"][i]}' for i in items))


RV.intro_kw = intro_kw


def main():
    if '--apply' in sys.argv:
        b = os.path.join(OUT, 'final_items_before_reverify_rest.jsonl')
        if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'final_items.jsonl'), b)
        rows = [json.loads(l) for l in open(b)]; R = {(r['paper_id'], r['item']): r for r in rows}; n = collections.Counter()
        for o in map(json.loads, open(os.path.join(OUT, 'reverify_rest.jsonl'))):
            r = R[(o['paper_id'], o['item'])]; n[o['outcome']] += 1
            if o['outcome'] == 'modified': r['final_before_reverify'] = r['final']; r['final'] = o['after']; r['how'] = (r.get('how') or '') + '+reverify'
            elif o['outcome'] == 'unresolved': r['reverify_flag'] = 'unresolved'
        with open(os.path.join(OUT, 'final_items.jsonl'), 'w') as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print('applied', dict(n)); return
    w = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 6
    ids = {a for a in sys.argv[1:] if a.startswith('FT')}
    rows = [json.loads(l) for l in open(os.path.join(OUT, 'final_items.jsonl'))]; R = {(r['paper_id'], r['item']): r for r in rows}
    done = {(o['paper_id'], o['item']) for o in map(json.loads, open(os.path.join(OUT, 'reverify.jsonl')))}
    rules = R6.field_rules(); want = collections.defaultdict(list)
    for (f, i), r in sorted(R.items()):
        if i in ITEMS and (f, i) not in done and r['final'] and (not ids or f in ids): want[f].append(i)
    print('reports', len(want), 'rows', sum(map(len, want.values())), flush=True)
    with cf.ThreadPoolExecutor(w) as ex: res = [y for x in ex.map(lambda f: RV.verify_report(f, want[f], R, rules), sorted(want)) for y in x]
    with open(os.path.join(OUT, 'reverify_rest.jsonl'), 'w') as f:
        for o in res: f.write(json.dumps(o, ensure_ascii=False) + '\n')
    for it in ITEMS:
        xs = [o for o in res if o['item'] == it]
        print(it, len(xs), dict(collections.Counter(o['outcome'] for o in xs)), flush=True)
    print('failed items', sum(o['outcome'] == 'failed' for o in res), flush=True)


if __name__ == '__main__':
    main()
