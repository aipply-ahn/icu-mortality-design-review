"""AUROC comparison (Figure 4) redefined for the v10 review (2026-11-26, item 4B). Replaces the ladder of numbers621.py.

Rows. AUROC / AUC / c-statistic point estimates (perf_rows_analysis.jsonl) of the main or comparator analysis, no subgroup,
not a duplicate, model not a clinical score, model mapped to an algorithm family, INTERNAL evaluation only (dataset_role
internal), label not dropped by task_scope.py (ineligible experiment), and not failed in ladder_verify.jsonl.
Cell = study x task x dataset/split. Within a cell each family is represented by its largest AUROC (the row used).

Level 1 (within study): in every cell with >= 2 families, the absolute difference for every pair of families; ONE value per
study = the median over all its cells and family pairs.
Levels 2 and 3 (between studies): one value per study x family x setting = median over the study's cells (of that setting)
of the family's value; setting = single-time-point vs monitoring-oriented (repeated or end-anchored) from the task's design
(cells whose task has no single classified design are left out). Every pair of studies with the same family: same setting ->
level 2, different setting -> level 3; absolute difference.
Uncertainty: study-cluster bootstrap (2,000 resamples of studies). Level 1: median of the resampled study values. Levels
2/3: weighted median of the pair differences with pair weight = product of the two studies' resample counts. Differences
between levels use the same resamples.
Design panel (Fig 4A): largest internal AUROC per study x task (cells merged over splits), by the task's design.
Paired sensitivity (v12 review, 2026-11-30): paired=True computes levels 1-3 on one study set (studies with a level-1 value
and a level-2 pair; with a restriction, level 1 from the cells meeting it).
Deep learning vs other: per study, median over its cells (with a deep and a non-deep family) of best deep minus best other.

--rows writes the rows used (runs/v2/ladder_rows.jsonl) for ladder_verify.py. Imported by numbers621.main()."""
import collections, json, os, random, re, statistics as st, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numbers621 as M

R2 = M.R2


def rows_ok():
    xs = [json.loads(l) for l in open(os.path.join(R2, 'perf_rows_analysis.jsonl'))]
    D = json.load(open(os.path.join(R2, 'task_scope_drop.json'))) if os.path.exists(os.path.join(R2, 'task_scope_drop.json')) else {}
    bad, checked = set(), set()
    for vf in ('ladder_verify.jsonl', 'perf_row_check.jsonl'):   # second file: v11 review check of every used row
        vf = os.path.join(R2, vf)
        if os.path.exists(vf):
            for l in open(vf):
                o = json.loads(l)
                if not o['verified']: bad.add(o['idx'])
                checked.add(o['idx'])
    out = []
    for i, x in enumerate(xs):
        if x.get('dup_drop') or not M.AU(x['metric']) or x['subgroup'] or x['metric_kind'] != 'estimate' or x['analysis'] not in ('main', 'comparator'): continue
        if x['dataset_role'] != 'internal' or i in bad or M.SCORES.search(x['model'] or ''): continue
        if M.LINKAGE == 'v3' and i not in checked: continue   # V3: only rows that both models checked against the report
        d = set(D.get(x['paper_id'], []))
        if d and (x['task'] in d or x['dataset_or_split'] in d or f"{x['task']} | {x['dataset_or_split']}" in d): continue
        v = M.num(x['estimate'] or x['value'])
        if v is None: continue
        F = M.FAMS.setdefault(x['paper_id'], M.families(x['paper_id'])); fam = M.fam_of(x['model'], F)
        if fam: out.append((i, x, fam, v))
    if M.LINKAGE in ('v1', 'v3'):   # V1 (2026-12-14): one source result counted once (see same_result)
        kept = collections.defaultdict(list); keep = []
        for r in out:
            k = dedup_key(r[1], r[3])
            twin = next((j for j, y in kept[k] if same_result(y, r[1])), None) if k else None
            if twin is None:
                keep.append(r)
                if k: kept[k].append((r[0], r[1]))
            else: DEDUP[r[0]] = twin
        out = keep
    return out


