"""JAMIA Figure 6 (user 2026-10-28): clock time as hidden outcome information in ICU records (MIMIC-IV 2.2).
Data: results/derived/time_of_day_check/leakage.json (tools/time_of_day_leakage_mimic.py). Writes paper/src/figures/fig_time_bias.pdf/png."""
import json, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = json.loads((R / 'results/derived/time_of_day_check/leakage.json').read_text())
plt.rcParams.update({'font.family': ['Liberation Sans', 'DejaVu Sans'], 'font.size': 7.5, 'axes.edgecolor': '#AEB6BF', 'axes.labelcolor': '#26313B',
                     'xtick.color': '#26313B', 'ytick.color': '#26313B', 'axes.titlesize': 8.5})
DIED, ALIVE, INK, LIGHT = '#C63E4E', '#27845B', '#26313B', '#C9D3DD'   # prompt 138: death red, live discharge green   # user 2026-10-29: death in a red hue
ENDA, ENDL, SLATE = '#7955A6', '#B7A3D0', '#344054'   # end-anchored purple (exact gap) and light purple (fixed clock); neutral slate   # end-anchored (exact-gap) bars keep the copper of the end-anchored design
f = plt.figure(figsize=(7.0, 8.5)); gs = f.add_gridspec(3, 2, height_ratios=[1.5, 1, 1], hspace=.62, wspace=.3)
s1, s2 = f.add_subplot(gs[0, 0]), f.add_subplot(gs[0, 1]); a, b, c, d = (f.add_subplot(gs[i, j]) for i, j in ((1, 0), (2, 0), (2, 1), (1, 1)))   # user 2026-10-31: B, C observed outcomes; D, E analyses
# A (schematic, prompts 135-139): illustrative records r1, r2, ..., r99, r100. Deaths occur at any hour (11:00, 22:00), live discharges
#   cluster in the afternoon (14:00, 15:00). Exact-gap selection: record = end - 6 h, so its clock time follows the event. Fixed-clock
#   selection: last midnight at least the minimum gap (6 h) before the end, so every record is at 00:00 and a buffer precedes the minimum gap.
GAPC, BUFC = '#5B6675', '#A7B1BB'   # minimum gap and buffer: neutral greys (prompt 138)   # minimum gap warm brown, buffer blue-grey
EX = (('r1', 'death 11:00', 11, DIED), ('r2', 'death 22:00', 22, DIED), None,
      ('r99', 'live discharge 14:00', 14, ALIVE), ('r100', 'live discharge 15:00', 15, ALIVE))
