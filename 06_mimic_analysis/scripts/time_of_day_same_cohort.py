"""Figure 6 check (prompt 135 review, 2026-10-28): records 6 h before the end vs the last midnight at least 6 h before the end, on the
SAME ICU stays and only in patients held out from the time-of-day model. AUROC for death vs discharge alive from (i) the clock hour of the
record and (ii) the daytime probability inferred from masked events, with bootstrap 95% CIs (stays resampled, 1,000 times).
Reuses cohort, records and features of tools/time_of_day_leakage_mimic.py. Writes results/derived/time_of_day_check/same_cohort.json."""
import json, numpy as np, pandas as pd
from pathlib import Path
from sklearn.metrics import roc_auc_score
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import GroupShuffleSplit
src = Path('tools/time_of_day_leakage_mimic.py').read_text().split('# ---------------------------------------------------------------- B:')[0]
g = {'__file__': 'tools/time_of_day_leakage_mimic.py', '__name__': 'leak'}; exec(compile(src, 'leak', 'exec'), g)
X, Rc, SEED, TARGETS, log, hour_auc = g['X'], g['Rc'], g['SEED'], g['TARGETS'], g['log'], g['hour_auc']
rnd = (Rc.kind == 'random').values
tr, te = next(GroupShuffleSplit(1, test_size=.25, random_state=SEED).split(X[rnd], groups=Rc.subject_id[rnd]))
DAY = HistGradientBoostingClassifier(max_iter=300, learning_rate=.08, random_state=SEED).fit(X[rnd].iloc[tr], TARGETS['day/night (08-20 h)'][rnd][tr])
held = set(Rc[rnd].subject_id.iloc[te])
both = set(Rc[Rc.kind == 'end6h'].stay_id) & set(Rc[Rc.kind == 'midnight'].stay_id)
keep = Rc.stay_id.isin(both) & Rc.subject_id.isin(held)
rng = np.random.default_rng(SEED)
def auc_ci(y, s, B=1000):
    a = roc_auc_score(y, s); a = max(a, 1 - a); n = len(y); bs = []
    for _ in range(B):
        i = rng.integers(0, n, n)
        if y[i].min() == y[i].max(): continue
        b = roc_auc_score(y[i], s[i]); bs.append(b if roc_auc_score(y, s) >= .5 else 1 - b)
    return [round(a, 3), [round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)]]
OUT = {'stays': len({*Rc[keep].stay_id}), 'held_out_patients': True}
for kind in ('end6h', 'midnight'):
    k = (keep & (Rc.kind == kind)).values; y = Rc.died[k].astype(int).values
    hr = ((Rc.t[k].values // 60) % 24)
    OUT[kind] = {'n': int(k.sum()), 'deaths': int(y.sum()),
                 'clock_hour': ([0.5, [0.5, 0.5]] if kind == 'midnight' else hour_auc(hr, y, Rc.subject_id[k].values)),
                 'inferred_daytime': auc_ci(y, DAY.predict_proba(X[k])[:, 1]),
                 'gap_to_end_h': (None if kind == 'end6h' else {q: round(float(v), 1) for q, v in zip(('min', 'median', 'max'), np.percentile((Rc.t[k].map(lambda t: t) * 0 + 0), [0, 50, 100]))})}
    log(kind, OUT[kind])
# gap from the midnight record to the end of the stay
m = Rc[keep & (Rc.kind == 'midnight')].set_index('stay_id').t; e = Rc[keep & (Rc.kind == 'end6h')].set_index('stay_id').t + 6 * 60
gap = ((e.loc[m.index] - m) / 60).values
OUT['midnight']['gap_to_end_h'] = {'min': round(float(gap.min()), 1), 'median': round(float(np.median(gap)), 1), 'max': round(float(gap.max()), 1)}
Path('results/derived/time_of_day_check/same_cohort.json').write_text(json.dumps(OUT, indent=1)); log('written', OUT)
