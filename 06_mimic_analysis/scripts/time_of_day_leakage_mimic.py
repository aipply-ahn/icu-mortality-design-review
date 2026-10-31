"""Time of day as hidden information in ICU mortality experiments (MIMIC-IV 2.2; user request 2026-10-28).
A. End of the ICU stay by hour of day: died in the ICU vs discharged alive; how well the clock hour of an end-anchored record
   (0, 6 or 24 h before the end) separates the outcomes (AUROC), compared with records anchored to midnight.
B. With the clock masked, can the current time be predicted from recent events (laboratory draws, charted observations, infusions,
   medication administrations and orders, procedures, outputs)? Records at random times within ICU stays; targets: day/night (08-20 h),
   4, 8 and 24 bins; gradient boosting, split by patient.
C. Does the inferred time carry the outcome in end-anchored records? The model of B, applied to end-anchored records (6 h before the end)
   and to midnight-anchored records, gives a predicted probability of daytime; its AUROC for death vs discharge alive.
D. Events in the hours before the end of the stay: opioid starts, intubation, comfort-measures code status, discharge and transfer orders.
Writes results/derived/time_of_day_check/leakage.json. Run with the 'spec' conda environment (scikit-learn)."""
from pathlib import Path
import json, sys, time
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupShuffleSplit

M = Path('/data/MIMIC_IV_private/mimic-iv-2.2'); R = Path(__file__).resolve().parents[1]; O = R / 'results/derived/time_of_day_check'
SEED = 20261028; rng = np.random.default_rng(SEED); T0 = time.time()
def log(*a): print(f'[{time.time() - T0:7.0f}s]', *a, flush=True)
def F(rel):   # some MIMIC-IV 2.2 tables are stored as a directory holding the csv
    p = M / rel; return p / p.name if p.is_dir() else p
mins = lambda s: (pd.to_datetime(s).values.astype('datetime64[m]').astype(np.int64))

# ---------------------------------------------------------------- cohort
I = pd.read_csv(F('icu/icustays.csv'), parse_dates=['intime', 'outtime'])
A = pd.read_csv(F('hosp/admissions.csv'), usecols=['hadm_id', 'deathtime'], parse_dates=['deathtime'])
Pt = pd.read_csv(F('hosp/patients.csv'), usecols=['subject_id', 'anchor_age'])
C = I.merge(A, on='hadm_id', how='left').merge(Pt, on='subject_id')
C = C[(C.anchor_age >= 18) & (C.outtime - C.intime >= pd.Timedelta(hours=12))].copy()
C['died'] = C.deathtime.notna() & ((C.deathtime - C.outtime).abs() <= pd.Timedelta(hours=6))
C = C[C.died | C.deathtime.isna()].reset_index(drop=True)
C['in_m'], C['out_m'] = mins(C.intime), mins(C.outtime)
log('cohort', len(C), int(C.died.sum()))
OUT = {'cohort': {'stays': int(len(C)), 'died_in_icu': int(C.died.sum()), 'discharged_alive': int((~C.died).sum()), 'database': 'MIMIC-IV 2.2, adults, ICU stay >= 12 h'}}

# ---------------------------------------------------------------- A: clock hour of end-anchored records
def hour_auc(hours, y, groups):
    """AUROC of the outcome from the clock hour alone: per-hour death rate learnt on 80% of patients, applied to the rest (5 splits)."""
    aucs = []
    for tr, te in GroupShuffleSplit(5, test_size=.2, random_state=SEED).split(hours, y, groups):
        rate = pd.Series(y[tr]).groupby(hours[tr]).mean(); p = pd.Series(hours[te]).map(rate).fillna(y[tr].mean()).values
        aucs.append(roc_auc_score(y[te], p))
    return round(float(np.mean(aucs)), 3), [round(float(x), 3) for x in (np.min(aucs), np.max(aucs))]
