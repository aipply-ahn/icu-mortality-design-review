"""Round-1 comparison of the two systems' coding (coding_run.py output), as KNHANES coding_compare.py.
Per report and item: same status? same values after mechanical normalisation (case, spaces, dashes, quotes, trailing
punctuation; units matched by normalised name, order ignored)? Evidence IDs are checked against the coding input; IDs
not in the input are removed and listed in invalid_evidence_ids. Performance rows matched by normalised (value,
evidence_id), then by value alone.
Classes: AGREE, STATUS_SAME_VALUES_DIFFER, STATUS_DIFFER, MISSING. Output: runs/<ver>/compare_r1.jsonl.
Mechanical only; nothing is decided here. Usage: coding_compare.py [FT ...]"""
import collections, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_render as CR
ITEMS = RUN.ITEMS; OUT = RUN.OUT
_ID = re.compile(r'^\s*\[([A-Za-z0-9_.#\-]+)\]\s?(.*)$')


def norm(s):
    s = (s or '').lower().replace('–', '-').replace('—', '-').replace('−', '-').replace('’', "'").replace('“', '"').replace('”', '"')
    s = re.sub(r'\s+', ' ', s).strip()
    return re.sub(r'[\s.;,:]+$', '', s)


def id_text(rendered):
    """ID -> printed text of that piece in the coding input."""
    out = {}
    for line in rendered.splitlines():
        if line.strip().startswith('header cells:'):       # several header cells on one line: [ID] text | [ID] text
            for m in re.finditer(r'\[([A-Za-z0-9_.#\-]+)\] ([^|]*)', line): out[m.group(1)] = m.group(2).strip()
            continue
        m = _ID.match(line.lstrip('#').strip()) if line.lstrip().startswith('#') else _ID.match(line)
        if m: out[m.group(1)] = m.group(2)
    return out


def vals(a):
    return sorted((norm(v['unit']), norm(v['value'])) for v in a.get('values') or []) + [('~inconsistency', a.get('inconsistency') or '')]


def latest(ids=None):
    best = {}
    for l in open(os.path.join(OUT, 'calls.jsonl')):
        r = json.loads(l)
        if r.get('answer') and r.get('items_version') == ITEMS['version'] and (not ids or r['paper_id'] in ids):
            best[(r['paper_id'], r['group'], r['assessor'])] = r['answer']
    return best


def check_ids(best):
    cache = {}
    for (fid, g, w), A in best.items():
        if fid not in cache: cache[fid] = set(id_text(CR.render(fid)))
        T = cache[fid]
        for x in A['items']:
            bad = [i for i in x['evidence_ids'] if i not in T]
            if bad: x['evidence_ids'] = [i for i in x['evidence_ids'] if i in T]; x['invalid_evidence_ids'] = bad
        for r in A.get('performance_rows') or []:
            if r['evidence_id'] and r['evidence_id'] not in T: r['invalid_evidence_id'] = r['evidence_id']


def main():
    want = [a for a in sys.argv[1:] if a.startswith('FT')]
    best = latest(want); check_ids(best)
    fids = sorted({k[0] for k in best})
    rows, cnt, by_item, perf, bad_ids = [], collections.Counter(), collections.defaultdict(collections.Counter), collections.Counter(), collections.Counter()
    for fid in fids:
        for g, items in ITEMS['groups'].items():
            A, B = best.get((fid, g, 'claude')), best.get((fid, g, 'codex'))
            if not (A and B): cnt['group_missing'] += 1; continue
            ia = {x['item']: x for x in A['items']}; ib = {x['item']: x for x in B['items']}
            for w, X in (('claude', A), ('codex', B)):
                bad_ids[w] += sum(len(x.get('invalid_evidence_ids') or []) for x in X['items'])
            for it in items:
                a, b = ia.get(it), ib.get(it)
                if not (a and b): c = 'MISSING'
                elif a['status'] != b['status']: c = 'STATUS_DIFFER'
                elif a['status'] in ('reported', 'unclear') and not (a['evidence_ids'] and b['evidence_ids']): c = 'STATUS_SAME_VALUES_DIFFER'
                elif vals(a) == vals(b): c = 'AGREE'
                else: c = 'STATUS_SAME_VALUES_DIFFER'
                ev = len(set(a['evidence_ids']) & set(b['evidence_ids'])) if a and b else 0
                rows.append(dict(paper_id=fid, group=g, item=it, cls=c, evidence_overlap=ev, claude=a, codex=b)); cnt[c] += 1; by_item[it][c] += 1
            if g.startswith('E_'):
                key = lambda r: (norm(r['value']), r['evidence_id'].strip())
                ka = collections.Counter(map(key, A['performance_rows'])); kb = collections.Counter(map(key, B['performance_rows']))
                perf['claude_rows'] += sum(ka.values()); perf['codex_rows'] += sum(kb.values()); perf['matched_value_and_id'] += sum((ka & kb).values())
                va = collections.Counter(k[0] for k in (ka - kb).elements()); vb = collections.Counter(k[0] for k in (kb - ka).elements())
                perf['matched_value_only'] += sum((va & vb).values())
    with open(os.path.join(OUT, 'compare_r1.jsonl'), 'w') as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    n = sum(v for k, v in cnt.items() if k != 'group_missing')
    print('reports', len(fids), 'item rows', n, dict(cnt))
    print('status agreement', round(1 - cnt['STATUS_DIFFER'] / max(1, n), 3), 'full agreement', round(cnt['AGREE'] / max(1, n), 3))
    print('performance rows', dict(perf)); print('invalid evidence ids', dict(bad_ids))
    print('items by status disagreement:')
    for it, c in sorted(by_item.items(), key=lambda x: -x[1]['STATUS_DIFFER'])[:20]:
        print(f'  {it}: {dict(c)}')


if __name__ == '__main__':
    main()
