"""Field-level rule settlement of the open data-coding items (2026-11-20), as KNHANES tools/oct_search/
coding_field_rules.py (author there: do not settle open items one by one - per field find what goes wrong, agree on one
minimal rule in at most three cross-checked rounds, apply it to every open case, send only the rest to the author).
Input: runs/<ver>/items_r2.jsonl (consensus output); open = final is None with both codings present (A = Claude's
coding, B = Codex's; never shown which is which).
Per field (item) with open cases:
  R1  Claude and Codex each (independent, text only, isolated) read the item definition, the coding rules and up to 10
      open cases (codings as X / Y in hash order; printed text of the cited IDs) and give the recurring causes, whether
      the existing rules decide each, and ONE minimal rule for the field.
  R2  Each sees both R1 rules (P / Q, hash order) with the same cases and chooses P, Q or REVISED. Same P/Q by both ->
      agreed.
  R3  Each tests both R2 rules on their own on up to 6 other cases (ok / counterexample); a rule accepted by both is
      agreed (both accepted: the shorter); none -> rule question for the author.
Application (agreed fields): per open case both systems judge X / Y each on its own under the rule (insufficient = the
cited text does not let one judge). Accepted by both while the other not -> field_rule_A/B; both accepted -> the one
with more values (A on a tie); none accepted by anyone -> Codex writes the coding under the rule, Claude checks it, one
revision -> field_rule_write. Everything else stays for the author.
Output (runs/<ver>/): field_rules_calls.jsonl (raw), field_rules.json, field_rules_applied.jsonl, final_items.jsonl
(items_r2 with field-rule finals), author_queue.jsonl (still open). Usage: coding_field_rules.py [--workers N] [--fields a,b]"""
import collections, concurrent.futures as cf, hashlib, json, os, sys, threading
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_consensus as CS, coding_compare as CMP, coding_render as CR
OUT = RUN.OUT; CALLS = os.path.join(OUT, 'field_rules_calls.jsonl'); LOCK = threading.Lock(); ITEMS = RUN.ITEMS
S = {'type': 'string'}; B = {'type': 'boolean'}
def obj(props, req=None): return {'type': 'object', 'additionalProperties': False, 'required': req or list(props), 'properties': props}
SCH1 = obj(dict(causes={'type': 'array', 'items': obj(dict(cause=S, cases={'type': 'array', 'items': {'type': 'integer'}}, existing_rules_decide=B))},
                new_rule_needed=B, rule=S))
