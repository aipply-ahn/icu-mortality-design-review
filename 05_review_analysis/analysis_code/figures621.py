"""Figures 2-5 of the JAMIA manuscript redrawn with the 621-study numbers (paper/src/generated621/numbers621.json, auroc621.json),
keeping the layout and colours of the previous version (tools/build_prompt94_figures.py: PAL). Figure 1 (schematic) and
Figure 6 (MIMIC-IV analysis) do not depend on the review counts and are reused unchanged.
Output: paper/src/figures621/fig2_prisma.pdf, fig3_design.pdf, fig4_auroc.pdf, fig5_reporting.pdf (+ png)."""
import json, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
ROOT = '/data2/project/ahnbi_c2/paper_EHR_survival_review'
GEN = os.path.join(ROOT, 'paper/src/generated621'); OUT = os.path.join(ROOT, 'paper/src/figures621'); os.makedirs(OUT, exist_ok=True)
N = json.load(open(os.path.join(GEN, 'numbers621.json'))); AU = json.load(open(os.path.join(GEN, 'auroc621.json')))
PAL = {'single_time_point': '#355C7D', 'repeated': '#368CA4', 'end_anchored': '#7955A6', 'unclassified': '#B5BBC3', 'ink': '#26313B', 'muted': '#5F6B76', 'rule': '#E3E7EA', 'box': '#E9EFF6', 'boxe': '#AEB9C6'}
DES = ('single_time_point', 'repeated', 'end_anchored')
GN = {'single_time_point': 'Single-time-point\nprognosis', 'repeated': 'Repeated\nprediction', 'end_anchored': 'End-anchored\nprediction'}
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.5, 'axes.edgecolor': '#8B96A0', 'axes.linewidth': .6, 'xtick.color': PAL['muted'], 'ytick.color': PAL['muted'],
                     'axes.labelcolor': PAL['ink'], 'text.color': PAL['ink'], 'pdf.fonttype': 42})
FLOW = json.load(open(os.path.join(GEN, 'flow621.json')))


def save(f, name):
    f.savefig(os.path.join(OUT, name + '.pdf'), bbox_inches='tight'); f.savefig(os.path.join(OUT, name + '.png'), dpi=160, bbox_inches='tight'); plt.close(f)