DEDUP = {}   # V1: dropped row index -> kept row index (same source result)
PAIR = {'claude_only', 'codex_only'}


def dedup_key(x, v):
    """V1: study, evidence ID (table cell or paragraph of the transcribed report), model, AUROC value (numeric, so '0.892' and
    '0.892 [0.888, 0.897]' are one value); None without an evidence ID (never merged). Every row here is an AUROC estimate
    (rows_ok), so the metric wording ('AUC', 'AUROC (AUC)') is not part of the key."""
    if not (x.get('evidence_id') or '').strip(): return None
    return (x['paper_id'], x['evidence_id'].strip(), ' '.join((x['model'] or '').lower().split()), round(v, 4))


def same_result(a, b):
    """V1: two rows with one dedup_key are one source result when the split text is the same, or when they are the two
    coders' separate extractions of it (one claude_only, one codex_only row: the split is then the same cell written in
    other words, e.g. '5-fold CV held-out folds' / 'five-fold cross-validation'). Rows of one coder with different splits
    (e.g. dataset B and dataset C sharing a value in one paragraph) stay separate."""
    norm = lambda y: ' '.join((y.get('dataset_or_split') or '').lower().split())
    return norm(a) == norm(b) or {a.get('source'), b.get('source')} == PAIR


def canon(rs):
    """Round 11 item 3: performance-row task labels that map to the same analysis prediction task are read as one task; the
    first label seen stands for the analysis task (labels of one analysis task share its design, window and outcome)."""
    first = {}; out = {}
    for i, x, fam, v in rs:
        f, t = x['paper_id'], x['task']; a = M.atask_of(f, t)
        out[i] = first.setdefault((f, a[1]), t) if a else t
    return out


