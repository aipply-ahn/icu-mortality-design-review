"""Mechanical reconciliation of the verification counts (v12 review, 2026-11-30, items 3 and 4).
1. Performance rows: every row judged by perf_row_check.py (runs/v2/perf_row_check.jsonl) against the rows used in
   Figure 4A/B (runs/v2/ladder_rows.jsonl) and Figure 4C (perf_pair_verify.jsonl); first pass vs replacement rounds.
2. Value categories: unit = one coded value in one study and design group ('value use'). Round 3 targets
   (value_source_check.jsonl) and their final status; the counts in numbers621.json value_category_source are evaluations
   (one value use x one classifier of one panel, so a value used by several panels is counted once per panel).
3. Figure 3 / Table 1: per panel and design, studies carrying 'Coders differ (not classified)', split into those with
   another category (numerators unchanged) and those with only this label (in the denominator, in no numerator), with
   the bound of each leading category if all of them belonged to it.
Output: paper/src/generated621/reconcile621.json and reconcile621.md. Usage: CODING_ITEMS=v2 python -I reconcile621.py"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numbers621 as M

LOG = []
_vc = M.vc
def vc_log(item, v, d, f=None, fn=None):
    r = _vc(item, v, d, f, fn); LOG.append(((f, item, d, v), fn, 'differ' if r == 'differ' else 'round3' if isinstance(r, dict) and r.get('round') == 3 else 'classified' if r else 'not classified')); return r
M.vc = vc_log


def perf():
    R2 = M.R2; rd = lambda n: [json.loads(l) for l in open(os.path.join(R2, n))]
    P = rd('perf_row_check.jsonl'); used = {o['idx'] for o in rd('ladder_rows.jsonl')}
    pv = {o['idx'] for o in rd('perf_pair_verify.jsonl') if o['verified']}
    first = 3112   # rows of the first run (perf_row_check_run.log: 'rows 3112 studies 428'); later lines = replacement rounds
    T = collections.Counter()
    for n, o in enumerate(P):
        use = 'used in Fig 4A/B' if o['idx'] in used else 'Fig 4C pair row, not a Fig 4A/B maximum' if o['idx'] in pv else 'not used (other candidate)'
        T[(o['role'], 'first pass' if n < first else 'replacement round', 'verified' if o['verified'] else 'failed', use)] += 1
    return dict(rows_judged=len(P), unique_rows=len({o['idx'] for o in P}), first_pass=first, replacement_rounds=len(P) - first,
                by_role={r: sum(o['role'] == r for o in P) for r in ('internal', 'external')}, used_rows=len(used),
                used_not_judged=len(used - {o['idx'] for o in P}), used_failed=sum(1 for o in P if o['idx'] in used and not o['verified']),
                table=[dict(role=k[0], round=k[1], result=k[2], use=k[3], rows=v) for k, v in sorted(T.items())])


def main():
    N = M.main()
    N = json.load(open(os.path.join(M.OUTD, 'numbers621.json')))
    out = dict(perf=perf())
    # values
    VS = M.VS
    fin = collections.defaultdict(set)
    for key, fn, res in LOG:
        if key in VS: fin[key].add(res)
    st = collections.Counter('agreed in round 3' if VS[k]['agree'] else
                             ('same figure labels (all panels)' if fin.get(k) == {'round3'} else 'still differ in at least one panel' if 'differ' in fin.get(k, set()) else 'not used by a panel')
                             for k in VS)
    ev = collections.Counter(res for key, fn, res in LOG)
    keys = collections.Counter(res for res in {(key, fn): res for key, fn, res in LOG}.values())
    out['values'] = dict(round3_value_uses=len(VS), round3_status=dict(st),
                         evaluations_all_panels=dict(ev), unique_value_use_x_classifier=dict(keys),
                         note='value_category_source counts evaluations: per_group is called once per panel component and classifier, so a value use read by several components (e.g. later-event selection for 3A, minimum and maximum stay) is counted once per component.')
    # Figure 3 coders differ
    D = []
    for (item, fn), S in M.STUDY_SETS.items():
        for d in M.DES:
            ss = [c for (f, dd), c in S.items() if dd == d]
            n = sum(1 for f in M.STUDIES if d in M.G[f])
            dif = [c for c in ss if M.DIFFER in c]
            if not dif: continue
            only = sum(1 for c in dif if len(c) == 1)
            cnt = collections.Counter(x for c in ss for x in c if x != M.DIFFER)
            lead = cnt.most_common(2)
            D.append(dict(item=item, classifier=fn, design=d, group_n=n, studies_with_differ=len(dif), differ_only=only, differ_with_other=len(dif) - only,
                          leading=[dict(category=c, n=k, bound_if_all_differ_only_belonged=k + only) for c, k in lead]))
    out['figure3_differ'] = D
    json.dump(out, open(os.path.join(M.OUTD, 'reconcile621.json'), 'w'), ensure_ascii=False, indent=1)
    L = ['# Reconciliation (reconcile621.py)', '', '## Performance rows', '', '| role | round | result | use | rows |', '|---|---|---|---|---|']
    L += [f"| {r['role']} | {r['round']} | {r['result']} | {r['use']} | {r['rows']} |" for r in out['perf']['table']]
    p = out['perf']; L += ['', f"Judged {p['rows_judged']} rows ({p['unique_rows']} distinct): first pass {p['first_pass']}, replacement rounds {p['replacement_rounds']}; internal {p['by_role']['internal']}, external {p['by_role']['external']}. Rows used in Fig 4A/B: {p['used_rows']} (not judged {p['used_not_judged']}, failed {p['used_failed']}).", '',
          '## Value categories', '', json.dumps(out['values'], ensure_ascii=False, indent=1), '', '## Figure 3: coders differ', '',
          '| item | design | n | with differ | differ only | leading categories (n; bound) |', '|---|---|---|---|---|---|']
    L += [f"| {x['item']} ({x['classifier']}) | {x['design']} | {x['group_n']} | {x['studies_with_differ']} | {x['differ_only']} | " + '; '.join(f"{y['category']} {y['n']} (<= {y['bound_if_all_differ_only_belonged']})" for y in x['leading']) + ' |' for x in D]
    open(os.path.join(M.OUTD, 'reconcile621.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