def fig2():
    f = plt.figure(figsize=(6.4, 8.6)); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 6.4); ax.set_ylim(-1.2, 7.6); ax.axis('off')

    def box(x, y, w, h, lines, bold=0):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=.05', facecolor=PAL['box'], edgecolor=PAL['boxe'], lw=.8))
        for i, s in enumerate(lines): ax.text(x + .08, y + h - .14 - i * .16, s, va='center', ha='left', fontsize=7.2, weight='bold' if i < bold else 'normal')

    def arrow(x0, y0, x1, y1): ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='-|>', lw=.8, color='#4A5560'))
    F = FLOW; L, W, R, WR = .2, 3.0, 3.6, 2.7
    box(L, 6.55, W, .85, [f"Records identified (n = {F['identified']:,})", f"PubMed {F['pubmed']:,}", f"Europe PMC {F['europepmc']:,}", f"OpenAlex {F['openalex']:,}"], 1)
    box(R, 6.75, WR, .45, [f"Duplicates removed (n = {F['duplicates']:,})"], 1)
    box(L, 5.75, W, .5, [f"Records after deduplication (n = {F['after_dedup']:,})"], 1)
    box(R, 5.6, WR, .8, [f"Removed by the publication-type rule", f"(n = {F['type_rule']:,})", f"Removed by later type update (n = {F['type_update']:,})"], 1)
    box(L, 4.95, W, .5, [f"Records screened (n = {F['screened']:,})"], 1)
    box(R, 4.75, WR, .66, [f"Excluded at title and abstract", f"(n = {F['ta_excluded']:,})", f"No abstract, set aside (n = {F['no_abstract_set_aside']})"], 1)
    box(L, 4.25, W, .5, [f"Records for full-text retrieval (n = {F['to_fulltext']:,})"], 1)
    rb = F['removed_before_retrieval_reasons']
    box(R, 3.85, WR, .82, [f"Removed before retrieval (n = {F['removed_before_retrieval']})"] + [f"  {k}: {v}" for k, v in rb.items()], 1)
    box(L, 3.55, W, .5, [f"Reports sought (n = {F['sought']:,})"], 1)
    box(R, 3.32, WR, .4, [f"Reports not retrieved (n = {F['not_retrieved']})"], 1)
    box(L, 2.85, W, .5, [f"Reports assessed in full text (n = {F['assessed']:,})"], 1)
    ex = F['ft_excluded_codes']; lines = [f"Reports excluded (n = {F['ft_excluded']:,})"] + [f"  {k}: {v}" for k, v in ex.items()]
    hx = .16 * len(lines) + .2; box(R, 3.1 - hx, WR, hx, lines, 1)
    box(L, 2.15, W, .5, [f"Studies included (n = {N['studies']})"], 1)
    for y0, y1 in [(6.55, 6.25), (5.75, 5.45), (4.95, 4.75), (4.25, 4.05), (3.55, 3.35), (2.85, 2.65)]: arrow(L + W / 2, y0, L + W / 2, y1)
    for y, yr in [(6.8, 6.97), (6.0, 6.0), (5.2, 5.08), (4.5, 4.26), (3.8, 3.52), (3.1, 2.9)]: arrow(L + W / 2, y, R, yr)
    # bottom: designs
    ax.add_patch(Rectangle((.1, -1.1), 6.2, 2.3, facecolor='white', edgecolor='#4A5560', lw=.9))
    cb = N['studies_design_combo']; multi = sum(v for k, v in cb.items() if '+' in k)
    ax.text(.25, 1.05, f"{N['studies']} included studies by the designs of their prediction tasks", fontsize=9, weight='bold', va='center')
    ax.text(.25, .83, f"Study counts (main unit); {multi} studies have tasks of two or more designs", fontsize=6.8, color=PAL['muted'], va='center')
    x = .25; wtot = 5.9; tot = N['studies']
    segs = [(d, cb.get(d, 0), GN[d].replace(chr(10), ' ') + ' only') for d in DES] + [('multi', multi, 'Two or more designs'), ('unclassified', cb.get('none classified', 0), 'No classified task')]
    colr = dict(PAL, multi='#8A9BB0')
    for i, (d, n, lab) in enumerate(segs):
        w = wtot * n / tot; ax.add_patch(Rectangle((x, .2), w - .02, .3, facecolor=colr[d], edgecolor='none'))
        if w > .5: ax.text(x + w / 2, .35, f"{n}", ha='center', va='center', fontsize=7, color='white', weight='bold')
        x += w
    for i, (d, n, lab) in enumerate(segs):   # legend: three items in the first row, two in the second
        lx = .25 + (i % 3) * 2.0; ly = .02 if i < 3 else -.2
        ax.add_patch(Rectangle((lx, ly - .05), .1, .1, facecolor=colr[d], edgecolor='none'))
        ax.text(lx + .15, ly, f"{lab} ({n})", fontsize=6.6, va='center', color=PAL['text'] if 'text' in PAL else '#2B3036')
    tb = N['tasks_by_design']; nm = lambda d: GN[d].replace(chr(10), ' ').lower()
    ax.text(.25, -.5, "Studies with each design (a study can count in more than one): " + ', '.join(f"{nm(d)} {N['studies_by_design'][d]}" for d in DES[:2]) + ',', fontsize=6.4, color=PAL['muted'])
    ax.text(.25, -.66, f"{nm(DES[2])} {N['studies_by_design'][DES[2]]}.", fontsize=6.4, color=PAL['muted'])
    ax.text(.25, -.86, f"Coded prediction tasks ({N['tasks_classified'] + N['tasks_unclassified']:,}): " + ', '.join(f"{nm(d)} {tb[d]}" for d in DES[:2]) + ',', fontsize=6.4, color=PAL['muted'])
    ax.text(.25, -1.02, f"{nm(DES[2])} {tb[DES[2]]}, unclassified {N['tasks_unclassified']}.", fontsize=6.4, color=PAL['muted'])
    save(f, 'fig2_prisma')


PANELS = [('A', 'Who is included at the prediction time', 'A', 6), ('B', 'When the prediction is made', 'B', 6), ('C', 'How many hours of history each record uses', 'C', 5),
          ('D', 'What counts as death', 'D', 5), ('E', 'Which records are used to compute the AUROC', 'E', 8), ('F', 'What sets the time of the evaluation records', 'F', 5)]


