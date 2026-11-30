"""Quote fidelity of final codings (2026-11-21; author's v2 review: check the evidence fidelity of the rewritten codings).
Mechanical, all final rows: every quoted passage (in "..." or “...”, at least 3 words) in a value or the rationale must
occur in the printed text of the coding's cited IDs (compared after NFKC (ligatures), normalising case, whitespace, quote marks, dashes
and ellipses; a quote with an ellipsis is split at the ellipsis and each part checked; consecutive cited pieces are joined, as a quote may run across a piece break). Elsewhere in the input -> 'other
ID'; nowhere -> 'not found'. Reported by how the final coding was reached, so the rewritten codings can be compared with
codings the two coders agreed on. A quote that is a phrase of the coding rules (general rules, item definitions, field rules) is
counted apart ('rule text': the coder quoted the rule, not the report). Output: runs/v2/quote_check.jsonl (rows with a quote outside the cited IDs) and a
summary. Usage: quote_check.py"""
import collections, json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rules_v6 as R6, coding_run as RUN, coding_field_rules as FRM
Q = re.compile(r'"([^"]{8,}?)"|“([^”]{8,}?)”')


def norm(s):
    s = unicodedata.normalize('NFKC', s).lower().replace('’', "'").replace('‘', "'").replace('–', '-').replace('—', '-').replace('−', '-')
    return re.sub(r'\s+', ' ', re.sub(r'[^\w%<>=.,;:()\[\]/+\'-]', ' ', s)).strip()


def quotes(f):
    for txt in [v.get('value', '') for v in f.get('values') or []] + [f.get('rationale') or '']:
      for m in Q.finditer(txt):
        q = m.group(1) or m.group(2)
        if q.count('(') != q.count(')') or q.lstrip()[:1] in '.,;:)': continue   # span between two separate quotes
        for part in re.split(r'\.\.\.|…|\[\.\.\.\]', q):
            p = norm(part)
            if len(p.split()) >= 3: yield part.strip(), p


def main():
    rules = norm(json.dumps({k: RUN.ITEMS[k] for k in ('general_rules', 'groups', 'items')}, ensure_ascii=False).replace('\\n', ' ')
                 + ' ' + ' '.join(json.load(open(os.path.join(RUN.OUT, 'field_rules_decided.json')))['rules'].values()) + ' ' + norm(FRM.HEAD) + ' ' + norm(R6.RULE12_V6 + ' ' + ' '.join(R6.FIELD_V6.values())))
    rows = [json.loads(l) for l in open(os.path.join(RUN.OUT, 'final_items.jsonl'))]
    tot, bad, out = collections.Counter(), collections.Counter(), []
    cache = {}
    for r in rows:
        f = r['final']
        if not f: continue
        h = r.get('how') or ''
        how = '+v6 (structure items)' if '+v6' in h else h.split('+')[0] + ('+reverify' if '+reverify' in h else '')
        if r['paper_id'] not in cache: cache = {r['paper_id']: {k: norm(v) for k, v in FRM.texts(r['paper_id']).items()}}
        T = cache[r['paper_id']]; cited = ' '.join(T.get(i, '') for i in f.get('evidence_ids') or []); allt = ' '.join(T.values())
        qs = [q for q in quotes(f) if q[1] not in rules]
        if not qs: continue
        tot[how] += 1
        miss = [(raw, 'other ID' if p in allt else 'not found') for raw, p in qs if p not in cited]
        if miss:
            bad[how] += 1; out.append(dict(paper_id=r['paper_id'], item=r['item'], how=how, missing=miss))
    with open(os.path.join(RUN.OUT, 'quote_check.jsonl'), 'w') as fo:
        for x in out: fo.write(json.dumps(x, ensure_ascii=False) + '\n')
    nf = collections.Counter(x['how'] for x in out if any(m[1] == 'not found' for m in x['missing']))
    print('how | rows with quotes | quote outside cited IDs | quote not in input')
    for k in sorted(tot, key=lambda k: -tot[k]):
        print(f"{k} | {tot[k]} | {bad[k]} ({bad[k] / tot[k]:.1%}) | {nf[k]} ({nf[k] / tot[k]:.1%})")


if __name__ == '__main__':
    main()
