"""Supplementary Figure S3 (JAMIA, user 2026-10-28): hour of day at which ICU stays end, by outcome, in MIMIC-IV and MIMIC-III
(results/derived/time_of_day_check/hour_of_day.json from tools/check_time_of_day_mimic.py). Writes paper/src/figures/supp_time_of_day.pdf/png."""
import json, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = json.loads((R / 'results/derived/time_of_day_check/hour_of_day.json').read_text())
plt.rcParams.update({'font.family': ['Liberation Sans', 'DejaVu Sans'], 'font.size': 8, 'axes.edgecolor': '#AEB6BF', 'axes.labelcolor': '#26313B', 'xtick.color': '#26313B', 'ytick.color': '#26313B'})
DIED, ALIVE = '#C63E4E', '#27845B'   # death in a red hue (user 2026-10-29)
f, axs = plt.subplots(1, 3, figsize=(7.2, 2.4))
for ax, db, lt in zip(axs, ('MIMIC-IV', 'MIMIC-III'), 'AB'):
    v = D[db]; hs = list(range(24))
    for g, col, lab in (('died', DIED, f"death within 6 h of ICU discharge (n = {v['n_died']:,})"), ('alive', ALIVE, f"live discharge (n = {v['n_alive']:,})")):
        sh = {int(k): x for k, x in v['gap0_hour_share'][g].items()}
        ax.plot(hs, [sh.get(h, 0) for h in hs], color=col, lw=1.6, marker='o', ms=2.5, label=lab)
    ax.set_title(f'({lt}) {db}: ICU stay end times', fontsize=8.5, weight='bold', loc='left', color='#26313B'); ax.set_xticks([0, 6, 12, 18, 23]); ax.set_xlabel('Recorded ICU discharge time (hour)')
    ax.spines[['top', 'right']].set_visible(False); ax.grid(axis='y', color='#E3E7EA', lw=.6)
axs[0].set_ylabel('Share of ICU stays (%)')
lab = {int(k): x for k, x in D['MIMIC-IV lab draws']['hour_share'].items()}; ax = axs[2]
ax.bar(range(24), [lab.get(h, 0) for h in range(24)], color='#7D9BBA', width=.8)
ax.set_title('(C) MIMIC-IV: laboratory draws', fontsize=8.5, weight='bold', loc='left', color='#26313B'); ax.set_xticks([0, 6, 12, 18, 23])
ax.set_xlabel('Hour of day of the draw'); ax.set_ylabel('Share of draws (%)'); ax.spines[['top', 'right']].set_visible(False); ax.grid(axis='y', color='#E3E7EA', lw=.6)
h_, l_ = axs[0].get_legend_handles_labels(); l_ = [x.split(' (n')[0] for x in l_]
f.legend(h_, l_, loc='lower center', ncol=2, frameon=False, fontsize=7.5)
f.tight_layout(rect=(0, .08, 1, 1))
for ext in ('pdf', 'png'): f.savefig(R / f'paper/src/figures/supp_time_of_day.{ext}', dpi=200)
print('S3 written')