X0 = -10   # the stay began earlier: records before midnight are shown, so midnight is not the left edge
ROWY = [5.0, 3.6, 2.45, 1.3, -.1]; SUBS = []
for ax_, title, sub, rule in ((s1, 'Exact-gap selection', ('(record clock times differ;', ')'), lambda e: e - 6),
                              (s2, 'Fixed-clock selection', ('(record clock times all 00:00;', ')'), lambda e: 0)):
    for k, row in enumerate(EX):
        yk = ROWY[k]
        if row is None:   # records r3 ... r98 omitted
            ax_.text(X0 - 1.2, yk, '\u22ee', ha='right', va='center', fontsize=9, color=INK); ax_.text(6, yk, '\u22ee', ha='center', va='center', fontsize=9, color='#7A8794')
            continue
        rid, lab, e, col = row; r = rule(e); g6 = e - 6   # g6: the point a minimum gap (6 h) before the end
        ax_.text(X0 - 1.2, yk, rid, ha='right', va='center', fontsize=6.8, color=INK, weight='bold')
        ax_.plot([X0, e], [yk, yk], color=LIGHT, lw=4, solid_capstyle='butt', zorder=1)
        ax_.plot([e, e], [yk - .2, yk + .2], color=col, lw=2.2, zorder=3)
        ax_.plot([r, r], [yk - .2, yk + .2], color=ENDA, lw=2.2, zorder=3)   # selected record: end-anchored purple
        ax_.annotate(f'{r:02d}:00', xy=(r, yk + .22), xytext=(r, yk + .5), ha='center', va='bottom', fontsize=6.2, color=INK, weight='bold',
                     arrowprops=dict(arrowstyle='-|>', color=ENDA, lw=.9, mutation_scale=6, shrinkA=1, shrinkB=0))   # selected record
        ax_.text(e + .6, yk, lab, ha='left', va='center', fontsize=6.2, color=col)
        def span(x0, x1, txt, c_):
            ax_.annotate('', xy=(x0, yk - .3), xytext=(x1, yk - .3), arrowprops=dict(arrowstyle='<->', color=c_, lw=1.0, shrinkA=0, shrinkB=0, mutation_scale=6))
            ax_.text((x0 + x1) / 2, yk - .36, txt, ha='center', va='top', fontsize=5.6, color=c_, weight='bold')
        if r < g6:   # buffer from the record to the minimum-gap point, then the minimum gap
            ax_.plot([g6, g6], [yk - .38, yk - .22], color=INK, lw=.7)
            span(r, g6, 'buffer', BUFC); span(g6, e, '6 h', GAPC)
        else:
            span(r, e, '6 h', GAPC)
    ax_.axvline(0, color='#AEB6BF', lw=.6, ls=':', zorder=0)
    ax_.set_xlim(X0 - .4, 33); ax_.set_ylim(-.75, 5.7); ax_.set_yticks([])
    ax_.set_xticks([-6, 0, 6, 12, 18, 24]); ax_.set_xticklabels(['18:00', '00:00', '06:00', '12:00', '18:00', '24:00'], fontsize=6.4)
    ax_.get_xticklabels()[1].set_weight('bold')
    ax_.spines[['top', 'right', 'left']].set_visible(False)
    ax_.set_title(f'{title}\n', loc='left', fontsize=7.6, color=INK, weight='bold')
    SUBS.append((ax_, sub))
for ax_, (pre, post) in SUBS:   # '(... with ' + 'min. gap 6 h' (minimum-gap colour) + ')', each piece anchored to the end of the previous one
    t0 = ax_.text(0, 1.035, pre + ' ', transform=ax_.transAxes, fontsize=6.6, color=INK)
    t1 = ax_.annotate('min. gap 6 h', xy=(1, 0), xycoords=t0, va='bottom', fontsize=6.6, color=GAPC, weight='bold')
    ax_.annotate(post, xy=(1, 0), xycoords=t1, va='bottom', fontsize=6.6, color=INK)
s1.text(-.06, 1.24, '(A) End-anchored record selection: an illustrative example', transform=s1.transAxes, weight='bold', fontsize=8.5, color=INK)
def style(x, t):
    x.set_title(t, loc='left', weight='bold', color=INK); x.spines[['top', 'right']].set_visible(False); x.grid(axis='y', color='#E3E7EA', lw=.6)
n = D['cohort']
# B: hour at which the ICU stay ended (terms as in A: ICU death, live discharge)
for g, col, lab in (('died', DIED, f"death within 6 h of ICU discharge (n = {n['died_in_icu']:,})"), ('alive', ALIVE, f"live discharge (n = {n['discharged_alive']:,})")):
    sh = {int(k): v for k, v in D['A']['end_hour_share'][g].items()}
    a.plot(range(24), [sh.get(h, 0) for h in range(24)], color=col, lw=1.6, marker='o' if g == 'died' else 's', ms=2.4, label=lab)
