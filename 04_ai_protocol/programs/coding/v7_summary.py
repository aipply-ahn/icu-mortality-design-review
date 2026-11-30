"""Distributions for the v7 report (의견요청25 v7): prediction design, schedule, prediction time (printed / constructed),
records per stay, record clock time, split unit and validation route, at three states: before re-verification
(final_items_before_reverify.jsonl), after re-verification under Reading A (final_items_before_v6.jsonl), and now
(final_items.jsonl). Category tokens are read from the coded values (first token per value). Output runs/v2/v7_summary.json."""
import collections, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN
OUT = RUN.OUT
CATS = {
    'task.design': ['single_time_point', 'repeated', 'end_anchored', 'unclassified'],
    'task.schedule': ['one_time', 'fixed_repeated', 'event_triggered', 'selected_landmarks'],
    'validation.split_unit': ['patient', 'icu stay', 'admission', 'hospital', 'record/sample/time', 'record/sample'],
    'validation.route': ['apparent', 'random_split', 'cross_validation', 'temporal', 'geographic_or_other_site', 'other_database', 'unclear'],
    'task.record_clock_time': ['every available time point', 'the end of the stay', 'admission'],
}


def load(p): return {(r['paper_id'], r['item']): r for r in map(json.loads, open(os.path.join(OUT, p)))}


def cats(item, a):
    # task.design is coded per task: an item status of unclear (some task unresolved) does not remove the other tasks' designs
    # (author decision on 의견요청25 v7); other items count reported rows only.
    if not a or (a.get('status') != 'reported' and not (item == 'task.design' and a.get('status') == 'unclear')): return set()
    out = set(); C = CATS[item]
    for v in a.get('values') or []:
        t = (v.get('value') or '').lower()
        hits = [(t.find(c), c) for c in C if c in t]
        if hits: out.add(min(hits)[1])
    return out


def status(a): return (a or {}).get('status', 'missing')


def report_level(S, item):
    """per report: status of the item and set of categories across tasks/datasets."""
    return {f: (status(r['final']), frozenset(cats(item, r['final']) if item in CATS else ())) for (f, i), r in S.items() if i == item}


def any_count(S, item):
    c = collections.Counter(); st = collections.Counter()
    for f, (s, cs) in report_level(S, item).items():
        st[s] += 1
        for x in cs: c[x] += 1
    return dict(status=dict(st), reports_with=dict(c))


def ptime(a):
    if not a or a.get('status') != 'reported': return status(a)
    t = ' '.join((v.get('value') or '') for v in a.get('values') or []).lower()
    co = 'constructed' in t; pr = 'printed' in t.replace('not printed', '')
    return 'printed+constructed' if pr and co else 'constructed' if co else 'printed_or_unmarked'


def oneper(a):
    if not a or a.get('status') != 'reported': return status(a)
    t = ' '.join((v.get('value') or '') for v in a.get('values') or []).lower()
    return 'one_per_unit' + ('_by_design' if 'by design' in t else '') if re.search(r'\bone (record |sample |prediction )?(per|for each)', t) else 'other_reported'


def main():
    st = {k: load(p) for k, p in [('before_reverify', 'final_items_before_reverify.jsonl'), ('before_v6', 'final_items_before_v6.jsonl'), ('now', 'final_items.jsonl')]}
    res = {}
    for k, S in st.items():
        d = {i: any_count(S, i) for i in CATS}
        for i, fn in [('task.prediction_time', ptime), ('task.training_records', oneper), ('task.evaluation_records', oneper)]:
            d[i] = dict(collections.Counter(fn(r['final']) for (f, j), r in S.items() if j == i))
        res[k] = d
    # report-level design transitions
    L = {k: report_level(S, 'task.design') for k, S in st.items()}
    tr = collections.Counter(); single = collections.Counter()
    for f in L['now']:
        a, b, c = ('single_time_point' in L[k][f][1] for k in ('before_reverify', 'before_v6', 'now'))
        single[(a, b, c)] += 1
        tr[('+'.join(sorted(L['before_reverify'][f][1])) or L['before_reverify'][f][0], '+'.join(sorted(L['now'][f][1])) or L['now'][f][0])] += 1
    res['single_transitions(before_reverify,before_v6,now)'] = {str(k): v for k, v in single.items()}
    res['design_transitions_before_reverify_to_now'] = sorted(([a, b, n] for (a, b), n in tr.items() if a != b), key=lambda x: -x[2])
    S = st['now']
    res['flags_now'] = {k: dict(collections.Counter(r['item'] for r in S.values() if r.get(k))) for k in ('v6_flag', 'reverify_flag', 'corr_flag')}
    res['v6_outcome'] = dict(collections.Counter(r.get('v6') for r in S.values() if r.get('v6')))
    json.dump(res, open(os.path.join(OUT, 'v7_summary.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(res, ensure_ascii=False, indent=1, default=str))


if __name__ == '__main__':
    main()
