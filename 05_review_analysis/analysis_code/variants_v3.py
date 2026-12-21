"""Round 37 (user request 2026-12-22): the illustrative variants of Figure 2 counted over the classified tasks of the final
extraction (data version V3), by a fixed program rule on the extracted facts. No new reading or coding.

Each classified task has one structure (A1-C2). Its variant is read from the evaluations of the task's design:
  A2-i   window from the start event: prediction offset equals the history length (t = S + L)
  A2-ii  delayed window: prediction offset longer than the history (t = S + a + L, a > 0)
  B1-i   random sampling: the evaluation describes one record at a random time
  B1-ii  periodic sampling: records at a regular sampling interval
  B2-i   moving window: every evaluation has a fixed history length
  B2-ii  cumulative window, or history length not stated (the extracted facts do not separate the two)
  C1-i   exact gap: the prediction time is a stated offset from the end (t = T - g)
  C1-ii  fixed clock: records at a fixed clock time before the end (not a fact of the extraction; no task identified)
  'other or not stated' (A2, C1): evaluations with no stated offset or history, offsets shorter than the history,
         or evaluations of one task that fall into different variants.
A1 and C2 have no variants. Usage: python -I variants_v3.py (prints the counts)."""
import collections, gzip, json, os
_H = os.path.dirname(os.path.abspath(__file__))
V3 = next((d for d in (os.path.join(_H, '..', '..', 'results', 'derived', 'search_v3', 'coding_v1', 'v3'), os.path.join(_H, '..', 'v3'))   # project tree, or 05_review_analysis/v3 of the public repository
           if os.path.exists(os.path.join(d, 'tasks_v3.jsonl')) or os.path.exists(os.path.join(d, 'tasks_v3.jsonl.gz'))), '')
_open = lambda n: open(os.path.join(V3, n)) if os.path.exists(os.path.join(V3, n)) else gzip.open(os.path.join(V3, n + '.gz'), 'rt')
K = {'at start': 'A1', 'start-relative': 'A2', 'sampled time(s)': 'B1', 'repeated updates': 'B2', 'end-relative': 'C1', 'whole stay': 'C2'}
NAMES = {'A1': 'At the start', 'A2': 'Start-relative', 'B1': 'Sampled time(s)', 'B2': 'Repeated risk updates', 'C1': 'End-relative', 'C2': 'Whole stay'}
VNAMES = {'A2-i': 'window from the start', 'A2-ii': 'delayed window', 'A2-o': 'other or not stated',
          'B1-i': 'random sampling', 'B1-ii': 'periodic sampling',
          'B2-i': 'moving window', 'B2-ii': 'cumulative window or history not stated',
          'C1-i': 'exact gap', 'C1-ii': 'fixed clock', 'C1-o': 'other or not stated'}
ORDER = {'A2': ['A2-i', 'A2-ii', 'A2-o'], 'B1': ['B1-i', 'B1-ii'], 'B2': ['B2-i', 'B2-ii'], 'C1': ['C1-i', 'C1-ii', 'C1-o']}


def _one(s, e):
    if s == 'A2':
        t, h = e.get('t_design'), e.get('history')
        if not t or h is None: return 'A2-o'
        return 'A2-i' if abs(t[1] - h) < 1e-9 else 'A2-ii' if t[1] > h else 'A2-o'
    if s == 'B1':
        return 'B1-i' if 'random' in (e.get('evaluation_label') or '').lower() else 'B1-ii'
    if s == 'B2':
        return 'B2-i' if isinstance(e.get('history'), (int, float)) else 'B2-ii'
    if s == 'C1':
        t = e.get('t_design'); return 'C1-i' if t and t[0] == 'T' else 'C1-o'
    return None


def task_variants():
    """{(study, task): (structure, variant or None)} for every classified task (evaluated, not a variant entry)."""
    T = [t for t in map(json.loads, _open('tasks_v3.jsonl')) if t['status'] == 'evaluated' and not t['variant']]
    ev = collections.defaultdict(list)
    for e in map(json.loads, _open('evaluations_v3.jsonl')): ev[e['study'], e['task']].append(e)
    out = {}
    for t in T:
        es = [e for e in ev[t['study'], t['task']] if e['design'] == t['design'] and e['structure'] in K]
        if not es: continue
        ss = {K[e['structure']] for e in es}; assert len(ss) == 1, t['task']
        s = ss.pop(); vs = {_one(s, e) for e in es}
        v = None if s in ('A1', 'C2') else vs.pop() if len(vs) == 1 else (s + '-o' if s + '-o' in VNAMES else s + '-ii')
        out[t['study'], t['task']] = (s, v)
    return out


def counts():
    """{code: (tasks, studies)} for structures and variants."""
    tk, st = collections.Counter(), collections.defaultdict(set)
    for (f, _), (s, v) in task_variants().items():
        for c in (s, v):
            if c: tk[c] += 1; st[c].add(f)
    codes = list(NAMES) + [v for vs in ORDER.values() for v in vs]
    return {c: (tk[c], len(st[c])) for c in codes}


if __name__ == '__main__':
    for c, (n, m) in counts().items(): print(f'{c:6s} {NAMES.get(c, VNAMES.get(c)):45s} {n:4d} tasks {m:4d} studies')
