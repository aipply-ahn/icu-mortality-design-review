"""V3 data: tasks, evaluations and AUROC rows of the 621 included studies from the v13 references (results_step7.json, which
carries the step-4/5 references), with integrity checks and the PhysioNet 2012 targeted audit. No model calls; nothing is decided
here: the design of every evaluation is the one schema_design_v13.derive gives for its reference record (re-derived and compared).
Items still open on the author pages are kept and marked 'open'; they are not counted in a design group.
Output: results/derived/search_v3/coding_v1/v3/ (tasks_v3.jsonl, evaluations_v3.jsonl, auroc_v3.jsonl, integrity_v3.json,
physionet2012_audit.json, summary_v3.json, freeze_v3.txt).
Usage: CODING_ITEMS=v2 V13_STEP=7 python -I v3_build.py"""
import collections, hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import v13_validate as Q
SD = Q.SD
OUT = os.path.join(os.path.dirname(Q.OUT), 'v3'); os.makedirs(OUT, exist_ok=True)
DESIGNS = ('Start-anchored', 'Within-stay', 'End-anchored')
FREEZE = ['design_rules_v12.py', 'schema_design_v13.py', 'v13_validate.py', 'v13_program.py', 'v13_compare.py', 'v13_author.py',
          'supp_design_v12_content.py', 'supp_design_v13_math.py', 'schema_v13_fixtures.json', 'benchmark_protocols.json', 'v3_build.py']


def sha(fn): return hashlib.sha256(open(fn, 'rb').read()).hexdigest()


