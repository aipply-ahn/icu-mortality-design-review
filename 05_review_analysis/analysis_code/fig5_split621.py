"""Round 38 (author decision 2026-12-23): main Figure 5 = (A) reporting of the temporal prediction design and (B) reporting of
machine learning development and evaluation, all 621 studies and each design group, in the layout of the former Figure 5
(dark stated, light partly stated, hatched not stated). Performance metrics are left out of (B) because Table 1 gives their use
(for a yes/no metric, use and reporting are the same count). The full TRIPOD+AI figure (figures621.fig5, fig5_reporting.pdf) is
Supplementary Figure S5.
Output: paper/src/figures621/fig5_split.pdf (+ png).  Usage: NUMBERS621_LINKAGE=v3 python -I fig5_split621.py"""
import json, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
H_ = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(H_, '..', '..')
N = json.load(open(os.path.join(ROOT, 'paper', 'src', 'generated621', 'numbers621.json')))
OUT = os.path.join(ROOT, 'paper', 'src', 'figures621')
DES = ('single_time_point', 'repeated', 'end_anchored')
import sys; sys.path.insert(0, H_); from figures621 import PAL   # same colors as the other figures
plt.rcParams.update({'font.family': 'DejaVu Sans', 'pdf.fonttype': 42})

PANELS = [
    ('(A) Temporal prediction design', [
        ('Purpose of the prediction timing', 'Purpose of the prediction timing'), ('Patient eligibility at the prediction time', 'Patients eligible at the prediction time'),
        ('Prediction time', 'Prediction time'), ('Observation history', 'Observation history of the inputs'),
        ('Input availability at the prediction time', 'When each input became available'), ('Mortality outcome', 'Mortality outcome'),
        ('Outcome horizon', 'Outcome horizon'), ('Evaluation records', 'Records used for evaluation'),
        ('Limitations about temporal design', 'Limitations about temporal design')]),
    ('(B) Machine learning development and evaluation', [
        ('Form of the EHR data', 'Form of the EHR data'), ('Handling of missing values', 'Handling of missing values'),
        ('Scaling and coding', 'Scaling and coding'), ('Preprocessing fitted on training data only', 'All data-dependent preprocessing\nfitted on training data only'),
        ('Data-driven input selection', 'Data-driven input selection'), ('Class-imbalance handling', 'Class-imbalance handling'),
        ('Algorithms', 'Algorithms'), ('Hyperparameter tuning', 'Hyperparameter tuning'), ('Data split', 'Data split'),
        ('Validation route', 'Validation route'), ('Size of each split', 'Size of each split'),
        ('External evaluation data described', 'External evaluation data described'), ('Code availability', 'Code availability')]),
]


def parts(cnt, fld):
    if fld == 'processing.fit_scope': return cnt.get('every step on training data only', 0), cnt.get('at least one step on training data only', 0)
    return cnt.get('stated', 0), cnt.get('partly', 0)


def items():
    """[(panel title, [(label, display, code, field, {col: (stated, partly, n)})])] with rows sorted by the all-study share."""
    T = N['tripod']; B = T['by_design']; subs = {sb['label']: (it['code'], sb['field']) for it in T['items'] for sb in it['subs']}
    out = []
    for title, rows in PANELS:
        rr = []
        for lab, disp in rows:
            code, fld = subs[lab]
            rr.append((lab, disp, code, fld, {d: (*parts(B[d]['items'][fld], fld), B[d]['n']) for d in ('all',) + DES}))
        rr.sort(key=lambda r: -r[4]['all'][0] / r[4]['all'][2])
        out.append((title, rr))
    return out


def main():
    B = N['tripod']['by_design']; cols = ['all'] + list(DES)
    HL = {'all': f"All studies\n(n = {B['all']['n']})", 'single_time_point': f"Start-anchored\n(n = {B['single_time_point']['n']})",
          'repeated': f"Within-stay\n(n = {B['repeated']['n']})", 'end_anchored': f"End-anchored\n(n = {B['end_anchored']['n']})"}
    CC = {'all': '#5F6B76', **{d: PAL[d] for d in DES}}
    P = items(); RH = .25; W = 7.2
    H = .62 + sum(.34 + RH * len(rr) for _, rr in P) + .08
    f = plt.figure(figsize=(W, H)); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')
    X0, GW, BW = 3.05, 1.03, .62
    y = H - .08
    ax.text(.05, y, 'Item', fontsize=7.6, weight='bold', va='top'); ax.text(2.6, y, 'TRIPOD+AI', fontsize=7.0, weight='bold', va='top', ha='center')
    for c, d in enumerate(cols): ax.text(X0 + c * GW, y, HL[d], fontsize=6.8, weight='bold', color=CC[d], va='top', linespacing=1.05)
    y -= .46
    for c in range(len(cols)):
        for v in (0, 50, 100): ax.text(X0 + c * GW + BW * v / 100, y, str(v), fontsize=5.8, color=PAL['muted'], ha='center', va='bottom')
    y -= .04
    for title, rr in P:
        y -= .06; ax.text(.05, y - .12, title, fontsize=7.6, weight='bold', color=PAL['ink'], va='center'); y -= .28
        for lab, disp, code, fld, v in rr:
            ax.plot([.05, W - .05], [y, y], color=PAL['rule'], lw=.5); yc = y - RH / 2
            ax.text(.05, yc, disp, fontsize=6.9, va='center', color=PAL['ink'], linespacing=1.0); ax.text(2.6, yc, code, fontsize=6.7, va='center', ha='center', color=PAL['muted'])
            for c, d in enumerate(cols):
                n, n2, S = v[d]; x = X0 + c * GW; col = CC[d]
                ax.add_patch(Rectangle((x, yc - .065), BW * n / S, .13, facecolor=col, edgecolor='none'))
                if n2: ax.add_patch(Rectangle((x + BW * n / S, yc - .065), BW * n2 / S, .13, facecolor=col, alpha=.35, edgecolor='none'))
                ax.add_patch(Rectangle((x + BW * (n + n2) / S, yc - .065), BW * (1 - (n + n2) / S), .13, facecolor='white', edgecolor='#8B96A0', hatch='//////', lw=.25))
                pc = 100 * n / S
                ax.text(x + BW + .04, yc, (f"{pc:.0f}" if pc >= .5 or n == 0 else '<1') + (f"+{100 * n2 / S:.0f}" if n2 else ''), fontsize=6.1, va='center', color=PAL['muted'])
            y -= RH
        ax.plot([.05, W - .05], [y, y], color=PAL['rule'], lw=.5)
    for ext in ('pdf', 'png'): f.savefig(os.path.join(OUT, f'fig5_split.{ext}'), dpi=300 if ext == 'png' else None)
    json.dump([[t, [(l, c, fld, v) for l, _, c, fld, v in rr]] for t, rr in P], open(os.path.join(ROOT, 'paper', 'src', 'generated621', 'fig5_split.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
