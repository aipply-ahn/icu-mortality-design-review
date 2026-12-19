"""Comparison stage of the v13 validation (v13_validate.py compare STEP). No model calls.

Reference per evaluation: the two audit references agree on every key fact (v13_validate.KEYS) -> that record; else the two
reconcile answers agree -> that record; else the task is open (author). Task status and label assignments the same way
(audit references; a label still different after the audit is open).
Reported (results_step<STEP>.json, report_step<STEP>.md in coding_v1/v13_validation):
  A mechanical checks of every extraction and reference: schema validity (accepted answers and first attempts), quotes found
    at their location, program reproducibility (derive twice and after a JSON round trip; classifier and schema test suites);
  B extraction accuracy per model against the reference: task status, record set, every key fact, design; error types listed
    by the verifiers (fact extraction errors);
  C design by code from the reference vs the earlier coding (V1 before AI resolution), with the reason of each difference
    to be read (rule change v11 -> v13 or an error);
  D step 4: the 68 trial cases, item labels derived from the reference vs earlier coded value, v12 trial answers and the
    author decisions (author_decisions_20261214.json);
  E linkage: label and AUROC-row assignment of the reference vs the pipeline (V0 and V1 task matching), design attached to
    each AUROC row by the pipeline vs the design of the row's reference task (data linkage errors).
Usage: python -I v13_validate.py compare STEP   |   (internal) python -I v13_compare.py links FT...  (env NUMBERS621_LINKAGE)"""
import collections, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))


# ================================================================== pipeline links (run in a subprocess per linkage version)
def links(fs):
    os.environ['NUMBERS621_NO_RESOLVE'] = '1'; os.environ.setdefault('CODING_ITEMS', 'v2'); sys.path.insert(0, HERE)
    import numbers621 as M, ladder621 as L
    out = dict(linkage=M.LINKAGE, rows={}, labels={})
    def tids(f, unit):
        if M.LINKAGE == 'v1': return [x['tid'] for x in M.best_tasks(f, unit)]
        u = M.toks(unit); C = [x for x in M.ALLT[f] if x['design']]
        if len(C) == 1: return [C[0]['tid']]
        sc = [(len(u & M.toks(x['tu'])) / (len(u | M.toks(x['tu'])) or 1), x['tid']) for x in C]
        m = max([j for j, _ in sc] or [0]); return [t for j, t in sc if j == m and j > 0]
    for i, x, fam, v in L.rows_ok():
        f = x['paper_id']
        if f in fs: out['rows'][str(i)] = dict(study=f, design=M.task_design(f, x['task']), tids=tids(f, x['task']), task=x['task'])
    for o in M.A:
        f = o['paper_id']
        if f not in fs: continue
        for t in (o.get('task_values') or []) + (o.get('values') or []):
            u = (t.get('unit') or '').strip()
            if u and (f, u) not in out['labels']:
                why = M.link_v1(f, u)[1] if M.LINKAGE == 'v1' else None
                out['labels'][(f, u)] = dict(study=f, label=u, groups=M.groups_of(f, u), tids=tids(f, u), reason=why)
    out['labels'] = list(out['labels'].values())
    print(json.dumps(out))


def pipeline(fs, linkage):
    env = dict(os.environ, NUMBERS621_LINKAGE=linkage, NUMBERS621_NO_RESOLVE='1', CODING_ITEMS='v2')
    p = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'v13_compare.py'), 'links', *fs], capture_output=True, text=True, env=env)
    line = [l for l in p.stdout.splitlines() if l.startswith('{')]
    if not line: raise SystemExit(p.stderr[-2000:])
    return json.loads(line[-1])


# ================================================================== helpers
NEWD = {'single_time_point': 'Start-anchored', 'repeated': 'Within-stay', 'end_anchored': 'End-anchored'}


def g(x): return ('%g' % x) if isinstance(x, (int, float)) else str(x)


def earlier_design(M, f, tid):
    """Earlier coding (V1, before AI resolution): new design name, 'Unclassified (missing)' / 'Other structure' / 'coders differ'."""
    T = {x['tid']: x for x in M.ALLT[f]}
    tv = (M.BY[f].get('task.design') or {}).get('task_values') or []
    i = int(tid.split('-T')[1]) - 1
    v = tv[i]['value'] if i < len(tv) else ''
    if T[tid]['design']: return NEWD[T[tid]['design']], v
    lv = v.lower()
    if 'differ' in lv: return 'coders differ', v
    if 'other structure' in lv: return 'Other structure', v
    if 'not counted' in lv or 'not evaluated' in lv or 'no result' in lv: return 'Not an evaluated task', v
    return 'Unclassified (missing)', v


