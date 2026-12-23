"""Additional File 1 (Excel workbook) rebuilt from the 621-study analysis (2026-11-29).

Every value is taken from the data and rules of numbers621.py / ladder621.py / perf_pair_summary.json (imported, not
re-implemented; the two Table 1 classifiers grid() and filling() are nested inside numbers621.main() and are copied verbatim).
Nothing from the obsolete 183-study workbook is reused. No abstracts, no full-text passages beyond the coded value quotes,
no MIMIC data.

Run:  CODING_ITEMS=v2 python -I tools/paper621/af1_build621.py            (build + verify)
      CODING_ITEMS=v2 python -I tools/paper621/af1_build621.py --verify   (verify the saved workbook only)
Output: paper/Additional_File_1_studies_and_tasks.xlsx"""
import collections, csv, json, os, re, statistics as st, sys
os.environ.setdefault('CODING_ITEMS', 'v2')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = '/data2/project/ahnbi_c2/paper_EHR_survival_review'
OUT = os.environ.get('AF1_OUT') or os.path.join(ROOT, 'paper/Additional_File_1_studies_and_tasks.xlsx')   # V1 (2026-12-14): AF1_OUT writes a data-version copy elsewhere
S3 = os.path.join(ROOT, 'results/derived/search_v3')
GEN = os.path.join(ROOT, 'paper/src/generated621')
DES = ('single_time_point', 'repeated', 'end_anchored')
GN = {'single_time_point': 'Start-anchored prediction', 'repeated': 'Within-stay prediction', 'end_anchored': 'End-anchored prediction'}   # v36: reader-facing names (internal keys unchanged)
CN = {'single_time_point': 'Start-anchored', 'repeated': 'Within-stay', 'end_anchored': 'End-anchored'}   # short names in Design combination
SN = {'at start': 'A1 At the start', 'start-relative': 'A2 Start-relative', 'sampled time(s)': 'B1 Sampled time(s)', 'repeated updates': 'B2 Repeated risk updates',
      'end-relative': 'C1 End-relative', 'whole stay': 'C2 Whole stay'}   # structures of Supplementary Table S7
PID = lambda f, t: t if t.startswith(f + '-') else f'{f}-{t}'   # v36: one task ID form everywhere (Study ID + task code)
NG = {v: k for k, v in GN.items()}
NONE = 'No value (not counted)'   # numbers621 '__none'
def _f5(cnt, fld):
    """Figure 5 bar parts of one item: dark, light, grey (figures621.fig5 parts())."""
    if fld == 'processing.fit_scope': return cnt.get('every step on training data only', 0), cnt.get('at least one step on training data only', 0), cnt.get('not applicable', 0)
    return cnt.get('stated', 0), cnt.get('partly', 0), cnt.get('not applicable', 0)


VAR_EXPECTED = {'A2-i': (570, 311), 'A2-ii': (27, 11), 'A2-o': (17, 10), 'A2-n': (79, 49), 'B1-i': (3, 1), 'B1-ii': (0, 0), 'B2-i': (81, 21), 'B2-ii': (16, 11), 'B2-o': (18, 10), 'B2-n': (14, 9), 'C1-i': (121, 35), 'C1-ii': (0, 0), 'C1-o': (22, 14), 'C1-n': (48, 19)}   # round 38: variants of Figure 2 (tasks, studies; variants_v3.py; o other specified, n not stated)
S7_EXPECTED = {'A1': (16, 13), 'A2': (693, 367), 'B1': (3, 1), 'B2': (129, 49), 'C1': (191, 61), 'C2': (42, 16)}   # Supplementary Table S7 (tasks, studies)


# ------------------------------------------------------------------ copied verbatim from numbers621.main() (nested there)
def grid(v, d=None):
    t = v.lower()
    m = re.search(r'(\d+(?:\.\d+)?)\s*-?\s*(min(?:ute)?s?|h(?:ours?|r)?|days?)\b', t)
    if not m or 'not_reported' in t[:m.start()]: return []
    n = float(m.group(1)); u = m.group(2); h = n / 60 if u.startswith('min') else n * 24 if u.startswith('d') else n
    return [f'{h:g} h grid']


def filling(v, d=None):
    t = v.lower(); out = []
    if re.search(r'carry|forward.?fill|last observ|most recent', t): out.append('carry forward')
    if re.search(r'\b(mean|median|average)', t) and not re.search(r'model-based|multiple imput|chained', t): out.append('mean or median')
    if re.search(r'model-based|multiple imput|chained|mice|nearest neighbo|knn|regression imput|missforest|autoencoder', t): out.append('model-based imputation')
    if re.search(r'normal.value|reference value|normal range', t): out.append('normal value')
    if re.search(r'interpolat', t): out.append('interpolation')
    if re.search(r'complete.case', t): out.append('complete-case exclusion')
    return out


