"""Round-2 consensus of the coding, blind (2026-11-19). Lessons from the KNHANES coding (coding_consensus.py,
coding_rule_blind.py): a system shown its own coding keeps choosing it, and re-asks without the cited text get "cannot
judge". So from the first consensus round the two codings are shown as X and Y (order by a hash of report and item, so
neither system can tell which is its own), with the printed text of every cited ID, the item definition and the coding
rules. Per item each system answers:
  X | Y            this coding follows the item definition and the rules and the other does not;
  equivalent       both say the same thing (wording, order, unit naming or detail differ, not the coded facts);
  neither          both are wrong or each misses something: give the correct coding (status, values, evidence_ids).
Settled (how): both the same of X/Y -> that coding (consensus_A/B); both equivalent, or one equivalent and the other
X or Y -> the named coding, else A (consensus_equivalent); both neither with written codings that agree after
mechanical normalisation -> that coding (consensus_written). Everything else stays open for the field-rule round.
Output: runs/<ver>/consensus_calls.jsonl, runs/<ver>/items_r2.jsonl (one row per report x item: final or open).
Usage: coding_consensus.py [FT ...] [--workers N]"""
import concurrent.futures as cf, hashlib, json, os, sys, threading
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_compare as CMP, coding_render as CR
ITEMS = RUN.ITEMS; OUT = RUN.OUT; CALLS = os.path.join(OUT, 'consensus_calls.jsonl'); LOCK = threading.Lock()
S = {'type': 'string'}
CODING = {'type': 'object', 'additionalProperties': False, 'required': ['status', 'values', 'evidence_ids'],
          'properties': {'status': {'type': 'string', 'enum': RUN.STATUS},
                         'values': {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False, 'required': ['unit', 'value', 'kind'],
                                                               'properties': {'unit': S, 'value': S, 'kind': {'type': 'string', 'enum': RUN.KIND}}}},
                         'evidence_ids': {'type': 'array', 'items': S}}}
SCHEMA = {'type': 'object', 'additionalProperties': False, 'required': ['decisions'], 'properties': {'decisions': {'type': 'array', 'items': {
    'type': 'object', 'additionalProperties': False, 'required': ['item', 'x_correct', 'y_correct', 'reason', 'coding'],
    'properties': {'item': S, 'x_correct': {'type': 'boolean'}, 'y_correct': {'type': 'boolean'}, 'reason': S,
                   'coding': {'anyOf': [CODING, {'type': 'null'}]}}}}}}
PROMPT = """Two independent codings (X and Y) of items of one research report, for a methodological systematic review of
machine-learning mortality prediction in ICU patients from structured EHR data, differ. Judge EACH coding on its own
against the printed text of the cited IDs, the item definition and the coding rules - not against the other coding:
- x_correct: true if X codes the item correctly (right status; every coded fact supported; no stated fact of the item
  missing; differences of wording, order, unit naming, quoting or detail do not make it wrong);
- y_correct: the same for Y. Both can be true (they code the same facts) and both can be false.
- If both are false, give the correct coding in "coding" (status, values with unit, value, kind, and evidence_ids
  taken from the IDs below or from X and Y); otherwise coding = null.
Apply the rules literally. reason: one sentence naming the fact or rule that decides it.

CODING RULES
{rules}

ITEMS
{items}

PRINTED TEXT OF THE CITED IDS
{evidence}"""


def swap(fid, item): return int(hashlib.sha256((fid + item).encode()).hexdigest(), 16) % 2 == 1


def show(a):
    if not a: return '(no answer)'
    v = '; '.join(f"[{x['unit']}] {x['value']} ({x['kind']})" if x['unit'] else f"{x['value']} ({x['kind']})" for x in a.get('values') or [])
    inc = f" | inconsistency: {a['inconsistency']} {a.get('inconsistency_note') or ''}" if a.get('inconsistency') not in (None, 'none') else ''
    return f"status {a['status']} | values: {v or '[]'} | evidence: {', '.join(a.get('evidence_ids') or []) or '-'}{inc} | rationale: {a.get('rationale', '')}"


def ask(who, prompt, tag):
    ps = hashlib.sha256(prompt.encode()).hexdigest()
    if os.path.exists(CALLS):
        for l in open(CALLS):
            r = json.loads(l)
            if r['tag'] == tag and r['assessor'] == who and r['prompt_sha256'] == ps and r.get('answer'): return r['answer']
    res, err, meta = RUN.text_call(who, prompt, SCHEMA, tag)
    ok = res is not None and isinstance(res.get('decisions'), list)
    with LOCK, open(CALLS, 'a') as f:
        f.write(json.dumps(dict(tag=tag, assessor=who, prompt_sha256=ps, answer=res if ok else None, error=None if ok else err, call=meta), ensure_ascii=False) + '\n')
    return res if ok else None


def same_written(a, b):
    if not (a and b) or a['status'] != b['status']: return False
    return CMP.vals({'values': a['values']}) == CMP.vals({'values': b['values']})


