"""Round 12 (author decision 2026-12-12, 프롬프트_v12_미분류반례검토_그림1.txt): falsification-oriented audit of the 146 studies
with no classified task in v11. Not a re-coding: the question is whether the report contains ANY evidence that overturns the
'no classifiable task' result.
Stage 1 (independent, once per AI): each AI reads the whole report (text, tables, figures, supplements) with the v11 design
definitions and the labels of the coded tasks (labels only; no earlier reasons, values, quotes or the other AI's answer). It
lists every eligible mortality prediction task it can find, coded or not, and for each gives the design that the report
establishes, or 'not_identifiable', with evidence IDs, verbatim quotes, the start and end of the input, contrary or limiting
evidence, and post-prediction input.
Quote check (mechanical): every quote must occur in the rendered report (normalized as in quote_check.py). A candidate
whose quotes are not all found is set aside as 'quote not found'.
Stage 2 (verification, only for candidates): every candidate with a classified design and verified quotes is checked by the
OTHER AI against the whole report, looking also for contrary evidence: confirmed / rejected (reason) / different design.
A candidate found by one AI is never rejected only because the other did not find it.
Decision: confirmed by the other AI -> the task is classified (existing coded task replaced, or a new task added); rejected
or a different design -> author adjudication (listed; the study stays unclassified until decided); no candidate -> the
earlier result stands ('not identifiable from the report after review').
Calls: runs/v2/unclassified_audit_calls.jsonl; output: paper/src/generated621/unclassified_audit.json.
Usage: CODING_ITEMS=v2 python -I unclassified_audit.py [--stage1|--stage2|--apply]"""
import collections, concurrent.futures as cf, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numbers621 as M
sys.path.insert(0, M.CV)
import coding_field_rules as FRM, coding_render as CR, analysis_export as AE
FRM.CALLS = os.path.join(M.R2, 'unclassified_audit_calls.jsonl'); FRM._cache = None
OUTF = os.path.join(M.OUTD, 'unclassified_audit.json')
S = {'type': 'string'}; SA = {'type': 'array', 'items': S}
DES = ['single_time_point', 'repeated', 'end_anchored_fixed_history', 'end_anchored_whole_stay', 'not_identifiable']
PI = ['total_length_of_stay', 'discharge_diagnoses_or_codes', 'during_stay_event_indicators', 'measurement_or_image_at_end', 'discharge_note', 'post_discharge_information', 'other_end_information']
DEF = """DESIGN DEFINITIONS (decide from the temporal construction of the EVALUATED model input)
- single_time_point: one fixed input window or time point per stay defined from ICU/hospital admission or another start
  event (e.g. 'first 24 h of the ICU stay', 'values at admission'); a stated prediction time fixed from admission with
  data up to that time is enough.
- repeated: input windows formed at several times during the stay and evaluated (sliding windows, all data up to each
  time, hourly or daily updated risk).
- end_anchored_fixed_history: an input window of fixed length placed relative to death or discharge (e.g. the 24 h before
  discharge), including decedents placed before death and survivors by another rule.
- end_anchored_whole_stay: the input covers or summarises the stay from admission to its observed end, built once.
- not_identifiable: the report does not establish where on the time axis of the stay the input was taken.
Rules: 'N hours of data' without placement is not_identifiable unless the report places it; the outcome horizon, the
model type and the number of evaluation records do not decide the design; 'last value' needs its reference point.
Information known only after the end (total length of stay, discharge diagnoses, a value or image selected at the end,
the discharge note) does not decide the design: give it as post_prediction_input and classify by the window of the
measured input. Do not infer a window from the dataset name or a benchmark alone."""
P1 = """A systematic review of ICU mortality-prediction studies (general or mixed adult ICU cohorts) could not classify the
design of ANY prediction task of the report below. Your job is to try to OVERTURN that result: search the whole report -
methods, tables, figure legends, experimental settings and supplementary material - for evidence that establishes the
design of at least one eligible mortality prediction task. Also find eligible mortality prediction tasks that the coded
list misses.

{defs}

For every eligible mortality prediction task you find, give: label (outcome and input, e.g. 'in-hospital mortality, first
24 h'); matches_coded_task (the exact coded label it corresponds to, or 'new'); design; end (icu_stay, hospital_stay,
not_stated, not_applicable); input_start and input_end (as the report states them, or 'not stated'); evidence_ids (IDs of
the numbered pieces); quotes (VERBATIM passages from the report, each at least 5 words, that establish the design);
contrary_evidence (passages in the report that limit or contradict it, or 'none'); post_prediction_input (list, may be
empty); reason (one or two sentences). Use not_identifiable when the report does not establish the design - do not force
a classification.

CODED TASK LABELS (labels only)
{labels}

REPORT
{input}"""
P2 = """A systematic review of ICU mortality-prediction studies could not classify the design of any task of the report
below. Another reviewer now claims that the report DOES establish the design of the task below. Check the claim against
the whole report: are the quotes from the report, do they concern this evaluated mortality task (not another experiment,
pre-training or a descriptive analysis), and does the report contain contrary evidence (another placement, an unclear
window, inputs of unstated timing)? Verdict: confirmed (the report establishes this design for this task),
different_design (give it), or rejected (the report does not establish a design for it; give the reason).

{defs}

CLAIM
task: {label}
claimed design: {design}; end: {end}
input start / end: {start} / {stop}
evidence IDs: {ev}
quotes: {quotes}
reason: {reason}

REPORT
{input}"""


