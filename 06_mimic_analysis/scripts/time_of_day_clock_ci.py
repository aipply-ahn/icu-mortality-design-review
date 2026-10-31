"""Clock-hour AUROC for records 6 h before the end (MIMIC-IV cohort of tools/time_of_day_leakage_mimic.py): out-of-fold per-hour death
rates (5-fold, grouped by patient), AUROC with a 95% CI from 1,000 bootstrap resamples of stays. Adds 'clock_hour_6h' to same_cohort.json."""
import json, numpy as np, pandas as pd
from pathlib import Path
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold
src = Path('tools/time_of_day_leakage_mimic.py').read_text().split('# ---------------------------------------------------------------- A:')[0]
g = {'__file__': 'tools/time_of_day_leakage_mimic.py', '__name__': 'leak'}; exec(compile(src, 'leak', 'exec'), g)
C, SEED = g['C'], g['SEED']
y = C.died.values.astype(int); h = ((C.out_m.values - 360) // 60) % 24; p = np.zeros(len(C))
for tr, te in GroupKFold(5).split(h, y, C.subject_id.values):
    rate = pd.Series(y[tr]).groupby(h[tr]).mean(); p[te] = pd.Series(h[te]).map(rate).fillna(y[tr].mean()).values
rng = np.random.default_rng(SEED); a = roc_auc_score(y, p); bs = []
for _ in range(1000):
    i = rng.integers(0, len(y), len(y)); bs.append(roc_auc_score(y[i], p[i]))
out = [round(a, 3), [round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)]]
J = Path('results/derived/time_of_day_check/same_cohort.json'); d = json.loads(J.read_text()); d['clock_hour_6h_all_stays'] = {'n': int(len(y)), 'auroc': out}
J.write_text(json.dumps(d, indent=1)); print(out)