def build():
    import numbers621 as M
    import ladder621 as LD
    N = json.load(open(os.path.join(GEN, 'numbers621.json')))
    FLOW = json.load(open(os.path.join(GEN, 'flow621.json')))
    STUDIES, BY, G, TASKS, est = M.STUDIES, M.BY, M.G, M.TASKS, M.est
    IDS = M.IDS; meta = M.meta
    j = lambda xs: '; '.join(x for x in xs if x)

    def schedule_cls(v, d): return M.ptime(v, d) if d == 'repeated' else []
    def endgap_cls(v, d): return M.ptime(v, d) if d == 'end_anchored' else []
    schedule_cls.__name__ = endgap_cls.__name__ = '<lambda>'   # numbers621 passes lambdas; only the name is read

    # component, panel, item, classifier, not-stated label, short heading
    COMP = [('A_risk', 'Fig 3A', 'task.risk_set', M.risk, 'Not stated'),
            ('A_later', 'Fig 3A', 'task.later_event_selection', M.later, '__none'),
            ('A_minstay', 'Table 1 (A)', 'task.later_event_selection', M.min_stay, '__none'),
            ('A_maxstay', 'Table 1 (A)', 'task.later_event_selection', M.max_stay, '__none'),
            ('B_time', 'Fig 3B', 'task.prediction_time', M.ptime_item, 'Not stated'),
            ('B_schedule', 'Fig 3B', 'task.schedule', schedule_cls, 'Not stated'),
            ('B_endgap', 'Fig 3B', 'task.end_gap', endgap_cls, 'Not stated'),
            ('C_history', 'Fig 3C', 'task.history', M.hist, 'Not stated'),
            ('D_scope', 'Fig 3D', 'outcome.event_scope', M.death, 'Not stated'),
            ('D_horizon', 'Fig 3D', 'outcome.horizon', M.horizon, '__none'),
            ('E_eval', 'Fig 3E', 'task.evaluation_records', M.evalrec, 'Not stated'),
            ('E_train', 'Table 1 (training records)', 'task.training_records', M.train_end, '__none'),
            ('F_clock', 'Fig 3F', 'task.record_clock_time', M.clock, 'Not stated'),
            ('T1_grid', 'Table 1 (EHR data)', 'predictors.grid_width', grid, 'Not stated'),
            ('T1_fill', 'Table 1 (EHR data)', 'processing.missing_values', filling, 'Not stated')]

    # ---------------------------------------------------------- tasks (task.design entries) and task IDs
    task_rows = []; TID = {}   # (f, index in TASKS[f]) -> task id
    if M.LINKAGE == 'v3':   # V3 (final round 2026-12-20): tasks of the rule-v13 re-extraction; each classified task is its own analysis task
        V3DIR = os.path.join(M.CV, 'v3'); T3 = {}; EV3 = collections.defaultdict(list)
        for l in open(os.path.join(V3DIR, 'tasks_v3.jsonl')):
            t = json.loads(l); T3[t['study'], t['task']] = t
        for l in open(os.path.join(V3DIR, 'evaluations_v3.jsonl')):
            e = json.loads(l); EV3[e['study'], e['task']].append(e)
    for f in (STUDIES if M.LINKAGE == 'v3' else ()):
        for x in M.ALLT[f]:
            key = next(k for k in ((f, x['tid']), (f, x['tid'].split('-', 1)[1])) if k in T3); t = T3[key]; evs = EV3.get(key, [])
            classified = x['k'] is not None
            if classified: TID[(f, x['k'])] = x['tid']
            pinfo = j(dict.fromkeys(fl for e in evs for fl in e['flags'] if 'post-prediction' in fl or 'end-dependent input' in fl))
            sts = sorted({e['structure'] for e in evs if e['structure'] and e['design'] == t['design']}) if classified else []
            assert len(sts) <= 1, (f, x['tid'], sts)
            task_rows.append(dict(f=f, tid=PID(f, x['tid']), atid=f"{f}-A{x['k'] + 1:02d}" if classified else '', pinfo=pinfo, unit=x['tu'] or '',
                                  value=f"{t['design']} (evaluations: {j(t['evaluation_designs'])})", tclass='not evaluated' if t['design'] == 'Not an evaluated task' else 'evaluated',
                                  structure=SN[sts[0]] if sts else '',
                                  design=GN[x['design']] if classified else 'Not counted' if t['design'] == 'Not an evaluated task' else 'Unclassified', counted='yes' if classified else 'no',
                                  uncl='no' if classified or t['design'] == 'Not an evaluated task' else 'yes', ev=j(dict.fromkeys(PID(f, e['evaluation_id']) for e in evs))))   # v33: 5 rows are not tasks
    for f in (() if M.LINKAGE == 'v3' else STUDIES):
        o = BY[f].get('task.design') or {}; k = 0; n = 0
        for t in o.get('task_values') or []:
            n += 1; tid = f'{f}-T{n:02d}'
            c = M.first_cat(t['value'], DES + ('unclassified',))
            classified = t['task_class'] == 'established' and o.get('class') in ('usable', 'unclear') and c in DES and (f, c) not in M.GROUP_DROP
            atid = ''
            if classified:
                assert TASKS[f][k][0] == c, (f, k); TID[(f, k)] = tid; atid = f'{f}-A{M.ATASK[f][k]:02d}'; k += 1
            pim = re.search(r'\[post-prediction input: ([^\]]+)\]', t['value'] or '')
            task_rows.append(dict(f=f, tid=tid, atid=atid, pinfo=pim.group(1) if pim else '', unit=t.get('unit') or '', value=t['value'], tclass=t['task_class'],
                                  design=GN[c] if classified else 'Unclassified' if c == 'unclassified' else 'Not counted',
                                  counted='yes' if classified else 'no', uncl='yes' if c == 'unclassified' else 'no', ev=j(o.get('evidence_ids') or [])))
        assert k == len(TASKS[f]), f

    def matched_tasks(f, unit, d):
        """Task IDs of design d whose label best matches the value label (the Jaccard rule of numbers621.groups_of)."""
        if M.LINKAGE in ('v1', 'v3'):   # V1: candidates are all coded tasks; groups_of has already left out unclassified / ambiguous matches
            ids = [] if M.study_wide_label(unit) else [x['tid'] for x in M.best_tasks(f, unit) if x['design'] == d]
            return ids or [x['tid'] for x in M.ALLT[f] if x['design'] == d]   # study-wide label or single-design study
        u = M.toks(unit); best = [(len(u & M.toks(tu)) / (len(u | M.toks(tu)) or 1), i) for i, (dd, tu) in enumerate(TASKS[f])]
        m = max(best)[0] if best else 0
        ids = [TID[(f, i)] for jj, i in best if (jj == m and jj > 0) and TASKS[f][i][0] == d]
        return ids or [TID[(f, i)] for i, (dd, tu) in enumerate(TASKS[f]) if dd == d]

    # ---------------------------------------------------------- per-value and per-study categories (mirrors numbers621.per_group)
    V3E = M.v3_eval_records()[1] if M.LINKAGE == 'v3' else {}   # V3 Figure 3E sets by (study, design)
    val_rows = []; stud = {}   # (comp, f, d) -> (cats list, {cat: sources})
    task_cat = collections.defaultdict(lambda: collections.defaultdict(list))   # (tid, item) -> lists
    for comp, panel, item, cls, ns in COMP:
        for f in STUDIES:
            if not G[f]: continue
            seen = collections.defaultdict(list); src = collections.defaultdict(set)
            o = BY[f].get(item)
            for t in est(o):
                if M.LINKAGE in ('v1', 'v3') and not M.groups_of(f, t.get('unit')):   # V1: value not linked to a classified task -> recorded, not counted
                    why = M.link_v1(f, t.get('unit'))[1]
                    val_rows.append(dict(f=f, comp=comp, panel=panel, item=item, unit=t.get('unit') or '', value=t['value'], d='Not linked (not counted)',
                                         cats='(not counted)', how='not linked: ' + why.replace('_', ' '), tasks=j(x['tid'] for x in M.best_tasks(f, t.get('unit') or '')), ev=j(o.get('evidence_ids') or [])))
                for d in M.groups_of(f, t.get('unit')):
                    if M.er_override(item, f, d) is not None: continue
                    r = M.vc(item, t['value'], d, f, cls.__name__)
                    if r == 'differ': cs, how = [M.DIFFER], 'coders differ'
                    elif r: cs, how = M.ai_labels(item, cls.__name__, r, d) or [], 'classified with the report' if r.get('round') == 3 else 'classified'
                    else: cs, how = cls(t['value'], d) or [], 'keyword rule'
                    for c in cs:
                        if c not in seen[d]: seen[d].append(c)
                        src[d, c].add(how)
                    mt = matched_tasks(f, t.get('unit') or '', d)
                    val_rows.append(dict(f=f, comp=comp, panel=panel, item=item, unit=t.get('unit') or '', value=t['value'], d=GN[d],
                                         cats=j(cs) if cs else '(no category)', how=how, tasks=j(mt), ev=j(o.get('evidence_ids') or [])))
                    for tid in mt:
                        task_cat[(tid, item)]['value'].append(t['value']); task_cat[(tid, item)]['cat'] += cs; task_cat[(tid, item)]['how'].append(how)
            for d in G[f]:
                eo = M.er_override(item, f, d)
                if eo is not None:   # end-anchored record check (end_record_check.py, v12 review)
                    for c in eo:
                        if c == 'Not stated': continue
                        if c not in seen[d]: seen[d].append(c)
                        src[d, c].add('coders differ (end-anchored record check)' if c == M.DIFFER else 'outcome-conditioned selection (outcome_conditioned.json, source check of both coders\' quotes)' if c == M.OC_LAB else 'end-anchored record check')
                    val_rows.append(dict(f=f, comp=comp, panel=panel, item=item, unit='(study, end-anchored tasks)', value='end_record_check.json: ' + json.dumps({w: M.ER[f][M.ER_LAB[item][0]][w]['cats'] for w in ('claude', 'codex')}),
                                         d=GN[d], cats=j(eo) if eo else '(no category)', how='end-anchored record check', tasks=j(matched_tasks(f, '', d)), ev=''))
                px = M.RES_P.get((f, item, d)) if (o or {}).get('class') == 'pending' else None   # pending field resolved by the AI rounds (numbers621.per_group)
                if px:
                    for c in px['labels']['*']:
                        if c not in seen[d]: seen[d].append(c)
                        src[d, c].add('pending field resolved (both AIs, from the report)')
                if M.LINKAGE == 'v3' and comp == 'E_eval':   # V3: Figure 3E from the rule-v13 facts of the evaluations (numbers621.v3_eval_records)
                    seen[d] = sorted(V3E.get((f, d), set())); src = collections.defaultdict(set, {(d, c): {'final extraction (rule v13, data version V3)'} for c in seen[d]})
                if seen[d]: stud[(comp, f, d)] = (seen[d], {c: j(sorted(src[d, c])) for c in seen[d]})
                else:
                    c = 'Pending' if (o or {}).get('class') == 'pending' and not px else ns
                    stud[(comp, f, d)] = ([c], {c: 'pending' if c == 'Pending' else 'not stated' if c == 'Not stated' else ''})

    # ---------------------------------------------------------- study-level values (rules of numbers621.main)
    yrs = {f: int(meta.get(IDS[f]['record_id'], {}).get('year') or 0) for f in STUDIES}
    per = lambda y: 'to 2015' if y <= 2015 else '2016-2020' if y <= 2020 else '2021-2023' if y <= 2023 else '2024-2026'
    conf = lambda f: bool(re.search(r'conference|proceedings|symposium|workshop|congress|lecture notes|ieee international|acm', (meta.get(IDS[f]['record_id'], {}).get('journal') or ''), re.I))
    db = lambda f: ' '.join(t['value'] for t in est(BY[f].get('data_source.databases'))).lower()
    own = lambda f: bool(re.search(r'hospital|institution|private|local|university|medical center|centre', db(f)))
    pub = lambda f: bool(re.search(r'mimic|eicu|hirid|amsterdam|sicdb|pic\b|physionet|zigong', db(f)))
    route = lambda f: ' '.join(t['value'] for t in est(BY[f].get('validation.route'))).lower()

    def strongest(f):
        xs = [x for (a, b, _), x in M.RES_P.items() if a == f and b == 'validation.route']   # pending field settled (numbers621.strongest)
        if xs and xs[-1]['labels']['*']: return xs[-1]['labels']['*'][0]
        r = route(f)
        if re.search(r'other_database|geographic_or_other_site', r): return 'another site or database'
        if 'temporal' in r: return 'later period'
        if re.search(r'random_split|cross_validation|bootstrap', r): return 'internal only'
        if 'apparent' in r: return 'apparent only'
        return 'not stated'
    jv = lambda f, it: ' '.join(t['value'] for t in est(BY[f].get(it))).lower()

    def status(f, item, test=None):
        o = BY[f].get(item, {}); vs = ' '.join(t['value'] for t in est(o)).lower()
        if o.get('class') == 'pending':
            x = M.pend_res(f, item, test)   # pending field settled (numbers621.status_share)
            return 'pending' if x is None else x
        if test and vs: return test(vs)
        return 'stated' if vs else 'not stated'
    REP = [('risk_set', 'task.risk_set', None), ('prediction_time', 'task.prediction_time', None), ('history', 'task.history', None), ('death', 'outcome.event_scope', None),
           ('representation', 'predictors.representation', None), ('route', 'validation.route', None), ('evaluation_records', 'task.evaluation_records', None),
           ('availability', 'processing.availability_at_prediction', None), ('fit_scope', 'processing.fit_scope', M.fit_all_train),
           ('comparison_test', 'performance.comparison_test', lambda vs: 'yes' if vs.startswith('yes') else 'no'),
           ('calibration', 'performance.calibration', lambda vs: 'no' if vs.strip().startswith('no') else 'yes'),
           ('auprc_prev', 'performance.auprc_prevalence', lambda vs: 'AUPRC with prevalence' if re.search(r'auprc: yes.*prevalence[^;]*: printed', vs) else 'AUPRC without prevalence' if 'auprc: yes' in vs else 'no AUPRC'),
           ('auroc', 'performance.auroc', lambda vs: 'yes' if vs.startswith('yes') else 'no')]
    REPLAB = {'risk_set': 'Who is included at the prediction time', 'prediction_time': 'When the prediction is made', 'history': 'Hours of history each record uses',
              'death': 'What counts as death', 'evaluation_records': 'Records used to compute the AUROC', 'representation': 'Form of the EHR data',
              'fit_scope': 'Every preprocessing step fitted on training data only', 'availability': 'When each value became available', 'route': 'Where the model was validated',
              'calibration': 'Calibration', 'auprc_prev': 'AUPRC with the death rate', 'comparison_test': 'Test or CI of the difference between two models', 'auroc': 'AUROC reported'}

    # ---------------------------------------------------------- AUROC rows (ladder621)
    rs = LD.rows_ok(); C = LD.cells(rs)
    IX = {i: (x, fam, v) for i, x, fam, v in rs}
    RC = {o['idx']: o for o in map(json.loads, open(os.path.join(M.R2, 'perf_row_check.jsonl')))}
    LV = {o['idx']: o for o in map(json.loads, open(os.path.join(M.R2, 'ladder_verify.jsonl')))}
    used_file = [json.loads(l)['idx'] for l in open(os.environ.get('LADDER_ROWS_FILE') or os.path.join(M.R2, 'ladder_rows.jsonl'))]   # V1 run: the V1 rows file
    au_rows = []; cell_id = {}
    for (f, t, sp), fm in sorted(C.items()):
        cid = cell_id.setdefault((f, t, sp), f'C{len(cell_id) + 1:04d}')
        d = M.task_design(f, t); s = LD.setting(f, t)
        _a = M.atask_of(f, t); at = f'{f}-A{_a[1]:02d}' if _a else f'{f} | {t}'; ad = _a[0] if _a else d
        _nd = 'No single classified design' if M.LINKAGE == 'v0' or not M.G[f] else 'Not attributed: ' + M.link_v1(f, t, study_wide=False)[1].replace('_', ' ')   # V1 record
        for fam, (v, i) in sorted(fm.items()):
            x = IX[i][0]; rc = RC.get(i); lv = LV.get(i)
            au_rows.append(dict(idx=i, f=f, task=x['task'], at=at, ad=GN[ad] if ad else _nd, split=x['dataset_or_split'], cell=cid, model=x['model'], fam=fam, deep='yes' if fam in M.DEEP else 'no',
                                metric=x['metric'], printed=x['estimate'] or x['value'], ci=x.get('ci') or '', v=round(v, 6), ev=x.get('evidence_id') or '', src=x.get('source') or '',
                                rc=('verified' if rc['verified'] else 'failed') + f" ({rc['source']})" if rc else 'not checked',
                                lv=('verified' if lv['verified'] else 'failed') if lv else 'not in this check',
                                d=GN[d] if d else _nd, s={'single': 'start-anchored', 'monitoring': 'within-stay or end-anchored'}.get(s, 'not assigned'),
                                ncell=len(fm), o=LD.outcome_of(t) or '', et=LD.evaltype_of(sp) or '', db=LD.db_of(sp, t) or ''))
    assert sorted(r['idx'] for r in au_rows) == sorted(used_file), 'AUROC rows differ from ladder_rows.jsonl'

    PP = json.load(open(os.path.join(M.R2, 'perf_pair_summary.json')))

    # ---------------------------------------------------------- sheets
    sheets = []   # (name, title line, [(col, definition)], rows)
    fam_txt = lambda f: j(sorted({M.NORM.get(v, v) for v in M.families(f).values()}))
    cnt = lambda f, d: sum(x == d for x, _ in TASKS[f])
    all_tasks = collections.Counter(r['f'] for r in task_rows)
    uncl = collections.Counter(r['f'] for r in task_rows if r['uncl'] == 'yes')
    nev = collections.Counter(r['f'] for r in task_rows if r['tclass'] == 'not evaluated')
    in_lad = {r['f'] for r in au_rows}; in_pair = set(PP['studies'])
    rid = lambda f: IDS[f]['record_id']
    doi = lambda f: (meta.get(rid(f), {}).get('doi') or (rid(f) if rid(f).startswith('10.') else ''))
    title = lambda f: IDS[f]['title']
    metric = {
        'auroc': lambda f: 'yes' in jv(f, 'performance.auroc')[:4],
        'auprc_prev': lambda f: bool(re.search(r'auprc: yes.*prevalence[^;]*: printed', jv(f, 'performance.auprc_prevalence'))),
        'calibration': lambda f: not jv(f, 'performance.calibration').strip().startswith('no') and bool(est(BY[f].get('performance.calibration')))}
    yn = lambda b: 'yes' if b else 'no'
    tod = lambda f: bool(est(BY[f].get('task.time_of_day_discussed'))) and 'yes' in jv(f, 'task.time_of_day_discussed')[:5]

    cols = [('Study ID', 'Identifier of the included study (paper_id, FT####) used throughout this workbook'),
            ('Record ID', 'Identifier of the search record (DOI, PMID or OpenAlex work ID)'), ('DOI', 'DOI where available'),
            ('Title', 'Title of the report'), ('Year', 'Publication year (search record)'), ('Venue', 'Journal or proceedings (search record)'),
            ('Publication type', "'Conference or proceedings' when the venue matches conference|proceedings|symposium|workshop|congress|lecture notes|ieee international|acm, otherwise 'Journal article' (numbers621 rule)"),
            ('Period', 'Publication period: to 2015, 2016-2020, 2021-2023, 2024-2026'),
            ('Databases (coded)', 'Coded values of data_source.databases (field values, unit label omitted), joined by ;'),
            ('MIMIC', "yes if 'mimic' appears in the coded databases"), ('eICU', "yes if 'eicu' appears in the coded databases"),
            ("Hospital's own data", 'yes if the coded databases mention a hospital, institution, private, local, university, medical center or centre source'),
            ("Own data only", "Hospital's own data and no public database (MIMIC, eICU, HiRID, AmsterdamUMCdb, SICdb, PIC, PhysioNet, Zigong)"),
            ('Design groups', 'Designs of the study\'s classified tasks (a study is in every group it has a task of)'),
            ('Design combination', "Exclusive combination of design groups (Figure 2B, studies): Start-anchored, Within-stay, End-anchored joined by ' + '; 'none classified' when no task has a classified design"),
            ('Start-anchored tasks', 'Number of classified start-anchored prediction tasks'), ('Within-stay tasks', 'Number of classified within-stay prediction tasks'),
            ('End-anchored tasks', 'Number of classified end-anchored prediction tasks'), ('Classified analysis tasks', 'Sum of the three columns before (column total 1,074; Figure 2B)'),
            ('Unclassified tasks', 'Evaluated tasks without a classified design (column total 386)'),
            ('Evaluated tasks', 'All evaluated analysis tasks of the study = classified + unclassified (column total 1,460)'),
            ('Not-evaluated task entries', "Task entries kept for audit whose task was not evaluated (Tasks: Task class = 'not evaluated'; column total 5)"),
            ('Algorithm families', 'Algorithm families mapped from model.algorithms (numbers621.families, normalized)'),
            ('Deep learning', 'yes if any family is feedforward, recurrent, convolutional, transformer/attention or graph network'),
            ('Validation route (coded)', 'Coded values of validation.route'),
            ('Strongest validation route', 'another site or database > later period > internal only (random split, cross-validation, bootstrap) > apparent only > not stated'),
            ('Internal hold-out method', 'How the internal held-out set was made (validation.route holdout_method), blank if not applicable'),
            ('AUROC reported (Table 1)', "yes if the coded performance.auroc value starts with 'yes' (Table 1 Metrics row)"),
            ('AUPRC with the death rate (Table 1)', 'yes if AUPRC is reported and the death rate (prevalence) is printed'),
            ('Calibration reported (Table 1)', "yes if performance.calibration is coded and does not start with 'no'"),
            ('Time of day discussed', "yes if task.time_of_day_discussed starts with 'yes'"),
            ('In AUROC comparison (Fig 4A/B)', 'yes if the study has at least one row in AUROC_records'),
            ('In external pair (Fig 4C)', 'yes if the study is in AUROC_pairs')]
    rows = []
    for f in STUDIES:
        rows.append([f, rid(f), doi(f), title(f), yrs[f] or None, meta.get(rid(f), {}).get('journal') or '', 'Conference or proceedings' if conf(f) else 'Journal article', per(yrs[f]),
                     j(t['value'] for t in est(BY[f].get('data_source.databases'))), yn('mimic' in db(f)), yn('eicu' in db(f)), yn(own(f)), yn(own(f) and not pub(f)),
                     j(GN[d] for d in G[f]), ' + '.join(CN[d] for d in G[f]) if G[f] else 'none classified', cnt(f, 'single_time_point'), cnt(f, 'repeated'), cnt(f, 'end_anchored'),
                     len(TASKS[f]), uncl[f], len(TASKS[f]) + uncl[f], nev[f], fam_txt(f), yn(bool({M.NORM.get(v, v) for v in M.families(f).values()} & M.DEEP)),
                     j(t['value'] for t in est(BY[f].get('validation.route'))), strongest(f), BY[f].get('validation.route', {}).get('holdout_method') or '',
                     yn(metric['auroc'](f)), yn(metric['auprc_prev'](f)), yn(metric['calibration'](f)), yn(tod(f)), yn(f in in_lad), yn(f in in_pair)])
    sheets.append(('Studies', 'One row per included study (621).', cols, rows))

    IT13 = [('task.risk_set', 'Risk set'), ('task.later_event_selection', 'Later-event selection (incl. min/max stay)'), ('task.prediction_time', 'Prediction time'),
            ('task.schedule', 'Schedule'), ('task.end_gap', 'End gap'), ('task.history', 'History'), ('outcome.event_scope', 'Event scope'), ('outcome.horizon', 'Horizon'),
            ('task.evaluation_records', 'Evaluation records'), ('task.training_records', 'Training records'), ('task.record_clock_time', 'Record clock time'),
            ('predictors.grid_width', 'Grid width'), ('processing.missing_values', 'Missing values')]
    cols = [('Study ID', 'Study (sheet Studies)'), ('Task ID', 'Study ID + task code of the final extraction (T## = task of the first coding, NEW# = task added in the final extraction); the same ID is used in V3_evaluations, V3_AUROC_linkage, Task_values and Task_entries'),
            ('Task label', 'Task label given by the coders'), ('Design (coded value)', 'Design of the task in the final extraction, with the designs of its evaluations'),
            ('Task class', "evaluated = an analysis task evaluated in the report (1,460: classified or unclassified); not evaluated = task entry kept for audit whose task was not evaluated (5; counted nowhere)"),
            ('Design group', "Start-anchored / Within-stay / End-anchored prediction for classified tasks; 'Unclassified' for evaluated tasks without one classified design; 'Not counted' for task entries not evaluated"),
            ('Structure', 'Representative structure of a classified task (Supplementary Table S7): A1 At the start, A2 Start-relative, B1 Sampled time(s), B2 Repeated risk updates, C1 End-relative, C2 Whole stay; from the structure of its evaluations (sheet V3_evaluations); blank for tasks not classified'),
            ('Variant', 'Variant of Figure 2 read from the extracted facts of the task\'s evaluations by a program rule (variants_v3.py; no new reading). History length = that of the evaluation or, when none is given, the study\'s single Figure 3C history category for the design. A2-i window from the start (prediction offset = history length, or cumulative history since admission), A2-ii delayed window (offset > history), A2-o other specified (window starting before admission, or evaluations in different variants), A2-n not stated; B1-i random sampling, B1-ii periodic sampling (not identified); B2-i moving window (fixed history length), B2-ii cumulative window (history since ICU admission), B2-o other specified (several or other histories), B2-n not stated; C1-i exact gap (stated offset from the end), C1-ii fixed clock (not identified), C1-o other specified (records within an interval before the end, at the last observation, or mixed selections), C1-n not stated. Blank for A1, C2 and tasks not classified'),
            ('Counted in Figure 2B', 'yes for classified tasks (Figure 2B; 1,074)'),
            ('Unclassified task', 'yes for evaluated tasks without a classified design (386)'),
            ('Evaluation IDs', 'Evaluations of the task (sheet V3_evaluations)'),
            ('Analysis task ID', 'Study ID + A## for classified tasks (each classified task is one analysis task; the unit of Figure 4 in AUROC_records); blank for tasks not classified'),
            ('Post-prediction input', 'Information from after the prediction time in the evaluated input, from the flags of the task\'s evaluations (V3_evaluations); blank = none recorded')]
    for it, lab in IT13:
        cols += [(f'{lab}: coded value', f'Coded {it} value(s) attached to this task (label match, see Task_values); display only'),
                 (f'{lab}: category', f'Figure 3 / Table 1 category assigned to those value(s) for the task\'s design (numbers621 rules)'),
                 (f'{lab}: category source', 'classified (both AIs, from the coded text) / classified with the report (both AIs after reading the report) / coders differ / keyword rule; blank = no value attached')]
    import variants_v3 as VV
    VAR_ = {PID(f_, t_): f"{v_} {VV.VNAMES[v_]}" for (f_, t_), (s_, v_) in VV.task_variants().items() if v_}
    assert {k: tuple(VV.counts()[k]) for k in VAR_EXPECTED} == VAR_EXPECTED and set(VAR_EXPECTED) == {v for o in VV.ORDER.values() for v in o}, 'update VAR_EXPECTED (variants_v3.py changed)'
    rows = []
    for r in task_rows:
        row = [r['f'], r['tid'], r['unit'], r['value'], r['tclass'], r['design'], r.get('structure', ''), VAR_.get(r['tid'], ''), r['counted'], r['uncl'], r['ev'], r['atid'], r['pinfo']]
        for it, lab in IT13:
            tc = task_cat.get((r['tid'], it), {})
            row += [j(dict.fromkeys(tc.get('value', []))), j(dict.fromkeys(tc.get('cat', []))), j(dict.fromkeys(tc.get('how', [])))]
        rows.append(row)
    sheets.append(('Tasks', 'One row per task entry of the final extraction: 1,460 evaluated tasks (1,074 classified, 386 unclassified) and 5 entries not evaluated. The 33 other entries (31 sensitivity analyses, 2 standalone comparators) are listed in Task_entries. Figure 3 counts are per study and are recomputed from Figure3_studies or Task_values, not from this sheet: coded values are recorded per item with their own labels and are attached to tasks here by label similarity.', cols, rows))

    cols = [('Study ID', 'Study'), ('Component', 'Analysis component (see Reproduce): A_risk, A_later, A_minstay, A_maxstay, B_time, B_schedule, B_endgap, C_history, D_scope, D_horizon, E_eval, E_train, F_clock, T1_grid, T1_fill'),
            ('Panel', 'Figure 3 panel or Table 1 row fed by the component'), ('Item', 'Coded field'), ('Unit label', 'Label of the coded value (task, model or dataset as written by the coders)'),
            ('Coded value', 'Coded value (contains the quoted report text)'), ('Design group', 'Design group the value is assigned to (the group whose task label matches best; all groups of the study when none matches)' if M.LINKAGE == 'v0' else "Design group the value is assigned to: the design of the coded task(s), classified or not, whose label matches best; all groups of the study for a study-wide label (no task-specific word) or when all of the study's coded tasks have one design; 'Not linked (not counted)' when the best match is an unclassified or not-counted task, tasks of different designs, or no task"),
            ('Categories', "Categories assigned (several possible); '(no category)' = value gives no category in this component"),
            ('Category source', 'classified (both AIs, from the coded text) / classified with the report (both AIs after reading the report) / end-anchored record check (evaluation and training records of end-anchored tasks, both AIs after reading the report, count and placement judged separately; end_record_check.py) / outcome-conditioned selection (end-anchored studies whose decedents\' evaluation records are placed before death and survivors\' by another rule; candidates from the record check, quotes confirmed in the report; outcome_conditioned.py) / coders differ (shown as not classified) / keyword rule (regular expressions of numbers621, used when the AIs gave no category)'),
            ('Matched task IDs', 'Tasks of that design whose label best matches the value label (display only)'), ('Evidence IDs', 'IDs of the report pieces cited for the field')]
    rows = [[r['f'], r['comp'], r['panel'], r['item'], r['unit'], r['value'], r['d'], r['cats'], r['how'], r['tasks'], r['ev']] for r in val_rows]
    sheets.append(('Task_values', f'Every coded value that enters Figure 3 and the Table 1 rows, for the {sum(bool(G[f]) for f in STUDIES)} studies with a classified design.', cols, rows))

    cols = [('Study ID', 'Study'), ('Design group', 'Design group (a study with tasks of two designs has rows for both)'), ('Component', 'As in Task_values'), ('Panel', 'As in Task_values'),
            ('Categories', f"Categories of the study in this design and component (union over its values). 'Not stated' = no categorized value; 'Pending' = field unresolved; '{NONE}' = component counts only stated categories"),
            ('Category source', 'Source(s) of each category, in the order of Categories, separated by |')]
    rows = []
    for comp, panel, item, cls, ns in COMP:
        for f in STUDIES:
            for d in G[f]:
                cs, src = stud[(comp, f, d)]
                rows.append([f, GN[d], comp, panel, j(NONE if c == '__none' else c for c in cs), ' | '.join(src[c] for c in cs)])
    sheets.append(('Figure3_studies', 'One row per study, design group and component: the counted unit of Figure 3 and Table 1.', cols, rows))

    cols = [('Study ID', 'Study'), ('Design groups', 'As in Studies')] + [(REPLAB[k], f"Coded state of {it}: " + ('stated / not stated / pending' if t is None else
             {'fit_scope': 'every step on training data only / at least one step on training data only / a step fitted on data outside the training set / not stated / pending',
              'comparison_test': 'yes / no / not stated', 'calibration': 'yes / no / not stated', 'auroc': 'yes / no / not stated',
              'auprc_prev': 'AUPRC with prevalence / AUPRC without prevalence / no AUPRC / not stated'}[k])) for k, it, t in REP]
    rows = [[f, j(GN[d] for d in G[f])] + [status(f, it, t) for k, it, t in REP] for f in STUDIES]
    sheets.append(('Reporting', 'Reporting of the main design items (Results text; Figure 5 and Supplementary Figure S4 are in TRIPOD_AI_reporting), one row per study (621).', cols, rows))
    # round 38: Table 1 (machine learning development and evaluation practices), one row per study; rules in table_ml621.py
    import table_ml621 as TM
    t1 = [(r_[0], r_[2], r_[3]) for _, _, rs_ in TM.ROWS for r_ in rs_]
    cols = [('Study ID', 'Study'), ('Design groups', 'As in Studies (the Table 1 columns; All studies = every row)')] + [(lab_, f'yes if the study reported this practice (Table 1; keyword rule of table_ml621.py on the coded values); blank = not reported or another practice') for lab_, _, _ in t1]
    rows = [[f, j(GN[d] for d in G[f])] + ['yes' if cat_ in fn_(f) else '' for _, fn_, cat_ in t1] for f in STUDIES]
    sheets.append(('Table1_ML', 'Table 1: machine learning development and evaluation practices reported by each study (621 rows).', cols, rows))

    # v36: every value behind Figure 5 (all TRIPOD+AI items), one row per study and reported item. The rules are those of
    # numbers621.main (TRIPOD+AI block, copied verbatim there as nested functions): codebook fields by status_share for one study,
    # items without a codebook field from the separate TRIPOD+AI coding (tripod_extra/final.json; items 1 and 2 by the scoring of
    # the title and abstract elements, tripod_abstract/final.json).
    NOTREP = re.compile(r'\s*(none_stated|not_reported|not reported|not stated|not_stated|unclear)\b')
    def stated_any(vs): return 'stated' if vs and not NOTREP.match(vs) else 'not stated'
    def yes_(vs): return 'stated' if re.match(r'\s*(yes|tripod)', vs) else 'not stated'
    TST = {'processing.fit_scope': M.fit_all_train, 'performance.auroc': yes_, 'performance.brier': yes_, 'performance.comparison_test': yes_,
           'performance.calibration': lambda vs: 'not stated' if vs.strip().startswith('no') else 'stated',
           'performance.auprc_prevalence': lambda vs: 'stated' if re.search(r'auprc: yes.*prevalence[^;]*: printed', vs) else 'not stated'}
    ORIG = {'task.risk_set', 'task.prediction_time', 'task.history', 'outcome.event_scope', 'predictors.representation', 'validation.route',
            'task.evaluation_records', 'processing.availability_at_prediction', 'task.design_purpose'}
    CV_ = os.path.join(ROOT, 'results/derived/search_v3/coding_v1')
    TX = json.load(open(os.path.join(CV_, 'tripod_extra/final.json')))['final']; TAF = json.load(open(os.path.join(CV_, 'tripod_abstract/final.json')))['final']
    for f, o in TAF.items():
        if not o or not TX.get(f): continue
        for code, pre in (('1', 'T'), ('2', 'A')):
            els = {k: v['status'] for k, v in o.items() if k.startswith(pre)}
            if any(v == 'coders differ' for v in els.values()): st_ = 'coders differ'
            elif all(v in ('yes', 'not_applicable') for v in els.values()) and (pre == 'A' or all(v == 'yes' for v in els.values())): st_ = 'reported'
            elif any(v == 'yes' for v in els.values()): st_ = 'partial'
            else: st_ = 'not_reported'
            TX[f][code] = dict(status=st_, how='scoring rules')
    XL = {'reported': 'stated', 'partial': 'partly', 'not_reported': 'not stated', 'not_applicable': 'not applicable', 'coders differ': 'pending'}
    SHOW = {'pending': 'not stated (coders left different)', 'missing': 'not stated (not coded)'}
    cols = [('Study ID', 'Study (sheet Studies; its Design groups give the Figure 5 columns)'), ('Item ID', 'TRIPOD+AI item number'), ('Item', 'TRIPOD+AI item'),
            ('Reported item', 'Row of Supplementary Figure S4 (codebook item, or the TRIPOD+AI item itself when no codebook item corresponds)'), ('Field', 'Codebook field, or tripod:<item> for the separate TRIPOD+AI coding'),
            ('Reporting status', "stated (dark bar) / partly (light bar) / not applicable (grey) / not stated (hatched; including 'coders left different' and 'not coded'); for preprocessing: every step on training data only (dark) / at least one step on training data only (light) / a step fitted on data outside the training set or not stated (hatched)"),
            ('Coding source', 'codebook item (two-AI coding of the report) / separate TRIPOD+AI coding (two AI systems) / TRIPOD+AI scoring of the title or abstract elements (two AI systems)')]
    rows = []
    for it in N['tripod']['items']:
        for sb in it['subs']:
            fld = sb['field']
            for f in STUDIES:
                if fld.startswith('tripod:'):
                    c = fld.split(':', 1)[1]; x = XL.get(((TX.get(f) or {}).get(c) or {}).get('status', 'missing'), 'missing')
                    src = 'TRIPOD+AI scoring of the title or abstract elements (two AI systems)' if c in ('1', '2') else 'separate TRIPOD+AI coding (two AI systems)'
                else:
                    x = next(iter(M.status_share(fld, None if (fld in ORIG and fld not in TST) else TST.get(fld, stated_any), [f])))
                    src = 'codebook item (two-AI coding of the report)'
                if M.LINKAGE == 'v3' and x == 'pending': pass   # v33: shown as not stated
                rows.append([f, it['code'], it['name'], sb['label'], fld, SHOW.get(x, x), src])
    sheets.append(('TRIPOD_AI_reporting', 'Supplementary Figure S4 (all items) and Figure 5 (temporal design and machine learning items): reporting of every TRIPOD+AI item coded in this review, one row per study and reported item.', cols, rows))

    # full-text exclusions / not retrieved / set aside
    SEL = [json.loads(l) for l in open(os.path.join(S3, 'screening_ft/final_run/selection_record.jsonl'))]
    CODE = {'NOT_ICU': 'Not an ICU cohort', 'SINGLE_CONDITION': 'Single disease or condition', 'NOT_ML': 'No machine-learning model', 'NOT_PATIENT_EHR': 'Not patient-level EHR data',
            'NOT_ORIGINAL': 'Not original research', 'NO_DEATH_OUTCOME': 'No death outcome', 'NOT_PREDICTION': 'Not a prediction', 'NOT_PEER_REVIEWED': 'Not peer reviewed', 'PAEDIATRIC': 'Pediatric only'}
    cols = [('Report ID', 'Full-text report identifier (FT####)'), ('Record ID', 'Search record identifier'), ('Title', 'Title of the report'), ('Year', 'Publication year'),
            ('Venue', 'Journal or proceedings'), ('Reason (Figure 1)', 'Exclusion reason as shown in Figure 1'), ('Reason code', 'Exclusion code of the eligibility criteria'),
            ('Decided at', 'Selection step that settled the decision (stage 1 = two-AI decision; later stages = obtained material, author direction or author judgment)')]
    rows = []
    for x in sorted(SEL, key=lambda x: x['paper_id']):
        if x['final']['decision'] != 'EXCLUDE': continue
        m = meta.get(x['id'], {})
        rows.append([x['paper_id'], x['id'], x['title'], int(m['year']) if str(m.get('year') or '').isdigit() else None, m.get('journal') or '', CODE[x['final']['code']], x['final']['code'], x['final']['decided_at']])
    sheets.append(('Fulltext_exclusions', 'Reports excluded at full-text assessment (649).', cols, rows))

    RR = list(csv.DictReader(open(os.path.join(S3, 'fulltext/retrieval_results.csv'))))
    NR = {r['id']: r for r in csv.DictReader(open(os.path.join(S3, 'fulltext/not_retrieved.csv')))}
    cols = [('Record ID', 'Search record identifier'), ('Report ID', 'FT#### for the two reports judged not obtainable at assessment, blank otherwise'), ('Title', 'Title'),
            ('Year', 'Publication year'), ('Venue', 'Journal or proceedings'), ('Stage', 'not obtained at retrieval / not obtainable at full-text assessment'), ('Why not retrieved', 'Retrieval note')]
    rows = []
    for r in RR:
        if r['status'] == 'ok': continue
        n = NR.get(r['id'], {})
        rows.append([r['id'], '', n.get('title') or '', int(n['year']) if str(n.get('year') or '').isdigit() else None, n.get('journal') or '', 'not obtained at retrieval', r['note']])
    for x in SEL:
        if x['final']['decision'] == 'NOT_RETRIEVED':
            m = meta.get(x['id'], {})
            rows.append([x['id'], x['paper_id'], x['title'], int(m['year']) if str(m.get('year') or '').isdigit() else None, m.get('journal') or '', 'not obtainable at full-text assessment', x['final']['decided_at']])
    sheets.append(('Not_retrieved', 'Reports sought but not retrieved (72).', cols, rows))

    TA = [json.loads(l) for l in open(os.path.join(S3, 'screening_ta/screening_results.jsonl'))]
    ftset = {x['id'] for x in TA if x['final_decision'] == 'FULL_TEXT'}; rrset = {r['id'] for r in RR}
    cols = [('Record ID', 'Search record identifier'), ('Title', 'Title'), ('Stage', "'No abstract, set aside' (title/abstract screening) or 'Removed before retrieval'"),
            ('Reason', 'Reason (removal check)'), ('Basis', 'How the removal was established')]
    rows = [[x['id'], x['title'], 'No abstract, set aside', 'no abstract or text available for screening', ''] for x in TA if x['final_decision'] == 'NO_ABSTRACT']
    for r in csv.DictReader(open(os.path.join(S3, 'report_checks_removed.csv'))):
        if r['id'] in ftset and r['id'] not in rrset:
            rows.append([r['id'], r['title'], 'Removed before retrieval', r['check'] + (f" ({r['language']})" if r.get('language') else ''), r['basis']])
    sheets.append(('Set_aside_records', 'Records without an abstract (19) and records removed before retrieval (37).', cols, rows))

    cols = [('Row index', 'Index of the row in the extracted performance rows (perf_rows_analysis.jsonl)'), ('Study ID', 'Study'), ('Task (as extracted)', 'Task label of the performance row'),
            ('Analysis task (Figure 4 unit)', 'Analysis task ID (sheet Tasks) that the row label matches; rows of one analysis task form one cell per split; a label matching no single analysis task keeps its own label'),
            ('Analysis task design (Figure 4A)', 'Design of the analysis task (Figure 4A grouping)'),
            ('Dataset or split', 'Internal evaluation dataset or split'), ('Cell ID', 'Cell = study x task x dataset/split'), ('Model', 'Model name as reported'),
            ('Algorithm family', 'Family mapped from the model name (numbers621.fam_of)'), ('Deep learning family', 'yes for feedforward, recurrent, convolutional, transformer/attention, graph'),
            ('Metric', 'Metric as reported'), ('Value printed', 'Point estimate as printed'), ('CI printed', 'Confidence interval as printed'),
            ('AUROC used', 'Value on the 0-1 scale; the largest value of the family in the cell (the row used)'), ('Evidence ID', 'Report piece holding the value'),
            ('Extracted by', 'both / claude_only / codex_only'), ('Row check', 'Two-AI check of every used row against the report (perf_row_check): verified (extraction source)'),
            ('Earlier ladder check', 'Earlier two-AI check (ladder_verify) where done'), ('Task design', 'Design of the task (numbers621.task_design; blank design = no single classified design)'),
            ('Setting', 'Broad design group of the AUROC comparison: start-anchored vs within-stay or end-anchored; not assigned when the task has no single design'),
            ('Families in cell', 'Number of families in the cell'),
            ('Death definition (S5)', 'Death definition read from the task for the restricted analyses of Supplementary Table S5 (ladder621.outcome_of); blank = not assigned, cell left out of restricted analyses'),
            ('Internal evaluation type (S5)', 'held-out split, cross-validation or bootstrap, read from the split (ladder621.evaltype_of); blank = not assigned'),
            ('Database (S5)', 'MIMIC-IV, MIMIC-III, eICU, PhysioNet 2012 or another MIMIC version, read from the split and task (ladder621.db_of); blank = not assigned')]
    rows = [[r['idx'], r['f'], r['task'], r['at'], r['ad'], r['split'], r['cell'], r['model'], r['fam'], r['deep'], r['metric'], r['printed'], r['ci'], r['v'], r['ev'], r['src'], r['rc'], r['lv'], r['d'], r['s'], r['ncell'], r['o'], r['et'], r['db']] for r in au_rows]
    sheets.append(('AUROC_records', 'Every internal AUROC row used in Figure 4A/B (one row per family and cell).', cols, rows))

    cols = [('Study ID', 'Study'), ('Pair keys', 'Number of usable model-task pairs with internal and external AUROC'), ('Internal AUROC', 'Median over the pair keys of the internal AUROC'),
            ('External AUROC', 'Median over the pair keys of the external AUROC'), ('External minus internal', 'Study value of Figure 4C: median over the pair keys of (external - internal)'),
            ('Model change before external evaluation', 'not done (stated) / refit or recalibrated (printed) / model change not reported (validation.recalibration)'),
            ('Proposed model available', 'yes if a pair key matches the proposed model'), ('External minus internal (proposed model)', 'Secondary analysis: median over the proposed-model keys')]
    rows = [[f, o['n_keys'], o['internal'], o['external'], o['diff'], o['model_update'], yn(o['proposed_available']), o['diff_proposed']] for f, o in sorted(PP['studies'].items())]
    sheets.append(('AUROC_pairs', 'Figure 4C: one value per study (41).', cols, rows))
    cols = [('Study ID', 'Study'), ('Task', 'Task label'), ('Model', 'Model'), ('Internal AUROC', 'Median of the verified internal rows'),
            ('External AUROC', 'Median of the verified external rows'), ('External minus internal', 'Difference')]
    rows = [[f, p['task'], p['model'], p['internal'], p['external'], p['diff']] for f, o in sorted(PP['studies'].items()) for p in o['pairs']]
    sheets.append(('AUROC_pair_keys', 'Figure 4C: every usable internal-external pair (125).', cols, rows))

    F = FLOW; fl = [('Records identified', F['identified'], 'all databases'), ('  PubMed', F['pubmed'], ''), ('  Europe PMC', F['europepmc'], ''), ('  OpenAlex', F['openalex'], ''),
                    ('Duplicates removed', F['duplicates'], ''), ('Records after de-duplication', F['after_dedup'], ''),
                    ('Removed by publication-type rules', F['type_rule'] + F['type_update'], f"{F['type_rule']} by the rules + {F['type_update']} after record update"),
                    ('Records screened (title and abstract)', F['screened'], ''), ('Excluded at title and abstract', F['ta_excluded'], ''),
                    ('No abstract, set aside', F['no_abstract_set_aside'], 'listed in Set_aside_records'), ('Records for full-text retrieval', F['to_fulltext'], ''),
                    ('Removed before retrieval', F['removed_before_retrieval'], 'listed in Set_aside_records')] + \
                   [('  ' + k, v, '') for k, v in F['removed_before_retrieval_reasons'].items()] + \
                   [('Reports sought', F['sought'], ''), ('Reports not retrieved', F['not_retrieved'], 'listed in Not_retrieved')] + \
                   [('  ' + k, v, '') for k, v in F['not_retrieved_detail'].items()] + \
                   [('Reports assessed in full text', F['assessed'], ''), ('Reports excluded', F['ft_excluded'], 'listed in Fulltext_exclusions')] + \
                   [('  ' + k, v, '') for k, v in F['ft_excluded_codes'].items()] + [('Studies included', F['included'], 'listed in Studies')]
    sheets.append(('PRISMA_flow', 'Counts of the selection flow (Figure 1).', [('Stage', 'Stage of the selection flow (indented = breakdown)'), ('Count', 'Number of records or reports'), ('Note', 'Where the records are listed')], [list(x) for x in fl]))

    # field-level coding
    cols = [('Study ID', 'Study'), ('Field', 'Coded field (codebook, Supplementary Table)'), ('State', 'usable / unclear / not_reported / not_applicable / pending (unresolved, excluded from analysis)'),
            ('Evidence IDs', 'IDs of the numbered pieces of the transcribed report (P = paragraph, T = table cell, F = figure, SUP = supplement) cited for the field'),
            ('Coded values', 'Established and unclear coded values as "unit label: value" (blank for pending fields); 8 very long cells (mostly performance.estimate) are cut at the Excel cell limit and marked')]
    rows = []
    for f in STUDIES:
        for it in sorted(BY[f]):
            o = BY[f][it]
            vals = '' if o['class'] == 'pending' else ' || '.join(f"{t.get('unit') or ''}: {t['value']}" for t in o.get('task_values') or [])
            rows.append([f, it, o['class'], j(o.get('evidence_ids') or []), vals])
    sheets.append(('Fields', 'Every extraction field of every study with its evidence locations.', cols, rows))

    S7 = {}
    for k in SN.values():
        rs_ = [r for r in task_rows if r.get('structure') == k and r['counted'] == 'yes']
        S7[k] = dict(tasks=len(rs_), studies=len({r['f'] for r in rs_}))
    if M.LINKAGE == 'v3': assert {k.split()[0]: (v['tasks'], v['studies']) for k, v in S7.items()} == S7_EXPECTED, S7
    L = N['ladder']; ab = N['auroc_by_design']; pp = N['perf_pairs']; sd = N['studies_by_design']; tb = N['tasks_by_design']; P = N['panels']; R = N['reporting']
    RN = lambda k: ' + '.join(CN.get(x, x) for x in str(k).split(' + '))   # v36: reader-facing design names in the expected values
    fmt = lambda d: '; '.join(f'{RN(k)}: {v}' for k, v in d.items())
    repro = [
        ('Figure 1 (flow)', 'PRISMA_flow; Fulltext_exclusions (Reason); Not_retrieved; Set_aside_records', 'Counts as listed; exclusion reasons = rows of Fulltext_exclusions by Reason.',
         f"identified {FLOW['identified']}; screened {FLOW['screened']}; assessed {FLOW['assessed']}; excluded {FLOW['ft_excluded']} ({fmt(FLOW['ft_excluded_codes'])}); not retrieved {FLOW['not_retrieved']}; included {FLOW['included']}"),
        ('Figure 2B (studies and tasks by design)', 'Studies: Design combination, Design groups; Tasks: Design group, Counted in Figure 2B, Unclassified task',
         'Studies per design = rows of Studies whose Design groups contain the design. Exclusive combinations = Design combination. Figure 2B tasks = number of distinct Analysis task ID values by Design group, among rows of Tasks with Counted in Figure 2B = yes. Classified tasks = rows of Tasks with Counted in Figure 2B = yes by Design group; unclassified = Unclassified task = yes; evaluated = Task class = evaluated. Tasks has 1,465 rows: 1,074 classified, 386 unclassified and 5 entries not evaluated (Task class = not evaluated). With the 33 sensitivity-analysis variants these are the 1,498 task entries of Task_entries.',
         f"studies {fmt(sd)}; combinations {fmt(N['studies_design_combo'])}; Figure 2B tasks {fmt(N['analysis_tasks']['by_design'])}; classified coded tasks {fmt(tb)}; unclassified tasks {N['tasks_unclassified']}"),
        ('Results text (studies)', 'Studies', 'Count rows by Period, Publication type, MIMIC, eICU, Own data only, Strongest validation route, Internal hold-out method, Deep learning.',
         f"periods {fmt(N['period_studies'])}; conference {N['conference']}, journal {N['journal']}; MIMIC {N['mimic']}; eICU {N['eicu']}; own data only {N['own_data_only']}; routes {fmt(N['route_strongest'])}; hold-out {fmt(N['holdout_method'])}; deep learning {N['deep_learning_studies']}"),
        ('Figure 3 A-F', 'Figure3_studies (counted unit); Task_values (values behind each study)',
         "For each component and design, count the rows of Figure3_studies whose Categories contain the category (a study counts once per category). Denominator = studies in the design. 'Coders differ (not classified)' and 'Pending' (a field the two coders left unresolved) are shown with 'Not stated' in the hatched bar. "
         "Panel A = A_risk, with 'Selected by information after the prediction time' = the studies whose A_risk or A_later categories contain it (union by Study ID), except the end-anchored studies FT0108, FT0284 and FT0496 (their only such entry is a minimum stay that the evaluated history itself requires, or landmark survival at 48 h). Panel B: start-anchored = B_time; within-stay = B_schedule; end-anchored = B_endgap plus the B_time categories that never occur in B_endgap (except Not stated). "
         "Panel C = C_history; D = D_scope, plus for within-stay the 'Within ... h of the prediction' categories of D_horizon; E = E_eval; F = F_clock. "
         "Categories come from the two-AI classification of each coded value; values the AIs classified differently even after reading the report are 'Coders differ (not classified)'; values the AIs did not classify use the keyword rules of numbers621.py.",
         f"E end-anchored: Only the record before the end of the stay {P['E']['end_anchored'].get('Only the record before the end of the stay')}; E repeated: Every prediction time {P['E']['repeated'].get('Every prediction time')}; E single: One record per ICU stay {P['E']['single_time_point'].get('One record per ICU stay')}; "
         f"A end-anchored: Selected relative to the end of the stay {P['A']['end_anchored'].get('Selected relative to the end of the stay')}; B repeated: every 1 h {P['B']['repeated'].get('every 1 h')}; F repeated: A fixed clock time {P['F']['repeated'].get('A fixed clock time', 0)}"),
        ('Stated purpose vs dataset (Results)', 'Fields (task.design_purpose); Task_values / Figure3_studies (A_risk, A_later, E_eval); Tasks (Design group)',
         "Purpose = the label at the start of each coded task.design_purpose value (early_prognosis, repeated_monitoring, placed_before_end), attached to the design group of the task(s) its unit label names (the label-matching rule of numbers621.groups_of; 'all tasks' = every design of the study). For each design, count studies with the purpose, and among them the studies counted in Figure 3A as selected by information after the prediction time and their Figure 3E evaluation-record categories ('Not stated' when no category). Studies whose report states no purpose are not counted.",
         "; ".join(f"{CN[d]}: early prognosis {N['purpose_alignment'][d]['early_prognosis']['studies']} (later-information selection {N['purpose_alignment'][d]['early_prognosis']['selected_by_later_information']}), monitoring {N['purpose_alignment'][d]['repeated_monitoring']['studies']} (every prediction time {N['purpose_alignment'][d]['repeated_monitoring']['evaluation_records'].get('Every prediction time', 0)}; not stated {N['purpose_alignment'][d]['repeated_monitoring']['evaluation_records'].get('Not stated', 0)})" for d in DES)),
        ('Table 1 (machine learning practices)', 'Table1_ML; Studies: Design groups',
         'For each practice column and table column (all studies, or studies whose Design groups contain the design): count rows with yes. Denominators 621, 374, 50, 73. The training-record note (47 of 73 end-anchored studies) = Figure3_studies E_train.',
         '; '.join(f"{r_['label']}: " + '/'.join(str(r_['n'][d_]) for d_ in ('all',) + DES) for s_ in json.load(open(os.path.join(GEN, 'table_ml621.json')))['sections'] for r_ in s_['rows']) + ' (all/start/within/end)'),
        ('Figure 5A and 5B (temporal design; machine learning development and evaluation)', 'TRIPOD_AI_reporting: Reported item, Field, Reporting status; Studies: Design groups',
         'Same rule as Supplementary Figure S4 (all TRIPOD+AI items), for the rows of Figure 5A and 5B (fig5_split621.py); rows sorted by the all-study share stated.',
         '; '.join(f"{t_[:3]} {l_}: " + '/'.join(str(v_[d_][0]) for d_ in ('all',) + DES) for t_, rr_ in json.load(open(os.path.join(GEN, 'fig5_split.json'))) for l_, _, _, v_ in rr_) + ' (stated: all/start/within/end)'),
        ('Figure 3 components behind the former Table 1 (minimum stay, training records, grid, filling)', 'Figure3_studies (components A_minstay, E_train, T1_grid, T1_fill and the Figure 3 components); Studies (Table 1 metric columns)',
         'Most common categories per design as in Figure 3; minimum stay = A_minstay; training records = E_train; grid and filling = T1_grid, T1_fill; metrics = Studies rows of the design with AUROC reported / AUPRC with the death rate / Calibration reported (Table 1) = yes.',
         f"start-anchored: 24 h after ICU admission {P['B']['single_time_point'].get('24 h after ICU admission')}, history 24 h {P['C']['single_time_point'].get('24 h')}, before hospital discharge {P['D']['single_time_point'].get('Before hospital discharge')}; "
         f"end-anchored training relative to end {P['E_train']['end_anchored'].get('Records selected relative to the end of the ICU stay')}; metrics {json.dumps({CN[k]: v for k, v in N['metrics_by_design'].items()})}"),
        ('Figure 2B structures; Supplementary Table S7', 'Tasks: Structure, Counted in Figure 2B, Study ID',
         'Classified tasks (Counted in Figure 2B = yes) by Structure; studies = distinct Study ID per Structure (a study with tasks of several structures counts once in each).',
         '; '.join(f"{k}: {v['tasks']} tasks ({v['studies']} studies)" for k, v in S7.items())),
        ('Figure 2 variants; Supplementary Table S7', 'Tasks: Variant, Study ID',
         'Classified tasks by the variant code at the start of Variant (blank for A1, C2); studies = distinct Study ID per variant. The variant is read from the extracted facts by the program rule in the Variant column definition; o = other specified, n = not stated; periodic sampling (B1-ii) and fixed-clock selection (C1-ii) were not identified.',
         '; '.join(f"{k}: {v[0]} tasks ({v[1]} studies)" for k, v in VAR_EXPECTED.items())),
        ('Figure 4A', 'AUROC_records: Analysis task (Figure 4 unit), AUROC used, Analysis task design (Figure 4A); study-level sensitivity: largest per Study ID and design',
         'Per study x task, the largest AUROC used over all its cells and families; median per Task design (tasks without a single classified design are left out).',
         '; '.join(f"{GN[d]} median {ab[d]['median']} ({ab[d]['n']} tasks)" for d in DES)),
        ('Figure 4B (ladder)', 'AUROC_records: Study ID, Cell ID, Algorithm family, AUROC used, Setting',
         'Level 1: in each cell with >=2 families, |difference| of every family pair; one value per study = median; reported value = median over studies. Levels 2/3: per study x family x setting, median of the family value over the study\'s cells; every pair of different studies with the same family; same setting = level 2, different = level 3; median of |difference|. CIs: study-cluster bootstrap (ladder621.py).',
         f"level 1 {L['1']['median']} ({L['1']['n']} studies); level 2 {L['2']['median']} ({L['2']['n']} pairs); level 3 {L['3']['median']} ({L['3']['n']} pairs); rows {N['ladder_rows_used']}; studies {N['auroc_comparison_studies']}; tasks {N['auroc_comparison_tasks']}"),
        ('Supplementary Table S5 (sensitivity analyses)', 'AUROC_records: as Figure 4B, plus Death definition (S5), Internal evaluation type (S5), Database (S5)',
         'Part A: level 2/3 pairs only between study-family-setting values built from cells with the same death definition (then also evaluation type, then also database); cells with a blank attribute are left out; level 1 as in Figure 4B. '
         'Part B (matched study set): level 1 from the cells meeting the restriction; S = studies with a level-1 value and at least one level-2 pair; keep level-2/3 pairs whose two studies are in S; level 1 from the studies left in level-2 pairs; level 2 minus level 1 = difference of the medians. CIs: study-cluster bootstrap (ladder621.py, paired=True).',
         '; '.join(f"part B {k}: level 2 minus level 1 {v['diff12']['est']} ({v['1']['n']} studies)" for k, v in N['ladder_sensitivity_paired'].items())),
        ('Figure 3E end-anchored; outcome-conditioned record selection', 'Figure3_studies (component E_eval, E_train, design End-anchored prediction)',
         'One evaluation-record category and at most one training-record category per end-anchored study, in the order: outcome-conditioned selection (outcome_conditioned.json), coders differ, number and placement of records (end_record_check.json).',
         'E_eval: ' + fmt({k: v for k, v in P['E']['end_anchored'].items() if v}) + '; E_train: ' + fmt({k: v for k, v in P['E_train']['end_anchored'].items() if v})),
        ('Trend in monitoring-oriented studies (Results)', 'Studies: Period, Design groups', 'Share of studies with a within-stay or end-anchored design group per period (to 2015, 2016-2020, 2021-2023, 2024-2026); Cochran-Armitage test with scores 1-4.',
         f"shares {N['period_trend']['shares']}; z {N['period_trend']['z']}; p {N['period_trend']['p']}"),
        ('Deep learning vs other', 'AUROC_records: Deep learning family', 'Per cell with a deep and a non-deep family: best deep minus best other; per study median; count studies with median > 0.',
         f"{N['deep_vs_other']['deep_higher']} of {N['deep_vs_other']['pairs']} studies"),
        ('Figure 4C', 'AUROC_pairs: External minus internal, Model change before external evaluation; AUROC_pair_keys', 'Median of the study values; by model-change category.',
         f"{pp['studies']} studies, median {pp['median_diff']}, IQR {pp['iqr'][0]} to {pp['iqr'][2]}, external lower in {pp['external_lower']}; " + '; '.join(f"{k}: n {v['n']}, median {v['median']}" for k, v in pp['by_update'].items())),
        ('Figure 5 (main design items, Results text)', 'Reporting', "Count rows with 'stated' (fit scope: 'every step on training data only', light bar 'at least one step on training data only'; calibration and comparison test: 'yes'; AUPRC: 'AUPRC with prevalence'). Denominator 621.",
         '; '.join(f"{REPLAB[k]}: {R[k].get('stated', R[k].get('yes', R[k].get('AUPRC with prevalence', R[k].get('every step on training data only'))))}" for k, _, _ in REP)),
        ('Supplementary Figure S4 (all TRIPOD+AI items)', 'TRIPOD_AI_reporting: Reported item, Field, Reporting status; Studies: Design groups',
         "For each Field (one bar row) and column (all studies, or studies whose Design groups contain the design): dark = rows with 'stated' or 'every step on training data only'; light = 'partly' or 'at least one step on training data only'; grey = 'not applicable'; hatched = the rest. Bar length = count / studies in the column.",
         '; '.join(f"{sb['label']} [{sb['field']}]: " + '/'.join(str(x) for x in _f5(N['tripod']['by_design']['all']['items'][sb['field']], sb['field'])) for it in N['tripod']['items'] for sb in it['subs']) + ' (all studies; dark/light/grey)')]
    sheets.append(('Reproduce', 'How each figure and table is recomputed from this workbook; expected values are those of the manuscript analysis (numbers621.json).',
                   [('Result', 'Figure or table'), ('Sheets and columns', 'Where the data are'), ('Rule', 'How to recompute'), ('Expected values', 'Numbers the rule reproduces')], [list(x) for x in repro]))
    if M.LINKAGE == 'v3':   # V3 (2026-12-20): the final extraction under rule v13, one row per evaluation and per linked AUROC row
        cols = [('Study ID', 'Study'), ('Task ID', 'Task'), ('Evaluation ID', 'Evaluation of the task (one per evaluated set of records)'), ('Evaluation', 'Evaluation as the report describes it'),
                ('Design', 'Design derived by the program from the extracted facts (Supplementary Table S9)'), ('Structure', 'Structure within the design'),
                ('Flags', 'Flags derived from the facts (end-dependent or post-prediction input, outcome-conditioned placement, truncation)'),
                ('Prediction time', 'Anchor and offset of the prediction time (S = start event, E = end event; hours)'), ('Time source', 'Where the prediction time comes from'),
                ('Records per stay', 'Records evaluated per stay'), ('History (h)', 'Hours of history of each record'), ('Evidence', 'Kind of evidence for the placement'),
                ('Open fields', 'Facts left unsettled after the last round (counted as not stated)'), ('Settled by', 'Agreement, program rule or author decision')]
        rows = [[e['study'], PID(e['study'], e['task']), PID(e['study'], e['evaluation_id']), e.get('evaluation_label') or '', str(e['design'] or ''), str(e['structure'] or ''), j(e['flags']),
                 ' '.join(str(x) for x in e['t_design']) if e.get('t_design') else '', e.get('t_source') or '', str(e.get('records_per_stay') or ''),
                 '' if e.get('history') is None else str(e['history']), e.get('evidence') or '', j(e.get('open_fields') or []), e.get('source') or '']
                for e in map(json.loads, open(os.path.join(V3DIR, 'evaluations_v3.jsonl')))]
        sheets.append(('V3_evaluations', 'Final extraction (rule v13, data version V3): one row per evaluation of every evaluated task. Task designs in Tasks come from these rows.', cols, rows))
        cols = [('Study ID', 'Study'), ('Row', 'Performance row ID'), ('Label', 'Task label of the row as coded'), ('Model', 'Model'), ('AUROC', 'Printed AUROC'),
                ('Location', 'Table cell or paragraph of the transcribed report'), ('Scope', 'one_task / several_tasks / study_wide / not linked'), ('Tasks', 'Tasks the row belongs to (Task IDs as in Task_entries; one exception: 5 rows of FT0928 are linked to FT0928-T01, a task entry of the first coding left open in the final extraction, where the evaluated task of the report is FT0928-NEW1; Figure 4 does not attribute these rows to a task)'),
                ('Design', 'Design of the linked task(s)'), ('Sensitivity variant', 'yes when the row belongs to a sensitivity analysis of a task'),
                ('Earlier design (V1)', 'Design the row had in the earlier extraction (data version V1, before the final extraction); kept for audit'), ('Design changed', 'yes when the final design differs from the earlier one')]
        rows = [[r['study'], r['row'], r['label'], r['model'], r['auroc'], r['location'], r['scope'], j(PID(r['study'], x) for x in r['tasks']), (j(r['design']) if isinstance(r['design'], list) else r['design'] or ''), yn(r['variant']),
                 (j(r['v1_design']) if isinstance(r['v1_design'], list) else r['v1_design'] or ''), yn(r['design_changed_from_v1'])] for r in map(json.loads, open(os.path.join(V3DIR, 'auroc_v3.jsonl')))]
        sheets.append(('V3_AUROC_linkage', 'Every coded AUROC row with its V3 task linkage; Figure 4 uses the internal rows in AUROC_records.', cols, rows))
        # v36: every task entry of the final extraction with its status (1,498 = 1,460 evaluated + 33 sensitivity variants + 5 not evaluated)
        tclass = {r['tid']: r for r in task_rows}
        cols = [('Study ID', 'Study'), ('Original task ID', 'Task entry of the final extraction (same ID form as Tasks and V3_evaluations)'),
                ('Final task ID', 'Task ID in Tasks under which the entry is counted (the entry itself for evaluated tasks); blank for entries not counted as analysis tasks'),
                ('Entry status', "evaluated (in Tasks, counted among the 1,460 evaluated tasks) / sensitivity analysis (31: a sensitivity analysis of another task in the same report, FT0686; not a task of its own) / standalone comparator (2: ROC of a single score used as a comparator, SAPS and RDW, FT0726; not an ML task) / not evaluated (5: in Tasks with Task class = not evaluated). Entries of the last three kinds are counted nowhere"),
                ('Note', "For sensitivity analyses and standalone comparators: the extraction note with its report location. The extraction did not record which task of the report a sensitivity analysis belongs to, so no representative task is given")]
        rows = []
        for t in map(json.loads, open(os.path.join(V3DIR, 'tasks_v3.jsonl'))):
            if t['status'] != 'evaluated': continue
            tid = PID(t['study'], t['task'])
            if t['variant']: rows.append([t['study'], tid, '', 'standalone comparator' if 'standalone comparator' in t['variant'] else 'sensitivity analysis', t['variant']]); continue
            r = tclass[tid]; rows.append([t['study'], tid, tid if r['tclass'] == 'evaluated' else '', r['tclass'], ''])
        assert collections.Counter(r[3] for r in rows) == {'evaluated': 1460, 'sensitivity analysis': 31, 'standalone comparator': 2, 'not evaluated': 5}, collections.Counter(r[3] for r in rows)
        sheets.append(('Task_entries', 'Every task entry of the final extraction (1,498): 1,460 evaluated tasks, 31 sensitivity analyses, 2 standalone comparator entries and 5 entries not evaluated.', cols, rows))
    return sheets, N


