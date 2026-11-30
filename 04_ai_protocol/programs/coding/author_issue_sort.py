"""Sort the author-issue rows (pending after unresolved_resolve.py) into substantive conflicts vs detail disagreements, for the
v8 report (의견요청25 v7 review: report only substantive conflicts to the author). Each row's settlement, the checker's
objection and the item are shown to both AIs (no report text: this is a classification of the objection, not a new
judgement): detail (the objection concerns wording, an inconsistency marker, evidence IDs, a finer detail, while the item's
status and category/value would stay the same) or substantive (status, category, value, unit or task linkage would change).
Both say detail -> detail; otherwise substantive. Rows the writer itself classed substantive stay substantive.
Output runs/v2/author_issue_sort.jsonl (does not change the coding)."""
import collections, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_consensus as CS
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'author_issue_sort_calls.jsonl'); FRM._cache = None
P = """Each row below is a coding settlement for an item of a systematic-review coding, with a checker's objection. Classify each
objection: detail (wording, an inconsistency marker, evidence IDs, finer detail; the item's status and category / value / unit /
task linkage would stay the same if the objection were accepted) or substantive (accepting it would change status, category,
value, unit or task linkage). Answer for every row ID.

{rows}"""


def main():
    xs = [json.loads(l) for l in open(os.path.join(OUT, 'unresolved_resolve.jsonl'))]
    R = {(r['paper_id'], r['item']): r for r in map(json.loads, open(os.path.join(OUT, 'final_items.jsonl')))}
    a = [x for x in xs if x['outcome'] == 'author' and R[(x['paper_id'], x['item'])].get('analysis_status') == 'pending']
    chk = [x for x in a if x['write']['cls'] != 'substantive']
    rows = '\n\n'.join(f"R{i + 1} [{x['item']}]\nSETTLEMENT: {CS.show(x['write']['coding'])[:1200]}\nOBJECTION: {(x['check'] or {}).get('problem', '')[:1200]}" for i, x in enumerate(chk))
    SCH = FRM.obj(dict(rows={'type': 'array', 'items': FRM.obj(dict(id={'type': 'string'}, kind={'type': 'string', 'enum': ['detail', 'substantive']}, why={'type': 'string'}))}))
    res = {w: {r['id'].lstrip('R'): r for r in (FRM.ask(w, P.format(rows=rows), SCH, 'author-issue-sort') or {}).get('rows', [])} for w in ('claude', 'codex')}
    out = []
    for i, x in enumerate(chk):
        k = [((res[w].get(str(i + 1)) or {}).get('kind')) for w in ('claude', 'codex')]
        out.append(dict(paper_id=x['paper_id'], item=x['item'], kind='detail' if k == ['detail', 'detail'] else 'substantive', votes=k, objection=(x['check'] or {}).get('problem')))
    for x in a:
        if x['write']['cls'] == 'substantive': out.append(dict(paper_id=x['paper_id'], item=x['item'], kind='substantive', votes=['writer'], positions=x['write'].get('positions')))
    with open(os.path.join(OUT, 'author_issue_sort.jsonl'), 'w') as fo:
        for o in out: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(len(a), dict(collections.Counter(o['kind'] for o in out)), dict(collections.Counter((o['item'], o['kind']) for o in out).most_common(12)))


if __name__ == '__main__':
    main()
