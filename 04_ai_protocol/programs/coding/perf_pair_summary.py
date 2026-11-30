"""Study-level summary of the verified internal-vs-external AUROC pairs (v9 review, item 3). Per usable pair key (perf_pairs.jsonl)
the internal and external AUROC are the medians of its verified rows (values on a 0-100 scale divided by 100). One value per
study: the pair key of the proposed model (model.proposed, name match) when there is one, else the median over the study's
keys. v10 review (2026-11-26): primary representative value = median over ALL usable pair keys of the study (same rule for every
study); the proposed-model value is kept as a secondary analysis. Rows of labels dropped by task_scope.py (ineligible experiments,
both AIs) are removed. Model update before external evaluation from validation.recalibration: refit / recalibrated (printed), not done
(stated), not reported. Studies with pair candidates but no usable pair are listed with the reason. Output
runs/v2/perf_pair_summary.json."""
import collections, json, os, re, statistics as st, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN
OUT = RUN.OUT


def num(s):
    m = re.search(r'\d*\.\d+|\d+', str(s or '').replace('·', '.').replace(',', '.')); v = float(m.group()) if m else None
    return v / 100 if v is not None and v > 1 else v


def main():
    xs = [json.loads(l) for l in open(os.path.join(OUT, 'perf_rows_analysis.jsonl'))]
    V = [json.loads(l) for l in open(os.path.join(OUT, 'perf_pair_verify.jsonl'))]
    K = [json.loads(l) for l in open(os.path.join(OUT, 'perf_pairs.jsonl'))]
    F = {(r['paper_id'], r['item']): r for r in map(json.loads, open(os.path.join(OUT, 'final_items.jsonl')))}
    D = json.load(open(os.path.join(OUT, 'task_scope_drop.json'))) if os.path.exists(os.path.join(OUT, 'task_scope_drop.json')) else {}
    def dropped(x):
        d = set(D.get(x['paper_id'], [])); return bool(d) and (x['task'] in d or x['dataset_or_split'] in d or f"{x['task']} | {x['dataset_or_split']}" in d)
    # v11 review (2026-11-27): rows failing the per-row source and eligibility check (perf_row_check.py) are left out
    rc = os.path.join(OUT, 'perf_row_check.jsonl'); BAD = {o['idx'] for o in map(json.loads, open(rc)) if not o['verified']} if os.path.exists(rc) else set()
    rows = collections.defaultdict(lambda: collections.defaultdict(list)); nd = 0; nbad = 0
    for v in V:
        if v['verified'] and dropped(xs[v['idx']]): nd += 1; continue
        if v['verified'] and v['idx'] in BAD: nbad += 1; continue
        if v['verified']: rows[(v['paper_id'], v['task'], v['model'])][v['role']].append(num(xs[v['idx']]['estimate'] or xs[v['idx']]['value']))
    per = collections.defaultdict(list)
    for k in K:
        if not k['usable']: continue
        r = rows[(k['paper_id'], k['task'], k['model'])]
        i, e = [x for x in r['internal'] if x], [x for x in r['external'] if x]
        if i and e: per[k['paper_id']].append(dict(model=k['model'], task=k['task'], internal=st.median(i), external=st.median(e), diff=st.median(e) - st.median(i)))
    out = {}
    for f, ps in per.items():
        prop = ' '.join(v.get('value', '') for v in (F[(f, 'model.proposed')]['final'] or {}).get('values') or []).lower()
        pp = [p for p in ps if p['model'].lower() in prop or any(w in p['model'].lower() for w in re.findall(r'[a-z][a-z0-9\-]{3,}', prop))]
        use = pp or ps
        rc = F[(f, 'validation.recalibration')]['final']; t = ' '.join(v.get('value', '') for v in rc.get('values') or []).lower()
        upd = 'not reported' if rc.get('status') != 'reported' else 'not done (stated)' if re.search(r'not done|without (retraining|recalibration)|no recalibration', t) else 'refit or recalibrated (printed)'
        upd = {'not reported': 'model change not reported'}.get(upd, upd)
        out[f] = dict(n_keys=len(ps), diff=st.median(p['diff'] for p in ps), internal=st.median(p['internal'] for p in ps), external=st.median(p['external'] for p in ps),
                      proposed_available=bool(pp), diff_proposed=st.median(p['diff'] for p in use), model_update=upd, pairs=ps)
    cand = {k['paper_id'] for k in K}; lost = {}
    for f in sorted(cand - set(out)):
        ks = [k for k in K if k['paper_id'] == f]
        lost[f] = 'no comparable pair' if not any(k['comparable'] for k in ks) else 'rows not verified' if not any(k['usable'] for k in ks) else 'no numeric value'
    def sm(d): return dict(n=len(d), median=round(st.median(d), 3), iqr=[round(x, 3) for x in st.quantiles(d, n=4)] if len(d) > 1 else None, external_lower=sum(x < 0 for x in d))
    d = [o['diff'] for o in out.values()]; dp = [o['diff_proposed'] for o in out.values()]; allp = [p['diff'] for o in out.values() for p in o['pairs']]
    summ = dict(studies=len(out), median_diff=round(st.median(d), 3), iqr=[round(x, 3) for x in st.quantiles(d, n=4)], external_lower=sum(x < 0 for x in d),
                pairs_total=len(allp), pairs_per_study=dict(collections.Counter(min(o['n_keys'], 5) for o in out.values())),
                secondary_proposed=dict(sm(dp), studies_with_proposed=sum(o['proposed_available'] for o in out.values())),
                pair_level_unweighted=sm(allp),
                by_update={u: sm(v) for u, v in ((u, [o['diff'] for o in out.values() if o['model_update'] == u]) for u in ('not done (stated)', 'refit or recalibrated (printed)', 'model change not reported')) if v},
                rows_dropped_scope=nd, rows_failed_row_check=nbad, lost=lost, lost_reasons=dict(collections.Counter(lost.values())))
    json.dump(dict(summary=summ, studies=out), open(os.path.join(OUT, 'perf_pair_summary.json'), 'w'), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == '__main__':
    main()
