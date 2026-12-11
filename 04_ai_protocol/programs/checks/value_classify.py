"""Category of each coded value for Figure 3 / Table 1 (v10 review, 2026-11-26, item 3: values that the regular expressions
of numbers621.py put in 'Another stated ...' and misread minimum stays, e.g. 'stays longer than 30 days excluded' read as a
minimum of 720 h). Every distinct (item, design group, value) used by the panels is classified by both AIs from the coded
value text (which quotes the report), with a fixed category set per item and the number of hours where the category has
one. Same answer from both -> used; otherwise the value is 'unresolved' (counted, listed in
value_classify_unresolved.json), never dropped. Round 2 (--reconcile): disagreeing values are re-judged by both AIs with both answers shown; values still differing fall back to the keyword rules of numbers621.py (counted in value_category_source).
Output: paper/src/generated621/value_cats.json {item: {design: {value: [labels]}}} read by numbers621.py."""
import collections, concurrent.futures as cf, hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numbers621 as M
sys.path.insert(0, M.CV)
import coding_field_rules as FRM
FRM.CALLS = os.path.join(M.R2, 'value_classify_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}; NUM = {'type': ['number', 'null']}

CATS = {
    'task.risk_set': (['alive_in_icu_at_prediction', 'selected_by_information_after_prediction', 'selected_relative_to_end_of_stay', 'other_rule', 'not_stated'],
                      "Who is included at the prediction time. alive_in_icu_at_prediction: landmark survivors, alive and still in the ICU. selected_by_information_after_prediction: e.g. length of stay at least as long as a later time, complete data after the prediction time. selected_relative_to_end_of_stay: sampled relative to death or discharge. Several may apply."),
    'task.later_event_selection': (['selects_by_later_information', 'none_stated'],
                                   "Selections that need information from after the prediction time. Also give min_stay_h = the minimum ICU (or hospital) stay required, in hours, if the value states one (e.g. 'stays shorter than 24 h excluded' -> 24), and max_stay_h = a maximum stay (e.g. 'stays longer than 30 days excluded' -> 720). A maximum is never a minimum."),
    'task.prediction_time': (['at_icu_admission', 'hours_after_icu_admission', 'hours_before_end_of_stay', 'at_end_of_stay', 'other_time_origin', 'several_or_range', 'not_stated'],
                             "When the prediction is made. hours_after_icu_admission with hours = h (e.g. 'after the first 24 h of ICU data' -> 24). other_time_origin: hospital admission, surgery, first measurement etc. (give the origin in note). several_or_range: several times or a range."),
    'task.schedule': (['fixed_interval', 'fixed_interval_length_not_stated', 'at_events_or_continuously', 'selected_landmarks', 'one_time', 'not_stated'],
                      "How often predictions are made. fixed_interval with hours = interval in hours (30 min -> 0.5)."),
    'task.end_gap': (['hours_before_end_of_stay', 'at_end_of_stay', 'other_placement', 'not_applicable'],
                     "Where the record is placed relative to the end of the stay. hours_before_end_of_stay with hours = h."),
    'task.history': (['fixed_window', 'everything_since_icu_admission', 'data_before_icu_admission', 'other_history', 'not_stated'],
                     "History of data used. fixed_window with hours = window length in hours (first 24 h -> 24; 2 days -> 48). data_before_icu_admission may be given together with a window."),
    'outcome.event_scope': (['death_before_icu_discharge', 'death_before_hospital_discharge', 'death_within_fixed_days', 'death_any_place', 'other_definition'],
                            "Which deaths count. death_within_fixed_days with hours = days x 24 (28-day -> 672)."),
    'outcome.horizon': (['window_after_prediction', 'no_fixed_horizon', 'fixed_days_from_admission', 'other'],
                        "Horizon. window_after_prediction with hours = window length when death within h hours of the prediction time is predicted."),
    'task.evaluation_records': (['one_record_per_stay', 'every_prediction_time', 'selected_prediction_times', 'one_summary_per_patient', 'only_record_before_end_of_stay', 'other_selection', 'not_stated'],
                                "Which records are used to compute the AUROC. one_summary_per_patient: maximum or last score of repeated predictions per patient."),
    'task.record_clock_time': (['fixed_clock_time', 'end_of_stay', 'every_available_time', 'icu_admission', 'other_anchor', 'not_stated', 'training_only_entry'],
                               "What fixes the clock time of the EVALUATION records. training_only_entry if the value is only about training records. "
                               "fixed_clock_time ONLY when the records are taken at a stated time of day (e.g. midnight, 06:00, 00/06/12/18 h) whatever the time of admission or of the end; "
                               "a record placed a fixed number of hours after ICU admission (e.g. at 24 h) takes its clock time from the admission -> icu_admission; "
                               "a record placed a fixed number of hours before death or discharge -> end_of_stay (round 11 clarification)."),
    'task.training_records': (['relative_to_end_of_stay', 'not_relative_to_end'],
                              "Whether the training records were selected relative to the end of the stay (death or discharge)."),
}
P = """A systematic review of ICU mortality-prediction studies coded the item '{item}' for each prediction task. Classify each
coded value below (design group of the task given) into the categories. {guide}
Categories: {cats}. Give every category that applies (usually one), hours where the category asks for it (else null),
min_stay_h / max_stay_h only for later-event selections (else null), and a short note for any 'other' category.

VALUES
{vals}"""


def triples():
    out = collections.defaultdict(set)
    for it in CATS:
        for f in M.STUDIES:
            if not M.G[f]: continue
            for t in M.est(M.BY[f].get(it)):
                for d in M.groups_of(f, t.get('unit')): out[it].add((d, t['value']))
    return {k: sorted(v) for k, v in out.items()}


def ask(it, chunk, n):
    cats, guide = CATS[it]
    vals = '\n'.join(f"V{i} [{d}] {v}" for i, (d, v) in enumerate(chunk))
    SCH = FRM.obj(dict(values={'type': 'array', 'items': FRM.obj(dict(id=S, cats={'type': 'array', 'items': {'type': 'string', 'enum': cats}}, hours=NUM, min_stay_h=NUM, max_stay_h=NUM, note=S))}))
    p = P.format(item=it, guide=guide, cats=', '.join(cats), vals=vals)
    res = {w: FRM.ask(w, p, SCH, f'{it}@vc{n}') for w in ('claude', 'codex')}   # n: chunk number ('n0', 'n1'... for new values under --keep)
    return {w: {r['id'].lstrip('V'): r for r in (res[w] or {}).get('values', [])} for w in res}


def key(r):
    if not r: return None
    h = lambda x: None if x is None else round(float(x), 2)
    return (tuple(sorted(r['cats'])), h(r.get('hours')), h(r.get('min_stay_h')), h(r.get('max_stay_h')))


def main():
    # round 12 (2026-12-12): --keep reuses the categories already assigned to an (item, design, value) and asks only the new
    # values (in their own chunks), so that adding values does not re-ask, and possibly re-answer, every shifted chunk;
    # values left unresolved earlier keep their earlier rounds; only the new unresolved values go to --reconcile.
    keep = '--keep' in sys.argv
    PREV = json.load(open(os.path.join(M.OUTD, 'value_cats.json'))) if keep else {}
    T = triples(); jobs = []; reused = collections.defaultdict(dict)
    for it, xs in T.items():
        if keep:
            old = [(d, v) for d, v in xs if v in PREV.get(it, {}).get(d, {})]
            for d, v in old: reused[it][(d, v)] = PREV[it][d][v]
            xs = [x for x in xs if x not in reused[it]]
        for n in range(0, len(xs), 60): jobs.append((it, xs[n:n + 60], ('n' if keep else '') + str(n // 60)))
    print('reused', sum(map(len, reused.values())), flush=True)
    print('values', sum(map(len, T.values())), 'calls', len(jobs), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda j: ask(*j), jobs))
    out = collections.defaultdict(lambda: collections.defaultdict(dict)); unres = []; agree = collections.Counter()
    for it, m in reused.items():
        for (d, v), r in m.items(): out[it][d][v] = r
    for (it, chunk, n), r in zip(jobs, res):
        for i, (d, v) in enumerate(chunk):
            a, b = r['claude'].get(str(i)), r['codex'].get(str(i))
            if a and b and key(a) == key(b): out[it][d][v] = dict(cats=a['cats'], hours=a['hours'], min_stay_h=a['min_stay_h'], max_stay_h=a['max_stay_h'], note=a['note']); agree[it, 'same'] += 1
            else:
                out[it][d][v] = dict(unresolved=True, claude=a, codex=b); unres.append(dict(item=it, design=d, value=v, claude=a, codex=b)); agree[it, 'differ'] += 1
    json.dump(out, open(os.path.join(M.OUTD, 'value_cats.json'), 'w'), ensure_ascii=False)
    json.dump(unres, open(os.path.join(M.OUTD, 'value_classify_unresolved.json'), 'w'), ensure_ascii=False, indent=0)
    print({f'{k[0]}:{k[1]}': v for k, v in sorted(agree.items())}, flush=True)


if __name__ == '__main__' and '--reconcile' not in sys.argv:
    main()


# Round 2 (2026-11-26): 1,125 of 6,676 values differed after round 1 (597 different categories, 214 overlapping, 314 same
# categories with different hours). Both AIs see the value, the guide and both round-1 answers (unlabelled A/B) and give a
# final answer; same final answer -> used, else the value stays unresolved. Reads/updates value_cats.json in place.
P2 = P.replace('Classify each\ncoded value below', 'Two coders classified each\ncoded value below differently (answers A and B). Give the final classification of each value') + "\n\nEARLIER ANSWERS\n{prev}"


def reconcile():
    U = json.load(open(os.path.join(M.OUTD, 'value_classify_unresolved.json'))); C = json.load(open(os.path.join(M.OUTD, 'value_cats.json')))
    by = collections.defaultdict(list)
    for x in U: by[x['item']].append(x)
    jobs = [(it, xs[n:n + 40], n // 40) for it, xs in by.items() for n in range(0, len(xs), 40)]
    def one(it, chunk, n):
        cats, guide = CATS[it]
        vals = '\n'.join(f"V{i} [{x['design']}] {x['value']}" for i, x in enumerate(chunk))
        f = lambda r: 'none' if not r else json.dumps({k: r.get(k) for k in ('cats', 'hours', 'min_stay_h', 'max_stay_h')})
        prev = '\n'.join(f"V{i} A={f(x['claude'])} B={f(x['codex'])}" for i, x in enumerate(chunk))
        SCH = FRM.obj(dict(values={'type': 'array', 'items': FRM.obj(dict(id=S, cats={'type': 'array', 'items': {'type': 'string', 'enum': cats}}, hours=NUM, min_stay_h=NUM, max_stay_h=NUM, note=S))}))
        p = P2.format(item=it, guide=guide, cats=', '.join(cats), vals=vals, prev=prev)
        res = {w: FRM.ask(w, p, SCH, f'{it}@vc2_{n}') for w in ('claude', 'codex')}
        return {w: {r['id'].lstrip('V'): r for r in (res[w] or {}).get('values', [])} for w in res}
    print('round 2 values', len(U), 'calls', len(jobs), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda j: one(*j), jobs))
    left = []; n_ok = 0
    for (it, chunk, n), r in zip(jobs, res):
        for i, x in enumerate(chunk):
            a, b = r['claude'].get(str(i)), r['codex'].get(str(i))
            if a and b and key(a) == key(b):
                C[it][x['design']][x['value']] = dict(cats=a['cats'], hours=a['hours'], min_stay_h=a['min_stay_h'], max_stay_h=a['max_stay_h'], note=a['note'], round=2); n_ok += 1
            else:
                x2 = dict(x, claude2=a, codex2=b); C[it][x['design']][x['value']] = dict(unresolved=True, claude=a, codex=b); left.append(x2)
    json.dump(C, open(os.path.join(M.OUTD, 'value_cats.json'), 'w'), ensure_ascii=False)
    json.dump(left, open(os.path.join(M.OUTD, 'value_classify_unresolved.json'), 'w'), ensure_ascii=False, indent=0)
    print('resolved in round 2', n_ok, 'still unresolved', len(left), collections.Counter(x['item'] for x in left), flush=True)


if __name__ == '__main__' and '--reconcile' in sys.argv:
    reconcile()
