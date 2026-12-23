"""Variants of Figure 2 counted over the classified tasks of the final extraction (data version V3), by a fixed program rule on
the extracted facts. No new reading or coding. Round 37 (2026-12-22) first version; round 38 (2026-12-23, reviewer and author
request) separates 'other specified' from 'not stated' and uses the study's observation-history category (Figure 3C) when the
evaluation gives no history length.

Each classified task has one structure (A1-C2). Its variant is read from the evaluations of the task's design. History length L
is the evaluation's history; if not given, the study's Figure 3C history category for that design is used when it is a single
category: one fixed length ('24 h') gives L; 'Everything since ICU admission' gives a cumulative window.
  A2-i   window from the start event: prediction offset equals L, or cumulative history since admission
  A2-ii  delayed window: prediction offset longer than L
  A2-o   other specified: window starting before the start event (offset shorter than L), or evaluations of one task in different variants
  A2-n   not stated: prediction offset or history not established
  B1-i   random sampling (evaluation labeled random); B1-ii periodic sampling (not identified)
  B2-i   moving window: a fixed history length
  B2-ii  cumulative window: history since ICU admission
  B2-o   other specified: several or other histories stated for the study's within-stay tasks
  B2-n   not stated
  C1-i   exact gap: prediction time stated as an offset from the end
  C1-ii  fixed clock (not a fact of the extraction; no task identified)
  C1-o   other specified: records within an interval before the end, at the last observation, or mixed selections
  C1-n   not stated: the position relative to the end is not established
A1 and C2 have no variants. Usage: python -I variants_v3.py (prints the counts)."""
import collections, gzip, json, os, re
_H = os.path.dirname(os.path.abspath(__file__))
_HC = [os.path.join(_H, 'history_cats621.json'), os.path.join(_H, '..', '..', 'paper', 'src', 'generated621', 'history_cats621.json')]   # study-level Figure 3C categories (frozen V3)
GN = {'Start-anchored': 'Start-anchored prediction', 'Within-stay': 'Within-stay prediction', 'End-anchored': 'End-anchored prediction'}
V3 = next((d for d in (os.path.join(_H, '..', '..', 'results', 'derived', 'search_v3', 'coding_v1', 'v3'), os.path.join(_H, '..', 'v3'))   # project tree, or 05_review_analysis/v3 of the public repository
           if os.path.exists(os.path.join(d, 'tasks_v3.jsonl')) or os.path.exists(os.path.join(d, 'tasks_v3.jsonl.gz'))), '')
_open = lambda n: open(os.path.join(V3, n)) if os.path.exists(os.path.join(V3, n)) else gzip.open(os.path.join(V3, n + '.gz'), 'rt')
K = {'at start': 'A1', 'start-relative': 'A2', 'sampled time(s)': 'B1', 'repeated updates': 'B2', 'end-relative': 'C1', 'whole stay': 'C2'}
NAMES = {'A1': 'At the start', 'A2': 'Start-relative', 'B1': 'Sampled time(s)', 'B2': 'Repeated risk updates', 'C1': 'End-relative', 'C2': 'Whole stay'}
VNAMES = {'A2-i': 'window from the start', 'A2-ii': 'delayed window', 'A2-o': 'other specified', 'A2-n': 'not stated',
          'B1-i': 'random sampling', 'B1-ii': 'periodic sampling',
          'B2-i': 'moving window', 'B2-ii': 'cumulative window', 'B2-o': 'other specified', 'B2-n': 'not stated',
          'C1-i': 'exact gap', 'C1-ii': 'fixed clock', 'C1-o': 'other specified', 'C1-n': 'not stated'}
ORDER = {'A2': ['A2-i', 'A2-ii', 'A2-o', 'A2-n'], 'B1': ['B1-i', 'B1-ii'], 'B2': ['B2-i', 'B2-ii', 'B2-o', 'B2-n'], 'C1': ['C1-i', 'C1-ii', 'C1-o', 'C1-n']}


def _hist_cats():
    for p in _HC:
        if os.path.exists(p): return json.load(open(p))
    raise FileNotFoundError('history_cats621.json')


def _study_L(cats):
    """single Figure 3C category -> ('fixed', hours) / ('cum', None) / ('none', None) / ('other', None)"""
    cs = [c for c in cats if c not in ('(no category)',)]
    if not cs or cs == ['Not stated']: return ('none', None)
    if len(cs) == 1:
        m = re.fullmatch(r'([0-9.]+) h', cs[0])
        if m: return ('fixed', float(m.group(1)))
        if cs[0] == 'Everything since ICU admission': return ('cum', None)
    return ('other', None)


def _one(s, e, sl):
    h = e.get('history')
    if s == 'A2':
        t = e.get('t_design')
        if not t: return 'A2-n'
        if h is None:
            if sl[0] == 'fixed': h = sl[1]
            elif sl[0] == 'cum': return 'A2-i'
            else: return 'A2-n'
        return 'A2-i' if abs(t[1] - h) < 1e-9 else 'A2-ii' if t[1] > h else 'A2-o'
    if s == 'B1':
        return 'B1-i' if 'random' in (e.get('evaluation_label') or '').lower() else 'B1-ii'
    if s == 'B2':
        if isinstance(h, (int, float)): return 'B2-i'
        return {'fixed': 'B2-i', 'cum': 'B2-ii', 'none': 'B2-n', 'other': 'B2-o'}[sl[0]]
    if s == 'C1':
        t = e.get('t_design')
        if t and t[0] == 'T': return 'C1-i'
        if e.get('records_per_stay') in ('end_relative_range', 'end_relative_last', 'subset_random'): return 'C1-o'
        return 'C1-n'
    return None


def task_variants():
    """{(study, task): (structure, variant or None)} for every classified task (evaluated, not a variant entry)."""
    T = [t for t in map(json.loads, _open('tasks_v3.jsonl')) if t['status'] == 'evaluated' and not t['variant']]
    ev = collections.defaultdict(list)
    for e in map(json.loads, _open('evaluations_v3.jsonl')): ev[e['study'], e['task']].append(e)
    out = {}; HC = _hist_cats()
    for t in T:
        es = [e for e in ev[t['study'], t['task']] if e['design'] == t['design'] and e['structure'] in K]
        if not es: continue
        ss = {K[e['structure']] for e in es}; assert len(ss) == 1, t['task']
        s = ss.pop(); sl = _study_L(HC.get(t['study'] + '|' + GN.get(t['design'], t['design']), []))
        vs = {_one(s, e, sl) for e in es}
        if len(vs) > 1 and s == 'C1' and vs <= {'C1-o', 'C1-n'}: vs = {'C1-o'}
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