style(a, '(B) ICU stay end times by outcome'); a.set_xticks([0, 6, 12, 18, 23]); a.set_xticklabels(['00:00', '06:00', '12:00', '18:00', '23:00'])
a.set_xlabel('Recorded ICU discharge time (hour)'); a.set_ylabel('ICU stays (%)'); a.set_ylim(0, 16); a.set_yticks([0, 4, 8, 12, 16])
a.legend(frameon=False, fontsize=6.6, loc='upper left', handlelength=1.6)
# C: outcome separated by the time of the record alone (same rules as in A)
SC = json.loads((R / 'results/derived/time_of_day_check/same_cohort.json').read_text())   # same stays, held-out patients (tools/time_of_day_same_cohort.py)
fix, fci = SC['clock_hour_6h_all_stays']['auroc']; inf_end, eci = SC['end6h']['inferred_daytime']; inf_mid, mci = SC['midnight']['inferred_daytime']
xs = [0, 1.05, 2.75, 3.8]; vals = [fix, .5, inf_end, inf_mid]; cols = [ENDA, ENDL, ENDA, ENDL]
b.bar(xs, vals, color=cols, width=.72, zorder=2)
for x_, (lo, hi) in ((xs[0], fci), (xs[2], eci), (xs[3], mci)): b.plot([x_, x_], [lo, hi], color=INK, lw=.9, zorder=3)
for x_, v, top in zip(xs, vals, [fci[1], .5, eci[1], mci[1]]): b.text(x_, top + .008, f'{v:.2f}', ha='center', va='bottom', color=INK, fontsize=7)
b.set_xticks(xs); b.set_xticklabels(['exact gap', 'fixed clock', 'exact gap', 'fixed clock'], fontsize=6.6)
for xm, lab in ((.525, 'clock hour'), (3.275, 'inferred time of day')):   # group labels above the bars
    b.text(xm, .772, lab, ha='center', va='bottom', color=INK, fontsize=6.8, weight='bold')
b.plot([-.36, 1.41], [.762, .762], color='#AEB6BF', lw=.8); b.plot([2.39, 4.16], [.762, .762], color='#AEB6BF', lw=.8)
b.set_ylim(.4, .83); b.set_yticks([.4, .5, .6, .7, .8]); b.axhline(.5, color='#AEB6BF', lw=.8, ls='--', zorder=1)
b.set_ylabel('AUROC, death vs live discharge'); style(b, '(D) Death vs live discharge from record time')
# D: time of day predicted from masked events
B = D['B']; keys = [('day/night (08-20 h)', 'day/night'), ('4 bins', '6-h periods'), ('8 bins', '3-h periods'), ('24 hours', 'hour')]
acc = [B[k]['all events']['accuracy'] * 100 for k, _ in keys]; base = [B[k]['all events']['majority_class'] * 100 for k, _ in keys]
xi = range(len(keys)); c.bar([x - .2 for x in xi], acc, width=.4, color=SLATE, label='recent events (clock masked)', zorder=2); c.bar([x + .2 for x in xi], base, width=.4, color=LIGHT, label='largest class', zorder=2)
for x, v in zip(xi, acc): c.text(x - .2, v + 1.5, f'{v:.0f}', ha='center', va='bottom', color=INK, fontsize=7)
c.set_xticks(list(xi)); c.set_xticklabels([l for _, l in keys], fontsize=6.6); c.set_ylabel('Correctly predicted (%)'); c.set_ylim(0, 100); c.set_yticks([0, 20, 40, 60, 80, 100])
style(c, '(E) Time of day from recent events')
c.legend(frameon=False, fontsize=6.6, loc='upper right', handlelength=1.2)
# E: events in the hours before the end of the stay
E = D['D']; hrs = list(range(24))
for name, g, col, ls, lab in (('opioid start', 'died', DIED, '-', 'opioid start, death'), ('opioid start', 'alive', ALIVE, '-', 'opioid start, live discharge'),
                              ('comfort measures (code status)', 'died', DIED, ':', 'comfort care, death'), ('transfer order', 'alive', ALIVE, '--', 'transfer order, live discharge')):
    d.plot(hrs, E[name][g][:24], color=col, ls=ls, lw=1.4, label=lab)
d.invert_xaxis(); d.set_xticks([0, 6, 12, 18, 23]); d.set_xlabel('Hours before the end of the ICU stay'); d.set_ylabel('ICU stays with the event (%)')
d.set_ylim(0, 30); d.set_yticks([0, 10, 20, 30])
d.legend(frameon=False, fontsize=6.4, loc='upper left', handlelength=1.8); style(d, '(C) Events before the end of the ICU stay')
for ext in ('pdf', 'png'): f.savefig(R / f'paper/src/figures/fig_time_bias.{ext}', dpi=200, bbox_inches='tight')
print('Figure 6 written', {'fixed': fix, 'inferred_end': round(inf_end, 3), 'inferred_mid': round(inf_mid, 3)})