def norm(s):
    s = unicodedata.normalize('NFKC', s).lower().replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-').replace('−', '-')
    return re.sub(r'\s+', ' ', re.sub(r'[^\w%<>=.,;:()\[\]/+\'-]', ' ', s)).strip()


def quote_ok(q, txt):
    parts = [norm(p) for p in re.split(r'\.\.\.|…|\[\.\.\.\]', q) if len(norm(p).split()) >= 3]
    return bool(parts) and all(p in txt for p in parts)


def target():
    return [f for f in M.STUDIES if not M.G[f]]


def labels(f):
    o = M.BY[f].get('task.design') or {}
    ls = [(t.get('unit') or '').strip() for t in (o.get('task_values') or o.get('pending_value') or o.get('note') or o.get('values') or [])]
    # labels only: phrases that carry an earlier judgment ('timing not stated', 'unclassified', ...) are removed
    clean = lambda l: ', '.join(x for x in re.split(r',\s*', l) if not re.search(r'not stated|not reported|unclear|unclassified|missing|unknown', x, re.I)).strip(' ,|')
    return [l for l in dict.fromkeys(clean(l) for l in ls) if l] or ['(no coded task label)']


def stage1(f):
    item = FRM.obj(dict(label=S, matches_coded_task=S, design={'type': 'string', 'enum': DES}, end={'type': 'string', 'enum': ['icu_stay', 'hospital_stay', 'not_stated', 'not_applicable']},
                        input_start=S, input_end=S, evidence_ids=SA, quotes=SA, contrary_evidence=S, post_prediction_input={'type': 'array', 'items': {'type': 'string', 'enum': PI}}, reason=S))
    SCH = FRM.obj(dict(tasks={'type': 'array', 'items': item}))
    p = P1.format(defs=DEF, labels='\n'.join(f'- {l}' for l in labels(f)), input=CR.render(f))
    return {w: FRM.ask(w, p, SCH, f'{f}@uaudit1') for w in ('claude', 'codex')}


def candidates(f, r1):
    txt = norm(CR.render(f)); out = []
    for w in ('claude', 'codex'):
        for k, t in enumerate((r1.get(w) or {}).get('tasks', [])):
            if t['design'] == 'not_identifiable': continue
            qok = [quote_ok(q, txt) for q in t['quotes']]
            out.append(dict(by=w, k=k, task=t, quotes_found=all(qok) and bool(qok), quote_check=qok))
    return out


def stage2(f, c):
    t = c['task']; other = 'codex' if c['by'] == 'claude' else 'claude'
    SCH = FRM.obj(dict(verdict={'type': 'string', 'enum': ['confirmed', 'different_design', 'rejected']}, design={'type': 'string', 'enum': DES}, reason=S, contrary_evidence=S))
    p = P2.format(defs=DEF, label=t['label'], design=t['design'], end=t['end'], start=t['input_start'], stop=t['input_end'], ev=', '.join(t['evidence_ids']),
                  quotes=' | '.join(t['quotes']), reason=t['reason'], input=CR.render(f))
    return FRM.ask(other, p, SCH, f"{f}@uaudit2:{c['by']}:{c['k']}")