def main():
    Z = json.load(open(os.path.join(Q.OUT, 'results_step7.json')))
    titles = {f: Q.D.title(f) for f in Z['reference']}
    VAR = Z.get('analysis_variant', {})
    chk = collections.Counter(); problems = []
    tasks, evals = [], []
    for f, ref in sorted(Z['reference'].items()):
        open_t = {t.replace(' (status)', '') for t in Z['open'].get(f, [])}
        by_task = collections.defaultdict(list)
        for k, x in ref['records'].items():
            t, n = k.rsplit('#', 1); by_task[t].append((int(n), x))
        status = dict(ref['status'])
        # tasks found by both models (NEW IDs) carry records but no status of their own; a NEW task decided by the author keeps
        # 'open' as status only when its status item is still open
        for t in set(by_task) | set(ref.get('new') or []):
            if t.startswith('NEW') and status.get(t, 'open') == 'open' and f'{t} (status)' not in Z['open'].get(f, []) and by_task.get(t):
                status[t] = 'evaluated'; chk['NEW task with records -> evaluated'] += 1
            status.setdefault(t, 'open')
        for t, st in sorted(status.items()):
            recs = sorted(by_task.get(t, []))
            if st == 'evaluated' and not recs and t not in open_t: problems.append(dict(check='evaluated task without records', study=f, task=t))
            if st != 'evaluated' and recs: chk[f'records kept out: task {st}'] += len(recs)
            ds = []
            for n, x in recs:
                d = SD.derive(x['record']); same = d['design'] == x['keys']['design']
                chk['re-derived design same' if same else 're-derived design differs'] += 1
                if not same and not x['source'].startswith(('author', 'program')):
                    problems.append(dict(check='stored design differs from re-derived', study=f, task=t, n=n, stored=x['keys']['design'], derived=d['design']))
                design = x['keys']['design']; ds.append(design)
                if st != 'evaluated': continue
                evals.append(dict(study=f, task=t, n=n, evaluation_id=x['record'].get('evaluation_id'), design=design, structure=x['keys']['structure'],
                                  flags=x['keys']['flags'], t_design=x['keys']['t'], t_source=d['prediction_time_source'],
                                  t_reported=d['reported_prediction_time'], records_per_stay=d['records_per_stay'], history=x['keys']['history'],
                                  k=x['keys']['k'], evidence=x['keys']['evidence'], evaluation_label=x['record']['F08b'].get('label'),
                                  open_fields=sorted(q for q, v in x['keys'].items() if v == '<open>'), source=x['source']))
            task_design = 'open' if t in open_t else (ds[0] if ds and len(set(ds)) == 1 else 'differs by evaluation' if ds else None)
            tasks.append(dict(study=f, title=titles[f], task=t, status='open' if t in open_t and st == 'open' else st, design=task_design,
                              evaluation_designs=sorted(set(ds)), n_evaluations=len(ds), variant=VAR.get(f, {}).get(t)))
    # ---------- AUROC rows (Figure 4 rows) linked through the reference labels
    TD = {(x['study'], x['task']): x for x in tasks}
    rows = []
    for r in Z['linkage_rows']:
        if r['kind'] != 'AUROC row': continue
        v = Z['reference'][r['study']]['labels'].get(r['id'])
        scope, ts = (v[0], list(v[1])) if v and v[0] != 'open' else ((v or ['missing'])[0], [])
        ds = sorted({TD[(r['study'], t)]['design'] for t in ts if (r['study'], t) in TD} - {None})
        bad = [t for t in ts if (r['study'], t) not in TD or TD[(r['study'], t)]['status'] not in ('evaluated', 'open')]
        if bad: problems.append(dict(check='AUROC row linked to a task that is not evaluated', study=r['study'], row=r['id'], tasks=bad))
        rows.append(dict(study=r['study'], row=r['id'], label=r['label'], model=r['model'], auroc=r['auroc'], location=r['location'], scope=scope,
                         tasks=ts, design=ds[0] if len(ds) == 1 else ('open' if not ds and scope == 'open' else ds or None),
                         variant=any(VAR.get(r['study'], {}).get(t) for t in ts), v1_design=r.get('v1_design'),
                         design_changed_from_v1=bool(len(ds) == 1 and r.get('v1_design') and r['v1_design'] != ds[0])))
    chk['AUROC rows'] = len(rows)
    ids = [r['row'] for r in rows]
    if len(ids) != len(set(ids)): problems.append(dict(check='duplicate AUROC row ids', n=len(ids) - len(set(ids))))
    all_rows = {i for f, xs in Q.auroc_rows().items() for i, _ in xs}
    missing = sorted(all_rows - {int(i[1:]) for i in ids})
    if missing: problems.append(dict(check='Figure 4 rows without a reference label', n=len(missing), rows=missing[:50]))
    if len(Z['reference']) != 621: problems.append(dict(check='studies', n=len(Z['reference'])))
    # ---------- PhysioNet 2012 targeted audit: tasks of the studies that name the benchmark (first 48 h, one record per stay)
    PN = json.load(open(os.path.join(Q.OUT, 'benchmark_physionet2012_studies.json')))
    aud = []
    for s in PN:
        f = s['study']
        for x in [e for e in evals if e['study'] == f]:
            cat = ('Start-anchored at S+48' if x['design'] == 'Start-anchored' and x['t_design'] == ['S', 48] else
                   'Start-anchored, other time' if x['design'] == 'Start-anchored' else
                   'Unclassified' if x['design'].startswith('Unclassified') else x['design'])
            aud.append(dict(study=f, title=s['title'], task=x['task'], n=x['n'], design=x['design'], t_design=x['t_design'], evidence=x['evidence'], category=cat))
        if not any(a['study'] == f for a in aud):
            aud.append(dict(study=f, title=s['title'], task=None, category='no evaluated record (open or not a task)'))
    # ---------- summary
    main_tasks = [x for x in tasks if x['status'] == 'evaluated' and not x['variant']]
    S = dict(
        studies=len(Z['reference']),
        task_status=collections.Counter(x['status'] for x in tasks),
        task_design=collections.Counter(x['design'] for x in main_tasks),
        task_design_with_variants=collections.Counter(x['design'] for x in tasks if x['status'] == 'evaluated'),
        evaluation_design=collections.Counter(x['design'] for x in evals),
        studies_with_design={d: len({x['study'] for x in main_tasks if d in x['evaluation_designs']}) for d in DESIGNS + ('Unclassified (missing)', 'Other structure')},
        studies_with_open_items=len(Z['open']) + len([f for f in Z['field_open'] if Z['field_open'][f] and f not in Z['open']]),
        auroc_rows_by_design=collections.Counter(str(r['design']) for r in rows if not r['variant']),
        auroc_rows_design_changed_from_v1=sum(r['design_changed_from_v1'] for r in rows),
        flags=collections.Counter(fl for x in evals for fl in x['flags']),
        physionet2012=collections.Counter(a['category'] for a in aud),
        checks=dict(chk), problems=len(problems))
    W = lambda name, xs: open(os.path.join(OUT, name), 'w').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in xs))
    W('tasks_v3.jsonl', tasks); W('evaluations_v3.jsonl', evals); W('auroc_v3.jsonl', rows)
    json.dump(dict(checks=dict(chk), problems=problems), open(os.path.join(OUT, 'integrity_v3.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump(aud, open(os.path.join(OUT, 'physionet2012_audit.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump(S, open(os.path.join(OUT, 'summary_v3.json'), 'w'), ensure_ascii=False, indent=1, default=dict)
    open(os.path.join(OUT, 'freeze_v3.txt'), 'w').write('# V3 build inputs (sha256)\n' + ''.join(f'{sha(os.path.join(HERE, x))}  {x}\n' for x in FREEZE if os.path.exists(os.path.join(HERE, x)))
                                                       + f"{sha(os.path.join(Q.OUT, 'results_step7.json'))}  results_step7.json\n")
    print(json.dumps(S, ensure_ascii=False, indent=1, default=dict)); print('problems by check', collections.Counter(p['check'] for p in problems))


if __name__ == '__main__':
    main()