SCH2 = obj(dict(check_P=S, check_Q=S, choice={'type': 'string', 'enum': ['P', 'Q', 'REVISED']}, rule=S))
SCH3 = obj(dict(P_ok=B, P_counterexample=S, Q_ok=B, Q_counterexample=S))
SCHA = obj(dict(insufficient=B, X_ok=B, X_problem=S, Y_ok=B, Y_problem=S))
CHECK = obj(dict(verdict={'type': 'string', 'enum': ['ok', 'problem']}, problem=S))
HEAD = """You help settle the coding rules of a methodological systematic review of machine-learning models that predict
mortality of intensive care unit (ICU) patients from structured electronic health record data. Two independent coders
(shown as X and Y, in no particular order) coded the item below in many reports and disagree on the cases shown. The aim
is the simplest rule that makes the coding of this item consistent and accurate across all reports (Occam's razor: the
fewest causes and the fewest, shortest rules that explain the disagreements). Do not assume either coder is right. Where
the existing rules already decide a case, no new rule is needed: then the rule to state is the exact reading of the
existing rule. A rule must not let a coder infer what the printed text does not state (facts fixed by the data
construction under general rule 12 are stated). Write every rule in general terms for all reports: no case numbers, no
report-specific names.

CODING RULES (general)
{rules}

ITEM
{item}: {definition}
"""
R1 = HEAD + """
TASK: list the recurring causes of the disagreement (each cause with the case numbers it explains and whether the
existing rules already decide it), then give ONE rule for this item that settles them: a few sentences to be added to
the item definition (or, if the existing rules suffice, the exact reading of the existing rules for these cases).

CASES
{cases}"""
R2 = HEAD + """
Two rules were proposed for this item (P and Q, in no particular order):
P: {p}
Q: {q}

TASK: check each against the cases and the existing rules (check_P, check_Q: one or two sentences: what it gets right,
what it gets wrong or leaves open). Then choose P or Q if it is right and sufficient as written; otherwise REVISED and
write the revised rule (the simplest wording that is right). rule: the text of the rule you choose (copied when P/Q).
When P and Q differ only on a convention on which both are defensible, the simpler one wins: fewer distinctions, closer
to the wording of the item definition and the general rules, less judgement asked of the coder.

CASES
{cases}"""
R3 = HEAD + """
Two final candidate rules for this item (P and Q, in no particular order):
P: {p}
Q: {q}

TASK: test each rule on its own on the cases below (other cases of the same item, not used to write the rules).
P_ok: true if coding these cases by P gives correct, consistent codings that the printed text supports; false only with
a counterexample (P_counterexample: the case number and what P gets wrong; '' when P_ok). The same for Q. Judge each
rule on its own: both can be acceptable, or neither.

CASES
{cases}"""
APP = HEAD + """
AGREED RULE FOR THIS ITEM
{rule}

TASK: apply the agreed rule and the coding rules to this report and judge each coding on its own. X_ok: true if
coding X follows them and states nothing the printed text of the cited IDs does not support and misses nothing it
clearly states; differences of wording, order, unit naming or detail do not make it wrong. false only with the problem
named (X_problem; '' when X_ok). The same for Y. Both can be acceptable, or neither. insufficient: true only if the
printed text does not let you judge under the rule (do not guess then).

CODING X
{x}

CODING Y
{y}

PRINTED TEXT OF THE CITED IDS
{evidence}"""
WRITE = HEAD + """
AGREED RULE FOR THIS ITEM
{rule}

TASK: two codings (X, Y) were both found wrong under the rule ({problems}). Write the correct coding of this item for
this report following the rule, the coding rules and the printed text of the cited IDs; add nothing the cited text does
not state; cite only IDs listed below.

CODING X
{x}

CODING Y
{y}

PRINTED TEXT OF THE CITED IDS
{evidence}"""
VERIFY = HEAD + """
AGREED RULE FOR THIS ITEM
{rule}

TASK: a final coding was written for this report under the rule. Answer ok if it follows the rule and the coding rules
and states nothing the printed text of the cited IDs does not support and misses nothing it clearly states; otherwise
problem, naming it in one sentence (problem '' when ok).

FINAL CODING
{final}

PRINTED TEXT OF THE CITED IDS
{evidence}"""
_cache = None


def ask(who, prompt, sch, tag):
    global _cache
    ps = hashlib.sha256(prompt.encode()).hexdigest()
    with LOCK:
        if _cache is None:
            _cache = {}
            if os.path.exists(CALLS):
                for l in open(CALLS):
                    r = json.loads(l)
                    if r.get('answer'): _cache[(r['tag'], r['assessor'], r['prompt_sha256'])] = r['answer']
        if (tag, who, ps) in _cache: return _cache[(tag, who, ps)]
    res, err, meta = RUN.text_call(who, prompt, sch, tag)
    with LOCK:
        open(CALLS, 'a').write(json.dumps(dict(tag=tag, assessor=who, prompt_sha256=ps, answer=res, error=err, call=meta), ensure_ascii=False) + '\n')
        if res: _cache[(tag, who, ps)] = res
    return res


def both(prompt, sch, tag):
    with cf.ThreadPoolExecutor(2) as ex: return list(ex.map(lambda w: ask(w, prompt, sch, tag), ('claude', 'codex')))


def h(s): return int(hashlib.sha256(s.encode()).hexdigest(), 16)


_T = {}
def texts(fid):
    with LOCK:
        if fid in _T: return _T[fid]
    t = CMP.id_text(CR.render(fid))
    with LOCK: _T[fid] = t
    return t


def xy(q):
    """Coding X / Y of a case (hash order, as in the consensus); returns (x, y, x_is_A)."""
    return (q['codex'], q['claude'], False) if CS.swap(q['paper_id'], q['item']) else (q['claude'], q['codex'], True)


