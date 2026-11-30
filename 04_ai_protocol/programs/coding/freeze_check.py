"""Consistency check before the coding freeze (2026-11-24; external review of 의견요청25 v3, item 6). Nothing is changed.
  1 item rows: 621 reports x 78 items; every row final, or open in author_queue.jsonl; no duplicate (report, item)
  2 evidence IDs: every evidence ID of every final row exists in the report's coding input; values of status
    not_reported carry no values
  3 performance rows: every row's report is included, evidence ID exists in the input, value number printed at that ID
    (verified); report has rows <-> performance.estimate final status reported
  4 flags: evidence_flag rows (evidence_fix unresolved), author_v3_unconfirmed rows, input gaps
Output: runs/v2/freeze_check.json; summary printed. Usage: CODING_ITEMS=v2 freeze_check.py"""
import collections, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM
OUT = RUN.OUT


def main():
    rows = [json.loads(l) for l in open(os.path.join(OUT, 'final_items.jsonl'))]
    aq = [json.loads(l) for l in open(os.path.join(OUT, 'author_queue.jsonl'))]
    items = list(RUN.ITEMS['items']); fids = sorted({r['paper_id'] for r in rows})
    res = {}
    keys = collections.Counter((r['paper_id'], r['item']) for r in rows)
    res['reports'] = len(fids); res['rows'] = len(rows); res['expected_rows'] = len(fids) * len(items)
    res['duplicate_keys'] = sum(1 for v in keys.values() if v > 1)
    res['missing_keys'] = len({(f, i) for f in fids for i in items} - set(keys))
    op = [(r['paper_id'], r['item']) for r in rows if r['final'] is None]
    res['open'] = len(op); res['open_not_in_author_queue'] = len(set(op) - {(q['paper_id'], q['item']) for q in aq})
    T = {}; bad_ev = []; nr_vals = 0
    for r in rows:
        f = r['final']
        if not f: continue
        if r['paper_id'] not in T: T[r['paper_id']] = FRM.texts(r['paper_id'])
        b = [i for i in f.get('evidence_ids', []) if i not in T[r['paper_id']]]
        if b: bad_ev.append((r['paper_id'], r['item'], b))
        if f['status'] == 'not_reported' and f.get('values'): nr_vals += 1
    res['rows_with_invalid_evidence_ids'] = len(bad_ev); res['invalid_evidence_examples'] = bad_ev[:20]
    res['not_reported_with_values'] = nr_vals
    P = [json.loads(l) for l in open(os.path.join(OUT, 'perf_rows_final.jsonl'))]
    res['perf_rows'] = len(P); res['perf_report_not_included'] = sum(1 for p in P if p['paper_id'] not in T)
    res['perf_invalid_evidence'] = sum(1 for p in P if p['paper_id'] in T and p['evidence_id'] not in T[p['paper_id']])
    res['perf_unverified_kept'] = sum(1 for p in P if not p.get('verified', True))
    has = {p['paper_id'] for p in P}
    est = {r['paper_id']: (r['final'] or {}).get('status') for r in rows if r['item'] == 'performance.estimate'}
    res['estimate_reported_without_rows'] = sorted(f for f, s in est.items() if s == 'reported' and f not in has)
    res['rows_without_estimate_reported'] = sorted(f for f in has if est.get(f) != 'reported')
    res['how'] = dict(collections.Counter((r.get('how') or 'open').split('+')[0] for r in rows))
    res['evidence_flag'] = dict(collections.Counter(r['evidence_flag'] for r in rows if r.get('evidence_flag')))
    res['author_v3_unconfirmed'] = sum(1 for r in rows if (r.get('how') or '').startswith('author_v3_unconfirmed'))
    res['input_gap_rows'] = sum(1 for r in rows if 'input_gap' in (r.get('how') or ''))
    json.dump(res, open(os.path.join(OUT, 'freeze_check.json'), 'w'), ensure_ascii=False, indent=1)
    for k, v in res.items():
        if k != 'invalid_evidence_examples': print(k, v if not isinstance(v, list) or len(v) < 15 else f'{len(v)}: {v[:15]}')


if __name__ == '__main__':
    main()
