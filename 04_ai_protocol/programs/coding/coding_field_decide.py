"""Rule decisions for the fields without an agreed rule and re-application (2026-11-20; author: '프롬프트.txt 반영해서
처리' = the external review of 의견요청25_코딩필드규칙_미합의_v1.md), as KNHANES tools/oct_search/coding_field_decide.py.
Rules: for each field in field_decisions_r1.json the decision is the review's ruling. Codex writes the field rule in
Occam form (core rule of one or two sentences plus at most two short exceptions, general terms) from the decision,
rules P and Q, the item definition and the general rules; Claude checks it (follows the decision, does not contradict
the item definition or the general rules); one revision; still a problem -> the decision text itself is the rule
(recorded as rule_source = decision). The common reading of the presence checks is appended to the rule of every
presence-check field. Fields with an agreed rule keep it.
Application: every open case (author_queue.jsonl, inputs kept as *_before_field_decide.jsonl) is judged as in
coding_field_rules.apply_case (same calls reused when the rule is unchanged). Cases left split, insufficient or with a
rejected write are not sent to the author on that ground: Codex re-reads the printed text of the cited IDs and writes
the coding under the rule (both judges' notes shown; unclear / not_reported where the printed text does not settle
it), Claude checks it, one revision. Only codings not accepted after the revision stay for the author.
Re-check of final rows (fields in recheck_final, rows already final with status reported, or unclear for
post_prediction_information): both systems check the final coding under the decided rule; both ok -> kept; otherwise
rewritten as above (how field_decide_recheck). Mechanical change of task.time_of_day_discussed 'no' rows.
Output (runs/<ver>/): field_decide_calls.jsonl (raw), field_rules_decided.json, field_decide_applied.jsonl,
final_items.jsonl / author_queue.jsonl updated. Usage: coding_field_decide.py [--workers N]"""
import collections, concurrent.futures as cf, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_consensus as CS, coding_field_rules as FRM
OUT = RUN.OUT; ITEMS = RUN.ITEMS
FRM.CALLS = os.path.join(OUT, 'field_decide_calls.jsonl'); FRM._cache = {}
for _f in (os.path.join(OUT, 'field_rules_calls.jsonl'), FRM.CALLS):
    if os.path.exists(_f):
        for _l in open(_f):
            _r = json.loads(_l)
            if _r.get('answer'): FRM._cache[(_r['tag'], _r['assessor'], _r['prompt_sha256'])] = _r['answer']
DEC = json.load(open(os.path.join(HERE, 'field_decisions_r1.json')))
PRESENCE = ['performance.auroc', 'performance.auprc_prevalence', 'performance.calibration', 'performance.brier', 'performance.comparison_test',
            'performance.alarm_simulation', 'performance.alarm_burden', 'performance.warning_time', 'reporting.guideline']
RULE = FRM.obj(dict(rule=FRM.S))
DRAFT = FRM.HEAD + """
Two coders proposed different rules for this item (P, Q); the author decided how to settle it (DECISION). Write the rule
for this item in Occam form: a core rule of one or two sentences, then at most two short exceptions only if the decision
requires them. Follow the decision exactly; general terms for all reports (no case numbers or report names); do not
contradict the item definition or the general rules; keep the existing value categories of the item.

P: {p}
Q: {q}

DECISION
{decision}"""
CHECKR = FRM.HEAD + """
Check a rule written for this item from the author's decision. Answer ok if the rule follows the decision (nothing
dropped that changes a coding, nothing added), is in general terms and does not contradict the item definition or the
general rules; otherwise problem, naming it in one sentence (problem '' when ok).

DECISION
{decision}

RULE
{rule}"""


