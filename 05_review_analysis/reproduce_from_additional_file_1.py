"""Recompute the reported numbers from Additional File 1 alone and compare them with the manuscript analysis.
Usage: python reproduce_from_additional_file_1.py [path/to/Additional_File_1_studies_and_tasks.xlsx]
Needs: openpyxl. Expected values: paper_values.json and prisma_flow.json (outputs of the analysis code in analysis_code/).
Prints one line per check (OK / FAIL) and ALL MATCH when every check agrees."""
import collections, json, os, statistics as st, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '03_extraction', 'Additional_File_1_studies_and_tasks.xlsx')
VALUES = os.path.join(HERE, 'paper_values.json'); FLOWF = os.path.join(HERE, 'prisma_flow.json'); TABLE1V = os.path.join(HERE, 'table1_values.json')
DES = tuple(["single_time_point", "repeated", "end_anchored"])
GN = {'single_time_point': 'Start-anchored prediction', 'repeated': 'Within-stay prediction', 'end_anchored': 'End-anchored prediction'}   # v36: reader-facing names (internal keys unchanged)
CN = {'single_time_point': 'Start-anchored', 'repeated': 'Within-stay', 'end_anchored': 'End-anchored'}   # short names in Design combination
SN = {'at start': 'A1 At the start', 'start-relative': 'A2 Start-relative', 'sampled time(s)': 'B1 Sampled time(s)', 'repeated updates': 'B2 Repeated risk updates',
      'end-relative': 'C1 End-relative', 'whole stay': 'C2 Whole stay'}   # structures of Supplementary Table S7
def _f5(cnt, fld):
    """Figure 5 bar parts of one item: dark, light, grey (figures621.fig5 parts())."""
    if fld == 'processing.fit_scope': return cnt.get('every step on training data only', 0), cnt.get('at least one step on training data only', 0), cnt.get('not applicable', 0)
    return cnt.get('stated', 0), cnt.get('partly', 0), cnt.get('not applicable', 0)


VAR_EXPECTED = {'A2-i': (570, 311), 'A2-ii': (27, 11), 'A2-o': (17, 10), 'A2-n': (79, 49), 'B1-i': (3, 1), 'B1-ii': (0, 0), 'B2-i': (81, 21), 'B2-ii': (16, 11), 'B2-o': (18, 10), 'B2-n': (14, 9), 'C1-i': (121, 35), 'C1-ii': (0, 0), 'C1-o': (22, 14), 'C1-n': (48, 19)}   # round 38: variants of Figure 2 (tasks, studies; variants_v3.py; o other specified, n not stated)
S7_EXPECTED = {'A1': (16, 13), 'A2': (693, 367), 'B1': (3, 1), 'B2': (129, 49), 'C1': (191, 61), 'C2': (42, 16)}   # Supplementary Table S7 (tasks, studies)
NG = {v: k for k, v in GN.items()}
NONE = 'No value (not counted)'


