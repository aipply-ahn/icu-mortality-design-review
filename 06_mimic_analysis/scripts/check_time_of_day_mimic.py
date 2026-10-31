"""Check (user, 2026-10-28): does the hour of day at which an ICU stay ends differ between death and discharge alive?
If so, records placed a fixed number of hours before the end carry the time of day, which can separate the outcomes.
MIMIC-IV (adults) and MIMIC-III; ICU death = hospital death time within 6 h of the ICU out time; alive = no hospital death.
Writes results/derived/time_of_day_check/hour_of_day.json."""
import json, pandas as pd, numpy as np
from pathlib import Path
from scipy.stats import chi2_contingency
O = Path(__file__).resolve().parents[1] / 'results/derived/time_of_day_check'
def summ(icu, adm, it, ot, ht, hk, age=None):
    d = icu.merge(adm, on=hk, how='left'); d = d[d[ot].notna()]
    if age is not None: d = d[age(d)]
    died = d[ht].notna() & ((d[ht] - d[ot]).abs() <= pd.Timedelta(hours=6)); alive = d[ht].isna()
    out = {'n_died': int(died.sum()), 'n_alive': int(alive.sum())}
    for gap in (0, 6):
        h = (d[ot] - pd.Timedelta(hours=gap)).dt.hour
        out[f'gap{gap}_daytime_08_20'] = {'died': round(100 * h[died].between(8, 19).mean(), 1), 'alive': round(100 * h[alive].between(8, 19).mean(), 1)}
        out[f'gap{gap}_hour_share'] = {g: (100 * h[m].value_counts(normalize=True).sort_index()).round(1).to_dict() for g, m in (('died', died), ('alive', alive))}
        out[f'gap{gap}_chi2_p'] = float(chi2_contingency(pd.crosstab(np.where(died[died | alive], 'died', 'alive'), h[died | alive]))[1])
    return out
R = {}
I = pd.read_csv('/data2/MIMIC_IV/icu/icustays.csv.gz', parse_dates=['intime', 'outtime'])
A = pd.read_csv('/data2/MIMIC_IV/hosp/admissions.csv.gz', parse_dates=['deathtime'], usecols=['hadm_id', 'deathtime'])
Pt = pd.read_csv('/data2/MIMIC_IV/hosp/patients.csv.gz', usecols=['subject_id', 'anchor_age'])
R['MIMIC-IV'] = summ(I.merge(Pt, on='subject_id'), A, 'intime', 'outtime', 'deathtime', 'hadm_id', age=lambda d: d.anchor_age >= 18)
I3 = pd.read_csv('/data/MIMIC_III/ICUSTAYS.csv', parse_dates=['INTIME', 'OUTTIME']); A3 = pd.read_csv('/data/MIMIC_III/ADMISSIONS.csv', parse_dates=['DEATHTIME'], usecols=['HADM_ID', 'DEATHTIME'])
R['MIMIC-III'] = summ(I3, A3, 'INTIME', 'OUTTIME', 'DEATHTIME', 'HADM_ID')
O.mkdir(parents=True, exist_ok=True); (O / 'hour_of_day.json').write_text(json.dumps(R, indent=1))
for k, v in R.items(): print(k, v['n_died'], v['n_alive'], v['gap0_daytime_08_20'], v['gap6_daytime_08_20'])

# laboratory draws by hour of day (MIMIC-IV, all lab events): daily routines make the clock time visible in the data
import collections as _co
_c = _co.Counter()
for ch in pd.read_csv('/data2/MIMIC_IV/hosp/labevents.csv.gz', usecols=['charttime'], chunksize=5_000_000):
    _c.update(pd.to_datetime(ch.charttime).dt.hour.value_counts().to_dict())
_n = sum(_c.values())
R['MIMIC-IV lab draws'] = {'n': int(_n), 'hour_share': {int(h): round(100 * v / _n, 2) for h, v in sorted(_c.items())}}
(O / 'hour_of_day.json').write_text(json.dumps(R, indent=1))
print('lab draws', _n, R['MIMIC-IV lab draws']['hour_share'])