def evidence(q, x, y, cut=None):
    T = texts(q['paper_id']); ids = list(dict.fromkeys((x.get('evidence_ids') or []) + (y.get('evidence_ids') or [])))
    return ids, '\n'.join(f"[{i}] {T.get(i, '(ID not found)')[:cut] if cut else T.get(i, '(ID not found)')}" for i in ids) or '(no IDs cited)'


def case_block(qs, cut=800):
    out = []
    for k, q in enumerate(qs, 1):
        x, y, _ = xy(q); _, ev = evidence(q, x, y, cut)
        out.append(f"CASE {k} ({q['paper_id']})\n X: {CS.show(x)}\n Y: {CS.show(y)}\n printed text:\n" + '\n'.join('  ' + l for l in ev.splitlines()))
    return '\n\n'.join(out)


def pq(field, a, b, rnd): return (b, a, True) if h(field + rnd) % 2 else (a, b, False)


def kw(field): return dict(rules='\n'.join(f'- {r}' for r in ITEMS['general_rules']), item=field, definition=ITEMS['items'][field])


def settle(field, qs):
    qs = sorted(qs, key=lambda q: h(q['paper_id'] + field))
    s1, s3 = qs[:10], (qs[10:16] or qs[:6])
    rec = dict(field=field, cases=len(qs), sample=[q['paper_id'] for q in s1], test=[q['paper_id'] for q in s3])
    r1 = both(R1.format(cases=case_block(s1), **kw(field)), SCH1, f'field@{field}-r1')
    if not all(r1): return dict(rec, status='failed_r1')
    rec['r1'] = r1
    p, q, sw = pq(field, r1[0]['rule'], r1[1]['rule'], 'r2')
    r2 = both(R2.format(p=p, q=q, cases=case_block(s1), **kw(field)), SCH2, f'field@{field}-r2')
    if not all(r2): return dict(rec, status='failed_r2')
    rec['r2'] = r2; rec['r2_order'] = 'codex,claude' if sw else 'claude,codex'
    ch = [x['choice'] for x in r2]
    if ch[0] == ch[1] and ch[0] in ('P', 'Q'): return dict(rec, status='agreed_r2', rule={'P': p, 'Q': q}[ch[0]])
    p, q, sw = pq(field, r2[0]['rule'], r2[1]['rule'], 'r3')
    r3 = both(R3.format(p=p, q=q, cases=case_block(s3), **kw(field)), SCH3, f'field@{field}-r3')
    if not all(r3): return dict(rec, status='failed_r3')
    rec['r3'] = r3; rec['r3_rules'] = dict(P=p, Q=q)
    ok = [k for k in ('P', 'Q') if all(x[k + '_ok'] for x in r3)]
    if ok: return dict(rec, status='agreed_r3', rule=min((rec['r3_rules'][k] for k in ok), key=len))
    return dict(rec, status='no_agreement')


def write_one(q, rule, x, y, ev_ids, ev, problems, sfx=''):
    T = texts(q['paper_id']); k = dict(kw(q['item']), rule=rule, evidence=ev)
    sch = RUN.schema(q['group'])['properties']['items']['items']; tag = f"{q['paper_id']}@fieldwrite{sfx}-{q['item']}"
    fin = ask('codex', WRITE.format(x=CS.show(x), y=CS.show(y), problems=problems, **k), sch, tag)
    for rnd in ('', '-rev'):
        if not fin: return None, 'write failed'
        bad = [i for i in fin['evidence_ids'] if i not in T]
        if bad: fin['evidence_ids'] = [i for i in fin['evidence_ids'] if i in T]; fin['invalid_evidence_ids'] = bad
        chk = ask('claude', VERIFY.format(final=CS.show(fin), **k), CHECK, tag + '-check' + rnd)
        if not chk: return None, 'check failed'
        if chk['verdict'] == 'ok': return fin, ''
        if rnd: return None, chk['problem']
        fin = ask('codex', WRITE.format(x=CS.show(x), y=CS.show(y), problems=problems + '; a checker found a problem in an earlier draft ('
                                        + CS.show(fin) + '): ' + chk['problem'] + ' Fix it.', **k), sch, tag + '-rev')


