"""Sort and settle the rows still flagged after v7 (author decision on 의견요청25 v7, 2026-11-25, item 2). Flags: v6_flag
(structure_v6 unresolved), design_flag (premise / repeated checks), reverify_flag, corr_flag. One round, no consensus loop:
per report, one AI (alternating by report) reads the whole report and every competing coding of each flagged row and
classifies the disagreement:
  info_absent      - the report does not print what the item needs -> not_reported / unclear (conservative category)
  task_mixing      - the codings mix facts of different tasks / datasets / evaluations -> split per task
  text_decides     - printed text read under the fixed rules decides between the codings (or a combination)
  substantive      - a genuine interpretive conflict the rules do not settle -> author (coding: give the more conservative reading)
and writes the settled coding for the first three. The other AI checks each row (accept / reject, with its own class).
Accepted and not substantive for either AI -> settled (final replaced, flags removed, how += '+settle'). Not accepted and one AI
classes it info_absent -> conservative unclear (no values). Otherwise the row is
an author issue: the current value is kept only for reference, analysis_status='pending' (not used as a verified value in
the main analysis), author_issue = both AIs' positions. Output runs/v2/unresolved_resolve.jsonl; --apply writes
final_items.jsonl (before: final_items_before_settle.jsonl)."""
import collections, concurrent.futures as cf, hashlib, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS, rules_v6 as R6, rules_v7 as R7, coding_author_v4 as A4, reverify as RV
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'settle_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
FLAGS = ('v6_flag', 'design_flag', 'reverify_flag', 'corr_flag')
CLASSES = ['info_absent', 'task_mixing', 'text_decides', 'substantive']
INTRO = """You are settling coding disagreements left open in a methodological systematic review of machine-learning models
that predict mortality of ICU patients from structured EHR data. Several earlier codings of each item below disagree. None of
them is right by default. Read the WHOLE report (body, tables, figures, supplement) and apply the rules as written.

GENERAL RULES
{rules}

FIELD RULES
{field_rules}
- {read_b}

Classify each disagreement:
- info_absent: the report does not print what the item needs. Settle with not_reported (nothing addressed) or unclear (addressed
  but left open), keeping any established part.
- task_mixing: the codings mix facts of different tasks, datasets or evaluations. Settle by giving one value per task / dataset.
- text_decides: printed text read under the rules decides (one coding, a combination, or a correction).
- substantive: a genuine interpretive conflict that the rules as written do not settle. Do not force a coding; state both
  positions and the printed pieces they rest on (in positions), and give the more conservative coding in coding.
Quote only printed text, copied exactly; cite IDs.
"""
WRITE = INTRO + """
ROWS
{rows}

REPORT
{input}"""
CHECK = INTRO + """
For each row, a settlement was written. Judge it against the whole report: accept (class and coding correct, complete,
correctly linked) or reject (say why, citing IDs). Give your own class.

ROWS
{rows}

REPORT
{input}"""