def draft(field):
    fr = json.load(open(os.path.join(OUT, 'field_rules.json'))).get(field, {})
    p, q = (fr.get('r3_rules') or {}).get('P', ''), (fr.get('r3_rules') or {}).get('Q', '')
    d = DEC['fields'][field]; kw = FRM.kw(field); tag = f'decide@{field}'
    r = FRM.ask('codex', DRAFT.format(p=p, q=q, decision=d, **kw), RULE, tag)
    if not r: return dict(rule=d, rule_source='decision (draft failed)')
    c = FRM.ask('claude', CHECKR.format(decision=d, rule=r['rule'], **kw), FRM.CHECK, tag + '-check')
    if c and c['verdict'] == 'ok': return dict(rule=r['rule'], rule_source='drafted')
    r2 = FRM.ask('codex', DRAFT.format(p=p, q=q, decision=d + '\nA checker found a problem in an earlier draft (' + r['rule'] + '): '
                                       + (c or {}).get('problem', 'check failed') + ' Fix it.', **kw), RULE, tag + '-rev')
    c2 = r2 and FRM.ask('claude', CHECKR.format(decision=d, rule=r2['rule'], **kw), FRM.CHECK, tag + '-check2')
    if c2 and c2['verdict'] == 'ok': return dict(rule=r2['rule'], rule_source='drafted (revised)', first_problem=c['problem'] if c else '')
    return dict(rule=d, rule_source='decision (draft not accepted)', problem=(c2 or c or {}).get('problem', ''))


def rewrite(q, rule, notes, tag_sfx=''):
    x, y, _ = FRM.xy(q); ids, ev = FRM.evidence(q, x, y)
    pr = (notes + ' Re-read the printed text of the cited IDs; where it does not settle the item use unclear or not_reported as the rules say.')
    return FRM.write_one(q, rule, x, y, ids, ev, pr, tag_sfx)


def notes_of(a):
    return ' / '.join(f"X: {z['X_problem'] or 'ok'} | Y: {z['Y_problem'] or 'ok'}" + (' (insufficient)' if z.get('insufficient') else '') for z in (a or []) if z)


def settle_case(q, rule):
    r = FRM.apply_case(q, rule)
    if r['outcome'] != 'open': return r
    fin, prob = rewrite(q, rule, 'Earlier judgements under the rule: ' + notes_of(r.get('answers')) + '.', '#d')
    if fin: return dict(outcome='field_decide_write', final=fin, answers=r.get('answers'), before=r.get('why'))
    return dict(outcome='open', why='rewrite not accepted: ' + prob, answers=r.get('answers'), before=r.get('why'))


def recheck(row, rule):
    f = row['final']; q = dict(row, claude=f, codex=f)
    _, ev = FRM.evidence(q, f, f); kw = dict(FRM.kw(row['item']), rule=rule, evidence=ev)
    a = FRM.both(FRM.VERIFY.format(final=CS.show(f), **kw), FRM.CHECK, f"{row['paper_id']}@recheck-{row['item']}")
    if all(a) and all(z['verdict'] == 'ok' for z in a): return dict(outcome='recheck_ok', answers=a)
    if not all(a): return dict(outcome='recheck_failed_call', answers=a)
    q = dict(row, claude=f, codex=f)
    fin, prob = rewrite(q, rule, 'A final coding was checked under the rule: ' + ' / '.join(z['problem'] for z in a if z['verdict'] != 'ok') + '.', '#r')
    if fin: return dict(outcome='field_decide_recheck', final=fin, answers=a, before=f)
    return dict(outcome='recheck_open', why=prob, answers=a)


