"""Reproduce the reported results from Additional File 1 alone (user 2026-10-23: "can the results be reproduced from the Additional File?").
[Public-repository copy: paths changed to 03_extraction/ (workbook), 05_review_analysis/paper_values.json and 05_review_analysis/output/; otherwise identical to tools/reproduce_from_additional_file_1.py in the project.]

Reads ONLY paper/Additional_File_1_studies_and_tasks.xlsx (no ledger, no analysis module) and recomputes every number the manuscript
reports from it, then compares each with the value printed in the text, figures or Supplementary Table S4.
Writes results/derived/af1_reproduction/reproduction.json and prints a table. Point values must match exactly (after the paper's
rounding); bootstrap intervals are recomputed with the stated method, but the workbook orders studies by publication year (Study #),
not by the internal study identifiers that fixed the original resampling order, so intervals agree only approximately.
Usage: python tools/reproduce_from_additional_file_1.py"""
from pathlib import Path
import json, math, collections as co
import numpy as np
import openpyxl
from scipy.stats import norm

R = Path(__file__).resolve().parents[1]
WB = openpyxl.load_workbook(R / '03_extraction/Additional_File_1_studies_and_tasks.xlsx', read_only=True)
def sheet(n):
    rows = list(WB[n].iter_rows(values_only=True)); h = rows[0]
    return [dict(zip(h, r)) for r in rows[1:]]
S, T, E, X, REP, AR, AP, PF = (sheet(n) for n in ('Studies', 'Tasks', 'End_anchored', 'Fulltext_exclusions', 'Reporting', 'AUROC_records', 'AUROC_pairs', 'PRISMA_flow'))
sp = lambda v: [x.strip() for x in str(v).split(';')] if v not in (None, '') else []
r3 = lambda x: math.floor(x * 1000 + 0.5) / 1000          # three decimals, halves up (Reproduce sheet)
CHECKS = []
_PVP = R / '05_review_analysis/paper_values.json'   # AF1 review loop: values as now printed in the paper (updated with the text each round)
PV = json.loads(_PVP.read_text())['values'] if _PVP.exists() else {}
def ck(where, what, reported, computed, approx=False):
    k_ = f'{where}|{what}'
    if k_ in PV: reported = tuple(PV[k_]) if isinstance(PV[k_], list) else PV[k_]
    ok = (abs(computed - reported) <= (0.0105 if approx else 1e-9)) if isinstance(reported, float) else computed == reported
    CHECKS.append({'where': where, 'what': what, 'reported': reported, 'computed': computed, 'match': bool(ok), 'approximate': approx})

# ---------------------------------------------------------------- Figure 3 and Section 3.1
pf = {r['Stage']: r['Count'] for r in PF}
ident = sum(v for k, v in pf.items() if k.startswith('Records from ') and 'citation' not in k) + pf['Records from citation searching']
ck('Figure 3', 'records identified', 36085, ident)
ck('Figure 3', 'records screened = identified - duplicates', 21356, ident - pf['Duplicates removed'])
ck('Figure 3', 'reports assessed = sought - not retrieved', 219, pf['Reports sought'] - pf['Not retrieved'])
ck('Figure 3', 'reports included = assessed - excluded', 185, pf['Reports assessed in full text'] - pf['Reports excluded at full text'])
ck('Figure 3', 'full-text exclusions listed', 34, len(X))
ck('Figure 3', 'studies', 183, len(S)); ck('Figure 3', 'prediction tasks', 324, len(T))
ck('Section 3.1', 'studies with a coded task', 182, len({t['Study #'] for t in T}))
ck('Section 3.1', 'studies published 2021 or later', 135, sum(1 for s in S if int(s['Year']) >= 2021))
ck('Section 3.1', 'journal articles', 125, sum(1 for s in S if s['Type'] == 'Journal article'))
ck('Section 3.1/3.3', 'studies using a MIMIC database', 163, sum(1 for s in S if 'MIMIC' in str(s['Databases'])))
vr = co.Counter(s['Validation (strongest route)'] for s in S)
ck('Section 3.1', 'studies validated only internally', 141, vr['Only on the same data'])
ck('Section 3.1', 'studies validated beyond the development data', 26, vr['Beyond the development data'])
ck('Section 3.1', 'studies validated only after retraining', 1, vr['Only after retraining at a new site'])
ck('Section 3.1', 'studies not stating the route', 15, vr['Not stated'])

# ---------------------------------------------------------------- designs, Figure 4 and Section 3.2
D = co.Counter(t['Design'] for t in T)
for d, n in (('Single-time-point prognosis', 209), ('Repeated prediction', 46), ('End-anchored prediction', 37), ('Unclassified', 32)):
    ck('Section 3.2', f'tasks: {d}', n, D[d])
