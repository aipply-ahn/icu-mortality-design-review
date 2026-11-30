"""Performance rows of the data coding (2026-11-19), as KNHANES tools/oct_search/coding_perf.py. Per report, the rows of
Claude and Codex (E_performance answers of one items version) are
  1. checked mechanically: every number in the row's value must occur in the printed text of its evidence_id (after
     unifying minus signs/dashes and dropping thousands separators); rows failing this, or citing an ID not in the
     coding input, are 'unverified';
  2. matched between the two systems by (normalised value, evidence_id), as a multiset (a value may occur several
     times in one cell);
  3. kept: matched rows (Claude's labels; label fields on which the two differ listed in label_diff, Codex's row in
     other) and verified rows found by one system only (source claude_only / codex_only). Unverified rows kept apart.
Labels (task, model, metric, dataset_role, analysis) are not decided here.
Output: runs/<ver>/perf_rows_final.jsonl, perf_rows_unverified.jsonl. Usage: CODING_ITEMS=v2 coding_perf.py [FT ...]"""
import collections, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_compare as CMP, coding_render as CR
OUT = CMP.OUT
LAB = ['task', 'model', 'analysis', 'dataset_role', 'dataset_or_split', 'subgroup', 'metric', 'ci', 'threshold']


def nnum(s):
    s = (s or '').replace('−', '-').replace('–', '-').replace('—', '-')
    return re.findall(r'\d+(?:\.\d+)?', re.sub(r'(?<=\d),(?=\d{3})', '', s))


def verified(row, T):
    t = T.get((row.get('evidence_id') or '').strip())
    if t is None: return False
    have = collections.Counter(nnum(t)); need = collections.Counter(nnum(row['value']))
    return bool(need) and all(have[k] >= v for k, v in need.items())


def main():
    want = [a for a in sys.argv[1:] if a.startswith('FT')]
    best = {}
    for l in open(os.path.join(OUT, 'calls.jsonl')):
        r = json.loads(l)
        if r.get('answer') and r['group'].startswith('E_') and r.get('items_version') == CMP.ITEMS['version'] and (not want or r['paper_id'] in want):
            best[(r['paper_id'], r['assessor'])] = r['answer'].get('performance_rows') or []
    fids = sorted({k[0] for k in best}); out, bad, cnt = [], [], collections.Counter()
    for fid in fids:
        if not ((fid, 'claude') in best and (fid, 'codex') in best): cnt['report_one_system_only'] += 1
        T = CMP.id_text(CR.render(fid)); A = best.get((fid, 'claude'), []); B = best.get((fid, 'codex'), [])
        key = lambda x: (CMP.norm(x['value']), (x.get('evidence_id') or '').strip())
        pool = collections.defaultdict(list)
        for x in B: pool[key(x)].append(x)
        for x in A:
            v = verified(x, T)
            if pool[key(x)]:
                y = pool[key(x)].pop(0); diff = [f for f in LAB if CMP.norm(str(x.get(f, ''))) != CMP.norm(str(y.get(f, '')))]
                (out if v else bad).append(dict(x, paper_id=fid, source='both', verified=v, label_diff=diff, other=y)); cnt['both' + ('' if v else '_unverified')] += 1
                for f in diff: cnt['diff_' + f] += 1
            else:
                (out if v else bad).append(dict(x, paper_id=fid, source='claude_only', verified=v)); cnt['claude_only' + ('' if v else '_unverified')] += 1
        for ys in pool.values():
            for y in ys:
                v = verified(y, T)
                (out if v else bad).append(dict(y, paper_id=fid, source='codex_only', verified=v)); cnt['codex_only' + ('' if v else '_unverified')] += 1
    with open(os.path.join(OUT, 'perf_rows_final.jsonl'), 'w') as f:
        for x in out: f.write(json.dumps(x, ensure_ascii=False) + '\n')
    with open(os.path.join(OUT, 'perf_rows_unverified.jsonl'), 'w') as f:
        for x in bad: f.write(json.dumps(x, ensure_ascii=False) + '\n')
    print('reports', len(fids), 'kept', len(out), 'unverified', len(bad), dict(sorted(cnt.items())))


if __name__ == '__main__':
    main()