def item_label(item, catset, rec, d):
    """Figure label of an item derived from one reference record (mechanical; no reading)."""
    f3 = rec['F03']; t = d['prediction_time']; st = d['structure']
    if catset == 'ptime_single':
        if f3['operation'] in ('periodic_update', 'event_update', 'random_sampling') or (rec['F04']['reported_prediction_time'] or {}).get('kind') == 'range':
            return 'Several times or a range'
        if t is None: return 'Not stated'
        if t[0] != 'S' or rec['F01']['kind'] not in ('icu_admission',): return 'Another time origin'
        return 'At ICU admission' if t[1] == 0 else f'{g(t[1])} h after ICU admission'
    if catset == 'end':
        if d['k_range']: return 'Another stated placement'
        if t is None or t[0] != 'T': return 'Not stated' if t is None else 'Another stated placement'
        return 'At the end of the ICU stay (0 h)' if t[1] == 0 else f'{g(-t[1])} h before the end of the ICU stay'
    if catset == 'hist':
        W = rec['F05_F06']
        if not W: return 'Not stated'
        w = next((x for x in W if x['task_level']), W[0])
        if w['end']['anchor'] == 'S' and (w['end']['offset_hours'] or 0) <= 0 and w['start']['anchor'] == 'S' and (w['start']['offset_hours'] or 0) < 0:
            return 'Data from before ICU admission'
        L = d['task_level_history'] if d['task_level_history'] is not None else (d['windows'][0]['L'] if len(d['windows']) == 1 else None)
        if L is not None: return f'{g(L)} h'
        if w['start']['anchor'] == 'S' and w['end']['anchor'] in ('t', 'T'): return 'Everything since ICU admission'
        return 'Another stated history'
    if catset == 'risk':
        li = d['selection_later_information']
        if any(x['later_information'] == 'yes' for x in li): return 'Selected by information after the prediction time'
        if d['design'] == 'End-anchored': return 'Selected relative to the end of the stay'
        if any(x['quantity'] == 'alive_at_t' or (x['quantity'] in ('icu_los', 'hospital_los') and x['later_information'] == 'no') for x in li):
            return 'Alive and in the ICU at the prediction time'
        if any(x['later_information'] == 'unclear' for x in li): return 'unclear (eligibility vs prediction time)'
        return 'Not stated' if not li else 'Another rule'
    if catset == 'later':
        y = [x for x in d['selection_later_information'] if x['later_information'] == 'yes']
        if y: return 'Selected by information after the prediction time'
        if any(x['later_information'] == 'unclear' for x in d['selection_later_information']): return 'unclear (eligibility vs prediction time)'
        return 'No selection by later information'
    if catset in ('evalrec', 'er_eval'):
        k = rec['F08b']['kind']; agg = rec['F09']['kind']
        if k == 'unknown': return 'Not stated'
        if agg not in ('none', 'not_reported'): return 'One summary per patient'
        if k == 'end_relative_last' or (k == 'all' and f3['anchor'] == 'T' and f3['operation'] in ('fixed_offset', 'fixed_clock')): return 'Only the record before the end of the stay'
        if k == 'end_relative_range': return 'Several records placed before the end of the stay'
        if k == 'start_landmark': return 'One record per ICU stay' if catset == 'evalrec' else 'Another stated selection'
        if k == 'all' and f3['operation'] in ('periodic_update', 'event_update'): return 'Every prediction time'
        if k == 'all': return 'One record per ICU stay' if catset == 'evalrec' else 'One record per ICU stay, placement not stated'
        if k in ('subset_random', 'subset_regular'): return 'Selected prediction times'
        if k == 'coverage_not_stated': return 'Not stated'
        return 'Another stated selection'
    if catset in ('train', 'er_train'):
        k = rec['F08a']['kind']
        if k in ('end_relative_last', 'end_relative_range'): return 'Records selected relative to the end of the ICU stay'
        return 'Not selected relative to the end of the ICU stay' if catset == 'train' else 'Records placed otherwise or not stated'
    if catset == 'clock':
        op, an = f3['operation'], f3['anchor']
        if op == 'fixed_clock': return 'A fixed clock time'
        if an == 'T': return 'The end of the ICU stay'
        if op in ('periodic_update', 'event_update'): return 'Every available time point'
        if op == 'not_reported': return 'Not stated'
        if an == 'S': return 'ICU admission'
        return 'Another stated anchor'
    if catset == 'postinfo':
        p = d['post_prediction_input']
        if any(x['post_prediction'] == 'yes' for x in p['inputs']) or p['processing']: return 'post-prediction input present'
        if any(x['post_prediction'] == 'unclear' for x in p['inputs']): return 'post-prediction input unclear'
        return 'no post-prediction input'
    if catset == 'window':
        if st == 'whole stay': return 'whole_stay'
        if any(w['start']['anchor'] == 'T' or w['end']['anchor'] == 'T' for w in rec['F05_F06']) or d['design'] == 'End-anchored': return 'end_relative_window'
        if d['design'] == 'Within-stay': return 'repeated'
        if d['design'] == 'Start-anchored': return 'admission_fixed_window'
        return 'not_stated'
    if catset == 'design':
        return d['design'] + (f' / {st}' if st else '')
    return None