YEAR = {s['Study #']: int(s['Year']) for s in S}
per = lambda y: 0 if y <= 2015 else 1 if y <= 2020 else 2 if y <= 2023 else 3
MON = ('Repeated prediction', 'End-anchored prediction')
nt = [0] * 4; mt = [0] * 4
for t in T: p = per(YEAR[t['Study #']]); nt[p] += 1; mt[p] += t['Design'] in MON
studies_p = [set(), set(), set(), set()]; mon_p = [set(), set(), set(), set()]
for t in T:
    p = per(YEAR[t['Study #']]); studies_p[p].add(t['Study #'])
    if t['Design'] in MON: mon_p[p].add(t['Study #'])
def ca(k, n):
    k, n = np.array(k, float), np.array(n, float); s = np.arange(len(k)); N = n.sum(); p = k.sum() / N
    z = np.sum(s * (k - n * p)) / math.sqrt(p * (1 - p) * (np.sum(n * s ** 2) - np.sum(n * s) ** 2 / N)); return float(2 * norm.sf(abs(z)))
ck('Figure 4A', 'tasks up to 2015 / 2024-2026', (24, 138), (nt[0], nt[3]))
ck('Figure 4B', 'monitoring-oriented share by period (%)', (33, 22, 29, 24), tuple(round(100 * m / n) for m, n in zip(mt, nt)))
ck('Section 3.2', 'test for trend, tasks (p)', 0.64, round(ca(mt, nt), 2))
ck('Section 3.2', 'studies with a monitoring-oriented task, first and last period', (5, 10, 16, 86), (len(mon_p[0]), len(studies_p[0]), len(mon_p[3]), len(studies_p[3])))
ck('Section 3.2', 'test for trend, studies (p)', 0.018, round(ca([len(x) for x in mon_p], [len(x) for x in studies_p]), 3))

# ---------------------------------------------------------------- Figure 5 and Section 3.3 (task counts)
cnt = lambda col: co.Counter(v for t in T for v in sp(t[col]))
a, b = cnt('A. Cohort rules'), cnt('B. Databases')
for k, n in (('One ICU stay per patient', 97), ('A minimum ICU stay', 124), ('A lower age limit', 146), ('Required measurements', 135), ('Some ICU types excluded', 26), ('No cohort rule stated', 36)):
    ck('Figure 5A', k, n, a[k])
ck('Figure 5B', 'MIMIC, any version', 285, sum(1 for t in T if 'MIMIC' in str(t['B. Databases'])))
for k, n in (('MIMIC-III', 173), ('MIMIC-IV', 95), ('MIMIC-II', 25), ('eICU', 64), ("A hospital's own data", 56)): ck('Figure 5B', k, n, b[k])
f = co.Counter(t['D. Form of the EHR data'] for t in T)
for k, n in (('Summary values (no time order)', 129), ('Values on a time grid', 106), ('Events in the order recorded', 35), ('Not stated', 54)): ck('Figure 5D', k, n, f[k])
ck('Figure 5C', 'cohort size stated / not stated (tasks)', (286, 38), (sum(1 for t in T if t['C. Largest cohort'] not in (None, '')), sum(1 for t in T if t['C. Largest cohort'] in (None, ''))))
ck('Figure 5D', 'one-hour grid', 77, sum(1 for t in T if t['D. Grid width'] == 'one value per hour (1 h grid)'))
e = co.Counter(t['E. Missing values'] for t in T)
for k, n in (('Filled in', 197), ('Marked with a 0/1 flag only', 10), ('Not stated', 117)): ck('Figure 5E', k, n, e[k])
fs = cnt('F. Scaling or coding')
for k, n in (('Normalised or standardised', 143), ('One-hot coded', 78), ('Binned into categories', 17), ('None of these stated', 124)): ck('Figure 5F', k, n, fs[k])
g = cnt('G. Algorithm families')
for k, n in (('Deep learning', 247), ('Regression', 109), ('Tree ensemble', 97), ('Support vector machine', 57), ('Survival model', 21), ('Clinical score, as a comparator', 39)): ck('Figure 5G', k, n, g[k])
ck('Figure 5H', 'tasks from studies comparing models', 205, sum(1 for t in T if t['H. Models compared'] == 'yes'))
ck('Section 3.3', 'studies comparing models', 118, sum(1 for s in S if s['Two or more models compared'] == 'yes'))
v = co.Counter(t['I. Validation'] for t in T)
for k, n in (('Only on the same data', 248), ('Beyond the development data', 52), ('Not stated', 23)): ck('Figure 5I', k, n, v[k])
j = cnt('J. Results reported')
for k, n in (('AUROC for the task', 220), ('Calibration', 50), ('AUPRC with the death rate', 98), ('None of these', 76)): ck('Figure 5J', k, n, j[k])
ck('Section 3.3', 'studies reporting calibration / AUPRC', (30, 53), (sum(1 for s in S if s['Calibration reported'] == 'yes'), sum(1 for s in S if s['AUPRC with the death rate'] == 'yes')))

