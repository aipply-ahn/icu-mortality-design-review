"""Figures 2-5 of the JAMIA manuscript redrawn with the 621-study numbers (paper/src/generated621/numbers621.json, auroc621.json),
keeping the layout and colors of the previous version (tools/build_prompt94_figures.py: PAL). Figure 1 (schematic) and
Figure 6 (MIMIC-IV analysis) do not depend on the review counts and are reused unchanged.
Output: paper/src/figures621/fig2_prisma.pdf, fig3_design.pdf, fig4_auroc.pdf, fig5_reporting.pdf (+ png)."""
import collections, json, os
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
    # Flow boxes in the style of the earlier Figure (tools/build_prompt94_figures.py fig2, v5.47): centred bold titles,
    # a rule above the body lines, one main column with a straight spine, side boxes branching off horizontally.
    F = FLOW; FS_ = 7.2; LP, TP, LH, IND = .08, .07, .16, .1
    XL, WL, XR, WR = .2, 3.0, 3.45, 2.85; G_, GA = .12, .24; INK = '#4A5560'
    tmp = plt.figure(figsize=(6.4, 4)); rr = tmp.canvas.get_renderer()
    def tw(s, bold):
        tx = tmp.text(0, 0, s, fontsize=FS_, weight='bold' if bold else 'normal'); w_ = tx.get_window_extent(rr).width / tmp.dpi; tx.remove(); return w_
    def lines_of(title, w):
        if tw(title, 1) <= w - .14: return [title]
        i = title.index(' (n ='); return [title[:i], title[i + 1:]]
    def height(title, body, w): return TP + len(lines_of(title, w)) * LH + (.09 + len(body) * LH if body else 0) + TP - .01
    rb = F['removed_before_retrieval_reasons']; ex = F['ft_excluded_codes']
    BX = [('identified', 'L', f"Records identified (n = {F['identified']:,})", [(0, f"PubMed {F['pubmed']:,}"), (0, f"Europe PMC {F['europepmc']:,}"), (0, f"OpenAlex {F['openalex']:,}")]),
          ('duplicates', 'R', f"Duplicates removed (n = {F['duplicates']:,})", []),
          ('dedup', 'L', f"Records after deduplication (n = {F['after_dedup']:,})", []),
          ('type', 'R', f"Removed by the publication-type rule (n = {F['type_rule']:,})", [(0, f"Removed by later type update {F['type_update']:,}")]),
          ('screened', 'L', f"Records screened (n = {F['screened']:,})", []),
          ('ta', 'R', f"Excluded at title and abstract (n = {F['ta_excluded']:,})", [(0, f"No abstract, set aside {F['no_abstract_set_aside']}")]),
          ('fulltext', 'L', f"Records for full-text retrieval (n = {F['to_fulltext']:,})", []),
          ('rb', 'R', f"Removed before retrieval (n = {F['removed_before_retrieval']})", [(0, f"{k} {v}") for k, v in rb.items()]),
          ('sought', 'L', f"Reports sought (n = {F['sought']:,})", []),
          ('nr', 'R', f"Reports not retrieved (n = {F['not_retrieved']})", []),
          ('assessed', 'L', f"Reports assessed in full text (n = {F['assessed']:,})", []),
          ('excluded', 'R', f"Reports excluded (n = {F['ft_excluded']:,})", [(0, f"{k} {v}") for k, v in ex.items()]),
          ('included', 'L', f"Studies included (n = {N['studies']})", [])]
    hh = {b[0]: height(b[2], b[3], WL if b[1] == 'L' else WR) for b in BX}
    # round 17: the design legend is one row; widen the figure if it does not fit, and centre the flow diagram
    LABS = [(d, GN[d].replace(chr(10), ' ')) for d in DES] + [('multi', 'Two or more designs (A only)'), ('unclassified', 'No classified task (A only)')]
    def tws(s_):
        tx = tmp.text(0, 0, s_, fontsize=6.6); w_ = tx.get_window_extent(rr).width / tmp.dpi; tx.remove(); return w_
    LW = [tws(l_) for _, l_ in LABS]; LGAP = .3
    need = sum(.15 + w_ for w_ in LW) + LGAP * (len(LW) - 1)
    FW = max(6.4, need + .5); DX = (FW - 6.4) / 2; XL += DX; XR += DX
    plt.close(tmp)
    # Layout (author request 2026-12-05, as in the KNHANES review): the left count boxes are taller than one-line side boxes; each
    # exclusion arrow leaves its left box at the lower third, and the side box starts just above that arrow and ends below the left box,
    # so the exclusion reads as the result of applying the step to the left box.
    HMIN, UP, DOWN = .46, .10, .09
    for b in BX:
        if b[1] == 'L': hh[b[0]] = max(hh[b[0]], HMIN if not b[3] else hh[b[0]] + .1)
    pairs = (('identified', 'duplicates'), ('dedup', 'type'), ('screened', 'ta'), ('fulltext', 'rb'), ('sought', 'nr'), ('assessed', 'excluded'))
    pos = {}; ya = {}; y = 0.0; rbot = 1e9
    for l_, r_ in pairs:
        hl = hh[l_]; hh[r_] = max(hh[r_], hl / 3 + UP + DOWN)
        y = min(y, rbot - G_ - UP - hl * 2 / 3 + hl)   # keep the side box below the previous one
        pos[l_] = y; ya[l_] = y - hl * 2 / 3; pos[r_] = ya[l_] + UP; rbot = pos[r_] - hh[r_]
        y -= hl + GA
    pos['included'] = y; y -= hh['included']
    flow_h = -min(y, rbot)
    top = 1.45 + flow_h; Hf = top + 1.2
    f = plt.figure(figsize=(FW, Hf * 8.6 / 8.8)); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, FW); ax.set_ylim(-1.1, top + .1); ax.axis('off')
    def arrow(x0, y0, x1, y1): ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='-|>', lw=.9, color=INK, mutation_scale=8, shrinkA=0, shrinkB=0))
    for name, col, title, body in BX:
        x, w = (XL, WL) if col == 'L' else (XR, WR); y1 = top + pos[name]; h = hh[name]
        ax.add_patch(FancyBboxPatch((x, y1 - h), w, h, boxstyle='round,pad=0,rounding_size=.05', facecolor='#E9EFF6' if col == 'L' else '#F3F5F8', edgecolor='#AEB9C6', lw=.9))
        tl = lines_of(title, w); used = TP + len(tl) * LH + (.09 + len(body) * LH if body else 0) + TP - .01
        yt = y1 - TP - LH / 2 - (h - used) / 2   # content centred vertically in the box
        for s_ in tl: ax.text(x + w / 2, yt, s_, ha='center', va='center', weight='bold', color='#1C3557', fontsize=FS_); yt -= LH
        if body:
            yr_ = yt + LH / 2 - .045; ax.plot([x + LP, x + w - LP], [yr_, yr_], color='#AEB9C6', lw=.7); yt = yr_ - .045 - LH / 2
            for ind, s_ in body: ax.text(x + LP + IND * ind, yt, s_, ha='left', va='center', fontsize=FS_, color='#2B3036'); yt -= LH
    xc = XL + WL / 2; bot = lambda k: top + pos[k] - hh[k]
    for a_, b_ in (('identified', 'dedup'), ('dedup', 'screened'), ('screened', 'fulltext'), ('fulltext', 'sought'), ('sought', 'assessed'), ('assessed', 'included')):
        arrow(xc, bot(a_), xc, top + pos[b_])
    for l_, r_ in pairs: arrow(XL + WL, top + ya[l_], XR, top + ya[l_])
    # bottom: designs. Round 17 (author request 2026-12-12): no explanatory prose lines in the figure; panel B is shown as the
    # analysis tasks of the studies with a classified task, boxed in panel A and joined to panel B by zoom lines.
    ax.add_patch(Rectangle((.1, -1.0), FW - .2, 2.2, facecolor='white', edgecolor='#4A5560', lw=.9))
    cb = N['studies_design_combo']; multi = sum(v for k, v in cb.items() if '+' in k); ncls = N['studies'] - cb.get('none classified', 0)
    colr = dict(PAL, multi='#8A9BB0'); TXT = '#2B3036'
    ax.text(.25, 1.05, f"{N['studies']} included studies by the designs of their prediction tasks", fontsize=9, weight='bold', va='center')
    ax.text(.25, .83, "(A) Studies (each study counted once)", fontsize=7.2, weight='bold', color=PAL['ink'], va='center')
    x = .25; wtot = FW - .5; tot = N['studies']; YA, HA = .42, .26
    segs = [(d, cb.get(d, 0)) for d in DES] + [('multi', multi), ('unclassified', cb.get('none classified', 0))]
    xcls = None
    for d, n in segs:
        w = wtot * n / tot; ax.add_patch(Rectangle((x, YA), w - .02, HA, facecolor=colr[d], edgecolor='none'))
        if w > .2: ax.text(x + w / 2, YA + HA / 2, f"{n}", ha='center', va='center', fontsize=7, color='white', weight='bold')
        x += w
        if d == 'multi': xcls = x - .02
    # box around the studies with a classified task
    bx0, by0, by1 = .21, YA - .05, YA + HA + .05
    ax.add_patch(Rectangle((bx0, by0), xcls + .04 - bx0, by1 - by0, facecolor='none', edgecolor=PAL['ink'], lw=1.0, ls=(0, (3, 2))))
    ax.text(xcls + .04, by1 + .04, f"{ncls} studies with a classified task", ha='right', va='bottom', fontsize=6.6, color=TXT)
    at = N['analysis_tasks']; ab = at['by_design']; YB, HB = -.42, .26
    ax.text(.32, .1, f"(B) Analysis prediction tasks of these {ncls} studies ({at['total']:,}; each task has one design)", fontsize=7.2, weight='bold', color=PAL['ink'], va='center')
    ax.plot([bx0, .25], [by0, YB + HB], color=PAL['ink'], lw=.7, ls=(0, (3, 2)))
    ax.plot([xcls + .04, .25 + wtot - .02], [by0, YB + HB], color=PAL['ink'], lw=.7, ls=(0, (3, 2)))
    x = .25
    for d in DES:
        n = ab.get(d, 0); w = wtot * n / at['total']; ax.add_patch(Rectangle((x, YB), w - .02, HB, facecolor=colr[d], edgecolor='none'))
        ax.text(x + w / 2, YB + HB / 2, f"{n} ({100 * n / at['total']:.0f}%)", ha='center', va='center', fontsize=7, color='white', weight='bold')
        x += w
    lx = .25 + (wtot - need) / 2; ly = -.72   # one shared legend in one row, centred under the bars
    for (d, lab), w_ in zip(LABS, LW):
        ax.add_patch(Rectangle((lx, ly - .05), .1, .1, facecolor=colr[d], edgecolor='none'))
        ax.text(lx + .15, ly, lab, fontsize=6.6, va='center', color=TXT); lx += .15 + w_ + LGAP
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
        if any(P[d].get('Coders differ (not classified)', 0) + P[d].get('Pending', 0) for d in DES): rows.append(('cat', 'Coders differ (not classified)', key))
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
            # round 18: 'Pending' = a field the two coders left unresolved; shown with coders differ, not with not stated
            n = N['panels'][key][d].get(txt, 0) + (N['panels'][key][d].get('Pending', 0) if txt == 'Coders differ (not classified)' else 0); den = N['studies_by_design'][d]
            w = .62 * n / den if den else 0; x = X0 + j * CW
            ax.add_patch(Rectangle((x, y - .055), max(w, .004), .11, facecolor=PAL['unclassified'] if txt == 'Not stated' else 'white' if txt == 'Coders differ (not classified)' else PAL[d], hatch='////' if txt == 'Not stated' else '....' if txt == 'Coders differ (not classified)' else None, edgecolor='#8B96A0' if txt in ('Not stated', 'Coders differ (not classified)') else 'white', lw=.3 if txt in ('Not stated', 'Coders differ (not classified)') else .0))
            ax.text(x + .66, y, f"{n} ({100 * n / den:.0f}%)" if n else '–', fontsize=6.4, va='center', color=PAL['muted'])
        y -= .19
    ax.text(.05, .12, 'Shares are of the studies in each design; answers are counted separately and can coexist within a study. Hatched, not stated; dotted, the two coders differed after reading the report or left the field unresolved.', fontsize=6.2, color=PAL['muted'])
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
        ms = np.median(AU['by_design_study'].get(d, [m])); ax.plot([ms], [j], 'D', ms=4.5, mfc=PAL['ink'], mec=PAL['ink'])
        ax.text(1.005, j, f"{m:.3f}\n({ms:.3f})", va='center', fontsize=6.6, color=PAL['ink'])
    ax.set_yticks(range(3)); ax.set_yticklabels([GN[d].replace('\n', ' ') + f"\n({len(AU['by_design'].get(d, []))} tasks; {len(AU['by_design_study'].get(d, []))} studies)" for d in DES]); ax.invert_yaxis()
    ax.set_xlim(.5, 1.0); ax.set_xlabel('Largest reported internal AUROC of the analysis task'); ax.spines[['top', 'right']].set_visible(False)
    f.text(.02, .985, '(A) Best reported internal AUROC per analysis task, by design (largest over the models tested)', weight='bold', fontsize=8, va='top')
    f.text(.3, .945, 'Open circle, median over tasks; filled diamond and value in parentheses, median with one value per study', fontsize=6.2, color=PAL['muted'], va='top')
    ax2 = f.add_axes([.3, .4, .65, .24]); L = N['ladder']
    labs = [f"Different algorithm families,\nsame study, task and split\n{L['1']['n']} studies", f"Same algorithm family,\ntwo studies, same design group\n{L['2']['studies']} studies\n({L['2']['n']:,} study pairs)",
            f"Same algorithm family,\ntwo studies, different design groups\n{L['3']['studies']} studies\n({L['3']['n']:,} study pairs)"]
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
        pu = c.get('pending', 0)   # round9: unresolved fields shown apart, not counted as not stated
        if pu: ax.add_patch(Rectangle((X0 + WB * (n + n2) / S, y - .07), WB * pu / S, .14, facecolor='white', edgecolor='#8B96A0', hatch='....', lw=.3))
        ax.add_patch(Rectangle((X0 + WB * (n + n2 + pu) / S, y - .07), WB * (1 - (n + n2 + pu) / S), .14, facecolor='white', edgecolor='#8B96A0', hatch='////', lw=.3))
        ax.text(X0 + WB + .08, y, f"{n} ({100 * n / S:.0f}%)" + (f" + {n2} partly" if n2 else '') + (f"; {pu} unresolved" if pu else ''), va='center', fontsize=6.8, color=PAL['muted']); y -= .24
    ax.text(.05, .08, 'Dark, stated; light, stated for at least one step; dotted, unresolved (the two models differed); hatched, not stated. Counts of stated items are lower bounds.', fontsize=6.2, color=PAL['muted'])
    save(f, 'fig5_reporting')


if __name__ == '__main__':
    fig2(); fig3(); fig4(); fig5(); print('ok', os.listdir(OUT))
