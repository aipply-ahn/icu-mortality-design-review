"""Check the relation between the printed evidence and the corrected coding (author decision on 의견요청25 v6, 2026-11-24,
item 4): rows modified in re-verification that mod_classify.py put under objective_omission or clear_error, plus the rows
whose classification the two AIs did not agree on (disagree) or that failed, for the four fields not re-coded by
structure_v6.py: validation.split_unit, validation.route, processing.fit_scope, processing.post_prediction_information.
A quote found in the report is not proof that the whole correction holds (e.g. a cross-validation sentence exists, but
which evaluation it belongs to is a further judgement). Both AIs read the whole report with the earlier and corrected
codings and judge the correction: supported (every changed part follows from the printed text and is linked to the right
task / dataset / evaluation), partly (name the part that does not hold), not_supported. Outcome: confirmed (both
supported), reverted (both not_supported: the earlier coding returns), disputed (otherwise; corrected coding kept with
corr_flag). Output runs/v2/corr_check.jsonl; --apply writes final_items.jsonl (before: final_items_before_corr_check.jsonl).
Usage: CODING_ITEMS=v2 corr_check.py [--workers N] | corr_check.py --apply"""
import collections, concurrent.futures as cf, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS, rules_v6 as R6, coding_author_v4 as A4
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'corr_check_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
ITEMS = ['validation.split_unit', 'validation.route', 'processing.fit_scope', 'processing.post_prediction_information']
PROMPT = """A systematic review of ICU mortality-prediction reports coded the items below. A re-verification corrected the
codings. Judge whether each correction holds against the WHOLE report (body, tables, figures, supplement), not only the
quoted pieces: a sentence that exists in the report does not by itself prove the correction (check which task, dataset,
model or evaluation it belongs to, and whether every changed part follows from printed text under the rules).
verdict: supported (every changed part holds and is correctly linked), partly (some part does not hold: name it),
not_supported (the earlier coding is better supported). Cite IDs.

GENERAL RULES
{rules}

FIELD RULES
{field_rules}
- {read_b}

ROWS
{rows}

REPORT
{input}"""


def one(f, rows, rules):
    items = [o['item'] for o in rows]
    txt = '\n\n'.join(f"[{o['item']}]\nEARLIER: {CS.show(o['before'])}\nCORRECTED: {CS.show(o['after'])}\nCLAIMED DIFFERENCES:\n" +
                      '\n'.join(f"- {d['type']}: {d['description']}" for d in o.get('differences', [])) for o in rows)
    p = PROMPT.format(rules='\n'.join(f'- {r}' for r in R6.general_rules()), read_b=A4.READ_B, rows=txt, input=CR.render(f),
                      field_rules='\n'.join(f'- {i}: {rules.get(i, "")}' for i in dict.fromkeys(items)))
    SCH = FRM.obj(dict(rows={'type': 'array', 'items': FRM.obj(dict(item={'type': 'string', 'enum': list(dict.fromkeys(items))},
                                                                   verdict={'type': 'string', 'enum': ['supported', 'partly', 'not_supported']}, problem=S, evidence_ids={'type': 'array', 'items': S}))}))
    res = {w: FRM.ask(w, p, SCH, f'{f}@corr-check') for w in ('claude', 'codex')}
    out = []
    for o in rows:
        g = {w: next((x for x in (r or {}).get('rows', []) if x['item'] == o['item']), None) for w, r in res.items()}
        v = [(g[w] or {}).get('verdict') for w in ('claude', 'codex')]
        oc = 'failed' if None in v else 'confirmed' if v == ['supported'] * 2 else 'reverted' if v == ['not_supported'] * 2 else 'disputed'
        out.append(dict(paper_id=f, item=o['item'], category=o['category'], claude=g['claude'], codex=g['codex'], outcome=oc))
    return out


def main():
    if '--apply' in sys.argv:
        b = os.path.join(OUT, 'final_items_before_corr_check.jsonl')
        if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'final_items.jsonl'), b)
        rows = [json.loads(l) for l in open(b)]; R = {(r['paper_id'], r['item']): r for r in rows}; n = collections.Counter()
        for o in map(json.loads, open(os.path.join(OUT, 'corr_check.jsonl'))):
            r = R[(o['paper_id'], o['item'])]; n[o['outcome']] += 1
            if o['outcome'] == 'reverted' and r.get('final_before_reverify'):
                r['final_reverify_reverted'] = r['final']; r['final'] = r['final_before_reverify']; r['how'] = (r.get('how') or '') + '+corr_reverted'
            elif o['outcome'] in ('disputed', 'failed'): r['corr_flag'] = o['outcome']
        with open(os.path.join(OUT, 'final_items.jsonl'), 'w') as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print('applied', dict(n)); return
    w = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 6
    cat = {(x['paper_id'], x['item']): x['category'] for x in map(json.loads, open(os.path.join(OUT, 'mod_classify.jsonl')))}
    by = collections.defaultdict(list)
    for o in map(json.loads, open(os.path.join(OUT, 'reverify.jsonl'))):
        k = (o['paper_id'], o['item'])
        if o['outcome'] == 'modified' and o['item'] in ITEMS and cat.get(k) in ('objective_omission', 'clear_error', 'disagree', 'failed'):
            by[o['paper_id']].append(dict(o, category=cat[k]))
    print('reports', len(by), 'rows', sum(map(len, by.values())), flush=True)
    rules = R6.field_rules()
    with cf.ThreadPoolExecutor(w) as ex: res = [y for x in ex.map(lambda f: one(f, by[f], rules), sorted(by)) for y in x]
    with open(os.path.join(OUT, 'corr_check.jsonl'), 'w') as f:
        for r in res: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    for c in ('objective_omission', 'clear_error', 'disagree', 'failed'):
        print(c, dict(collections.Counter(r['outcome'] for r in res if r['category'] == c)), flush=True)


if __name__ == '__main__':
    main()
