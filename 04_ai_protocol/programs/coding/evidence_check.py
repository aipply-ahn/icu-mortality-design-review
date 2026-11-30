"""Evidence sufficiency of final codings of the key fields (2026-11-21; external review of 의견요청25 v3: not only whether a
quote is printed, but whether the cited text supports the coded value). Fields: processing.post_prediction_information,
processing.fit_scope, validation.route, validation.patient_overlap, use.clinical_stage. Sample: 40 final rows per field
with a coding other than not_reported, drawn at random (seed fixed), stratified by how the coding was reached (rows
written in the rule / decision / residual stages vs rows the two coders agreed on or settled by consensus, 20 each when
available). Claude and Codex each judge every row from the cited pieces and the whole input:
  supported      the cited printed text establishes the value as coded (status, each value, its scope)
  partly         some value or its scope goes beyond what the cited text establishes, or a needed piece is not cited
  not_supported  the cited text does not establish the value, or establishes something else
A row is counted as a problem when either judge says not_supported, or both say partly.
Output: runs/v2/evidence_check.jsonl; summary printed. Usage: CODING_ITEMS=v2 evidence_check.py [--workers N]"""
import collections, concurrent.futures as cf, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS
OUT = RUN.OUT; FRM.CALLS = os.path.join(OUT, 'evidence_check_calls.jsonl'); FRM._cache = None
FIELDS = ['processing.post_prediction_information', 'processing.fit_scope', 'validation.route', 'validation.patient_overlap', 'use.clinical_stage']
WRITTEN = ('field_rule_write', 'field_decide_write', 'field_decide_recheck', 'residual_settled', 'residual_input_gap', 'author_v3', 'author_v3_unconfirmed', 'consensus_written')
SCH = FRM.obj(dict(verdict={'type': 'string', 'enum': ['supported', 'partly', 'not_supported']}, problem={'type': 'string'}))
P = FRM.HEAD + """
FIXED RULE FOR THIS ITEM
{rule}

TASK: judge whether the printed text cited by the coding below supports the coded value. supported = the cited text
establishes the status and every value as coded, including its scope (which tasks, models, steps, data); partly = some
value or scope goes beyond what the cited text establishes, or the coding depends on text it does not cite; not_supported
= the cited text does not establish the value or establishes something else. Use the whole input to judge, but the
coding must rest on printed text. problem: '' or one sentence.

CODING
{final}

CITED PIECES
{cited}

INPUT OF THE REPORT
{input}"""


def main():
    w = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 8
    rows = [json.loads(l) for l in open(os.path.join(OUT, 'final_items.jsonl'))]
    rules = json.load(open(os.path.join(OUT, 'field_rules_decided.json')))['rules']
    rnd = random.Random(20261121); samp = []
    for f in FIELDS:
        cand = [r for r in rows if r['item'] == f and r['final'] and r['final']['status'] != 'not_reported' and r['final'].get('evidence_ids')]
        wr = [r for r in cand if (r.get('how') or '').split('+')[0] in WRITTEN]; ag = [r for r in cand if r not in wr]
        a = rnd.sample(wr, min(20, len(wr))); b = rnd.sample(ag, min(40 - len(a), len(ag)))
        samp += [(r, 'written') for r in a] + [(r, 'agreed') for r in b]
    def one(x):
        r, st = x; T = FRM.texts(r['paper_id']); f = r['final']
        pr = P.format(rule=rules.get(r['item']) or '(no field rule)', final=CS.show(f), cited='\n'.join(f"[{i}] {T.get(i, '(not found)')}" for i in f['evidence_ids']),
                      input=CR.render(r['paper_id']), **FRM.kw(r['item']))
        a = {who: FRM.ask(who, pr, SCH, f"{r['paper_id']}@evcheck-{r['item']}") for who in ('claude', 'codex')}
        v = [z['verdict'] for z in a.values() if z]
        prob = 'not_supported' in v or (len(v) == 2 and v.count('partly') == 2)
        return dict(paper_id=r['paper_id'], item=r['item'], how=r.get('how'), stratum=st, judges=a, problem=prob)
    with cf.ThreadPoolExecutor(w) as ex: res = list(ex.map(one, samp))
    with open(os.path.join(OUT, 'evidence_check.jsonl'), 'w') as fo:
        for x in res: fo.write(json.dumps(x, ensure_ascii=False) + '\n')
    for f in FIELDS:
        for st in ('written', 'agreed'):
            xs = [x for x in res if x['item'] == f and x['stratum'] == st]
            if xs: print(f"{f} | {st} | {len(xs)} | problem {sum(x['problem'] for x in xs)} | " + str(dict(collections.Counter(z['verdict'] for x in xs for z in x['judges'].values() if z))), flush=True)


if __name__ == '__main__':
    main()