def positions(r, ctx):
    k = (r['paper_id'], r['item']); L = [f"CURRENT VALUE: {CS.show(r['final'])}"]
    if k in ctx['v6'] and r.get('v6_flag'):
        o = ctx['v6'][k]; L += [f"V6 BLIND CODER 1: {CS.show(o.get('blind_claude'))}", f"V6 BLIND CODER 2: {CS.show(o.get('blind_codex'))}"]
        if o.get('proposed'): L += [f"V6 RECONCILED (rejected): {CS.show(o['proposed'])}", 'V6 CHECKER: ' + ' | '.join(c.get('problem', '') for c in o.get('checks', []))]
    if r['item'] == 'task.design' and r.get('design_flag'):
        for src in ('premise', 'repeated'):
            o = ctx[src].get(r['paper_id'])
            if o and o.get('claude'):
                L += [f"{src.upper()} CHECK CODER 1: {CS.show(o['claude'].get('coding'))}", f"{src.upper()} CHECK CODER 2: {CS.show(o['codex'].get('coding'))}"]
                if src == 'repeated': L += ['STRUCTURES: ' + '; '.join(f"{w}: " + ', '.join(f"{t['task']}={t['structure']}" for t in o[w]['tasks']) for w in ('claude', 'codex'))]
    if r.get('reverify_flag') and k in ctx['rv']:
        o = ctx['rv'][k]; L += [f"RE-VERIFICATION BLIND: {CS.show(o.get('blind'))}", f"RE-VERIFICATION PROPOSAL: {CS.show(o.get('proposed'))}",
                                'RE-VERIFICATION CHECKER: ' + ' | '.join(c.get('problem', '') for c in o.get('checks', []))]
    if r.get('corr_flag') and k in ctx['corr']:
        o = ctx['corr'][k]; L += [f"EARLIER VALUE (before re-verification): {CS.show(r.get('final_before_reverify'))}"] + \
            [f"CORRECTION CHECK {w}: {(o.get(w) or {}).get('verdict')} - {(o.get(w) or {}).get('problem', '')}" for w in ('claude', 'codex')]
    return '\n'.join(L)


def one(f, rows, ctx, rules):
    items = [r['item'] for r in rows]
    txt = '\n\n'.join(f"[{r['item']}] flags: {', '.join(x + '=' + str(r[x]) for x in FLAGS if r.get(x))}\n{positions(r, ctx)}" for r in rows)
    K = dict(rules='\n'.join(f'- {x}' for x in R7.general_rules()), field_rules='\n'.join(f'- {i}: {rules.get(i, "")}' for i in dict.fromkeys(items)), read_b=A4.READ_B, input=CR.render(f))
    ISCH = RV.item_schema(list(dict.fromkeys(items)))
    WS = FRM.obj(dict(rows={'type': 'array', 'items': FRM.obj(dict(item={'type': 'string', 'enum': list(dict.fromkeys(items))}, cls={'type': 'string', 'enum': CLASSES},
                                                                  coding=ISCH, positions=S, rationale=S))}))
    w = ('claude', 'codex')[int(hashlib.sha256(f.encode()).hexdigest(), 16) % 2]; c = 'codex' if w == 'claude' else 'claude'
    W = FRM.ask(w, WRITE.format(rows=txt, **K), WS, f'{f}@settle-write')
    Wr = {x['item']: x for x in (W or {}).get('rows', [])}
    todo = [r for r in rows if r['item'] in Wr and Wr[r['item']]['cls'] != 'substantive' and Wr[r['item']].get('coding')]
    Cr = {}
    if todo:
        ct = '\n\n'.join(f"[{r['item']}]\n{positions(r, ctx)}\nSETTLEMENT ({Wr[r['item']]['cls']}): {CS.show(Wr[r['item']]['coding'])}\nWHY: {Wr[r['item']].get('rationale', '')}" for r in todo)
        KS = FRM.obj(dict(rows={'type': 'array', 'items': FRM.obj(dict(item={'type': 'string', 'enum': [r['item'] for r in todo]}, verdict={'type': 'string', 'enum': ['accept', 'reject']}, cls={'type': 'string', 'enum': CLASSES}, problem=S))}))
        C = FRM.ask(c, CHECK.format(rows=ct, **K), KS, f'{f}@settle-check'); Cr = {x['item']: x for x in (C or {}).get('rows', [])}
    out = []
    for r in rows:
        wr, cr = Wr.get(r['item']), Cr.get(r['item'])
        if not wr: oc = 'failed'
        elif wr['cls'] == 'substantive' or not wr.get('coding'): oc = 'author'
        elif not cr: oc = 'failed'
        elif cr['verdict'] == 'accept' and cr['cls'] != 'substantive': oc = 'settled'
        else: oc = 'author'
        out.append(dict(paper_id=f, item=r['item'], flags={x: r[x] for x in FLAGS if r.get(x)}, writer=w, write=wr, check=cr, outcome=oc))
    return out