def fig3():
    rows = []
    for L, title, key, k in PANELS:
        P = N['panels'][key]; cats = []
        for d in DES:
            for c, n in P[d].items():
                if c not in cats and not c.startswith('__') and c not in ('Not stated', 'Pending', 'Coders differ (not classified)'): cats.append(c)
        tot = {c: sum(P[d].get(c, 0) for d in DES) for c in cats}
        cats = sorted(cats, key=lambda c: -tot[c])
        top = []
        for d in DES:   # keep each design's two most common answers
            for c, _ in sorted(((c, P[d].get(c, 0)) for c in cats), key=lambda t: -t[1])[:2]:
                if c not in top: top.append(c)
        for c in cats:
            if c not in top and len(top) < k: top.append(c)
        if L in ('A', 'E'): rows.append(('group', 'The prediction task' if L == 'A' else 'The evaluation records', None))
        rows.append(('title', f'({L}) {title}', None)); [rows.append(('cat', c, key)) for c in top]; rows.append(('cat', 'Not stated', key))
        if any(P[d].get('Coders differ (not classified)', 0) for d in DES): rows.append(('cat', 'Coders differ (not classified)', key))
    H = .19 * len(rows) + 1.75; f = plt.figure(figsize=(7.2, H)); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 7.2); ax.set_ylim(0, H); ax.axis('off')
    X0, CW = 2.75, 1.45; y = H - .2
    ax.text(.05, y, f"What differs between the three designs (studies; a study is counted in each design it has)", fontsize=8.5, weight='bold', va='top'); y -= .3
    for j, d in enumerate(DES):
        ax.text(X0 + j * CW, y, GN[d] + f"\n{N['studies_by_design'][d]} studies", fontsize=7.2, weight='bold', color=PAL[d], va='top')
    y -= .42
    for kind, txt, key in rows:
        if kind == 'group':
            y -= .1; ax.text(.05, y, txt.upper(), fontsize=7.6, weight='bold', color=PAL['muted'], va='center'); y -= .2; continue
        if kind == 'title':
            y -= .06; ax.plot([.05, 7.15], [y + .1, y + .1], color=PAL['rule'], lw=.7); ax.text(.05, y, txt, fontsize=7.4, weight='bold', va='center'); y -= .19; continue
        ax.text(.18, y, txt[:1].upper() + txt[1:], fontsize=6.8, va='center', color=PAL['muted'] if txt in ('Not stated', 'Coders differ (not classified)') else PAL['ink'])
        for j, d in enumerate(DES):
            n = N['panels'][key][d].get(txt, 0) + (N['panels'][key][d].get('Pending', 0) if txt == 'Not stated' else 0); den = N['studies_by_design'][d]
            w = .62 * n / den if den else 0; x = X0 + j * CW
            ax.add_patch(Rectangle((x, y - .055), max(w, .004), .11, facecolor=PAL['unclassified'] if txt == 'Not stated' else 'white' if txt == 'Coders differ (not classified)' else PAL[d], hatch='////' if txt == 'Not stated' else '....' if txt == 'Coders differ (not classified)' else None, edgecolor='#8B96A0' if txt in ('Not stated', 'Coders differ (not classified)') else 'white', lw=.3 if txt in ('Not stated', 'Coders differ (not classified)') else .0))
            ax.text(x + .66, y, f"{n} ({100 * n / den:.0f}%)" if n else '–', fontsize=6.4, va='center', color=PAL['muted'])
        y -= .19
    ax.text(.05, .12, 'Shares are of the studies in each design; answers are counted separately and can coexist within a study. Hatched, not stated; dotted, the two coders differed after reading the report.', fontsize=6.2, color=PAL['muted'])
    save(f, 'fig3_design')


def violin(ax, data, y, color='#C9D2DC'):
    import numpy as np
    d = np.clip(np.array(data), 0, .2)
    v = ax.violinplot([d], positions=[y], vert=False, widths=.7, showextrema=False)
    for b in v['bodies']: b.set_facecolor(color); b.set_edgecolor('#9AA7B5'); b.set_alpha(1); b.set_lw(.6)