def nl(s):
    s = (s or '').strip().lower().rstrip('.')
    s = {'not_stated': 'unclassified (missing)', 'not stated / none': 'not stated', 'no': 'no selection by later information', 'none': 'not stated'}.get(s, s)
    s = re.sub(r'^not stated.*', 'not stated', s)
    return re.sub(r'\s+', ' ', s)


# ================================================================== main
OPENV = '<open>'
DESIGN_LEVEL = ('design', 'structure', 'flags', 't', 'k', 'k_range', 'history')


def carried(Q):
    """{study: (step, reference, open tasks, open fields)} of the studies of steps 4 and 5 (results_step4/5.json, as settled
    by the AI stages and the author reading of that step)."""
    out = {}
    for st in ('4', '5'):
        fn = os.path.join(Q.OUT, f'results_step{st}.json')
        if not os.path.exists(fn): continue
        R = json.load(open(fn))
        for f, v in R['reference'].items():
            recs = {}
            for k, x in v['records'].items():
                t, n = k.rsplit('#', 1); recs[t, int(n)] = dict(record=x['record'], alt=x['alt'], keys=x['keys'], source=f'step {st}: ' + x['source'])
            lab = lambda x: x if not x else ('open',) + tuple(lab(y) for y in x[1:]) if x[0] == 'open' else (x[0], tuple(x[1]))
            labs = {l: lab(x) for l, x in v['labels'].items()}
            out[f] = (st, dict(records=recs, status=v['status'], labels=labs, new=v['new']), R['open'].get(f, []), R.get('field_open', {}).get(f, []))
    return out