def run(do2):
    U = target(); print('studies', len(U), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: R1 = dict(zip(U, ex.map(stage1, U)))
    res = {}
    for f in U:
        r1 = R1[f]; res[f] = dict(labels=labels(f), claude=r1.get('claude'), codex=r1.get('codex'), failed=[w for w in r1 if not r1[w]], candidates=candidates(f, r1) if all(r1.values()) else [])
    print('stage1 failed', [f for f in U if res[f]['failed']])
    print('studies with a candidate: claude', sum(any(c['by'] == 'claude' for c in res[f]['candidates']) for f in U),
          'codex', sum(any(c['by'] == 'codex' for c in res[f]['candidates']) for f in U),
          'both', sum({c['by'] for c in res[f]['candidates']} == {'claude', 'codex'} for f in U), flush=True)
    if do2:
        jobs = [(f, c) for f in U for c in res[f]['candidates'] if c['quotes_found']]
        with cf.ThreadPoolExecutor(8) as ex: V = list(ex.map(lambda j: stage2(*j), jobs))
        for (f, c), v in zip(jobs, V): c['verification'] = v
        print('verified', collections.Counter((v or {}).get('verdict', 'failed') for v in V))
    json.dump(res, open(OUTF, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__' and '--apply' not in sys.argv:
    run('--stage2' in sys.argv)


# ---------------------------------------------------------------- decision and application
HEAD = {'single_time_point': 'single_time_point', 'repeated': 'repeated',
        'end_anchored_fixed_history': 'end_anchored [fixed_history; end: {end}]', 'end_anchored_whole_stay': 'end_anchored [whole_stay; end: {end}]'}
PIL = {'total_length_of_stay': 'total length of stay', 'discharge_diagnoses_or_codes': 'discharge diagnoses', 'during_stay_event_indicators': 'events during the stay',
       'measurement_or_image_at_end': 'measurement or image at the end', 'discharge_note': 'discharge note', 'post_discharge_information': 'post-discharge information', 'other_end_information': 'other end information'}
CLEAN = lambda l: ', '.join(x for x in re.split(r',\s*', l) if not re.search(r'not stated|not reported|unclear|unclassified|missing|unknown', x, re.I)).strip(' ,|')


def decide(res):
    """accepted: verified counterexamples, one per task; author: rejected / different design / conflicting designs."""
    acc, author, aside = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list)
    for f, r in res.items():
        by_task = collections.defaultdict(list)
        for c in r['candidates']:
            if not c['quotes_found']: aside[f].append(c); continue
            v = c.get('verification') or {}
            key = c['task']['matches_coded_task'] if c['task']['matches_coded_task'] != 'new' else 'new: ' + norm(c['task']['label'])
            if v.get('verdict') == 'confirmed': by_task[key].append(c)
            else: author[f].append(c)
        # a design is accepted only when no check of the same design in the study rejected it (the same claim confirmed one
        # way and rejected the other way is a conflict for the author)
        rej = {c['task']['design'] for c in author.get(f, [])}
        # the two AIs may name the same new task differently: merge new-task keys of one design whose labels overlap (Jaccard >= .5)
        tk = lambda k: set(re.findall(r'[a-z0-9]+', k)) - {'new', 'mortality', 'in', 'the', 'of', 'h', 'only'}
        for k1 in [k for k in list(by_task) if k.startswith('new: ')]:
            for k2 in [k for k in list(by_task) if k.startswith('new: ') and k != k1]:
                if k1 in by_task and k2 in by_task and by_task[k1][0]['task']['design'] == by_task[k2][0]['task']['design'] and len(tk(k1) & tk(k2)) / (len(tk(k1) | tk(k2)) or 1) >= .5:
                    by_task[k1] += by_task.pop(k2)
        for key, cs in by_task.items():
            if len({c['task']['design'] for c in cs}) > 1 or cs[0]['task']['design'] in rej: author[f] += cs
            else: acc[f].append((key, cs))
    return acc, {k: v for k, v in author.items() if v}, aside


def value_of(cs):
    t = cs[0]['task']; end = {'icu_stay': 'ICU stay', 'hospital_stay': 'hospital stay'}.get(t['end'], 'not stated')
    head = HEAD[t['design']].format(end=end)
    pi = sorted({p for c in cs for p in c['task']['post_prediction_input']})
    tag = f" [post-prediction input: {', '.join(PIL[p] for p in pi)}]" if pi else ''
    q = '; '.join(f'"{x}"' for x in t['quotes'][:3])
    return f"{head}{tag} (explicit): input {t['input_start']} to {t['input_end']}; {q} (round 12 audit: found by {' and '.join(sorted({c['by'] for c in cs}))}, confirmed by the other model)"


def apply():
    res = json.load(open(OUTF)); acc, author, aside = decide(res)
    rows = [json.loads(l) for l in open(os.path.join(M.R2, 'final_items.jsonl'))]; n_new = n_rep = 0
    for r in rows:
        f = r['paper_id']
        if r['item'] != 'task.design' or f not in acc: continue
        fin = r['final'] or dict(item='task.design', status='not_reported', values=[], evidence_ids=[])
        vals = list(fin.get('values') or []); r['v12_audit'] = dict(old=r['final'], changes=[])
        for key, cs in acc[f]:
            nv = value_of(cs); ev = sorted({e for c in cs for e in c['task']['evidence_ids']})
            hit = [i for i, v in enumerate(vals) if not key.startswith('new: ') and CLEAN((v.get('unit') or '').strip()) == key]
            if hit:
                for i in hit: vals[i] = dict(vals[i], value=nv)
                n_rep += 1
            else:
                vals.append(dict(unit=cs[0]['task']['label'], value=nv, kind='judged')); n_new += 1
            r['v12_audit']['changes'].append(dict(task=key, value=nv, evidence_ids=ev))
            fin['evidence_ids'] = sorted(set(fin.get('evidence_ids') or []) | set(ev))
        est = [v for v in vals if AE.task_class('task.design', v) == 'established']
        fin.update(values=vals, status='reported' if len(est) == len(vals) else 'unclear')
        r['final'] = fin
        for k in ('v6_flag', 'design_flag', 'v9_flag', 'v10_flag', 'analysis_status'):
            if k in r: r.setdefault('v12_cleared', {})[k] = r.pop(k)
    with open(os.path.join(M.R2, 'final_items.jsonl'), 'w') as fo:
        for r in rows: fo.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('studies changed', len(acc), 'tasks replaced', n_rep, 'tasks added', n_new, '| author', len(author), '| quote not found', len(aside))


if __name__ == '__main__' and '--apply' in sys.argv:
    apply()