def fig4():
    import numpy as np
    f = plt.figure(figsize=(6.6, 8.4))
    ax = f.add_axes([.3, .735, .65, .2]); rnd = np.random.default_rng(1)
    for j, d in enumerate(DES):
        v = np.array(AU['by_design'].get(d, [])); yy = j + rnd.uniform(-.22, .22, len(v))
        ax.scatter(v, yy, s=5, color=PAL[d], alpha=.55, lw=0)
        m = np.median(v); ax.plot([m], [j], 'o', ms=7, mfc='white', mec=PAL['ink'], mew=1.2)
        ax.text(1.005, j, f"{m:.3f}", va='center', fontsize=7, color=PAL['ink'])
    ax.set_yticks(range(3)); ax.set_yticklabels([GN[d].replace('\n', ' ') + f"\n({len(AU['by_design'].get(d, []))} tasks)" for d in DES]); ax.invert_yaxis()
    ax.set_xlim(.5, 1.0); ax.set_xlabel('Largest reported internal AUROC of the task'); ax.spines[['top', 'right']].set_visible(False)
    f.text(.02, .985, '(A) Best reported internal AUROC per task, by design (largest over the models tested)', weight='bold', fontsize=8, va='top')
    ax2 = f.add_axes([.3, .4, .65, .24]); L = N['ladder']
    labs = [f"Different algorithm families,\nsame study, task and split\n{L['1']['n']} studies", f"Same algorithm family,\ntwo studies, same setting\n{L['2']['studies']} studies\n({L['2']['n']:,} study pairs)",
            f"Same algorithm family,\ntwo studies, different settings\n{L['3']['studies']} studies\n({L['3']['n']:,} study pairs)"]
    for j, k in enumerate(('L1', 'L2', 'L3')):
        violin(ax2, AU[k], j); l = L[str(j + 1)]
        ax2.plot([l['lo'], l['hi']], [j, j], color=PAL['ink'], lw=1.4); ax2.plot([l['median']], [j], 'o', ms=6, mfc='white', mec=PAL['ink'], mew=1.2)
        ax2.text(l['median'], j - .3, f"{l['median']:.3f}", ha='center', fontsize=7.5, weight='bold')
    for (a, b, k) in [(0, 1, 'diff12'), (1, 2, 'diff23')]:
        dd = L[k]; ax2.annotate('', xy=(.205, a + .05), xytext=(.205, b - .05), arrowprops=dict(arrowstyle='-', lw=.8))
        ax2.text(.208, (a + b) / 2, f"Level {b + 1} \u2212 level {a + 1}\n{dd['est']:+.3f}\n({dd['lo']:.3f} to {dd['hi']:.3f})", fontsize=6.5, va='center')
    ax2.set_yticks(range(3)); ax2.set_yticklabels(labs, fontsize=6.8); ax2.invert_yaxis(); ax2.set_xlim(0, .2); ax2.set_xlabel('Absolute AUROC difference (internal evaluation)')
    ax2.spines[['top', 'right']].set_visible(False)
    f.text(.02, .685, '(B) Spread of reported AUROC within and between studies (internal evaluation)', weight='bold', fontsize=8, va='top')
    MP = N['ladder_sensitivity_paired']; m0, m3 = MP['main'], MP['same_outcome_evaltype_db']
    f.text(.3, .352, f"Matched study set (all three levels from the same studies): level 2 \u2212 level 1 = {m0['diff12']['est']:.3f} ({m0['diff12']['lo']:.3f} to {m0['diff12']['hi']:.3f}; {m0['1']['n']} studies);\n"
           f"with death definition, type of internal evaluation and database also matched, {m3['diff12']['est']:.3f} ({m3['diff12']['lo']:.3f} to {m3['diff12']['hi']:.3f}; {m3['1']['n']} studies).", fontsize=6.4, color=PAL['muted'], va='top')
    PP = json.load(open(os.path.join(ROOT, 'results/derived/search_v3/coding_v1/runs/v2/perf_pair_summary.json')))['studies']
    ax3 = f.add_axes([.3, .06, .65, .2])
    grp = [('not done (stated)', 'Model not changed\n(stated)'), ('refit or recalibrated (printed)', 'Refitted or recalibrated\n(stated)'), ('model change not reported', 'Model change\nnot reported')]
    for j, (k, lab) in enumerate(grp):
        v = np.array([o['diff'] for o in PP.values() if o['model_update'] == k])
        if not len(v): continue
        jy = j + rnd.uniform(-.18, .18, len(v)); lo = v < -.2
        ax3.scatter(v[~lo], jy[~lo], s=9, color=PAL['single_time_point'], alpha=.7, lw=0)
        if lo.any(): ax3.scatter(np.full(lo.sum(), -.205), jy[lo], s=16, marker='<', color=PAL['single_time_point'], lw=0)
        m = np.median(v); ax3.plot([m], [j], 'o', ms=7, mfc='white', mec=PAL['ink'], mew=1.2); ax3.text(.105, j, f"{m:+.3f} (n = {len(v)})", va='center', fontsize=7)
    ax3.axvline(0, color='#8B96A0', lw=.7, ls='--')
    ax3.set_yticks(range(3)); ax3.set_yticklabels([g[1] for g in grp], fontsize=6.8); ax3.invert_yaxis(); ax3.set_xlim(-.21, .1)
    ax3.set_xlabel('External minus internal AUROC (one value per study; triangles: below -0.20)'); ax3.spines[['top', 'right']].set_visible(False)
    pp = N['perf_pairs']
    f.text(.02, .305, f"(C) Reported external minus internal AUROC, same model and task ({pp['studies']} studies; median {pp['median_diff']:+.3f})", weight='bold', fontsize=8, va='top')
    save(f, 'fig4_auroc')