def main(step):
    import v13_validate as Q
    M, D, SD = Q.M, Q.D, Q.SD
    fs = Q.studies(step)
    E, A, R = Q.latest('extract', set(fs)), Q.latest('audit', set(fs)), Q.latest('reconcile', set(fs))
    calls = [json.loads(l) for l in open(Q.CALLS)] if os.path.exists(Q.CALLS) else []
    res = dict(step=step, studies=len(fs), models=Q.MODELS, per_study={})
    chk = collections.Counter(); first = collections.Counter()
    for c in calls:
        if c['paper_id'] in fs: first[(c['stage'], c['assessor'], 'ok' if c['ok'] else 'fail', c['attempt'])] += 1

    # ---------- reference (per key fact: audit agreement, else reconcile agreement, else open)
    REF, OPEN, FOPEN = {}, collections.defaultdict(list), collections.defaultdict(list)
    import v13_author as AU
    AUTO_ALIAS = {}
    for f in fs:
        if (f, 'claude') not in A or (f, 'codex') not in A: OPEN[f].append('audit missing'); continue
        ra, rb = A[f, 'claude'], A[f, 'codex']
        # from step 7 on, Sol's NEW task IDs are aligned with Opus's by label co-assignment (v13_author.align); steps 4-5 as run
        am = AU.align(Q.lab_map(ra), Q.lab_map(rb)) if step not in ('4', '5') else {}
        if am: AUTO_ALIAS[f] = {'codex': am}
        ea = Q.by_eval(Q.check_records(f, ra['reference_records'])[0]); eb = Q.by_eval(AU.remap(Q.check_records(f, rb['reference_records'])[0], am))
        rc = (R.get((f, 'claude')), R.get((f, 'codex')))
        xa = Q.by_eval(Q.check_records(f, rc[0]['records'])[0]) if all(rc) else {}
        xb = Q.by_eval(AU.remap(Q.check_records(f, rc[1]['records'])[0], am)) if all(rc) else {}
        rtasks = {k[0] for k in xa} | {k[0] for k in xb}   # tasks sent to reconcile: their records come from the reconcile answers
        rec, open_t = {}, set()
        for k in sorted(set(ea) | set(eb) | set(xa) | set(xb)):
            if k[0] in rtasks:
                if not (k in xa and k in xb): open_t.add(k[0]); continue
                ka, kb = Q.key(xa[k]), Q.key(xb[k]); ra_, rb_ = xa[k], xb[k]
                # a non-design-level key the two audits agreed on stays settled even if the reconcile answers drift
                pa = Q.key(ea[k]) if k in ea else None; pb = Q.key(eb[k]) if k in eb else None
                keys = {c: (ka[c] if ka[c] == kb[c] else (pa[c] if pa and pb and pa[c] == pb[c] and c not in DESIGN_LEVEL else OPENV)) for c in Q.KEYS}
                src = 'reconcile'
            else:
                if not (k in ea and k in eb): open_t.add(k[0]); continue
                ka, kb = Q.key(ea[k]), Q.key(eb[k]); ra_, rb_ = ea[k], eb[k]
                keys = {c: (ka[c] if ka[c] == kb[c] else OPENV) for c in Q.KEYS}; src = 'audit'
            if any(keys[c] == OPENV for c in DESIGN_LEVEL): open_t.add(k[0])
            for c in Q.KEYS:
                if keys[c] == OPENV and c not in DESIGN_LEVEL: FOPEN[f].append(dict(task=k[0], n=k[1], field=c, a=ka[c], b=kb[c]))
            rec[k] = dict(record=ra_, alt=rb_, keys=keys, source=src + (' agreement' if all(v != OPENV for v in keys.values()) else ' (some fields open)'))
        for t in sorted(open_t):
            OPEN[f].append(t)
            for k in [k for k in rec if k[0] == t]: del rec[k]
        sa = {t['task_id']: t['status'] for t in ra['reference_task_review']}; sb = {am.get(t['task_id'], t['task_id']): t['status'] for t in rb['reference_task_review']}
        status = {t: (sa[t] if sa.get(t) == sb.get(t) else 'open') for t in set(sa) | set(sb)}
        for t, s in status.items():
            if s == 'open' and t not in OPEN[f]: OPEN[f].append(t + ' (status)')
        la, lb = Q.lab_map(ra), AU.remap_labels(Q.lab_map(rb), am)
        labs = {l: (la[l] if la.get(l) == lb.get(l) else ('open', la.get(l), lb.get(l))) for l in set(la) | set(lb)}
        REF[f] = dict(records=rec, status=status, labels=labs, new=[t['task_id'] for t in ra['reference_new_tasks'] if t['task_id'] in {x['task_id'] for x in rb['reference_new_tasks']}])

    # ---------- AI adjudication (both models chose the same candidate) settles the item
    import v13_adjudicate as AJ
    AOK, AREST = AJ.settled(step); adj = collections.Counter()
    import v13_exchange as XC                      # stage 5 (from step 7): exchange of the adjudication reasons
    XOK = XC.settled(step)
    for i, d in XOK.items():
        if i not in AOK: AOK[i] = d; AREST.pop(i, None); adj['exchange'] += 1
    RC = R
    for i, d in AOK.items():
        parts = i.split('|'); f = parts[0]
        if f not in REF: continue
        w = d['model']; ref = REF[f]
        if len(parts) == 2 and parts[1].startswith(('R', 'L')) and parts[1] in ref['labels']:
            v = Q.lab_map(A[f, w]).get(parts[1]); ref['labels'][parts[1]] = v; adj['label'] += 1
        elif len(parts) == 3 and parts[2] == 'status':
            t = parts[1]; ref['status'][t] = {x['task_id']: x['status'] for x in A[f, w]['reference_task_review']}.get(t, 'open')
            OPEN[f] = [x for x in OPEN[f] if x != t + ' (status)']; adj['status'] += 1
        elif len(parts) == 3:
            t, n = parts[1].rsplit('#', 1); c = parts[2]; k = (t, int(n))
            if k in ref['records']:
                cand, _ = AJ.candidates(f, t, A, RC); recs = Q.by_eval(cand[w])
                if k in recs: ref['records'][k]['keys'][c] = Q.key(recs[k])[c]; adj['field'] += 1
                FOPEN[f] = [x for x in FOPEN[f] if not (x['task'] == t and x['n'] == int(n) and x['field'] == c)]
        else:
            t = parts[1]; cand, _ = AJ.candidates(f, t, A, RC)
            for k, x in Q.by_eval(cand[w]).items():
                ref['records'][k] = dict(record=x, alt=x, keys=Q.key(x), source='AI adjudication')
            OPEN[f] = [x for x in OPEN[f] if x != t]; FOPEN[f] = [x for x in FOPEN[f] if x['task'] != t]; adj['task'] += 1
    # ---------- program settlement of open tasks whose facts agree (v13_program, author instruction 2026-12-17)
    import v13_program as PG
    import v13_author as AU
    S45 = set(carried(Q)) if step not in ('4', '5') else set()
    DECIDED = {k for k, d in AU.load(Q, step).items() if d.get('choice') is not None}
    PN, PLOG, IDN = PG.settle(Q, AJ, REF, OPEN, FOPEN, A, RC, DECIDED, skip=S45)
    FN, FLOG = PG.settle_fields(REF, FOPEN, DECIDED, skip=S45); PN.update(FN)
    # ---------- author decisions (author_step<STEP>.json) settle what the AI stages left; held items stay open
    AUN, AUHELD = AU.apply(Q, AJ, step, REF, OPEN, FOPEN, A, RC)
    VARIANTS = AU.variants(Q, step)                      # AU is rebound to the v12 decisions in section D of step 4
    for f in list(IDN):
        IDN[f] = [x for x in IDN[f] if not {f"{f}|{x['task']}", f"{f}|{x['task']}|evaluations"} & DECIDED]
        if not IDN[f]: del IDN[f]
    ALIAS = {**AUTO_ALIAS, **AU.aliases(Q, step)}
    # ---------- from step 7 on: studies of steps 4-5 keep the reference settled there (AI stages + author reading);
    # their open items stay those of results_step4/5.json, and their aliases are those of author_step4/5.json
    CARRIED = carried(Q) if step not in ('4', '5') else {}
    for f, (st, rf, op, fo) in CARRIED.items():
        if f not in fs: continue
        REF[f] = rf; OPEN[f] = list(op); FOPEN[f] = list(fo)
        if f in AU.variants(Q, st): VARIANTS[f] = AU.variants(Q, st)[f]
        for w, m in AU.aliases(Q, st).get(f, {}).items(): ALIAS.setdefault(f, {}).setdefault(w, {}).update(m)
    PN['P4 all_tasks labels'] = PG.all_tasks(REF)
    for f in list(OPEN):
        if not OPEN[f]: del OPEN[f]

    # ---------- A mechanical checks
    mech = collections.Counter(); quote = collections.Counter(); repro = collections.Counter(); qbad = []
    for (f, w), r in list(E.items()) + [((f, 'audit_' + w), x) for (f, w), x in A.items()]:
        recs = r.get('records') if 'records' in r else r.get('reference_records')
        cl, probs = Q.check_records(f, recs)
        for x in cl:
            mech[(w, 'records')] += 1
            if SD.validate(x): mech[(w, 'schema invalid')] += 1
            d1 = SD.derive(x); d2 = SD.derive(json.loads(json.dumps(x)))
            repro['same' if json.dumps(d1, sort_keys=True, default=str) == json.dumps(d2, sort_keys=True, default=str) else 'different'] += 1
            for ev in x['F13']:
                s = Q.quote_status(Q.render(f), ev['location_id'], ev['quote']); quote[(w, s)] += 1
                if s != 'ok': qbad.append(dict(study=f, who=w, task=x['task_id'], location=ev['location_id'], status=s, quote=ev['quote'][:200]))
    tests = {}
    for t in ('test_schema_v13.py', 'design_rules_v12.py'):
        p = subprocess.run([sys.executable, '-I', os.path.join(HERE, t)] + (['test'] if t == 'design_rules_v12.py' else []), capture_output=True, text=True, cwd=HERE)
        tests[t] = dict(exit=p.returncode, tail=(p.stdout + p.stderr).strip().splitlines()[-3:])

    # ---------- B extraction accuracy per model vs reference
    acc = collections.defaultdict(collections.Counter); ex_rows = []
    for f in fs:
        if f not in REF: continue
        ref = REF[f]
        for w in Q.MODELS:
            if (f, w) not in E: continue
            r = E[f, w]; cl, _ = Q.check_records(f, r['records']); am = ALIAS.get(f, {}).get(w); ev = Q.by_eval(AU.remap(cl, am))
            st = {t['task_id']: t['status'] for t in r['task_review']}
            for t, s in ref['status'].items():
                if s == 'open': continue
                acc[w]['task status n'] += 1; acc[w]['task status correct'] += st.get(t) == s
            for k, x in ref['records'].items():
                acc[w]['evaluations n'] += 1
                if k not in ev: acc[w]['evaluation missing'] += 1; ex_rows.append(dict(study=f, model=w, task=k[0], n=k[1], missing=True)); continue
                kr, km = x['keys'], Q.key(ev[k])
                settled = [c for c in Q.KEYS if kr[c] != OPENV]
                bad = [c for c in settled if kr[c] != km[c]]
                for c in settled: acc[w][f'key {c} n'] += 1; acc[w][f'key {c} correct'] += c not in bad
                if len(settled) == len(Q.KEYS): acc[w]['all key facts n'] += 1; acc[w]['all key facts correct'] += not bad
                acc[w]['design+structure correct'] += not (set(bad) & set(Q.DESIGN_KEYS))
                acc[w]['design-level facts correct'] += not (set(bad) & set(DESIGN_LEVEL))
                acc[w]['design correct'] += 'design' not in bad
                if bad: ex_rows.append(dict(study=f, model=w, task=k[0], n=k[1], wrong=bad, ref={c: kr[c] for c in bad}, got={c: km[c] for c in bad}))
            extra = [k for k in ev if k not in ref['records'] and k[0] not in OPEN.get(f, [])]
            acc[w]['extra evaluations'] += len(extra)
            lm = AU.remap_labels(Q.lab_map(r), am)
            for l, v in ref['labels'].items():
                if v and v[0] == 'open': continue
                acc[w]['labels n'] += 1; acc[w]['labels correct'] += lm.get(l) == v or (v[0] == 'all_tasks' and (lm.get(l) or ('',))[0] == 'all_tasks')
    # verifier-listed error types (by the model whose extraction is wrong)
    etypes = collections.defaultdict(collections.Counter); elist = []
    for f in fs:
        if (f, 'claude') not in A or (f, 'codex') not in A: continue
        a, b = Q._order(f); who = {'X': a, 'Y': b}; seen = collections.defaultdict(set)
        for aud in ('claude', 'codex'):
            for e in A[f, aud]['errors']:
                k = (who[e['reader']], e['task_id'], e['field'], e['error_type']); seen[k].add(aud)
                elist.append(dict(study=f, auditor=aud, reader_model=who[e['reader']], **{x: e[x] for x in ('task_id', 'evaluation_id', 'field', 'error_type', 'reader_value', 'correct_value', 'location_id', 'note')}))
        for (m, t, fld, et), aud in seen.items():
            etypes[m][(et, 'both verifiers' if len(aud) == 2 else 'one verifier')] += 1

    # ---------- C design from reference vs earlier coding
    des_rows = []; des_cmp = collections.Counter()
    for f in fs:
        if f not in REF: continue
        for k, x in sorted(REF[f]['records'].items()):
            d = SD.derive(x['record']); tid = k[0]
            if tid.startswith('NEW'): old, ov = 'not in earlier coding', ''
            else: old, ov = earlier_design(M, f, tid)
            new = d['design']
            same = old == new
            des_cmp[('same' if same else f'{old} -> {new}')] += 1
            des_rows.append(dict(study=f, title=D.title(f), task=tid, n=k[1], earlier=old, earlier_value=ov[:400], reference=new, structure=d['structure'],
                                 flags=d['flags'], source=x['source'], same=same))
        for t, s in REF[f]['status'].items():
            if s not in ('evaluated', 'open') and not t.startswith('NEW'):
                old, ov = earlier_design(M, f, t)
                des_rows.append(dict(study=f, title=D.title(f), task=t, n=0, earlier=old, earlier_value=ov[:400], reference='not evaluated: ' + s, structure=None, flags=[],
                                     source='task review', same=old == 'Not an evaluated task'))
                des_cmp[('same' if old == 'Not an evaluated task' else f'{old} -> not evaluated ({s})')] += 1

    # ---------- D step-4 cases
    cases = []
    if step == '4':
        TR = json.load(open(os.path.join(M.CV, 'v12_trial', 'results.json')))['cases']
        AU = json.load(open(os.path.join(M.CV, 'v12_trial', 'author_decisions_20261214.json')))['decisions']
        for c in TR:
            f = c['paper_id']; cat = D.catset(dict(kind=c['kind'], item=c['item'], design=c['design'] if c['design'] not in ('None', '') else None,
                                                    k='evaluation' if c['item'] == 'task.evaluation_records' else 'training'))
            if f not in REF: cases.append(dict(case_id=c['case_id'], study=f, status='no reference')); continue
            if c['kind'] in ('design', 'postinfo', 'window') and c['unit']:
                T = [t for t in Q.tasks(f) if t['label'] == c['unit'].split(' | ')[0].strip()] or [t for t in Q.tasks(f) if t['label'] in c['unit']]
                tids = [t['task_id'] for t in T]
            else:
                tids = [x['tid'] for x in M.ALLT[f] if x['design'] == c['design']] or [x['tid'] for x in M.ALLT[f]]
            labs, opened = {}, []
            for k, x in REF[f]['records'].items():
                if k[0] in tids:
                    la_ = item_label(c['item'], cat, x['record'], SD.derive(x['record'])); lb_ = item_label(c['item'], cat, x['alt'], SD.derive(x['alt']))
                    labs[f'{k[0]}#{k[1]}'] = la_ if la_ == lb_ else OPENV
            opened = [t for t in tids if t in OPEN.get(f, [])]
            per_model = {}
            for w in Q.MODELS:
                if (f, w) not in E: continue
                cl, _ = Q.check_records(f, E[f, w]['records']); per_model[w] = sorted({item_label(c['item'], cat, r, SD.derive(r)) for r in cl if r['task_id'] in tids})
            v12 = {v['model']: v['decision'] for v in c['v12']}
            au = AU.get(c['case_id'], {}).get('decision')
            refset = sorted(set(labs.values()) - {OPENV}); label_open = OPENV in labs.values()
            cmp_ = lambda s: None if s is None else any(nl(s) == nl(x) or nl(s) in nl(x) for x in refset)
            cases.append(dict(case_id=c['case_id'], study=f, title=c['title'], kind=c['kind'], item=c['item'], design_group=c['design'], unit=c['unit'],
                              earlier_value=c['value'][:300], v12_status=c['status'], v12=v12, author=au, reference=refset, reference_by_eval=labs, open_tasks=opened, label_open=label_open,
                              models_agree_before_audit=(len(per_model) == 2 and per_model['claude'] == per_model['codex']), extraction=per_model,
                              matches_author=cmp_(au), matches_v12={m: cmp_(v) for m, v in v12.items()}))

    # ---------- E linkage
    P0, P1 = pipeline(fs, 'v0'), pipeline(fs, 'v1')
    link = collections.Counter(); link_rows = []
    lab_by = {(l['study'], l['label']): l for l in P1['labels']}; lab0 = {(l['study'], l['label']): l for l in P0['labels']}
    for f in fs:
        if f not in REF: continue
        L = {l['label_id']: l for l in Q.labels(f)}
        des_of = {}
        for k, x in REF[f]['records'].items(): des_of.setdefault(k[0], set()).add(SD.derive(x['record'])['design'])
        for lid, v in REF[f]['labels'].items():
            l = L.get(lid)
            if not l: continue
            if v and v[0] == 'open': link['label open (author)'] += 1; continue
            scope, rt = v
            rdes = sorted({d for t in rt for d in des_of.get(t, {'(task not evaluated or open)'})})
            if l['kind'] == 'AUROC row':
                p1, p0 = P1['rows'].get(lid[1:]), P0['rows'].get(lid[1:])
                pd1 = NEWD.get((p1 or {}).get('design')); pd0 = NEWD.get((p0 or {}).get('design'))
                ok_task = scope == 'one_task' and p1 and p1['tids'] == list(rt)
                if scope != 'one_task': kind = f'reference: {scope}'
                elif not p1 or not p1['design']: kind = 'pipeline V1: no design attached' + (' (reference task evaluated, design ' + '/'.join(rdes) + ')')
                elif ok_task: kind = 'pipeline V1: same task'
                else: kind = 'pipeline V1: other task'
                link['AUROC ' + kind] += 1
                link_rows.append(dict(study=f, id=lid, kind='AUROC row', label=l['label'], model=l['model'], auroc=l['auroc'], location=l['location'],
                                      reference_scope=scope, reference_tasks=list(rt), reference_design=rdes, v1_tasks=(p1 or {}).get('tids'), v1_design=pd1,
                                      v0_tasks=(p0 or {}).get('tids'), v0_design=pd0, verdict=kind,
                                      v0_wrong_design=False, v1_wrong_design=False))
                settled = scope == 'one_task' and rdes and not any(d.startswith('(') for d in rdes)
                for v, pd, pp in (('V0', pd0, p0), ('V1', pd1, p1)):
                    if not settled: continue
                    r0 = rdes[0]
                    if pd == r0 or (pd is None and r0 in ('Unclassified (missing)', 'Other structure')): lk = 'correct design'
                    elif ((pp or {}).get('tids') or []) == list(rt): lk = 'right task, task design differs (classification)'
                    else: lk = 'other task linked (linkage error)'
                    link[f'AUROC {v} (reference task design settled): {lk}'] += 1
                    link_rows[-1][f'{v.lower()}_linkage'] = lk
            else:
                p1, p0 = lab_by.get((f, l['label'])), lab0.get((f, l['label']))
                same = p1 and scope == 'one_task' and p1['tids'] == list(rt)
                link['value label ' + ('same task (V1)' if same else f'reference {scope}, V1 {(p1 or {}).get("reason")}')] += 1
                link_rows.append(dict(study=f, id=lid, kind='value label', label=l['label'], reference_scope=scope, reference_tasks=list(rt), reference_design=rdes,
                                      v1_tasks=(p1 or {}).get('tids'), v1_groups=[NEWD.get(x, x) for x in (p1 or {}).get('groups', [])], v1_reason=(p1 or {}).get('reason'),
                                      v0_tasks=(p0 or {}).get('tids'), v0_groups=[NEWD.get(x, x) for x in (p0 or {}).get('groups', [])]))

    res.update(adjudication=dict(settled=dict(adj), still_different=len(AREST)), adjudication_rest=AREST, author=dict(settled=dict(AUN), held=AUHELD), task_id_alias=ALIAS, program=dict(settled=dict(PN), log=PLOG, fields=FLOG), identity_open=IDN, analysis_variant=VARIANTS, field_open={f: v for f, v in FOPEN.items()}, calls={'|'.join(map(str, k)): v for k, v in sorted(first.items())}, open={f: v for f, v in OPEN.items()},
               mechanical=dict(records={'|'.join(k): v for k, v in mech.items()}, quotes={'|'.join(k): v for k, v in quote.items()}, reproducible=dict(repro), tests=tests),
               quote_problems=qbad, accuracy={w: dict(v) for w, v in acc.items()}, extraction_errors=ex_rows,
               verifier_error_types={m: {f'{a} ({b})': n for (a, b), n in v.items()} for m, v in etypes.items()}, verifier_errors=elist,
               design_vs_earlier=dict(des_cmp), design_rows=des_rows, cases=cases, linkage=dict(link), linkage_rows=link_rows,
               reference={f: dict(status=v['status'], labels={k: list(x) if x else x for k, x in v['labels'].items()}, new=v['new'],
                                  records={f'{k[0]}#{k[1]}': dict(source=x['source'], keys=x['keys'], record=x['record'], alt=x['alt'], derived=SD.derive(x['record'])) for k, x in v['records'].items()})
                          for f, v in REF.items()})
    fn = os.path.join(Q.OUT, f'results_step{step}.json'); json.dump(res, open(fn, 'w'), ensure_ascii=False, indent=1, default=str)
    print('written', fn)
    print(json.dumps(dict(open={f: v for f, v in OPEN.items()}, accuracy=res['accuracy'], design_vs_earlier=res['design_vs_earlier'], linkage=res['linkage'],
                          quotes=res['mechanical']['quotes'], reproducible=res['mechanical']['reproducible'], tests=tests), ensure_ascii=False, indent=1, default=str))


if __name__ == '__main__' and sys.argv[1] == 'links':
    links(set(sys.argv[2:]))
