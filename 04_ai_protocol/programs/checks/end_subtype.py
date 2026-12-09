"""End-anchored input subtype (round 10; round 11: two subtypes, end_dependent_other withdrawn, author decision 2026-12-09, 프롬프트_20261209b): for every study with an end-anchored task,
both AIs read the whole report and give, for the study's end-anchored tasks, which input subtype(s) they use and which end
(ICU stay / hospital stay): fixed_history (a fixed-length window placed relative to the end), whole_stay (the stay from
admission or the start of the data to its observed end, built once), end_dependent_other (a fixed admission-relative window
plus information known only at or after the end, e.g. total length of stay or discharge diagnoses, or a last-observation
snapshot at the end). Same set from both AIs -> the study's subtypes (numbers621.py); different -> 'Coders differ'.
Calls: runs/v2/end_subtype_calls.jsonl; output: paper/src/generated621/end_subtype.json.
Usage: CODING_ITEMS=v2 python -I end_subtype.py"""
import collections, concurrent.futures as cf, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('NUMBERS621_NO_MS', '')
import numbers621 as M
sys.path.insert(0, M.CV)
import coding_field_rules as FRM, coding_render as CR
FRM.CALLS = os.path.join(M.R2, 'end_subtype_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
ST = ['fixed_history', 'whole_stay']   # round 11: end_dependent_other withdrawn (post-prediction input is its own axis, post_info.py)
P = """A systematic review of ICU mortality-prediction studies classed the tasks below of this report as END-ANCHORED: the
evaluated model input can be built only with knowledge of the observed end of the stay (death, ICU discharge or hospital
discharge). Read the whole report and say which input subtype the end-anchored tasks use (all that apply across the tasks):
- fixed_history: an input window of fixed length placed relative to the end (e.g. the 24 h ending 6 h before death or
  discharge; several end-relative windows are still fixed_history);
- whole_stay: the input covers or summarises the stay from admission (or the start of the data) to its observed end, built
  once per stay (e.g. all measurements during the ICU stay, mean or maximum over the stay, the complete series to discharge);
Information known only at or after the end that is added to the input (total length of stay, discharge diagnoses, a
value or image selected at the end) is recorded elsewhere and does not decide the subtype.
Also say which end defines the input (icu_stay, hospital_stay, both, not_stated) and give a short quote or section reference
for each subtype. Decide from what the report states or its described data construction; do not infer from the dataset.

END-ANCHORED TASKS (coded)
{tasks}

REPORT
{input}"""
OUTF = os.path.join(M.OUTD, 'end_subtype.json')


def one(f):
    tasks = '\n'.join(f'- {u}' for d, u in M.TASKS[f] if d == 'end_anchored')
    SCH = FRM.obj(dict(subtypes={'type': 'array', 'items': {'type': 'string', 'enum': ST}}, end={'type': 'string', 'enum': ['icu_stay', 'hospital_stay', 'both', 'not_stated']}, quote=S))
    res = {w: FRM.ask(w, P.format(tasks=tasks, input=CR.render(f)), SCH, f'{f}@endsub') for w in ('claude', 'codex')}
    if not all(res.values()): return f, None
    a, b = sorted(set(res['claude']['subtypes'])), sorted(set(res['codex']['subtypes']))
    return f, dict(agree=bool(a) and a == b, subtypes=a if a == b else None, end=res['claude']['end'] if res['claude']['end'] == res['codex']['end'] else 'differ', claude=res['claude'], codex=res['codex'])


def main():
    EA = [f for f in M.STUDIES if 'end_anchored' in M.G[f]]
    print('studies', len(EA), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: R = dict(ex.map(one, EA))
    json.dump({f: v for f, v in R.items() if v}, open(OUTF, 'w'), ensure_ascii=False, indent=1)
    print(collections.Counter(tuple(v['subtypes']) if v['agree'] else 'differ' for v in R.values() if v))
    print('end', collections.Counter(v['end'] for v in R.values() if v))
    print('failed', [f for f, v in R.items() if v is None], flush=True)


if __name__ == '__main__':
    main()
