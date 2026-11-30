"""Link quotes to their pieces (v8 review, item 4). quote_check.py finds some quotes printed in the report but outside the
coding's cited IDs ('other ID'). The piece(s) where the quote is printed are added to evidence_ids (mechanical; the quote
text is unchanged). Performance rows are left to the performance verification. Before: final_items_before_link_fix.jsonl."""
import collections, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, quote_check as QC
OUT = RUN.OUT


def main():
    b = os.path.join(OUT, 'final_items_before_link_fix.jsonl')
    if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'final_items.jsonl'), b)
    rows = [json.loads(l) for l in open(b)]; R = {(r['paper_id'], r['item']): r for r in rows}; n = collections.Counter(); T = {}
    for x in map(json.loads, open(os.path.join(OUT, 'quote_check.jsonl'))):
        if x['item'] == 'performance.estimate': continue
        r = R[(x['paper_id'], x['item'])]
        if x['paper_id'] not in T: T = {x['paper_id']: {k: QC.norm(v) for k, v in FRM.texts(x['paper_id']).items()}}
        N = T[x['paper_id']]
        for raw, kind in x['missing']:
            if kind != 'other ID': continue
            p = QC.norm(raw); ids = [k for k, v in N.items() if p in v]
            if ids:
                add = [k for k in ids[:3] if k not in r['final'].get('evidence_ids', [])]
                r['final']['evidence_ids'] = (r['final'].get('evidence_ids') or []) + add; r['evidence_linked'] = r.get('evidence_linked', []) + add; n['linked'] += 1
            else: n['span across pieces (left)'] += 1
    with open(os.path.join(OUT, 'final_items.jsonl'), 'w') as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(dict(n))


if __name__ == '__main__':
    main()
