"""Independent re-verification before the coding freeze (2026-11-24; external review of 의견요청25 v4, kept as
screening_ft/adjudication/versions/의견요청25_v4외부검토_v4.txt). The question changes from 'is there evidence for this
coding?' to 'when all related information in the whole report is found, is this coding complete, accurate and linked to
the right task / model / dataset / evaluation?'. Rules unchanged; the author's readings A and B of v4 are applied.
Per report, one verifier (Claude or Codex, alternating by a hash of the report) and the other system as checker:
  1 BLIND  the verifier gets the whole input (body, tables, figures, supplementary text), the item definitions and
           the fixed rules, NOT the existing coding. It first searches the report systematically (methods, results,
           every table and figure, supplementary parts) and lists every piece related to the items (search_log), then
           codes each item per task / model / dataset / evaluation unit with evidence IDs. not_reported only when the
           whole report was searched and nothing relevant found.
  2 COMPARE the same verifier sees its blind coding and the existing final coding of each item, and for each item gives
           keep, or differ with every difference typed (omission | extra | wrong_value | wrong_status | mislink), the
           printed evidence for and against each side (counter-evidence included), and the coding the whole input
           supports (neither side wins automatically: existing, blind, or a combination).
  3 CHECK  for each 'differ' item the other system reads the whole input and judges the proposed coding against the
           existing one: proposed_ok -> modified; existing_ok -> kept (difference rejected); neither -> the verifier
           revises once with the problem, the checker checks again; still not accepted -> unresolved (existing final
           kept, flagged reverify_unresolved, both sides recorded). Nothing is forced to agreement.
Scope (bundles):
  T  all 621 reports: task.design, task.schedule, task.prediction_time, task.history_start, task.training_records,
     task.evaluation_records, task.record_clock_time, validation.split_unit (the facts general rule 12 settles together)
  V  processing.fit_scope, validation.route, processing.post_prediction_information: every row changed or flagged by
     evidence_fix.py, plus samples of rows it found supported (40 per field) and of not_reported rows (40 per field,
     not checked before)
Output: runs/v2/reverify.jsonl (one record per report x item: outcome keep / modified / existing_kept / unresolved /
failed, before and after, differences, evidence, reasons, verifier, checker, how of the row before), final_items.jsonl
updated (before: final_items_before_reverify.jsonl), calls reverify_calls.jsonl. Usage: CODING_ITEMS=v2 reverify.py
[--workers N] [--bundles T,V] [FT ...]"""
import collections, concurrent.futures as cf, hashlib, json, os, random, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS, coding_residual as CRS
import coding_author_v3 as A3, coding_author_v4 as A4
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'reverify_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
T_ITEMS = ['task.design', 'task.schedule', 'task.prediction_time', 'task.history_start', 'task.training_records',
           'task.evaluation_records', 'task.record_clock_time', 'validation.split_unit']