def main():
    workers = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 10
    for n in ('final_items', 'author_queue'):
        b = os.path.join(OUT, f'{n}_before_field_decide.jsonl')
        if not os.path.exists(b): shutil.copy(os.path.join(OUT, n + '.jsonl'), b)
    rows = [json.loads(l) for l in open(os.path.join(OUT, 'final_items_before_field_decide.jsonl'))]; R = {(r['paper_id'], r['item']): r for r in rows}
    Q = [json.loads(l) for l in open(os.path.join(OUT, 'author_queue_before_field_decide.jsonl'))]
    FR = json.load(open(os.path.join(OUT, 'field_rules.json')))
    fields = list(DEC['fields'])
    with cf.ThreadPoolExecutor(workers) as ex: D = dict(zip(fields, ex.map(draft, fields)))
    rules = {f: v['rule'] for f, v in FR.items() if v.get('rule')}
    for f, v in D.items(): rules[f] = v['rule']
    for f in PRESENCE:
        if f in rules: rules[f] = rules[f] + ' Common reading: ' + DEC['common']
    json.dump(dict(decided=D, rules=rules, common=DEC['common']), open(os.path.join(OUT, 'field_rules_decided.json'), 'w'), ensure_ascii=False, indent=1)
    print('rules', collections.Counter(v['rule_source'].split(' (')[0] for v in D.values()), flush=True)
    jobs = [q for q in Q if q.get('claude') and q.get('codex') and q['item'] in rules]
    with cf.ThreadPoolExecutor(workers) as ex: res = list(ex.map(lambda q: settle_case(q, rules[q['item']]), jobs))
    out = {(q['paper_id'], q['item']): r for q, r in zip(jobs, res)}
    rc = []
    for r in rows:
        if r['final'] is None or r['item'] not in DEC['recheck_final']: continue
        st = r['final']['status']
        if st == 'reported' or (st == 'unclear' and r['item'] == 'processing.post_prediction_information'): rc.append(r)
    print('cases', len(jobs), 'recheck', len(rc), flush=True)
    with cf.ThreadPoolExecutor(workers) as ex: rres = list(ex.map(lambda r: recheck(r, rules[r['item']]), rc))
    log, left = [], []
    for q in Q:
        k = (q['paper_id'], q['item']); o = out.get(k)
        if o and o['outcome'] != 'open': R[k]['final'], R[k]['how'] = o['final'], o['outcome']
        else: left.append(dict(q, field_rule=rules.get(q['item']), field_decide=o))
        log.append(dict(paper_id=k[0], item=k[1], stage='open_case', **{a: b for a, b in (o or dict(outcome='open', why='no rule or missing coding')).items() if a != 'final'}))
    for r, o in zip(rc, rres):
        k = (r['paper_id'], r['item'])
        if o['outcome'] == 'field_decide_recheck': R[k]['final_before_recheck'] = R[k]['final']; R[k]['final'], R[k]['how'] = o['final'], o['outcome']
        elif o['outcome'] in ('recheck_open', 'recheck_failed_call'):
            R[k]['final_before_recheck'] = R[k]['final']; R[k]['final'] = None; R[k]['how'] = 'open (' + o['outcome'] + ')'
            left.append(dict(R[k], field_rule=rules[r['item']], field_decide=o))
        log.append(dict(paper_id=k[0], item=k[1], stage='recheck', **{a: b for a, b in o.items() if a != 'final'}))
    n_mech = 0
    for r in rows:  # item definition of task.time_of_day_discussed: no discussion -> not_reported
        f = r['final']
        if r['item'] == 'task.time_of_day_discussed' and f and f['status'] == 'reported' and all(v['value'].strip().lower().startswith('no') for v in f['values']):
            r['final_before_mechanical'] = f; nf = dict(f, status='not_reported', values=[], evidence_ids=f['evidence_ids'])
            nf['rationale'] = (f.get('rationale') or '') + ' [Earlier value: ' + '; '.join(v['value'] for v in f['values']) + '. Item definition: no discussion -> not_reported (author 2026-11-20).]'
            r['final'] = nf; r['how'] = (r.get('how') or '') + '+mechanical_tod'; n_mech += 1
    for name, data in (('final_items', rows), ('author_queue', left), ('field_decide_applied', log)):
        with open(os.path.join(OUT, name + '.jsonl'), 'w') as f:
            for x in data: f.write(json.dumps(x, ensure_ascii=False) + '\n')
    print('open cases', dict(collections.Counter(x['outcome'] for x in log if x['stage'] == 'open_case')), flush=True)
    print('recheck', dict(collections.Counter(x['outcome'] for x in log if x['stage'] == 'recheck')), 'mechanical tod', n_mech, flush=True)
    print('left for author', len(left), 'final open', sum(1 for r in rows if r['final'] is None), 'of', len(rows), flush=True)


if __name__ == '__main__':
    main()