def apply_case(q, rule):
    x, y, x_is_A = xy(q); ids, ev = evidence(q, x, y)
    a = both(APP.format(rule=rule, x=CS.show(x), y=CS.show(y), evidence=ev, **kw(q['item'])), SCHA, f"{q['paper_id']}@fieldapply-{q['item']}")
    if not all(a): return dict(outcome='open', why='call failed', answers=a)
    if any(z['insufficient'] for z in a): return dict(outcome='open', why='insufficient text under the rule', answers=a)
    okx, oky = all(z['X_ok'] for z in a), all(z['Y_ok'] for z in a)
    A_ok, B_ok = (okx, oky) if x_is_A else (oky, okx)
    if A_ok or B_ok:
        ab = ('B' if len(q['codex']['values']) > len(q['claude']['values']) else 'A') if A_ok and B_ok else ('A' if A_ok else 'B')
        return dict(outcome='field_rule_' + ab, final=q['claude' if ab == 'A' else 'codex'], answers=a)
    if not any(z['X_ok'] or z['Y_ok'] for z in a):
        fin, prob = write_one(q, rule, x, y, ids, ev, ' / '.join(z['X_problem'] + ' | ' + z['Y_problem'] for z in a))
        if fin: return dict(outcome='field_rule_write', final=fin, answers=a)
        return dict(outcome='open', why='write not accepted: ' + prob, answers=a)
    return dict(outcome='open', why='split: each system accepts a different coding', answers=a)


def main():
    workers = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 8
    only = sys.argv[sys.argv.index('--fields') + 1].split(',') if '--fields' in sys.argv else None
    rows = [json.loads(l) for l in open(os.path.join(OUT, 'items_r2.jsonl'))]
    Q = [r for r in rows if r['final'] is None and r.get('claude') and r.get('codex')]
    by = collections.defaultdict(list)
    for q in Q:
        if not only or q['item'] in only: by[q['item']].append(q)
    print('fields', len(by), 'cases', sum(map(len, by.values())), flush=True)
    with cf.ThreadPoolExecutor(workers) as ex: FR = dict(zip(by, ex.map(lambda f: settle(f, by[f]), by)))
    json.dump(FR, open(os.path.join(OUT, 'field_rules.json'), 'w'), ensure_ascii=False, indent=1)
    print('rules', dict(collections.Counter(v['status'] for v in FR.values())), flush=True)
    jobs = [(q, FR[f]['rule']) for f, qs in by.items() if FR[f].get('rule') for q in qs]
    with cf.ThreadPoolExecutor(workers) as ex: res = list(ex.map(lambda j: apply_case(*j), jobs))
    out = {(q['paper_id'], q['item']): r for (q, _), r in zip(jobs, res)}
    left, log = [], []
    for r in rows:
        if r['final'] is not None: continue
        k = (r['paper_id'], r['item']); o = out.get(k)
        if o and o['outcome'] != 'open': r['final'], r['how'] = o['final'], o['outcome']
        else:
            fr = FR.get(r['item'], {}); left.append(dict(r, field_rule=fr.get('rule'), field_rule_status=fr.get('status'), field_apply=o))
        if r['item'] in by and r.get('claude') and r.get('codex'):
            log.append(dict(paper_id=k[0], item=k[1], **{a: b for a, b in (o or dict(outcome='open', why=FR[r['item']]['status'])).items() if a != 'final'}))
    for name, data in (('final_items', rows), ('author_queue', left), ('field_rules_applied', log)):
        with open(os.path.join(OUT, name + '.jsonl'), 'w') as f:
            for x in data: f.write(json.dumps(x, ensure_ascii=False) + '\n')
    print('outcomes', dict(collections.Counter(x['outcome'] for x in log)), 'left', len(left), flush=True)
    print('field\tcases\tstatus\tresolved\tleft')
    for f, v in sorted(FR.items(), key=lambda z: -z[1]['cases']):
        n = sum(1 for x in log if x['item'] == f and x['outcome'] != 'open')
        print(f"{f}\t{v['cases']}\t{v['status']}\t{n}\t{v['cases'] - n}", flush=True)


if __name__ == '__main__':
    main()