V_ITEMS = ['processing.fit_scope', 'validation.route', 'processing.post_prediction_information']
DTYPES = ['omission', 'extra', 'wrong_value', 'wrong_status', 'mislink']
INTRO = """You are an independent verifier for a methodological systematic review of machine-learning models that predict
mortality of intensive care unit (ICU) patients from structured electronic health record (EHR) data. Below are the coding
rules, the items, and the whole report: body paragraphs, tables (cell by cell, with column headers and row labels),
figures (printed elements), and supplementary text, each piece with its ID in square brackets.

GENERAL RULES
{rules}

FIELD RULES AND READINGS (fixed; apply them, do not make new rules)
{field_rules}
{remind}
{principle}
{readings}

ITEMS
{items}
"""
BLIND = INTRO + """
TASK (blind coding). Search the whole report systematically before coding: the methods (data, cohort, preprocessing,
task and label definitions, validation), the results, every table and every figure (including their notes and
captions), and the supplementary text. In search_log list every piece (ID) that bears on any item, with one short note
of what it says; include pieces that contradict others. Then code each item from everything found: one value per task /
model / dataset / evaluation unit where they differ, link each value to the right unit, cite IDs, quote only printed
text. Use not_reported only when the whole report was searched and nothing relevant was found; unclear when the printed
text leaves the value open. Code every item exactly once.

REPORT
{input}"""
COMPARE = INTRO + """
TASK (comparison). You coded these items blind (YOUR BLIND CODING). The EXISTING CODING below was made earlier by other
coders. For each item compare the two against the whole report. Neither is right by default. Give keep when the existing
coding is complete, accurate and linked to the right units (wording may differ). Otherwise give differ and list every
difference with its type: omission (information printed in the report is missing from the existing coding), extra (the
existing coding includes something the report or the rules do not support), wrong_value, wrong_status, mislink (a value
attached to the wrong task, model, dataset, prediction time or evaluation). For each difference cite the printed
evidence for and against (look for counter-evidence: text that supports the existing coding or another reading). Then
give in proposed the coding the whole report supports under the rules (it may be the existing coding with corrections,
your blind coding, or a combination). For keep, proposed = the existing coding unchanged.

YOUR BLIND CODING
{blind}

EXISTING CODING
{existing}

REPORT
{input}"""
CHECK = INTRO + """
TASK (check). For the item {item}, an existing coding and a proposed correction are given with the differences the
verifier claims. Read the whole report and judge: proposed_ok (the proposed coding is complete, accurate and correctly
linked, and better than the existing one), existing_ok (the existing coding is right; the claimed differences do not
hold), or neither (both have a problem: say what, in one or two sentences). Check the claims against the printed text,
including text neither side cites.

EXISTING CODING
{existing}

PROPOSED CODING
{proposed}

CLAIMED DIFFERENCES
{diffs}

REPORT
{input}"""


def item_schema(items):
    return FRM.obj({'item': {'type': 'string', 'enum': items}, 'status': {'type': 'string', 'enum': RUN.STATUS},
                    'values': {'type': 'array', 'items': FRM.obj({'unit': S, 'value': S, 'kind': {'type': 'string', 'enum': RUN.KIND}})},
                    'evidence_ids': {'type': 'array', 'items': S}, 'rationale': S,
                    'inconsistency': {'type': 'string', 'enum': ['none', 'present', 'uncertain']}, 'inconsistency_note': S})


def intro_kw(items, rules):
    return dict(rules='\n'.join(f'- {r}' for r in RUN.ITEMS['general_rules']),
                field_rules='\n'.join(f'- {i}: {rules.get(i) or "(no field rule: the item definition and the general rules apply)"}' for i in items),
                remind=CRS.REMIND, principle=A3.PRINCIPLE, readings=A4.READ_A + '\n' + A4.READ_B,
                items='\n'.join(f'- {i}: {RUN.ITEMS["items"][i]}' for i in items))