y = C.died.values.astype(int); g = C.subject_id.values
OUT['A'] = {'end_hour_share': {k: (100 * (C[C.died == (k == 'died')].outtime.dt.hour.value_counts(normalize=True).sort_index())).round(2).to_dict() for k in ('died', 'alive')}}
for gap in (0, 6, 24):
    h = ((C.out_m.values - gap * 60) // 60) % 24
    OUT['A'][f'auroc_hour_gap{gap}h'] = hour_auc(h, y, g)
# midnight anchor: the last midnight at least 6 h before the end -> clock hour 0 for every record (no information by construction)
OUT['A']['auroc_hour_midnight'] = [0.5, [0.5, 0.5]]
log('A', {k: v for k, v in OUT['A'].items() if k.startswith('auroc')})

# ---------------------------------------------------------------- records for B and C
S = C.sample(n=min(20000, len(C)), random_state=SEED).reset_index(drop=True)
rec = []
for _, s in S.iterrows():
    lo, hi = s.in_m + 6 * 60, s.out_m - 60
    for t in rng.uniform(lo, hi, 6).astype(np.int64): rec.append((s.stay_id, s.hadm_id, s.subject_id, t, 'random', s.died))
    rec.append((s.stay_id, s.hadm_id, s.subject_id, s.out_m - 6 * 60, 'end6h', s.died))
    mid = ((s.out_m - 6 * 60) // 1440) * 1440            # last midnight at least 6 h before the end
    if mid >= s.in_m: rec.append((s.stay_id, s.hadm_id, s.subject_id, mid, 'midnight', s.died))
Rc = pd.DataFrame(rec, columns=['stay_id', 'hadm_id', 'subject_id', 't', 'kind', 'died'])
stays, hadms = set(S.stay_id), set(S.hadm_id)
log('records', Rc.kind.value_counts().to_dict())

# ---------------------------------------------------------------- event streams (clock masked: only times relative to the record)
SRC = {'lab': ('hosp/labevents.csv', 'hadm_id', 'charttime'), 'chart': ('icu/chartevents.csv', 'stay_id', 'charttime'),
       'infusion': ('icu/inputevents.csv', 'stay_id', 'starttime'), 'procedure': ('icu/procedureevents.csv', 'stay_id', 'starttime'),
       'output': ('icu/outputevents.csv', 'stay_id', 'charttime'), 'med_admin': ('hosp/emar.csv', 'hadm_id', 'charttime'),
       'med_order': ('hosp/prescriptions.csv', 'hadm_id', 'starttime')}
import pickle
_CACHE = O / 'events_cache.pkl'; O.mkdir(parents=True, exist_ok=True)
EV = pickle.loads(_CACHE.read_bytes()) if _CACHE.exists() else {}
for name, (f, key, tcol) in SRC.items():
    if name in EV: log('events (cached)', name); continue
    keep = stays if key == 'stay_id' else hadms; parts = []
    for ch in pd.read_csv(F(f), usecols=[key, tcol], chunksize=20_000_000):
        ch = ch[ch[key].isin(keep)].dropna()
        if len(ch): parts.append(pd.DataFrame({'k': ch[key].astype(np.int64).values, 't': mins(ch[tcol])}))
    E = pd.concat(parts).sort_values(['k', 't'])
    EV[name] = (key, {k: v.t.values for k, v in E.groupby('k')})
    log('events', name, len(E)); _CACHE.write_bytes(pickle.dumps(EV))
WIN = [(0, 60), (60, 120), (120, 240), (240, 480), (480, 1440)]
def feats(df):
    cols = {}
    for name, (key, d) in EV.items():
        ks = df[key].values; ts = df.t.values
        cnt = np.zeros((len(df), len(WIN))); last = np.full(len(df), 48.0)
        for i, (k, t) in enumerate(zip(ks, ts)):
            a = d.get(k)
            if a is None: continue
            for j, (w0, w1) in enumerate(WIN):
                cnt[i, j] = np.searchsorted(a, t - w0, 'right') - np.searchsorted(a, t - w1, 'right')
            p = np.searchsorted(a, t, 'right')
            if p: last[i] = min((t - a[p - 1]) / 60, 48.0)
        for j, (w0, w1) in enumerate(WIN): cols[f'{name}_{w0 // 60}_{w1 // 60}h'] = cnt[:, j]
        cols[f'{name}_since_last_h'] = last
    return pd.DataFrame(cols)
X = feats(Rc); log('features', X.shape)
hour = (Rc.t.values // 60) % 24
TARGETS = {'day/night (08-20 h)': ((hour >= 8) & (hour < 20)).astype(int), '4 bins': hour // 6, '8 bins': hour // 3, '24 hours': hour}
GROUPS = {'all events': list(X.columns)} | {n: [c for c in X.columns if c.startswith(n + '_')] for n in SRC}

# ---------------------------------------------------------------- B: predict the clock time from masked events (random records)
rnd = (Rc.kind == 'random').values
tr, te = next(GroupShuffleSplit(1, test_size=.25, random_state=SEED).split(X[rnd], groups=Rc.subject_id[rnd]))
OUT['B'] = {}
for tname, yv in TARGETS.items():
    yr = yv[rnd]; res = {}
    for gname, cols in GROUPS.items():
        if gname != 'all events' and tname not in ('day/night (08-20 h)', '4 bins'): continue
        m = HistGradientBoostingClassifier(max_iter=300, learning_rate=.08, random_state=SEED).fit(X[rnd].iloc[tr][cols], yr[tr])
        pr = m.predict_proba(X[rnd].iloc[te][cols]); acc = float((pr.argmax(1) == yr[te]).mean())
        chance = float(pd.Series(yr[tr]).value_counts(normalize=True).max())
        r = {'accuracy': round(acc, 3), 'majority_class': round(chance, 3)}
        if pr.shape[1] == 2: r['auroc'] = round(float(roc_auc_score(yr[te], pr[:, 1])), 3)
        if tname == '24 hours':
            d = np.abs(pr.argmax(1) - yr[te]); d = np.minimum(d, 24 - d); r['within_1h'] = round(float((d <= 1).mean()), 3); r['within_2h'] = round(float((d <= 2).mean()), 3)
        res[gname] = r
        if gname == 'all events' and tname == 'day/night (08-20 h)': DAY = m
    OUT['B'][tname] = res; log('B', tname, res.get('all events'))

# ---------------------------------------------------------------- C: does the inferred time carry the outcome?
OUT['C'] = {}
for kind in ('end6h', 'midnight'):
    k = (Rc.kind == kind).values; p = DAY.predict_proba(X[k])[:, 1]
    OUT['C'][kind] = {'n': int(k.sum()), 'auroc_outcome_from_inferred_daytime': round(float(roc_auc_score(Rc.died[k].astype(int), p)), 3),
                      'mean_p_daytime': {'died': round(float(p[Rc.died[k].values].mean()), 3), 'alive': round(float(p[~Rc.died[k].values].mean()), 3)}}
log('C', OUT['C'])

# ---------------------------------------------------------------- D: events in the hours before the end of the stay
di = pd.read_csv(F('icu/d_items.csv')); defib = di[di.label.str.contains('efibrill|ardioversion', na=False) & (di.linksto == 'procedureevents')].itemid.tolist()
ip = pd.read_csv(F('icu/inputevents.csv'), usecols=['stay_id', 'starttime', 'itemid']); ip = ip[ip.itemid.isin([225154, 221744, 221833])]
pe = pd.read_csv(F('icu/procedureevents.csv'), usecols=['stay_id', 'starttime', 'itemid'])
ce = []
for ch in pd.read_csv(F('icu/chartevents.csv'), usecols=['stay_id', 'charttime', 'itemid', 'value'], chunksize=20_000_000):
    ch = ch[(ch.itemid == 223758) & ch.value.astype(str).str.contains('Comfort|CMO', case=False, na=False)]
    if len(ch): ce.append(ch)
ce = pd.concat(ce) if ce else pd.DataFrame(columns=['stay_id', 'charttime'])
po = pd.read_csv(F('hosp/poe.csv'), usecols=['hadm_id', 'ordertime', 'order_type', 'order_subtype'])
po = po[po.order_type == 'ADT orders']
EVD = {'opioid start': ip.rename(columns={'starttime': 't'})[['stay_id', 't']],
       'intubation': pe[pe.itemid == 224385].rename(columns={'starttime': 't'})[['stay_id', 't']],
       'defibrillation or cardioversion': pe[pe.itemid.isin(defib)].rename(columns={'starttime': 't'})[['stay_id', 't']],
       'comfort measures (code status)': ce.rename(columns={'charttime': 't'})[['stay_id', 't']]}
for sub in ('Discharge', 'Transfer'):
    q = po[po.order_subtype == sub].merge(C[['hadm_id', 'stay_id']], on='hadm_id').rename(columns={'ordertime': 't'})[['stay_id', 't']]
    EVD[f'{sub.lower()} order'] = q
OUT['D'] = {'defibrillation_itemids': defib}
end = C.set_index('stay_id').out_m; died = C.set_index('stay_id').died
for name, E in EVD.items():
    E = E[E.stay_id.isin(end.index)].copy(); E['h'] = (end.loc[E.stay_id].values - mins(E.t)) / 60
    E = E[(E.h >= 0) & (E.h < 48)]; E['b'] = E.h.astype(int)
    res = {}
    for grp, flag in (('died', True), ('alive', False)):
        n = int((died == flag).sum()); st = E[died.loc[E.stay_id].values == flag].drop_duplicates(['stay_id', 'b'])
        res[grp] = (100 * st.groupby('b').size().reindex(range(48), fill_value=0) / n).round(3).tolist()
    OUT['D'][name] = res
log('D done')
O.mkdir(parents=True, exist_ok=True); (O / 'leakage.json').write_text(json.dumps(OUT, indent=1))
log('written', O / 'leakage.json')
