"""Evidence sufficiency check of all final rows of the fields where the sample of evidence_check.py found many problems,
and repair (2026-11-23). evidence_check.py (40 rows per field, whole input) found problems in 18/40 rows of
processing.fit_scope and 20/40 of validation.route (mostly 'partly': a step the fixed rule says to list is left out -
e.g. manual input-feature selection -, an excluded step is listed - model internals, loss / class weights, categorical
encoding -, or evaluations with printed values are left out or merged), and 7/40 of processing.post_prediction_information.
The re-check of coding_field_decide.py showed the judges only the cited pieces, so omissions could not be seen.
Fields checked in full (all final rows with a status other than not_reported): FULL below. For the other key fields
(validation.patient_overlap, use.clinical_stage) only the problem rows of the evidence_check sample are repaired.
Per row: Claude and Codex judge with the evidence_check prompt (whole input; same calls file, so sampled rows reuse
their answers). Problem (either not_supported, or both partly) -> Codex writes the final coding from the whole input,
the fixed rule and both judges' problems (coding_author_v3.TASK, no case direction), Claude checks (one revision); not
accepted -> roles swapped once (Claude writes, Codex checks, one revision); still not accepted -> the final stays and
the row is flagged (evidence_unresolved). Rows written by the author's direction (how author_v3*) are judged but not
rewritten (flagged only).
Output: runs/v2/evidence_fix.jsonl, final_items.jsonl updated (before: final_items_before_evidence_fix.jsonl).
Usage: CODING_ITEMS=v2 evidence_fix.py [--workers N]"""
import collections, concurrent.futures as cf, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS, coding_residual as CRS
import coding_author_v3 as A3, evidence_check as EC
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'evidence_check_calls.jsonl'); FRM._cache = None
FULL = ['processing.fit_scope', 'validation.route', 'processing.post_prediction_information']
DIRECTION = ("No case-specific direction. Two checkers read this report's whole input and found that the current final "
             "coding is not fully supported (problems below). Write the corrected final coding under the fixed rule: list "
             "every step / evaluation the rule asks for, leave out what the rule excludes, and use unclear or not_reported "
             "where the printed text does not settle a value.")


def judge(r, rules):
    T = FRM.texts(r['paper_id']); f = r['final']
    pr = EC.P.format(rule=rules.get(r['item']) or '(no field rule)', final=CS.show(f), cited='\n'.join(f"[{i}] {T.get(i, '(not found)')}" for i in f['evidence_ids']),
                     input=CR.render(r['paper_id']), **FRM.kw(r['item']))
    a = {who: FRM.ask(who, pr, EC.SCH, f"{r['paper_id']}@evcheck-{r['item']}") for who in ('claude', 'codex')}
    v = [z['verdict'] for z in a.values() if z]
    return a, ('not_supported' in v or (len(v) == 2 and v.count('partly') == 2)), len(v) == 2


def write(r, rule, probs, writer, checker, sfx):
    inp = CR.render(r['paper_id']); T = FRM.texts(r['paper_id']); kw = dict(FRM.kw(r['item']), rule=rule)
    sch = RUN.schema(r['group'])['properties']['items']['items']; tag = f"{r['paper_id']}@evfix{sfx}-{r['item']}"
    pr = probs
    for rnd in ('', '-rev'):
        fin = FRM.ask(writer, A3.TASK.format(remind=CRS.REMIND, principle=A3.PRINCIPLE, direction=DIRECTION, codings='current final: ' + CS.show(r['final']),
                                             problems=pr, input=inp, **kw), sch, tag + rnd)
        if not fin: return None, pr
        fin['item'] = r['item']
        bad = [i for i in fin['evidence_ids'] if i not in T]
        if bad: fin['evidence_ids'] = [i for i in fin['evidence_ids'] if i in T]; fin['invalid_evidence_ids'] = bad
        c = FRM.ask(checker, A3.CHK.format(principle=A3.PRINCIPLE, direction=DIRECTION, final=CS.show(fin), input=inp, **kw), FRM.CHECK, tag + rnd + '-check')
        if not c: return None, pr
        if c['verdict'] == 'ok': return fin, pr
        pr += f"\n- a checker found a problem in an earlier draft ({CS.show(fin)}): {c['problem']}"
    return None, pr


def one(r, rules):
    a, prob, both = judge(r, rules)
    rec = dict(paper_id=r['paper_id'], item=r['item'], how=r.get('how'), judges=a, problem=prob)
    if not both: return dict(rec, outcome='judge call failed')
    if not prob: return dict(rec, outcome='supported')
    if (r.get('how') or '').startswith('author_v3'): return dict(rec, outcome='evidence_unresolved (author direction kept)')
    rule = rules.get(r['item']) or '(no field rule: the item definition and the general rules apply)'
    probs = '\n'.join(f"- {w}: {z['verdict']}: {z['problem']}" for w, z in a.items() if z and z['verdict'] != 'supported')
    fin, pr = write(r, rule, probs, 'codex', 'claude', '')
    if fin: return dict(rec, outcome='evidence_fix', final=fin)
    fin, pr = write(r, rule, pr, 'claude', 'codex', '-swap')
    if fin: return dict(rec, outcome='evidence_fix_swap', final=fin)
    return dict(rec, outcome='evidence_unresolved', problems=pr)


def main():
    w = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 8
    b = os.path.join(OUT, 'final_items_before_evidence_fix.jsonl')
    if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'final_items.jsonl'), b)
    rows = [json.loads(l) for l in open(b)]
    rules = json.load(open(os.path.join(OUT, 'field_rules_decided.json')))['rules']
    samp_prob = {(x['paper_id'], x['item']) for x in map(json.loads, open(os.path.join(OUT, 'evidence_check.jsonl'))) if x['problem']}
    todo = [r for r in rows if r['final'] and r['final']['status'] != 'not_reported' and r['final'].get('evidence_ids')
            and (r['item'] in FULL or (r['paper_id'], r['item']) in samp_prob)]
    print('rows to check', len(todo), dict(collections.Counter(r['item'] for r in todo)), flush=True)
    with cf.ThreadPoolExecutor(w) as ex: res = list(ex.map(lambda r: one(r, rules), todo))
    for r, o in zip(todo, res):
        if o.get('final'):
            r['final_before_evidence_fix'] = r['final']; r['final'] = o['final']; r['how'] = (r.get('how') or '') + '+' + o['outcome']
        elif o['outcome'].startswith('evidence_unresolved'): r['evidence_flag'] = o['outcome']
    with open(os.path.join(OUT, 'final_items.jsonl'), 'w') as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    with open(os.path.join(OUT, 'evidence_fix.jsonl'), 'w') as f:
        for o in res: f.write(json.dumps(o, ensure_ascii=False) + '\n')
    for it in sorted({r['item'] for r in todo}):
        print(it, dict(collections.Counter(o['outcome'] for r, o in zip(todo, res) if r['item'] == it)), flush=True)


if __name__ == '__main__':
    main()