def verify_report(fid, items, R, rules):
    who = ('claude', 'codex')[int(hashlib.sha256(fid.encode()).hexdigest(), 16) % 2]; other = 'codex' if who == 'claude' else 'claude'
    inp = CR.render(fid); T = FRM.texts(fid); kw = dict(intro_kw(items, rules), input=inp); ISCH = item_schema(items)
    b = FRM.ask(who, BLIND.format(**kw), FRM.obj(dict(search_log={'type': 'array', 'items': FRM.obj(dict(id=S, note=S))},
                                                    items={'type': 'array', 'items': ISCH})), f'{fid}@reverify-blind-{"-".join(items)}')
    if not b: return [dict(paper_id=fid, item=i, outcome='failed', step='blind', verifier=who) for i in items]
    ex = '\n'.join(f'{i}: {CS.show(R[(fid, i)]["final"])}' for i in items)
    CSCH = FRM.obj(dict(items={'type': 'array', 'items': FRM.obj(dict(
        item={'type': 'string', 'enum': items}, verdict={'type': 'string', 'enum': ['keep', 'differ']},
        differences={'type': 'array', 'items': FRM.obj(dict(type={'type': 'string', 'enum': DTYPES}, description=S, evidence_for_existing=S, evidence_for_change=S))},
        proposed=ISCH))}))
    c = FRM.ask(who, COMPARE.format(blind=json.dumps(b['items'], ensure_ascii=False, indent=0), existing=ex, **kw), CSCH, f'{fid}@reverify-compare-{"-".join(items)}')
    if not c: return [dict(paper_id=fid, item=i, outcome='failed', step='compare', verifier=who) for i in items]
    got = {x['item']: x for x in c['items']}; blind = {x['item']: x for x in b['items']}; out = []
    for i in items:
        r = R[(fid, i)]; base = dict(paper_id=fid, item=i, verifier=who, checker=other, how_before=r.get('how'), before=r['final'],
                                     blind=blind.get(i), search_log_n=len(b.get('search_log', [])))
        x = got.get(i)
        if not x: out.append(dict(base, outcome='failed', step='compare: item missing')); continue
        if x['verdict'] == 'keep': out.append(dict(base, outcome='keep')); continue
        prop = dict(x['proposed'], item=i)
        bad = [e for e in prop['evidence_ids'] if e not in T]
        if bad: prop['evidence_ids'] = [e for e in prop['evidence_ids'] if e in T]; prop['invalid_evidence_ids'] = bad
        diffs = '\n'.join(f"- {d['type']}: {d['description']} | for existing: {d['evidence_for_existing']} | for change: {d['evidence_for_change']}" for d in x['differences'])
        hist = []
        for rnd in ('', '-rev'):
            k = FRM.ask(other, CHECK.format(item=i, existing=CS.show(r['final']), proposed=CS.show(prop), diffs=diffs, **kw),
                        FRM.obj(dict(verdict={'type': 'string', 'enum': ['proposed_ok', 'existing_ok', 'neither']}, problem=S)), f'{fid}@reverify-check{rnd}-{i}')
            if not k: out.append(dict(base, outcome='failed', step='check', differences=x['differences'], proposed=prop)); break
            hist.append(k)
            if k['verdict'] == 'proposed_ok': out.append(dict(base, outcome='modified', after=prop, differences=x['differences'], checks=hist)); break
            if k['verdict'] == 'existing_ok': out.append(dict(base, outcome='existing_kept', proposed=prop, differences=x['differences'], checks=hist)); break
            if rnd: out.append(dict(base, outcome='unresolved', proposed=prop, differences=x['differences'], checks=hist)); break
            rv = FRM.ask(who, COMPARE.format(blind=json.dumps(b['items'], ensure_ascii=False, indent=0), existing=ex, **kw)
                         + f"\n\nA CHECKER READ YOUR EARLIER PROPOSAL FOR {i} ({CS.show(prop)}) AND FOUND: {k['problem']}\nRevise the proposal for {i} (and keep the others as they were).",
                         CSCH, f'{fid}@reverify-revise-{i}')
            nx = {y['item']: y for y in (rv or {}).get('items', [])}.get(i)
            if not nx or nx['verdict'] == 'keep':
                out.append(dict(base, outcome='existing_kept' if nx else 'unresolved', proposed=prop, differences=x['differences'], checks=hist,
                                note='verifier withdrew the change after the check' if nx else 'revision failed')); break
            prop = dict(nx['proposed'], item=i); x = nx
            bad = [e for e in prop['evidence_ids'] if e not in T]
            if bad: prop['evidence_ids'] = [e for e in prop['evidence_ids'] if e in T]; prop['invalid_evidence_ids'] = bad
            diffs = '\n'.join(f"- {d['type']}: {d['description']} | for existing: {d['evidence_for_existing']} | for change: {d['evidence_for_change']}" for d in x['differences'])
    return out