def write(sheets):
    import openpyxl
    from openpyxl.styles import Font, Alignment
    from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
    def clean(v):   # Excel holds at most 32,767 characters per cell; longer cells are cut and marked
        if not isinstance(v, str): return v
        v = ILLEGAL_CHARACTERS_RE.sub('', v)
        return v if len(v) <= 32000 else v[:31900] + ' ... [cut at the Excel cell limit; full value in the coding data]'
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Columns'
    ws.append(['Additional File 1. Coded data of the review (621 included studies)']); ws['A1'].font = Font(bold=True)
    ws.append(['Every value follows the coding rules of the codebook (Supplementary Table) and the analysis rules given in the sheet Reproduce. Study ID = full-text report ID (FT####).'])
    ws.append([]); ws.append(['Sheet', 'Column', 'Definition'])
    for c in ws[4]: c.font = Font(bold=True)
    for name, desc, cols, rows in sheets:
        ws.append([name, '(sheet)', desc + f' Rows: {len(rows)}.'])
        for c, dfn in cols: ws.append([name, c, dfn])
    ws.column_dimensions['A'].width = 20; ws.column_dimensions['B'].width = 40; ws.column_dimensions['C'].width = 120
    for name, desc, cols, rows in sheets:
        w = wb.create_sheet(name); w.append([c for c, _ in cols])
        for c in w[1]: c.font = Font(bold=True); c.alignment = Alignment(wrap_text=True, vertical='top')
        for r in rows:
            assert len(r) == len(cols), (name, len(r), len(cols)); w.append([clean(v) for v in r])
        w.freeze_panes = 'B2' if name not in ('Reproduce', 'PRISMA_flow') else 'A2'
        if rows: w.auto_filter.ref = w.dimensions
        for i, (c, _) in enumerate(cols, 1):
            L = max([len(str(c))] + [len(str(r[i - 1])) for r in rows[:300] if r[i - 1] is not None])
            w.column_dimensions[openpyxl.utils.get_column_letter(i)].width = max(10, min(60, L + 2))
        if name == 'Reproduce':
            for col in 'BCD': w.column_dimensions[col].width = 70
            for row in w.iter_rows(min_row=2):
                for c in row: c.alignment = Alignment(wrap_text=True, vertical='top')
    wb.save(OUT)


