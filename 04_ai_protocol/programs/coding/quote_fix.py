"""Correct quotes that are not found in the report (author decision on 의견요청25 v7, 2026-11-25, item 3: quote fidelity is
corrected, not left to sensitivity analysis; whether the coding value holds is checked apart from whether the quote is exact).
Scope: every final coding row except performance.estimate (perf rows are checked with the analysis) with a quoted passage
that quote_check.py does not find anywhere in the input (structure items first reported by v7, same rule for all items).
1. Mechanical: the closest word window in the report pieces (cited pieces first) with similarity >= 0.92 after normalisation
   -> the quote is replaced by that printed text (formatting difference: symbols, line breaks, ligatures, small typos).
2. The rest, per report: one AI (alternating by report) reads the whole report and says for each quote: formatting (give the
   exact printed text), paraphrase (give the exact printed text it paraphrases, or a rewrite without quote marks),
   coder_words (the coder's own words in quote marks: rewrite without quote marks), not_in_report (nothing printed says it).
   For not_in_report it also says whether the coding value still holds on other printed pieces (holds + IDs / not_supported).
   An exact text must be found in the report mechanically; otherwise the other AI is asked once; still not found -> the quote
   is unquoted (marks removed, 'quote_unverified') rather than kept as a quote.
3. not_supported codings -> analysis_status='pending', evidence_issue (author list).
Output runs/v2/quote_fix.jsonl; --apply edits values / rationales in final_items.jsonl (before: final_items_before_quote_fix.jsonl)."""
import collections, concurrent.futures as cf, difflib, hashlib, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS, quote_check as QC
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'quote_fix_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
PROMPT = """Codings in a systematic review quote the report in quotation marks. The quotes below were not found in the report
text. For each, read the WHOLE report and say what it is:
- formatting: the passage is printed but differs in symbols, spacing, line breaks or small typos -> exact: the printed text,
  copied character for character from one piece, and its ID.
- paraphrase: it restates printed text -> exact: the printed text it restates (copied exactly, with ID) if one passage carries
  it; otherwise rewrite: the same content without quotation marks, as the coder's description.
- coder_words: the coder's own description put in quotation marks -> rewrite without quotation marks.
- not_in_report: nothing printed says it -> rewrite without quotation marks if the statement is still a fair description of
  other printed pieces, else empty; and holds: does the coding value (shown) still follow from other printed pieces?
  (holds with IDs / not_supported with the reason).
Copy exact text only from the report; never invent.

QUOTES
{quotes}

REPORT
{input}"""


def windows(raw, n):
    w = raw.split()
    for i in range(0, max(1, len(w) - n + 1)):
        for m in (n - 1, n, n + 1):
            if m > 0 and i + m <= len(w): yield ' '.join(w[i:i + m])


def best(q, T, ids):
    qn = QC.norm(q); n = len(q.split()); bestv = (0, None, None)
    for pool in (ids, [k for k in T if k not in ids]):
        for k in pool:
            t = T.get(k, '')
            if not t or len(t) < len(q) * 0.5: continue
            sm = difflib.SequenceMatcher(None, qn, '', autojunk=False)
            for w in windows(t, n):
                sm.set_seq2(QC.norm(w))
                if sm.real_quick_ratio() < 0.92 or sm.quick_ratio() < 0.92: continue
                r = sm.ratio()
                if r > bestv[0]: bestv = (r, w, k)
        if bestv[0] >= 0.92: break
    return bestv


def found(text, T):
    p = QC.norm(text); return bool(p) and any(p in QC.norm(v) for v in T.values())