# ---------------------------------------------------------------- Figure 6 and Section 3.4
by = lambda col, d: co.Counter(t[col] for t in T if t['Design'] == d)
EP, RP, PL = 'Single-time-point prognosis', 'Repeated prediction', 'End-anchored prediction'
ck('Figure 6A', 'end-anchored chosen by what happened later', 32, by('6A. Who is included at the prediction time', PL)['Chosen by what happened after that time'])
ck('Figure 6A', 'rule not stated (single-time-point, repeated)', (90, 22), (by('6A. Who is included at the prediction time', EP)['Not stated'], by('6A. Who is included at the prediction time', RP)['Not stated']))
ck('Figure 6B', 'single-time-point at 24 or 48 h', 115, sum(1 for t in T if t['Design'] == EP and t['6B. Detail'] in ('at 24 h', 'at 48 h')))
ck('Figure 6B', 'end-anchored 0-6 h before the end', 29, sum(1 for t in T if t['Design'] == PL and t['6B. Detail'] == '0–6 h before'))
ck('Figure 6E', 'repeated tasks using every prediction time', 20, by('6E. Records used to compute the AUROC', RP)['Every record over the ICU stay'])
ck('Figure 6E', 'end-anchored evaluated only on the record before the end', 35, by('6E. Records used to compute the AUROC', PL)['Only the record placed before the end'])
ck('Section 3.4', 'end-anchored rows in End_anchored', 37, len(E))

# ---------------------------------------------------------------- Figure 7A
for d, n, med in ((EP, 149, 0.876), (RP, 28, 0.883), (PL, 20, 0.901)):
    xs = [t['Largest AUROC of the task'] for t in T if t['Design'] == d and t['Largest AUROC of the task'] is not None]
    ck('Figure 7A', f'tasks with an AUROC: {d}', n, len(xs)); ck('Figure 7A', f'median largest AUROC: {d}', med, r3(float(np.median(xs))))

# ---------------------------------------------------------------- Figure 7B and Supplementary Table S4
def pairs(an, L): return [p for p in AP if p['Analysis'] == an and p['Level'] == L]
def wq(x, w, q):
    o = np.argsort(x); x, w = np.asarray(x)[o], np.asarray(w, float)[o]; c = np.cumsum(w); return float(x[np.searchsorted(c, q * c[-1])])
def boot(an, B=2000, seed=20260925):
    P = {L: pairs(an, L) for L in ('Level 1', 'Level 2', 'Level 3')}
    st = sorted({p[k] for v in P.values() for p in v for k in ('Study # 1', 'Study # 2')}); ix = {s: i for i, s in enumerate(st)}
    rng = np.random.default_rng(seed); out = {L: [] for L in P}
    arr = {L: (np.array([p['Absolute AUROC difference'] for p in v]), np.array([[ix[p['Study # 1']], ix[p['Study # 2']]] for p in v])) for L, v in P.items()}
    for _ in range(B):
        m = np.bincount(rng.integers(0, len(st), len(st)), minlength=len(st))
        for L, (d, i2) in arr.items():
            w = m[i2[:, 0]] if L == 'Level 1' else m[i2[:, 0]] * m[i2[:, 1]]
            out[L].append(wq(d, w, .5) if w.sum() else np.nan)
    return {L: np.array(v) for L, v in out.items()}
REPS = {'Main (pre-specified)': (0.031, 0.052, 0.065), 'b. Internal validation only': (0.030, 0.048, 0.060), 'c. Same database': (0.032, 0.039, 0.054), 'd. First-listed AUROC': (0.030, 0.066, 0.080)}
NP = {'Main (pre-specified)': (60, 2636, 1201)}
for an, meds in REPS.items():
    for L, m in zip(('Level 1', 'Level 2', 'Level 3'), meds):
        d = [p['Absolute AUROC difference'] for p in pairs(an, L)]
        ck('Figure 7B' if an.startswith('Main') else 'Table S4', f'{an}: {L} median', m, r3(float(np.median(d))))
        if an in NP: ck('Figure 7B', f'{L} pairs', NP[an][('Level 1', 'Level 2', 'Level 3').index(L)], len(d))
B0 = boot('Main (pre-specified)')
ci = lambda x: (r3(float(np.nanpercentile(x, 2.5))), r3(float(np.nanpercentile(x, 97.5))))
for L, rep in (('Level 1', (0.023, 0.043)), ('Level 2', (0.041, 0.065)), ('Level 3', (0.049, 0.082))):
    c_ = ci(B0[L]); ck('Figure 7B', f'{L} median 95% CI lower', rep[0], c_[0], approx=True); ck('Figure 7B', f'{L} median 95% CI upper', rep[1], c_[1], approx=True)