def verify():
    """Recompute key numbers from the saved workbook alone and compare with numbers621.json."""
    import openpyxl
    wb = openpyxl.load_workbook(OUT, read_only=True)
    sh = lambda n: (lambda rs: [dict(zip(rs[0], r)) for r in rs[1:]])(list(wb[n].iter_rows(values_only=True)))
    N = json.load(open(os.path.join(GEN, 'numbers621.json'))); out = []; TABLE1F = os.path.join(GEN, 'table_ml621.json')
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
    chk('Fulltext_exclusions rows', len(sh('Fulltext_exclusions')), json.load(open(os.path.join(GEN, 'flow621.json')))['ft_excluded'])
    chk('Exclusion reasons', dict(collections.Counter(r['Reason (Figure 1)'] for r in sh('Fulltext_exclusions'))), json.load(open(os.path.join(GEN, 'flow621.json')))['ft_excluded_codes'])
    chk('Not_retrieved rows', len(sh('Not_retrieved')), 72)
    chk('Set_aside rows', dict(collections.Counter(r['Stage'] for r in sh('Set_aside_records'))), {'No abstract, set aside': 19, 'Removed before retrieval': 37})
    for name, got, exp, ok in out: print('OK  ' if ok else 'FAIL', name, '|', str(got)[:160], '|', '' if ok else str(exp)[:160])
    print('rows:', {w.title: w.max_row - 1 for w in wb.worksheets})
    return all(o[3] for o in out)


if __name__ == '__main__':
    if '--verify' not in sys.argv:
        sheets, N = build(); write(sheets); print('written', OUT)
    print('ALL MATCH' if verify() else 'MISMATCH')