def load(p): return [json.loads(l) for l in open(os.path.join(OUT, p))] if os.path.exists(os.path.join(OUT, p)) else []


def main():
    if '--apply' in sys.argv:
        b = os.path.join(OUT, 'final_items_before_settle.jsonl')
        if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'final_items.jsonl'), b)
        rows = [json.loads(l) for l in open(b)]; R = {(r['paper_id'], r['item']): r for r in rows}; n = collections.Counter()
        T = {}
        for o in load('unresolved_resolve.jsonl'):
            r = R[(o['paper_id'], o['item'])]; n[(o['outcome'], (o.get('write') or {}).get('cls'))] += 1
            if o['outcome'] == 'settled':
                T.setdefault(o['paper_id'], FRM.texts(o['paper_id'])); fin = dict(o['write']['coding'], item=o['item'])
                fin['evidence_ids'] = [e for e in fin.get('evidence_ids', []) if e in T[o['paper_id']]]
                r['final_before_settle'] = r['final']; r['final'] = fin; r['how'] = (r.get('how') or '') + '+settle'; r['settle_class'] = o['write']['cls']
                for k in FLAGS: r.pop(k, None)
            elif 'info_absent' in ((o.get('write') or {}).get('cls'), (o.get('check') or {}).get('cls')):
                # one AI finds the information absent and the settlement was not accepted: neither reading is decisive ->
                # conservative undetermined category (v7 review: 'conservative category'), not an author issue
                r['final_before_settle'] = r['final']; r['how'] = (r.get('how') or '') + '+settle_conservative'; r['settle_class'] = 'conservative_unclear'
                r['final'] = dict(item=o['item'], status='unclear', values=[], evidence_ids=(r['final'] or {}).get('evidence_ids', []),
                                  rationale='Conservative: the AIs did not agree whether the report prints what the item needs. Writer: ' + ((o.get('write') or {}).get('rationale') or '')[:600] + ' | Checker: ' + ((o.get('check') or {}).get('problem') or '')[:600])
                for k in FLAGS: r.pop(k, None)
                n['conservative_unclear'] += 1
            else:
                r['analysis_status'] = 'pending'; r['author_issue'] = dict(outcome=o['outcome'], writer_class=(o.get('write') or {}).get('cls'), positions=(o.get('write') or {}).get('positions'),
                                                                           checker=(o.get('check') or {}).get('problem'), checker_class=(o.get('check') or {}).get('cls'))
        with open(os.path.join(OUT, 'final_items.jsonl'), 'w') as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print('applied', {str(k): v for k, v in sorted(n.items(), key=str)}); return
    rows = load('final_items.jsonl')
    ctx = dict(v6={(o['paper_id'], o['item']): o for o in load('structure_v6.jsonl')}, premise={o['paper_id']: o for o in load('premise_check.jsonl')},
               repeated={o['paper_id']: o for o in load('repeated_check.jsonl')}, corr={(o['paper_id'], o['item']): o for o in load('corr_check.jsonl')},
               rv={(o['paper_id'], o['item']): o for o in load('reverify.jsonl') + load('reverify_rest.jsonl')})
    by = collections.defaultdict(list)
    for r in rows:
        if any(r.get(x) for x in FLAGS): by[r['paper_id']].append(r)
    print('reports', len(by), 'rows', sum(map(len, by.values())), flush=True)
    rules = R7.field_rules()
    with cf.ThreadPoolExecutor(8) as ex: res = [y for x in ex.map(lambda f: one(f, by[f], ctx, rules), sorted(by)) for y in x]
    with open(os.path.join(OUT, 'unresolved_resolve.jsonl'), 'w') as fo:
        for o in res: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(dict(collections.Counter((o['outcome'], (o.get('write') or {}).get('cls')) for o in res)), flush=True)
    print('failed', sum(o['outcome'] == 'failed' for o in res), flush=True)


if __name__ == '__main__':
    main()