ck('Figure 7B', 'pairs above 0.2 (levels 2, 3)', (111, 43), tuple(sum(1 for p in pairs('Main (pre-specified)', L) if p['Absolute AUROC difference'] > 0.2) for L in ('Level 2', 'Level 3')))
# a. study-balanced: per study, the median of the differences of the main pairs it enters; then the median over studies
for L, rep in (('Level 2', 0.046), ('Level 3', 0.061)):
    per_s = co.defaultdict(list)
    for p in pairs('Main (pre-specified)', L):
        for k in ('Study # 1', 'Study # 2'): per_s[p[k]].append(p['Absolute AUROC difference'])
    ck('Table S4', f'a. study-balanced: {L} median', rep, r3(float(np.median([np.median(v) for v in per_s.values()]))))
DL = {'Recurrent network', 'Convolutional network', 'Feedforward network', 'Attention or transformer', 'Hybrid network', 'Graph network', 'State-space model'}
l1 = pairs('Main (pre-specified)', 'Level 1'); dlo = [p for p in l1 if (p['Family 1'] in DL) != (p['Family 2'] in DL)]
dl_hi = sum(1 for p in dlo if (p['AUROC 1'] if p['Family 1'] in DL else p['AUROC 2']) > (p['AUROC 2'] if p['Family 1'] in DL else p['AUROC 1']))
ck('Section 3.5', 'deep learning vs another family: pairs, deep learning higher', (31, 24), (len(dlo), dl_hi))

# ---------------------------------------------------------------- Figure 8 and Section 3.6
st = lambda col: sum(1 for r in REP if r[col] == 'Stated')
for col, n in (('A. Who is included at the prediction time', 183), ('B. When the prediction is made', 216), ('C. Hours of history each record uses', 279),
               ('D. What counts as death', 265), ('F. Form of the EHR data', 270), ('F. Every filling and scaling step fitted on training data only', 14),
               ('F. When each value became available', 16), ('G. Where the model was validated', 301),
               ('G. Confidence interval of the AUROC difference between two models', 1)):
    ck('Figure 8', col, n, st(col))
ck('Figure 8', 'E. records for the AUROC stated or set by design', 269, sum(1 for r in REP if r['E. Which records are used to compute the AUROC'] != 'Not stated'))
ck('Section 3.6', 'monitoring-oriented tasks stating the AUROC records', 60, sum(1 for r in REP if r['Design'] in MON and r['E. Which records are used to compute the AUROC'] == 'Stated'))
fitc = co.Counter(r['Preprocessing fit (coded)'] for r in REP)
ck('Section 3.6', 'at least one step training-only / a step fitted beyond training', (58, 27),
   (fitc['At least one step training-only, not all stated'], fitc['A step fitted beyond the training data'] + fitc['A step fitted on development and validation data']))

# ---------------------------------------------------------------- Section 3.6, study-level items (Studies sheet)
stp = co.Counter(s_['Model comparison: highest step met'] for s_ in S)
reach = lambda k: sum(n for lab, n in stp.items() if lab[:1].isdigit() and int(lab[0]) >= k)
ck('Section 3.6', 'studies comparing models / step 2 / 3 / 4 / 5 (all conditions)', (118, 14, 5, 2, 1), tuple(reach(k) for k in (1, 2, 3, 4, 5)))
ck('Section 3.6', 'studies with the selected experiment fully specified', 2, sum(1 for s_ in S if s_['Selected experiment fully specified'] == 'yes'))
ck('Section 3.6', 'alarm use simulated / alarm burden / warning time (studies)', (5, 5, 3),
   tuple(sum(1 for s_ in S if s_[c] == 'yes') for c in ('Alarm use simulated', 'Alarm burden reported', 'Warning time reported')))

# ---------------------------------------------------------------- report
ok = sum(c['match'] for c in CHECKS)
out = R / '05_review_analysis/output'; out.mkdir(parents=True, exist_ok=True)
(out / 'reproduction.json').write_text(json.dumps({'source': 'paper/Additional_File_1_studies_and_tasks.xlsx only', 'checks': CHECKS, 'matched': ok, 'total': len(CHECKS)}, indent=1, ensure_ascii=False, default=str))
for c in CHECKS:
    print(('OK  ' if c['match'] else 'DIFF'), ('~' if c['approximate'] else ' '), f"{c['where']:<13} {c['what'][:70]:<70} reported {c['reported']}  computed {c['computed']}")
print(f'{ok}/{len(CHECKS)} reported values reproduced from Additional File 1')