def cells(rs, agg='max'):
    CN = canon(rs)
    rs = [(i, dict(x, task=CN[i]), fam, v) for i, x, fam, v in rs]
    C = collections.defaultdict(dict)   # (f, task, split) -> fam -> (v, idx)
    if agg == 'median':   # sensitivity (v11 review): the family's median over its rows in the cell instead of its largest
        T = collections.defaultdict(list)
        for i, x, fam, v in rs: T[(x['paper_id'], x['task'], x['dataset_or_split'], fam)].append((v, i))
        for (f, t, sp, fam), vs in T.items():
            vs = sorted(vs); C[(f, t, sp)][fam] = (st.median(v for v, i in vs), vs[len(vs) // 2][1])
        return C
    for i, x, fam, v in rs:
        k = (x['paper_id'], x['task'], x['dataset_or_split'])
        if fam not in C[k] or v > C[k][fam][0]: C[k][fam] = (v, i)
    return C


def outcome_of(task):
    t = task.lower()
    if re.search(r'hospital|inpatient|in-hosp|hosp\b', t): return 'hospital'
    m = re.search(r'(\d+)\s*-?\s*(day|dy|d\b|month|year|yr)', t)
    if m: return f"fixed {m.group(1)} {m.group(2)[:2]}"
    m = re.search(r'(\d+)\s*-?\s*(h\b|hour|hr)', t)
    if m and re.search(r'within|next|ahead|acute|decompensation|\d+\s*-?\s*(h|hour|hr)s?\s*(mortality|death)', t): return f"window {m.group(1)} h"
    if 'decompensation' in t: return 'window 24 h'
    if re.search(r'\bicu\b', t) and re.search(r'mortal|death|surviv|discharge', t): return 'icu'
    return None


def evaltype_of(split):
    t = split.lower()
    return 'cv' if re.search(r'fold|\bcv\b|cross', t) else 'bootstrap' if 'bootstrap' in t else 'split'


def db_of(split, task):
    t = (split + ' ' + task).lower()
    for k, r in (('mimic-iv', r'mimic[- ]?iv'), ('mimic-iii', r'mimic[- ]?iii|mimic[- ]?3'), ('eicu', r'eicu'), ('physionet2012', r'physionet|challenge 2012|p12'), ('mimic', r'mimic')):
        if re.search(r, t): return k
    return None


def setting(f, task):
    d = M.task_design(f, task)
    return None if d is None else 'single' if d == 'single_time_point' else 'monitoring'


def wmedian(d, w):
    o = np.argsort(d, kind='stable'); d, w = d[o], w[o]; c = np.cumsum(w)
    return float(d[np.searchsorted(c, c[-1] / 2)]) if c[-1] > 0 else float('nan')


def compute(B=2000, seed=1, agg='max', restrict=None, paired=False):
    rs = rows_ok(); C = cells(rs, agg)
    IX = {i: x for i, x, fam, v in rs}
    used = sorted({i for fm in C.values() for v, i in fm.values()})
    # level 1
    s1 = collections.defaultdict(list)
    for (f, t, sp), fm in C.items():
        fs = sorted(fm)
        for a in range(len(fs)):
            for b in range(a + 1, len(fs)): s1[f].append(abs(fm[fs[a]][0] - fm[fs[b]][0]))
    if paired and restrict:   # v12 review (2026-11-30): level 1 from the cells that meet the same restriction
        s1 = collections.defaultdict(list)
        for (f, t, sp), fm in C.items():
            if None in tuple(dict(outcome=outcome_of(t), evaltype=evaltype_of(sp), db=db_of(sp, t))[k] for k in restrict): continue
            fs = sorted(fm)
            for a in range(len(fs)):
                for b in range(a + 1, len(fs)): s1[f].append(abs(fm[fs[a]][0] - fm[fs[b]][0]))
    L1 = {f: st.median(v) for f, v in s1.items()}
    # levels 2/3
    per = collections.defaultdict(list)
    for (f, t, sp), fm in C.items():
        s = setting(f, t)
        if s is None: continue
        a = ()   # restriction attributes (sensitivity, v11 review): pairs only between cells with the same attributes
        if restrict:
            a = tuple(dict(outcome=outcome_of(t), evaltype=evaltype_of(sp), db=db_of(sp, t))[k] for k in restrict)
            if None in a: continue
        for fam, (v, i) in fm.items(): per[(f, fam, s, a)].append(v)
    val = {k: st.median(v) for k, v in per.items()}
    byfam = collections.defaultdict(list)
    for (f, fam, s, a), v in val.items(): byfam[(fam, a)].append((f, s, v))
    studies = sorted({k[0] for k in val} | set(L1)); ix = {f: n for n, f in enumerate(studies)}
    pa, pb, pd, lv = [], [], [], []
    for fam, xs in byfam.items():
        for a in range(len(xs)):
            for b in range(a + 1, len(xs)):
                if xs[a][0] == xs[b][0]: continue
                pa.append(ix[xs[a][0]]); pb.append(ix[xs[b][0]]); pd.append(abs(xs[a][2] - xs[b][2])); lv.append(2 if xs[a][1] == xs[b][1] else 3)
    pa, pb, pd, lv = map(np.array, (pa, pb, pd, lv))
    if paired:   # v12 review: one study set for both levels = studies with a level-1 value and a level-2 pair
        S = {ix[f] for f in L1} & {int(x) for x in np.r_[pa[lv == 2], pb[lv == 2]]}
        keep = np.array([a in S and b in S for a, b in zip(pa, pb)], dtype=bool)
        pa, pb, pd, lv = pa[keep], pb[keep], pd[keep], lv[keep]
        S2 = {int(x) for x in np.r_[pa[lv == 2], pb[lv == 2]]}
        L1 = {f: v for f, v in L1.items() if ix[f] in S2}
    share = {}
    for k in (2, 3):   # largest share of the level's pairs that involve one study
        m = lv == k
        if m.any():
            cnt = np.bincount(np.r_[pa[m], pb[m]], minlength=len(studies)); j = int(cnt.argmax()); share[str(k)] = dict(study=studies[j], pairs=int(cnt[j]), share=round(float(cnt[j] / m.sum()), 3))
    l1s = np.array([ix[f] for f in L1]); l1v = np.array([L1[f] for f in L1])
    rnd = np.random.default_rng(seed); res = collections.defaultdict(list)
    for _ in range(B):
        w = np.bincount(rnd.integers(0, len(studies), len(studies)), minlength=len(studies)).astype(float)
        m1 = wmedian(l1v, w[l1s]); pw = w[pa] * w[pb]
        m2 = wmedian(pd[lv == 2], pw[lv == 2]); m3 = wmedian(pd[lv == 3], pw[lv == 3])
        res['1'].append(m1); res['2'].append(m2); res['3'].append(m3); res['diff12'].append(m2 - m1); res['diff23'].append(m3 - m2)
    ci = lambda a: (round(float(np.nanpercentile(a, 2.5)), 3), round(float(np.nanpercentile(a, 97.5)), 3))
    est = {'1': float(np.median(l1v)), '2': float(np.median(pd[lv == 2])), '3': float(np.median(pd[lv == 3]))}
    lad = {k: dict(median=round(est[k], 3), lo=ci(res[k])[0], hi=ci(res[k])[1]) for k in est}
    lad['1'].update(n=len(L1), unit='studies (one value each)', cells=sum(len(fm) >= 2 for fm in C.values()))
    for k in ('2', '3'): lad[k].update(n=int((lv == int(k)).sum()), unit='study pairs', studies=len({int(x) for x in np.r_[pa[lv == int(k)], pb[lv == int(k)]]}), largest_study_share=share.get(k))
    lad['diff12'] = dict(est=round(est['2'] - est['1'], 3), lo=ci(res['diff12'])[0], hi=ci(res['diff12'])[1])
    lad['diff23'] = dict(est=round(est['3'] - est['2'], 3), lo=ci(res['diff23'])[0], hi=ci(res['diff23'])[1])
    # design panel
    # round 11 item 3: unit = analysis prediction task (performance-row task label -> coded task -> analysis task); a label that
    # matches no single analysis task keeps its own unit with the design of numbers621.task_design
    def unit(f, t):
        a = M.atask_of(f, t)
        return ((f, 'A', a[1]), a[0]) if a else ((f, 'T', t), M.task_design(f, t))
    bt = collections.defaultdict(float); dsg = {}
    for (f, t, sp), fm in C.items():
        u, d = unit(f, t); bt[u] = max(bt[u], max(v for v, i in fm.values())); dsg[u] = d
    bd = collections.defaultdict(list); allv = collections.defaultdict(list); bdm = collections.defaultdict(list)
    for (f, t, sp), fm in C.items(): allv[unit(f, t)[0]] += [v for v, i in fm.values()]
    bs = collections.defaultdict(float)   # sensitivity: one value per study and design (largest over its analysis tasks)
    for u, v in bt.items():
        d = dsg[u]
        if d: bd[d].append(v); bdm[d].append(st.median(allv[u])); bs[(u[0], d)] = max(bs[(u[0], d)], v)
    bds = collections.defaultdict(list)
    for (f, d), v in bs.items(): bds[d].append(v)
    # deep vs other
    dv = collections.defaultdict(list)
    for (f, t, sp), fm in C.items():
        dp = [v for fam, (v, i) in fm.items() if fam in M.DEEP]; ot = [v for fam, (v, i) in fm.items() if fam not in M.DEEP]
        if dp and ot: dv[f].append(max(dp) - max(ot))
    deep = dict(studies=len(dv), deep_higher=sum(st.median(v) > 0 for v in dv.values()), tie=sum(st.median(v) == 0 for v in dv.values()))
    return dict(ladder=lad, by_design=bd, by_design_median=bdm, by_design_study=bds, L1=list(l1v), L2=list(pd[lv == 2]), L3=list(pd[lv == 3]), used=used, deep=deep,
                studies=len({f for f, t, sp in C}), tasks=len({(f, t) for f, t, sp in C}), rows=len(rs))



def design_pairs(B=2000, seed=1):
    """v33 review (2026-12-20): level-2/3 style comparison by the three designs instead of the two broad groups. Same family,
    different studies; one value per study, family and design (median over its cells); pair types Start-Start, ..., Within-End.
    Bootstrap of studies as in compute()."""
    rs = rows_ok(); C = cells(rs)
    per = collections.defaultdict(list)
    for (f, t, sp), fm in C.items():
        d = M.task_design(f, t)
        if d is None: continue
        for fam, (v, i) in fm.items(): per[(f, fam, d)].append(v)
    byfam = collections.defaultdict(list)
    for (f, fam, d), v in per.items(): byfam[fam].append((f, d, st.median(v)))
    studies = sorted({k[0] for k in per}); ix = {f: n for n, f in enumerate(studies)}
    O = ('single_time_point', 'repeated', 'end_anchored')
    pa, pb, pd, pt = [], [], [], []
    for fam, xs in byfam.items():
        for a in range(len(xs)):
            for b in range(a + 1, len(xs)):
                if xs[a][0] == xs[b][0]: continue
                k = tuple(sorted((xs[a][1], xs[b][1]), key=O.index))
                pa.append(ix[xs[a][0]]); pb.append(ix[xs[b][0]]); pd.append(abs(xs[a][2] - xs[b][2])); pt.append(k)
    pa, pb, pd = map(np.array, (pa, pb, pd)); types = sorted(set(pt), key=lambda k: (O.index(k[0]), O.index(k[1])))
    tix = np.array([types.index(k) for k in pt])
    rnd = np.random.default_rng(seed); res = collections.defaultdict(list)
    for _ in range(B):
        w = np.bincount(rnd.integers(0, len(studies), len(studies)), minlength=len(studies)).astype(float); pw = w[pa] * w[pb]
        for j, k in enumerate(types): res[k].append(wmedian(pd[tix == j], pw[tix == j]))
    out = {}
    for j, k in enumerate(types):
        m = tix == j
        out['|'.join(k)] = dict(median=round(float(np.median(pd[m])), 3), lo=round(float(np.nanpercentile(res[k], 2.5)), 3), hi=round(float(np.nanpercentile(res[k], 97.5)), 3),
                                pairs=int(m.sum()), studies=len({int(x) for x in np.r_[pa[m], pb[m]]}))
    return out

if __name__ == '__main__':
    r = compute(B=200 if '--quick' in sys.argv else 2000)
    if '--rows' in sys.argv:
        xs = [json.loads(l) for l in open(os.path.join(R2, 'perf_rows_analysis.jsonl'))]
        with open(os.environ.get('LADDER_ROWS_FILE') or os.path.join(R2, 'ladder_rows.jsonl'), 'w') as fo:   # V1 run: written to the data-version folder
            for i in r['used']: fo.write(json.dumps(dict(idx=i, **{k: xs[i][k] for k in ('paper_id', 'task', 'model', 'dataset_role', 'dataset_or_split', 'metric', 'value', 'ci', 'evidence_id', 'source')}), ensure_ascii=False) + '\n')
    print(json.dumps(dict(ladder=r['ladder'], deep=r['deep'], studies=r['studies'], tasks=r['tasks'], rows=r['rows'], used=len(r['used']),
                          by_design={d: dict(n=len(v), median=round(st.median(v), 3)) for d, v in r['by_design'].items()}), indent=1))
