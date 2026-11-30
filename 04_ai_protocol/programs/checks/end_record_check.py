"""End-anchored evaluation and training records read again from the report (v12 review, 2026-11-30, item 1).
The v12 rule that treated 'one record per ICU stay' of an end-anchored task as 'only the record before the end of the stay'
is withdrawn: one record per stay is a count, not a placement. For every study with an end-anchored task, both AIs read the
whole report and classify, separately for the EVALUATION records (those used to compute the AUROC) and the TRAINING records,
how many records per stay are used and where they are placed relative to the end of the stay (death or ICU discharge).
A record counts as placed before the end only when the report states it or the described data extraction fixes it (basis:
explicit / structural); one record per stay without a stated placement stays 'placement not stated'.
Same categories from both AIs -> the study's categories (numbers621.py, round 4); different -> 'Coders differ'.
Calls: runs/v2/end_record_check_calls.jsonl; output: paper/src/generated621/end_record_check.json.
Usage: CODING_ITEMS=v2 python -I end_record_check.py"""
import concurrent.futures as cf, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numbers621 as M
sys.path.insert(0, M.CV)
import coding_field_rules as FRM, coding_render as CR
FRM.CALLS = os.path.join(M.R2, 'end_record_check_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
EV = ['single_record_placed_before_end', 'several_records_placed_before_end', 'one_record_placement_not_stated',
      'one_record_placed_otherwise', 'every_prediction_time', 'other_selection', 'not_stated']
TR = ['only_records_placed_before_end', 'records_before_end_and_other_records', 'one_record_placement_not_stated',
      'records_placed_otherwise', 'not_stated']
P = """A systematic review of ICU mortality-prediction studies classed the tasks below of this report as END-ANCHORED (the
prediction record is placed relative to the end of the ICU stay - death or discharge - rather than to admission). Read the
whole report and classify, SEPARATELY for the evaluation records (the records on which the AUROC is computed) and the
training records, how many records each ICU stay contributes and where they are placed relative to the end of the stay.

Count and placement are different things. 'One record per ICU stay' is a count: such a record may be built at admission, at
24 h, at a random time or just before discharge. Use a 'placed before end' category ONLY when the report states that the
record(s) are taken at a time fixed relative to death or ICU discharge (e.g. 'the last 24 h before discharge', 'the 6 h
before death or discharge', 'the final measurement before the end of the stay'), or when the described data extraction fixes
it unambiguously (basis 'structural', e.g. the features are aggregated over the whole stay up to death or discharge). If only
the count is given, use 'one_record_placement_not_stated'.

Evaluation categories:
- single_record_placed_before_end: one evaluated record per stay, placed relative to the end of the stay.
- several_records_placed_before_end: several evaluated records per stay, all placed relative to the end (e.g. 6, 12, 24 h before).
- one_record_placement_not_stated: one record per stay (or per patient); its placement relative to the end is not stated.
- one_record_placed_otherwise: one record per stay placed by admission or another anchor, not by the end.
- every_prediction_time: records at every prediction time over the stay.
- other_selection: another selection (say which in the note).
- not_stated.
Training categories:
- only_records_placed_before_end: every training record is placed relative to the end of the stay (one or several per stay).
- records_before_end_and_other_records: the training set also contains records placed otherwise (e.g. windows across the whole stay).
- one_record_placement_not_stated: one training record per stay; placement relative to the end not stated.
- records_placed_otherwise: training records placed by admission, another anchor or every time.
- not_stated (also when the report says nothing separate about training records and nothing can be inferred).
Give every category that applies across the listed tasks (usually one), the basis (explicit / structural / none) and a
short quote or section reference.

END-ANCHORED TASKS (coded)
{tasks}

REPORT
{input}"""
OUTF = os.path.join(M.OUTD, 'end_record_check.json')


def one(f):
    tasks = '\n'.join(f'- {u}' for d, u in M.TASKS[f] if d == 'end_anchored')
    SCH = FRM.obj(dict(evaluation=FRM.obj(dict(cats={'type': 'array', 'items': {'type': 'string', 'enum': EV}}, basis={'type': 'string', 'enum': ['explicit', 'structural', 'none']}, quote=S)),
                       training=FRM.obj(dict(cats={'type': 'array', 'items': {'type': 'string', 'enum': TR}}, basis={'type': 'string', 'enum': ['explicit', 'structural', 'none']}, quote=S))))
    res = {w: FRM.ask(w, P.format(tasks=tasks, input=CR.render(f)), SCH, f'{f}@endrec') for w in ('claude', 'codex')}
    if not all(res.values()): return f, None
    out = {}
    for k in ('evaluation', 'training'):
        a, b = sorted(set(res['claude'][k]['cats'])), sorted(set(res['codex'][k]['cats']))
        out[k] = dict(agree=bool(a) and a == b, cats=a if a == b else None, claude=res['claude'][k], codex=res['codex'][k])
    return f, out


def main():
    EA = [f for f in M.STUDIES if 'end_anchored' in M.G[f]]
    print('studies', len(EA), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: R = dict(ex.map(one, EA))
    miss = [f for f, v in R.items() if v is None]
    json.dump({f: v for f, v in R.items() if v}, open(OUTF, 'w'), ensure_ascii=False, indent=1)
    import collections
    for k in ('evaluation', 'training'):
        print(k, collections.Counter(tuple(v[k]['cats']) if v[k]['agree'] else 'differ' for v in R.values() if v))
    print('failed', miss, flush=True)


if __name__ == '__main__':
    main()