def scope(rows, bundles, ids):
    R = {(r['paper_id'], r['item']): r for r in rows}; fids = sorted({r['paper_id'] for r in rows}); want = collections.defaultdict(list)
    if 'T' in bundles:
        for f in fids: want[f].extend(T_ITEMS)
    if 'V' in bundles:
        ef = [json.loads(l) for l in open(os.path.join(OUT, 'evidence_fix.jsonl'))]; rnd = random.Random(20261124); pick = set()
        pick |= {(o['paper_id'], o['item']) for o in ef if o['item'] in V_ITEMS and o['outcome'] != 'supported'}
        for it in V_ITEMS:
            sup = sorted((o['paper_id'], o['item']) for o in ef if o['item'] == it and o['outcome'] == 'supported')
            nr = sorted((r['paper_id'], r['item']) for r in rows if r['item'] == it and r['final'] and r['final']['status'] == 'not_reported')
            pick |= set(rnd.sample(sup, min(40, len(sup)))) | set(rnd.sample(nr, min(40, len(nr))))
        for f, i in sorted(pick): want[f].append(i)
    if ids: want = {f: v for f, v in want.items() if f in ids}
    return R, {f: list(dict.fromkeys(v)) for f, v in want.items() if all(R[(f, i)]['final'] for i in v)}


def main():
    w = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 8
    bundles = sys.argv[sys.argv.index('--bundles') + 1].split(',') if '--bundles' in sys.argv else ['T', 'V']
    ids = {a for a in sys.argv[1:] if a.startswith('FT')}
    b = os.path.join(OUT, 'final_items_before_reverify.jsonl')
    if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'final_items.jsonl'), b)
    rows = [json.loads(l) for l in open(b)]
    rules = json.load(open(os.path.join(OUT, 'field_rules_decided.json')))['rules']
    R, want = scope(rows, bundles, ids)
    jobs = []   # bundle T and bundle V items of one report go in separate calls (smaller outputs)
    for f, v in want.items():
        t = [i for i in v if i in T_ITEMS]; vv = [i for i in v if i in V_ITEMS]
        if t: jobs.append((f, t))
        if vv: jobs.append((f, vv))
    print('reports', len(want), 'calls groups', len(jobs), 'rows', sum(len(v) for v in want.values()), flush=True)
    with cf.ThreadPoolExecutor(w) as ex: res = [y for x in ex.map(lambda j: verify_report(j[0], j[1], R, rules), jobs) for y in x]
    for o in res:
        r = R[(o['paper_id'], o['item'])]
        if o['outcome'] == 'modified': r['final_before_reverify'] = r['final']; r['final'] = o['after']; r['how'] = (r.get('how') or '') + '+reverify'
        elif o['outcome'] == 'unresolved': r['reverify_flag'] = 'unresolved'
    with open(os.path.join(OUT, 'final_items.jsonl'), 'w') as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    with open(os.path.join(OUT, 'reverify.jsonl'), 'w') as f:
        for o in res: f.write(json.dumps(o, ensure_ascii=False) + '\n')
    agreed = lambda h: (h or '').split('+')[0] in ('agree_r1', 'consensus_A', 'consensus_B', 'consensus_equivalent', 'consensus_written')
    for it in T_ITEMS + V_ITEMS:
        xs = [o for o in res if o['item'] == it]
        if not xs: continue
        dt = collections.Counter(d['type'] for o in xs if o['outcome'] == 'modified' for d in o.get('differences', []))
        print(it, len(xs), dict(collections.Counter(o['outcome'] for o in xs)), 'modified in agreed rows', sum(1 for o in xs if o['outcome'] == 'modified' and agreed(o['how_before'])),
              'of', sum(1 for o in xs if agreed(o['how_before'])), 'types', dict(dt), flush=True)


if __name__ == '__main__':
    main()
