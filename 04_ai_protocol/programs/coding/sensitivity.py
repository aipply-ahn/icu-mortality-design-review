"""Sensitivity of the main coding results (v8 review, item 5): the same study-level summaries computed on the coding states
before re-verification, after Reading A, v7 (after the v6 application), and now (v8 actions), and now without pending fields.
None of the earlier states is treated as correct; the question is whether a main conclusion changes.
Output runs/v2/sensitivity.json + printed table."""
import collections, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, v7_summary as V
OUT = RUN.OUT
STATES = [('before_reverify', 'final_items_before_reverify.jsonl'), ('reading_A', 'final_items_before_v6.jsonl'),
          ('v7', 'final_items_before_repeated_check.jsonl'), ('now', 'final_items.jsonl')]


def summ(S, drop_pending=False):
    keep = lambda r: not (drop_pending and r.get('analysis_status') == 'pending')
    out = {}
    D = collections.Counter(); n = 0
    for (f, i), r in S.items():
        if i == 'task.design' and keep(r):
            n += 1
            for c in V.cats(i, r['final']): D[c] += 1
    out['design_n'] = n; out.update({f'design_{k}': D[k] for k in ('single_time_point', 'repeated', 'end_anchored')})
    R = collections.Counter(); m = 0; ho = collections.Counter()
    for (f, i), r in S.items():
        if i == 'validation.route' and keep(r):
            m += 1
            cs = V.cats(i, r['final'])
            for c in cs: R[c] += 1
            if cs & {'other_database', 'geographic_or_other_site', 'temporal'}: R['any_external_or_temporal'] += 1
            if r.get('holdout_method'): ho[r['holdout_method']] += 1
    out['route_n'] = m; out.update({f'route_{k}': R[k] for k in ('random_split', 'cross_validation', 'apparent', 'any_external_or_temporal')})
    out.update({f'holdout_{k}': v for k, v in ho.items()})
    for it, fn, lab in [('task.training_records', V.oneper, 'train_one_per_unit'), ('task.prediction_time', V.ptime, 'ptime')]:
        c = collections.Counter(fn(r['final']) for (f, i), r in S.items() if i == it and keep(r))
        if lab == 'ptime': out['ptime_reported_any'] = sum(v for k, v in c.items() if k not in ('not_reported', 'unclear'))
        else: out[lab] = c['one_per_unit'] + c['one_per_unit_by_design']
    rc = collections.Counter(r['final'].get('status') for (f, i), r in S.items() if i == 'task.record_clock_time' and keep(r)); out['record_clock_reported'] = rc['reported']
    su = collections.Counter(r['final'].get('status') for (f, i), r in S.items() if i == 'validation.split_unit' and keep(r)); out['split_unit_reported'] = su['reported']
    return out


def main():
    res = {k: summ(V.load(p)) for k, p in STATES}
    res['now_without_pending'] = summ(V.load('final_items.jsonl'), True)
    json.dump(res, open(os.path.join(OUT, 'sensitivity.json'), 'w'), indent=1)
    keys = list(dict.fromkeys(k for v in res.values() for k in v))
    print('measure | ' + ' | '.join(res))
    for k in keys: print(k + ' | ' + ' | '.join(str(res[s].get(k, '')) for s in res))


if __name__ == '__main__':
    main()
