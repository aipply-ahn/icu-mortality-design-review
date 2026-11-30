"""Evidence link of key rows whose quotes were unquoted by quote_fix.py (v8 review, item 4: removing quotation marks does not
show the coding is sufficiently supported). Key items: task.design, task.schedule, task.prediction_time, task.history_start,
validation.route, validation.split_unit. Both AIs read the cited pieces and the whole report: does the coding value follow
from the cited pieces (supported / partly / not_supported, with the pieces that do support it)? Both supported -> kept (any
supporting IDs named by both are added); otherwise analysis_status='pending' with evidence_issue. Output
runs/v2/key_link_check.jsonl; --apply (before: final_items_before_key_link.jsonl)."""
import collections, concurrent.futures as cf, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS
OUT = RUN.OUT; FRM.CALLS = os.path.join(OUT, 'key_link_check_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
K = {'task.design', 'task.schedule', 'task.prediction_time', 'task.history_start', 'validation.route', 'validation.split_unit'}
P = """A coding of an ICU mortality-prediction report is shown with its cited evidence IDs. Some of its quotations were removed
because they were not printed verbatim. Judge whether the coding value (every value entry) follows from the printed pieces
it cites, and if not, whether other printed pieces support it: verdict supported (cited or other pieces support every entry:
list them in support_ids), partly (name the entry that is not supported), not_supported. Cite IDs.

CODING [{item}]
{coding}

REPORT
{input}"""


def one(f, item, final):
    SCH = FRM.obj(dict(verdict={'type': 'string', 'enum': ['supported', 'partly', 'not_supported']}, support_ids={'type': 'array', 'items': S}, problem=S))
    res = {w: FRM.ask(w, P.format(item=item, coding=CS.show(final), input=CR.render(f)), SCH, f'{f}@key-link:{item}') for w in ('claude', 'codex')}
    v = [(res[w] or {}).get('verdict') for w in res]
    return dict(paper_id=f, item=item, claude=res['claude'], codex=res['codex'], outcome='kept' if v == ['supported'] * 2 else 'pending')


def main():
    rows = [json.loads(l) for l in open(os.path.join(OUT, 'final_items.jsonl'))]
    if '--apply' in sys.argv:
        b = os.path.join(OUT, 'final_items_before_key_link.jsonl')
        if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'final_items.jsonl'), b)
        rows = [json.loads(l) for l in open(b)]; R = {(r['paper_id'], r['item']): r for r in rows}; n = collections.Counter()
        for o in map(json.loads, open(os.path.join(OUT, 'key_link_check.jsonl'))):
            r = R[(o['paper_id'], o['item'])]; n[o['outcome']] += 1; T = FRM.texts(o['paper_id'])
            if o['outcome'] == 'kept':
                add = [i for i in set(o['claude']['support_ids']) & set(o['codex']['support_ids']) if i in T and i not in r['final'].get('evidence_ids', [])]
                r['final']['evidence_ids'] = r['final'].get('evidence_ids', []) + add
            else:
                r['analysis_status'] = 'pending'; r['evidence_issue'] = dict(source='key_link_check', claude=o['claude'], codex=o['codex'])
        with open(os.path.join(OUT, 'final_items.jsonl'), 'w') as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print('applied', dict(n)); return
    todo = [(r['paper_id'], r['item'], r['final']) for r in rows if r['item'] in K and r.get('analysis_status') != 'pending'
            and any(q.get('action') == 'unquote' for q in r.get('quote_fix', []))]
    print('rows', len(todo), flush=True)
    with cf.ThreadPoolExecutor(6) as ex: res = list(ex.map(lambda t: one(*t), todo))
    with open(os.path.join(OUT, 'key_link_check.jsonl'), 'w') as fo:
        for o in res: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(dict(collections.Counter(o['outcome'] for o in res)), flush=True)


if __name__ == '__main__':
    main()