def verify():
    """Recompute key numbers from the saved workbook alone and compare with numbers621.json."""
    import openpyxl
    wb = openpyxl.load_workbook(OUT, read_only=True)
    sh = lambda n: (lambda rs: [dict(zip(rs[0], r)) for r in rs[1:]])(list(wb[n].iter_rows(values_only=True)))
    N = json.load(open(VALUES)); out = []; TABLE1F = TABLE1V
    chk = lambda name, got, exp: out.append((name, got, exp, got == exp))
    S = sh('Studies'); T = sh('Tasks'); F3 = sh('Figure3_studies'); RP = sh('Reporting'); AR = sh('AUROC_records'); AP = sh('AUROC_pairs')
    chk('studies', len(S), N['studies'])
    for d in DES: chk(f'studies {d}', sum(GN[d] in (s['Design groups'] or '') for s in S), N['studies_by_design'][d])
    chk('tasks by design', dict(collections.Counter(NG[t['Design group']] for t in T if t['Counted in Figure 2B'] == 'yes')), N['tasks_by_design'])
    chk('tasks unclassified', sum(t['Unclassified task'] == 'yes' for t in T), N['tasks_unclassified'])
    chk('analysis tasks', len({t['Analysis task ID'] for t in T if t['Analysis task ID']}), N['analysis_tasks']['total'])
    chk('analysis tasks by design (Figure 2B)', dict(collections.Counter(NG[t['Design group']] for t in {t['Analysis task ID']: t for t in T if t['Analysis task ID']}.values())), N['analysis_tasks']['by_design'])
    chk('design combinations', dict(collections.Counter(s['Design combination'] for s in S)), {(' + '.join(CN[x] for x in k.split(' + ')) if k != 'none classified' else k): v for k, v in N['studies_design_combo'].items()})
    chk('conference', sum(s['Publication type'] != 'Journal article' for s in S), N['conference'])
    chk('mimic', sum(s['MIMIC'] == 'yes' for s in S), N['mimic']); chk('own data only', sum(s["Own data only"] == 'yes' for s in S), N['own_data_only'])
    chk('route strongest', dict(collections.Counter(s['Strongest validation route'] for s in S)), N['route_strongest'])
    chk('holdout', dict(collections.Counter(s['Internal hold-out method'] for s in S if s['Internal hold-out method'])), N['holdout_method'])
    chk('deep learning studies', sum(s['Deep learning'] == 'yes' for s in S), N['deep_learning_studies'])
    chk('period', dict(collections.Counter(s['Period'] for s in S)), N['period_studies'])
    chk('metrics by design', {d: dict(n=sum(GN[d] in (s['Design groups'] or '') for s in S), auroc=sum(GN[d] in (s['Design groups'] or '') and s['AUROC reported (Table 1)'] == 'yes' for s in S),
                                      auprc_prev=sum(GN[d] in (s['Design groups'] or '') and s['AUPRC with the death rate (Table 1)'] == 'yes' for s in S),
                                      calibration=sum(GN[d] in (s['Design groups'] or '') and s['Calibration reported (Table 1)'] == 'yes' for s in S)) for d in DES}, N['metrics_by_design'])
    # Figure 3 and Table 1 panels from Figure3_studies
    cnt = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for r in F3:
        for c in (r['Categories'] or '').split('; '):
            cnt[r['Component']][NG[r['Design group']]]['__none' if c == NONE else c] += 1
    P = {}
    for d in DES:
        a = collections.Counter(cnt['A_risk'][d]); k = 'Selected by information after the prediction time'
        a[k] = len({r['Study ID'] for r in F3 if r['Component'] in ('A_risk', 'A_later') and NG[r['Design group']] == d and k in (r['Categories'] or '').split('; ')}
                   - ({'FT0108', 'FT0284', 'FT0496'} if d == 'end_anchored' else set())); P.setdefault('A', {})[d] = a  # round 18: union by study, 3 decided exclusions
        P.setdefault('A_minstay', {})[d] = cnt['A_minstay'][d]; P.setdefault('A_maxstay', {})[d] = cnt['A_maxstay'][d]
        if d == 'single_time_point': b = cnt['B_time'][d]
        elif d == 'repeated': b = cnt['B_schedule'][d]
        else:
            eg = cnt['B_endgap'][d]; b = eg + collections.Counter({c: v for c, v in cnt['B_time'][d].items() if c not in eg and c != 'Not stated'}) if eg else cnt['B_time'][d]
        P.setdefault('B', {})[d] = b
        dd = collections.Counter(cnt['D_scope'][d])
        if d == 'repeated':
            for c, v in cnt['D_horizon'][d].items():
                if c.startswith('Within'): dd[c] = v
        P.setdefault('D', {})[d] = dd
        for key, comp in (('C', 'C_history'), ('E', 'E_eval'), ('E_train', 'E_train'), ('F', 'F_clock'), ('repr_grid', 'T1_grid'), ('repr_fill', 'T1_fill')): P.setdefault(key, {})[d] = cnt[comp][d]
    for key in N['panels']:
        got = {d: {c: v for c, v in P[key][d].items() if v} for d in DES}; exp = {d: {c: v for c, v in N['panels'][key][d].items() if v} for d in DES}
        chk(f'panel {key}', got == exp, True)
    chk("Fig 3E end-anchored 'Only the record before the end of the stay'", P['E']['end_anchored']['Only the record before the end of the stay'], N['panels']['E']['end_anchored']['Only the record before the end of the stay'])
    # Figure 5
    for col, key in (('Who is included at the prediction time', 'risk_set'), ('Records used to compute the AUROC', 'evaluation_records'), ('Every preprocessing step fitted on training data only', 'fit_scope'),
                     ('Calibration', 'calibration'), ('AUPRC with the death rate', 'auprc_prev'), ('Test or CI of the difference between two models', 'comparison_test'), ('When each value became available', 'availability')):
        chk(f'Fig 5 {key}', dict(collections.Counter(r[col] for r in RP)), N['reporting'][key])
    # Figure 5, every TRIPOD+AI item (v36)
    TR = sh('TRIPOD_AI_reporting'); dg = {s['Study ID']: (s['Design groups'] or '') for s in S}
    PART = {'stated': 0, 'every step on training data only': 0, 'partly': 1, 'at least one step on training data only': 1, 'not applicable': 2}
    got5 = collections.defaultdict(lambda: [0, 0, 0])
    for r in TR:
        k = PART.get(r['Reporting status'])
        if k is None: continue
        for d in ('all',) + DES:
            if d == 'all' or GN[d] in dg[r['Study ID']]: got5[(d, r['Field'])][k] += 1
    exp5 = {(d, sb['field']): list(_f5(N['tripod']['by_design'][d]['items'][sb['field']], sb['field'])) for it in N['tripod']['items'] for sb in it['subs'] for d in ('all',) + DES}
    chk('Fig 5 all TRIPOD+AI items (rows x columns)', {k: got5[k] for k in exp5}, exp5)
    chk('Fig 5 rows per item', len(TR), len(S) * sum(len(it['subs']) for it in N['tripod']['items']))
    # Table 1 machine learning practices (round 38)
    T1 = sh('Table1_ML'); EXP1 = json.load(open(TABLE1F))['sections']
    got1 = {r_['label']: {d: sum(1 for x in T1 if x[r_['label']] == 'yes' and (d == 'all' or GN[d] in (x['Design groups'] or ''))) for d in ('all',) + DES} for s_ in EXP1 for r_ in s_['rows']}
    chk('Table 1 machine learning practices (rows x columns)', got1, {r_['label']: r_['n'] for s_ in EXP1 for r_ in s_['rows']})
    chk('Table 1 rows', len(T1), len(S))
    # Tasks status, IDs and structures (v36)
    TE = sh('Task_entries'); EV = sh('V3_evaluations'); AL = sh('V3_AUROC_linkage')
    chk('Tasks: Task class', dict(collections.Counter(t['Task class'] for t in T)), {'evaluated': 1460, 'not evaluated': 5})
    chk('Tasks: evaluated = classified + unclassified', sum(t['Task class'] == 'evaluated' for t in T), sum(t['Counted in Figure 2B'] == 'yes' for t in T) + sum(t['Unclassified task'] == 'yes' for t in T))
    chk('Task_entries status', dict(collections.Counter(r['Entry status'] for r in TE)), {'evaluated': 1460, 'sensitivity analysis': 31, 'standalone comparator': 2, 'not evaluated': 5})
    tids = {t['Task ID'] for t in T}; eids = {e['Task ID'] for e in EV}
    chk('ID join: every Tasks row has evaluations in V3_evaluations', len(tids - eids), 0)
    chk('ID join: every V3_evaluations task is in Task_entries', len(eids - {r['Original task ID'] for r in TE}), 0)
    chk('ID join: V3_AUROC_linkage tasks are in Task_entries (documented exception FT0928-T01)', sorted({x for a in AL for x in (a['Tasks'] or '').split('; ') if x} - {r['Original task ID'] for r in TE}), ['FT0928-T01'])
    chk('ID form: Study ID prefix', sum(not str(x[1]).startswith(x[0] + '-') for x in [(t['Study ID'], t['Task ID']) for t in T] + [(e['Study ID'], e['Task ID']) for e in EV] + [(e['Study ID'], e['Evaluation ID']) for e in EV]), 0)
    s7 = {}
    for t in T:
        if t['Counted in Figure 2B'] == 'yes': s7.setdefault(t['Structure'].split()[0], []).append(t['Study ID'])
    chk('Supplementary Table S7 structures (tasks, studies)', {k: (len(v), len(set(v))) for k, v in sorted(s7.items())}, S7_EXPECTED)
    vr = {k: [] for k in VAR_EXPECTED}
    for t in T:
        if t['Counted in Figure 2B'] == 'yes' and t['Variant']: vr[t['Variant'].split()[0]].append(t['Study ID'])
    chk('Figure 2 variants (tasks, studies)', {k: (len(v), len(set(v))) for k, v in vr.items()}, VAR_EXPECTED)
    chk('Studies: Classified / Evaluated / Not-evaluated task columns', (sum(s['Classified analysis tasks'] for s in S), sum(s['Evaluated tasks'] for s in S), sum(s['Not-evaluated task entries'] for s in S)), (1074, 1460, 5))
    # Figure 4A
    bt = collections.defaultdict(float); des = {}
    for r in AR: k = r['Analysis task (Figure 4 unit)']; bt[k] = max(bt[k], r['AUROC used']); des[k] = r['Analysis task design (Figure 4A)']
    for d in DES:
        v = [x for k, x in bt.items() if des[k] == GN[d]]
        chk(f'Fig 4A median {d}', (len(v), round(st.median(v), 3)), (N['auroc_by_design'][d]['n'], N['auroc_by_design'][d]['median']))
    # Figure 4B point estimates
    cell = collections.defaultdict(dict); cs = {}
    for r in AR: cell[r['Cell ID']][r['Algorithm family']] = r['AUROC used']; cs[r['Cell ID']] = (r['Study ID'], r['Setting'])
    s1 = collections.defaultdict(list); per = collections.defaultdict(list)
    for c, fm in cell.items():
        f, s = cs[c]; v = sorted(fm.items())
        for a in range(len(v)):
            for b in range(a + 1, len(v)): s1[f].append(abs(v[a][1] - v[b][1]))
        if s != 'not assigned':
            for fam, x in fm.items(): per[(f, fam, s)].append(x)
    l1 = round(st.median([st.median(v) for v in s1.values()]), 3)
    byf = collections.defaultdict(list)
    for (f, fam, s), v in per.items(): byf[fam].append((f, s, st.median(v)))
    l2, l3 = [], []
    for fam, xs in byf.items():
        for a in range(len(xs)):
            for b in range(a + 1, len(xs)):
                if xs[a][0] == xs[b][0]: continue   # same study in two settings: not a between-study pair (ladder621)
                (l2 if xs[a][1] == xs[b][1] else l3).append(abs(xs[a][2] - xs[b][2]))
    chk('Fig 4B ladder medians', (l1, round(st.median(l2), 3), round(st.median(l3), 3), len(s1), len(l2), len(l3)),
        (N['ladder']['1']['median'], N['ladder']['2']['median'], N['ladder']['3']['median'], N['ladder']['1']['n'], N['ladder']['2']['n'], N['ladder']['3']['n']))
    # Supplementary Table S5 part B (matched study set), point estimates
    def paired(restrict):
        att = lambda r: tuple(r[c] for c in restrict)
        s1p = collections.defaultdict(list); perp = collections.defaultdict(list); cr = {}
        for r in AR: cr[r['Cell ID']] = r
        for c, fm in cell.items():
            r = cr[c]; f, s = cs[c]; a = att(r)
            if restrict and any(x in (None, '') for x in a): continue
            v = sorted(fm.items())
            for i1 in range(len(v)):
                for i2 in range(i1 + 1, len(v)): s1p[f].append(abs(v[i1][1] - v[i2][1]))
            if s != 'not assigned':
                for fam, x in fm.items(): perp[(f, fam, s, a)].append(x)
        L1p = {f: st.median(v) for f, v in s1p.items()}
        bf = collections.defaultdict(list)
        for (f, fam, s, a), v in perp.items(): bf[(fam, a)].append((f, s, st.median(v)))
        pr = []
        for xs in bf.values():
            for i1 in range(len(xs)):
                for i2 in range(i1 + 1, len(xs)):
                    if xs[i1][0] != xs[i2][0]: pr.append((xs[i1][0], xs[i2][0], abs(xs[i1][2] - xs[i2][2]), xs[i1][1] == xs[i2][1]))
        S_ = set(L1p) & {f for a, b, d, same in pr if same for f in (a, b)}
        pr = [x for x in pr if x[0] in S_ and x[1] in S_]
        S2 = {f for a, b, d, same in pr if same for f in (a, b)}
        l1v = [v for f, v in L1p.items() if f in S2]
        return round(round(st.median([d for a, b, d, same in pr if same]), 6) - st.median(l1v), 3), len(l1v)
    for k, rs_ in (('main', ()), ('same_outcome_evaltype_db', ('Death definition (S5)', 'Internal evaluation type (S5)', 'Database (S5)'))):
        e = N['ladder_sensitivity_paired'][k]
        chk(f'S5 part B {k}', paired(rs_), (e['diff12']['est'], e['1']['n']))
    chk('AUROC rows / studies / tasks', (len(AR), len({r['Study ID'] for r in AR}), len({r['Analysis task (Figure 4 unit)'] for r in AR})), (N['ladder_rows_used'], N['auroc_comparison_studies'], N['auroc_comparison_tasks']))
    # Figure 4C
    dv = [r['External minus internal'] for r in AP]
    chk('Fig 4C studies / median', (len(dv), round(st.median(dv), 3), sum(x < 0 for x in dv)), (N['perf_pairs']['studies'], N['perf_pairs']['median_diff'], N['perf_pairs']['external_lower']))
    # flow
    chk('Fulltext_exclusions rows', len(sh('Fulltext_exclusions')), json.load(open(FLOWF))['ft_excluded'])
    chk('Exclusion reasons', dict(collections.Counter(r['Reason (Figure 1)'] for r in sh('Fulltext_exclusions'))), json.load(open(FLOWF))['ft_excluded_codes'])
    chk('Not_retrieved rows', len(sh('Not_retrieved')), 72)
    chk('Set_aside rows', dict(collections.Counter(r['Stage'] for r in sh('Set_aside_records'))), {'No abstract, set aside': 19, 'Removed before retrieval': 37})
    for name, got, exp, ok in out: print('OK  ' if ok else 'FAIL', name, '|', str(got)[:160], '|', '' if ok else str(exp)[:160])
    print('rows:', {w.title: w.max_row - 1 for w in wb.worksheets})
    return all(o[3] for o in out)

if __name__ == '__main__':
    print('ALL MATCH' if verify() else 'MISMATCH')
