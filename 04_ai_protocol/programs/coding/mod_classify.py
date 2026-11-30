"""Classify every row modified in re-verification (runs/v2/reverify.jsonl, outcome modified) by the nature of the change
(v5 external review, 2026-11-24, request 4): objective omission / clear error / rule interpretation, with the rule or reading
the change depends on. Both AIs classify each row independently from the existing coding, the modified coding, the claimed
differences, the checker's note and the item's field rule; agreement gives the category, disagreement is kept as such.
For omission and error rows the classifier must give the printed text that settles the change; that quote is then checked
mechanically against the report text (found in the cited piece / elsewhere / not found). This classifies; it does not
decide correctness, and final_items.jsonl is not touched. Output runs/v2/mod_classify.jsonl (calls mod_classify_calls.jsonl).
Usage: CODING_ITEMS=v2 mod_classify.py [--workers N] [FT ...]"""
import collections, concurrent.futures as cf, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_consensus as CS, coding_author_v4 as A4
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'mod_classify_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
CATS = ['objective_omission', 'clear_error', 'rule_interpretation']
BASIS = ['reading_A_window_vs_record_or_single_time_point', 'reading_B_internal_holdout', 'repeated_vs_pooled_outputs',
         'end_anchored_placement', 'split_unit_inference', 'fit_scope_inference', 'route_classification',
         'post_prediction_information_judgement', 'task_unit_division', 'other_rule', 'none']
RULE12 = next(r for r in RUN.ITEMS['general_rules'] if r.startswith('Established by data construction'))
PROMPT = """A systematic review coded ICU mortality-prediction reports. An independent re-verification changed the codings below
(another AI accepted each change against the whole report). Classify the NATURE of each change; do not judge again which
coding is right.

- objective_omission: the report prints information (e.g. a second split, an extra validation dataset, another task,
  a stated time) that the earlier coding left out; adding it needs no interpretation, only the printed text.
- clear_error: the earlier coding states something a direct reading of the printed text contradicts or does not contain
  (wrong number or label, value attached to another task/dataset/model, a step the report does not describe).
- rule_interpretation: the printed text is the same for both codings and the change comes from how a rule or reading is
  applied to it (e.g. whether a fixed input window establishes one record per stay or a single-time-point design; whether
  an internal hold-out counts as a random split; whether pooled outputs make a repeated design; what establishes a split
  unit or a fit scope; how a validation route is classified). If any essential part of the change depends on such an
  application, choose rule_interpretation.
Give rule_basis (the rule or reading the change depends on; none for omission/error unless relevant) and, for
objective_omission or clear_error, settling_quote: the shortest printed phrase that settles the change, copied exactly
from the evidence shown, with its piece ID.

RULES REFERRED TO
- General rule 12: {rule12}
- {read_a}
- {read_b}
{field_rules}

ROWS
{rows}"""
SCH = FRM.obj(dict(rows={'type': 'array', 'items': FRM.obj(dict(
    item=S, category={'type': 'string', 'enum': CATS}, rule_basis={'type': 'string', 'enum': BASIS},
    settling_quote=S, settling_id=S, reason=S))}))


def norm(s): return re.sub(r'[^a-z0-9]+', '', (s or '').lower())


def merge(xs):
    """A classifier may split one item into sub-rows (item name with a suffix): any interpretation part makes the row
    rule_interpretation, else any error makes it clear_error, else omission; the first sub-row's quote is kept."""
    if not xs: return None
    if len(xs) == 1: return xs[0]
    cat = next(c for c in ('rule_interpretation', 'clear_error', 'objective_omission') if any(x['category'] == c for x in xs))
    m = dict(next(x for x in xs if x['category'] == cat)); m['category'] = cat; m['sub_rows'] = xs
    return m


def one(f, rows, rules):
    items = [o['item'] for o in rows]
    txt = '\n\n'.join(
        f"[{o['item']}]\nEARLIER: {CS.show(o['before'])}\nMODIFIED: {CS.show(o['after'])}\nDIFFERENCES:\n" +
        '\n'.join(f"- {d['type']}: {d['description']} | for earlier: {d['evidence_for_existing']} | for change: {d['evidence_for_change']}" for d in o.get('differences', [])) +
        '\nCHECKER: ' + ' / '.join(c.get('problem', '') for c in o.get('checks', [])) for o in rows)
    p = PROMPT.format(rule12=RULE12, read_a=A4.READ_A, read_b=A4.READ_B, rows=txt,
                      field_rules='\n'.join(f'- Field rule {i}: {rules.get(i, "")}' for i in dict.fromkeys(items)))
    res = {w: FRM.ask(w, p, SCH, f'{f}@mod-classify') for w in ('claude', 'codex')}
    T = {k: norm(v) for k, v in FRM.texts(f).items()}; allt = ' '.join(T.values()); out = []
    for o in rows:
        g = {w: merge([x for x in (r or {}).get('rows', []) if x['item'].split()[0].split(':')[0].strip() == o['item']]) for w, r in res.items()}
        def qc(x):
            if not x or x['category'] == 'rule_interpretation' or not x.get('settling_quote'): return None
            q = norm(x['settling_quote']); sid = (x.get('settling_id') or '').strip('[] ')
            return 'cited_piece' if q and sid in T and q in T[sid] else 'elsewhere' if q and q in allt else 'not_found'
        cc, cx = (g['claude'] or {}).get('category'), (g['codex'] or {}).get('category')
        out.append(dict(paper_id=f, item=o['item'], how_before=o.get('how_before'), verifier=o.get('verifier'),
                        diff_types=sorted({d['type'] for d in o.get('differences', [])}),
                        claude=g['claude'], codex=g['codex'], quote_claude=qc(g['claude']), quote_codex=qc(g['codex']),
                        category=cc if cc and cc == cx else 'failed' if not (cc and cx) else 'disagree',
                        basis=sorted({(g[w] or {}).get('rule_basis') for w in g if g[w]} - {None})))
    return out


def main():
    w = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 8
    ids = {a for a in sys.argv[1:] if a.startswith('FT')}
    rules = json.load(open(os.path.join(OUT, 'field_rules_decided.json')))['rules']
    by = collections.defaultdict(list)
    for o in map(json.loads, open(os.path.join(OUT, 'reverify.jsonl'))):
        if o['outcome'] == 'modified' and (not ids or o['paper_id'] in ids): by[o['paper_id']].append(o)
    print('reports', len(by), 'rows', sum(map(len, by.values())), flush=True)
    with cf.ThreadPoolExecutor(w) as ex: res = [y for x in ex.map(lambda f: one(f, by[f], rules), sorted(by)) for y in x]
    with open(os.path.join(OUT, 'mod_classify.jsonl'), 'w') as fo:
        for r in res: fo.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('category', dict(collections.Counter(r['category'] for r in res)), flush=True)
    for it in sorted({r['item'] for r in res}):
        print(it, dict(collections.Counter(r['category'] for r in res if r['item'] == it)), flush=True)


if __name__ == '__main__':
    main()