def one(f, items):
    T = FRM.texts(f); out = []; ai = []
    for x in items:
        for raw in x['quotes']:
            r, w, k = best(raw, T, x['ids'])
            if w: out.append(dict(paper_id=f, item=x['item'], quote=raw, kind='formatting', action='replace', new=w, id=k, by='mechanical', sim=round(r, 3)))
            else: ai.append((x, raw))
    if ai:
        qs = '\n'.join(f"Q{i + 1} [{x['item']}] \"{raw}\"\n   coding value: {CS.show(x['final'])[:1500]}" for i, (x, raw) in enumerate(ai))
        SCH = FRM.obj(dict(quotes={'type': 'array', 'items': FRM.obj(dict(q={'type': 'string'}, kind={'type': 'string', 'enum': ['formatting', 'paraphrase', 'coder_words', 'not_in_report']},
                                                                            exact=S, id=S, rewrite=S, holds={'type': 'string', 'enum': ['holds', 'not_supported', 'not_applicable']}, reason=S, evidence_ids={'type': 'array', 'items': S}))}))
        order = ('claude', 'codex') if int(hashlib.sha256(f.encode()).hexdigest(), 16) % 2 == 0 else ('codex', 'claude')
        ans = {}
        for n, w in enumerate(order):
            pend = [i for i in range(len(ai)) if i not in ans or (ans[i].get('exact') and not found(ans[i]['exact'], T) and not ans[i].get('rewrite'))]
            if not pend: break
            sub = '\n'.join(f"Q{i + 1} [{ai[i][0]['item']}] \"{ai[i][1]}\"\n   coding value: {CS.show(ai[i][0]['final'])[:1500]}" for i in pend)
            res = FRM.ask(w, PROMPT.format(quotes=sub, input=CR.render(f)), SCH, f'{f}@quote-fix' + ('' if n == 0 else '-2'))
            for a in (res or {}).get('quotes', []):
                m = re.match(r'Q?(\d+)', a.get('q', '')); i = int(m.group(1)) - 1 if m else -1
                if i in pend and (i not in ans or (a.get('exact') and found(a['exact'], T)) or a.get('rewrite')): ans[i] = dict(a, by=w)
        for i, (x, raw) in enumerate(ai):
            a = ans.get(i)
            if not a: out.append(dict(paper_id=f, item=x['item'], quote=raw, kind='failed', action='unquote', new=raw, by=None)); continue
            if a.get('exact') and found(a['exact'], T): act, new = 'replace', a['exact']
            elif a.get('rewrite'): act, new = 'unquote', a['rewrite']
            else: act, new = 'unquote', raw
            out.append(dict(paper_id=f, item=x['item'], quote=raw, kind=a['kind'], action=act, new=new, id=a.get('id'), by=a['by'], holds=a.get('holds'), reason=a.get('reason'), evidence_ids=a.get('evidence_ids')))
    return out


def edit(s, q, act, new):
    if not s or q not in s: return s, False
    if act == 'replace': return s.replace(q, new.replace('"', "'")), True
    for pat in (r'"[^"]*' + re.escape(q) + r'[^"]*"', '“[^”]*' + re.escape(q) + '[^”]*”'):
        m = re.search(pat, s)
        if m: return s[:m.start()] + new + s[m.end():], True
    return s.replace(q, new), True


def main():
    if '--apply' in sys.argv:
        b = os.path.join(OUT, 'final_items_before_quote_fix.jsonl')
        if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'final_items.jsonl'), b)
        rows = [json.loads(l) for l in open(b)]; R = {(r['paper_id'], r['item']): r for r in rows}; n = collections.Counter()
        for o in map(json.loads, open(os.path.join(OUT, 'quote_fix.jsonl'))):
            r = R[(o['paper_id'], o['item'])]; f = r['final']; ok = False
            for v in f.get('values') or []:
                v['value'], e = edit(v.get('value'), o['quote'], o['action'], o['new']); ok |= e
            f['rationale'], e = edit(f.get('rationale'), o['quote'], o['action'], o['new']); ok |= e
            n[(o['kind'], o['action'], ok)] += 1
            r.setdefault('quote_fix', []).append(dict(kind=o['kind'], action=o['action'], applied=ok))
            if o['kind'] == 'failed': r['quote_unverified'] = True
            if o.get('holds') == 'not_supported':
                r['analysis_status'] = 'pending'; r['evidence_issue'] = dict(quote=o['quote'], reason=o.get('reason')); n['not_supported'] += 1
        with open(os.path.join(OUT, 'final_items.jsonl'), 'w') as fo:
            for r in rows: fo.write(json.dumps(r, ensure_ascii=False) + '\n')
        print('applied', {str(k): v for k, v in n.items()}); return
    rows = {(r['paper_id'], r['item']): r for r in map(json.loads, open(os.path.join(OUT, 'final_items.jsonl')))}
    by = collections.defaultdict(list)
    for x in map(json.loads, open(os.path.join(OUT, 'quote_check.jsonl'))):
        if x['item'] == 'performance.estimate': continue
        qs = list(dict.fromkeys(m[0] for m in x['missing'] if m[1] == 'not found'))
        if qs:
            r = rows[(x['paper_id'], x['item'])]; by[x['paper_id']].append(dict(item=x['item'], quotes=qs, ids=r['final'].get('evidence_ids') or [], final=r['final']))
    print('reports', len(by), 'rows', sum(map(len, by.values())), 'quotes', sum(len(y['quotes']) for v in by.values() for y in v), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: res = [y for x in ex.map(lambda f: one(f, by[f]), sorted(by)) for y in x]
    with open(os.path.join(OUT, 'quote_fix.jsonl'), 'w') as fo:
        for o in res: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(dict(collections.Counter((o['kind'], o['action'], o.get('by') == 'mechanical') for o in res)), 'not_supported', sum(o.get('holds') == 'not_supported' for o in res), flush=True)


if __name__ == '__main__':
    main()