def fig5():
    R = N['reporting']; S = N['studies']
    items = [('Design decisions', None), ('Who is included at the prediction time', 'risk_set'), ('When the prediction is made', 'prediction_time'), ('How many hours of history each record uses', 'history'),
             ('What counts as death', 'death'), ('Which records are used to compute the AUROC', 'evaluation_records'), ('How the EHR data enter the model', None),
             ('Form of the EHR data (summary, time grid, events)', 'representation'), ('Whether every preprocessing step was fitted on training data only', 'fit_scope'),
             ('When each value became available', 'availability'), ('How the model was evaluated', None), ('Where the model was validated', 'route'),
             ('Calibration', 'calibration'), ('AUPRC with the death rate', 'auprc_prev'), ('Test or CI of the difference between two models', 'comparison_test')]
    f = plt.figure(figsize=(6.6, 4.4)); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 6.6); ax.set_ylim(0, 4.4); ax.axis('off'); y = 4.15
    ax.text(.05, y + .12, f"Whether each design item is stated in the report (n = {S} studies)", weight='bold', fontsize=9, va='center'); y -= .15
    X0, WB = 3.6, 1.6
    for lab, k in items:
        if k is None: y -= .06; ax.text(.05, y, lab, weight='bold', fontsize=7.6, va='center'); y -= .24; continue
        c = R[k]
        if k == 'fit_scope': n = c.get('every step on training data only', 0); n2 = c.get('at least one step on training data only', 0)
        elif k in ('calibration', 'comparison_test'): n = c.get('yes', 0); n2 = 0
        elif k == 'auprc_prev': n = c.get('AUPRC with prevalence', 0); n2 = 0
        else: n = c.get('stated', 0); n2 = 0
        ax.text(3.5, y, lab, ha='right', va='center', fontsize=7)
        ax.add_patch(Rectangle((X0, y - .07), WB * n / S, .14, facecolor=PAL['single_time_point'], edgecolor='none'))
        if n2: ax.add_patch(Rectangle((X0 + WB * n / S, y - .07), WB * n2 / S, .14, facecolor='#A9C8E6', edgecolor='none'))
        ax.add_patch(Rectangle((X0 + WB * (n + n2) / S, y - .07), WB * (1 - (n + n2) / S), .14, facecolor='white', edgecolor='#8B96A0', hatch='////', lw=.3))
        ax.text(X0 + WB + .08, y, f"{n} ({100 * n / S:.0f}%)" + (f" + {n2} partly" if n2 else ''), va='center', fontsize=6.8, color=PAL['muted']); y -= .24
    ax.text(.05, .08, 'Dark, stated; light, stated for at least one step; hatched, not stated. Counts of stated items are lower bounds.', fontsize=6.2, color=PAL['muted'])
    save(f, 'fig5_reporting')


if __name__ == '__main__':
    fig2(); fig3(); fig4(); fig5(); print('ok', os.listdir(OUT))