def settle(fid, item, A, B, da, db):
    """da, db: judgements of claude, codex on X and Y; returns (final, how) or (None, why).
    A coding is taken when both judges accept it and at least one rejects the other (consensus_A/B), or when both
    accept both (consensus_equivalent: A). Both judges reject both and write codings that agree -> consensus_written."""
    x_is_a = not swap(fid, item)
    if not (da and db): return None, 'open (missing judgement)'
    acc = {}
    for d in (da, db):
        a_ok, b_ok = (d['x_correct'], d['y_correct']) if x_is_a else (d['y_correct'], d['x_correct'])
        acc.setdefault('A', []).append(a_ok); acc.setdefault('B', []).append(b_ok)
    A_ok, B_ok = all(acc['A']), all(acc['B'])
    if A_ok and B_ok: return A, 'consensus_equivalent'
    if A_ok and not any(acc['B']) or A_ok and not all(acc['B']): return A, 'consensus_A'
    if B_ok: return B, 'consensus_B'
    if not any(acc['A'] + acc['B']) and same_written(da.get('coding'), db.get('coding')):
        w = dict(da['coding']); w['rationale'] = da.get('reason', ''); return w, 'consensus_written'
    lab = lambda d: ('A' if (d['x_correct'] if x_is_a else d['y_correct']) else '') + ('B' if (d['y_correct'] if x_is_a else d['x_correct']) else '') or 'none'
    return None, f'open ({lab(da)} / {lab(db)})'


def one(fid, group, rows, T):
    lines = []
    for r in rows:
        a, b = r['claude'], r['codex']
        x, y = (a, b) if not swap(fid, r['item']) else (b, a)
        lines.append(f"- {r['item']}: {ITEMS['items'][r['item']]}\n  X: {show(x)}\n  Y: {show(y)}")
    ids = list(dict.fromkeys(i for r in rows for s in ('claude', 'codex') for i in ((r[s] or {}).get('evidence_ids') or [])))
    ev = '\n'.join(f'[{i}] {T.get(i, "(ID not found in the report)")}' for i in ids)
    p = PROMPT.format(rules='\n'.join(f'- {x}' for x in ITEMS['general_rules']), items='\n'.join(lines), evidence=ev or '(no IDs cited)')
    with cf.ThreadPoolExecutor(2) as ex:
        ra, rb = ex.map(lambda w: ask(w, p, f'{fid}@consensus-{group}'), ('claude', 'codex'))
    va = {d['item']: d for d in (ra or {}).get('decisions', [])}; vb = {d['item']: d for d in (rb or {}).get('decisions', [])}
    out = []
    for r in rows:
        fin, how = settle(fid, r['item'], r['claude'], r['codex'], va.get(r['item']), vb.get(r['item']))
        out.append(dict(paper_id=fid, group=group, item=r['item'], r1=r['cls'], how=how, final=fin,
                        claude=r['claude'], codex=r['codex'], d_claude=va.get(r['item']), d_codex=vb.get(r['item'])))
    return out


def main():
    want = [a for a in sys.argv[1:] if a.startswith('FT')]
    workers = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 6
    rows = [json.loads(l) for l in open(os.path.join(OUT, 'compare_r1.jsonl'))]
    rows = [r for r in rows if not want or r['paper_id'] in want]
    final = [dict(paper_id=r['paper_id'], group=r['group'], item=r['item'], r1=r['cls'], how='agree_r1', final=r['claude'], claude=r['claude'], codex=r['codex'])
             for r in rows if r['cls'] == 'AGREE']
    todo = {}
    for r in rows:
        if r['cls'] != 'AGREE' and r['claude'] and r['codex']: todo.setdefault((r['paper_id'], r['group']), []).append(r)
        elif r['cls'] == 'MISSING': final.append(dict(paper_id=r['paper_id'], group=r['group'], item=r['item'], r1='MISSING', how='open (missing answer)', final=None, claude=r['claude'], codex=r['codex']))
    texts = {}
    for fid in {k[0] for k in todo}: texts[fid] = CMP.id_text(CR.render(fid))
    print('consensus calls', 2 * len(todo), 'items', sum(len(v) for v in todo.values()), flush=True)
    with cf.ThreadPoolExecutor(workers) as ex:
        for res in ex.map(lambda kv: one(kv[0][0], kv[0][1], kv[1], texts[kv[0][0]]), todo.items()): final += res
    with open(os.path.join(OUT, 'items_r2.jsonl'), 'w') as f:
        for r in sorted(final, key=lambda r: (r['paper_id'], r['group'], r['item'])): f.write(json.dumps(r, ensure_ascii=False) + '\n')
    import collections
    c = collections.Counter(r['how'].split(' (')[0] for r in final)
    print(dict(c)); print('open', sum(1 for r in final if r['final'] is None), 'of', len(final))


if __name__ == '__main__':
    main()
