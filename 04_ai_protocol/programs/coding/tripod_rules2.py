"""Round 26 (author decisions 2026-12-13): TRIPOD+AI items 3a, 12d, 22, 23b, 26 recoded for all 621 reports with explicit
judging rules, same procedure (two coders, precedent stage, Fable/Astra stage, author). Overrides those items of tripod_extra.
Derived from tripod_extra.py. TRIPOD+AI items without a codebook item (user request 2026-12-13: 'code what is needed' for the grey rows of Figure 5).
Same input and isolation as coding_run.py (coding_render.render: the whole report with citable IDs; text-only calls), two
independent coders (latest models: claude-opus-5-5, gpt-6.2-sol), item wording from the TRIPOD+AI 2024 expanded checklist.
Status per study: reported | partial | not_reported | not_applicable, with evidence IDs.
Stage run:       both coders code every report independently.
Stage reconcile: where the two statuses differ, each coder sees both answers and the report again and gives a final status;
                 still different -> 'coders differ' (shown dotted). Cited IDs are checked against the report.
Usage: python -I tripod_extra.py run|reconcile|summary [--workers N] [FT... for a subset]"""
import json, os, re, sys, hashlib, threading, concurrent.futures as cf, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('CODING_ITEMS', 'v2')
import coding_run as RUN, coding_render as CR
RUN.SCREENERS['claude'] = dict(model='claude-opus-5-5', effort='medium'); RUN.SCREENERS['codex'] = dict(model='gpt-6.2-sol', effort='high')
OUT = os.path.join(HERE, 'tripod_rules2'); os.makedirs(os.path.join(OUT, 'raw'), exist_ok=True); RUN.RAW = os.path.join(OUT, 'raw')
LOCK = threading.Lock()
ITEMS = [
 ('3a', 'Background: explains the healthcare context (diagnostic or prognostic) and the rationale for developing or evaluating the model, including references to existing models. RULE (author 2026-12-13): reported = the clinical context of ICU mortality prediction AND reference to existing prediction models or prior mortality-prediction work (benchmarks count); partial = context or rationale given but no reference to existing models or prior prediction work (e.g. only the need for a data-processing technique); not_reported = neither. A methods-focused paper is not marked down for that reason alone.'),
 ('12d', 'Describes if and how heterogeneity in model parameters or performance across clusters was handled and quantified. RULE (author 2026-12-13): a cluster is a data-generating site: hospital, institution, or source database. ICU types or units within one hospital are subgroups, not clusters. not_applicable = data from a single hospital or institution (including a single-centre database such as MIMIC); multi-site or multi-database data without any handling of site heterogeneity = not_reported; reported = site-level handling or quantification described (e.g. leave-one-hospital-out, random effects by hospital, per-site analysis); partial = sites acknowledged as a source of heterogeneity but not analyzed.'),
 ('22', 'Provides the full prediction model allowing predictions in new individuals. RULE (author 2026-12-13): reported = the trained model is available (model weights or object, formula with coefficients, scoring table, or an API or application that returns predictions); partial = code, architecture or hyperparameters are released or described in a way that allows retraining but no trained model is available; not_reported = neither.'),
 ('23b', 'Reports results of heterogeneity in model performance across clusters. RULE (author 2026-12-13): clusters as in 12d (hospital, institution, source database; ICU types within one hospital are subgroups). not_applicable = single hospital or institution; multi-site data without site-level performance = not_reported; reported = performance reported by site or database (or a summary of its variation); partial = site variation mentioned without results.'),
 ('26', 'Limitations: discusses limitations of the study and their effects on bias, uncertainty or generalizability. RULE (author 2026-12-13): reported = at least one specific limitation of this study AND its effect or consequence (on bias, uncertainty, validity or generalizability) is explained; partial = a specific limitation of this study is mentioned without its effect; not_reported = no limitation of this study. The examples in the item (sample, sample size, overfitting, missing data) are examples, not all required; a separate Limitations section is not required.'),
]
CODES = [c for c, _ in ITEMS]; STAT = ['reported', 'partial', 'not_reported', 'not_applicable']
S = {'type': 'string'}
SCH = {'type': 'object', 'additionalProperties': False, 'required': ['items'], 'properties': {'items': {'type': 'array', 'items': {
    'type': 'object', 'additionalProperties': False, 'required': ['item', 'status', 'evidence_ids', 'rationale'],
    'properties': {'item': {'type': 'string', 'enum': CODES}, 'status': {'type': 'string', 'enum': STAT}, 'evidence_ids': {'type': 'array', 'items': S}, 'rationale': S}}}}}
HEAD = """You are one of two independent reviewers assessing a research report against items of the TRIPOD+AI 2024 reporting
guideline, for a methodological systematic review of machine-learning models that predict mortality of intensive care unit
patients from electronic health records. Below the items is the whole report (body, tables, figures, supplementary text,
declarations), each piece with its ID in square brackets. For every item decide whether the report states it:
reported = the report gives the information asked (cite the IDs); partial = only part of it, as the item defines;
not_reported = nothing in the report gives it; not_applicable = the item does not apply to this study, as the item defines.
Judge reporting, not quality. A statement that something was not done counts as reported when the item asks for it to be
stated. Cite IDs exactly as printed, without brackets; rationale: one sentence.

ITEMS (answer every item exactly once, in this order)
"""
def prompt(rep): return HEAD + '\n'.join(f'- {c}: {d}' for c, d in ITEMS) + '\n\nREPORT\n' + rep
def ids_of(rep): return set(re.findall(r'\[([A-Za-z0-9_.:#\-]+)\]', rep))
def load(fn):
    out = {}
    if os.path.exists(fn):
        for l in open(fn):
            r = json.loads(l)
            if r.get('answer'): out[r['paper_id'], r['assessor']] = r
    return out
def studies():
    sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', 'tools', 'paper621'))
    ids = [a for a in sys.argv[2:] if a.startswith('FT')]
    if ids: return ids
    return sorted(json.load(open(os.path.join(HERE, '..', '..', '..', '..', 'paper', 'src', 'generated621', 'study_ids621.json'))))
def call(fid, w, p, tag, fn):
    res, err, meta = RUN.text_call(w, p, SCH, tag)
    ok = res is not None and set(CODES) <= {x.get('item') for x in res.get('items', [])}
    rec = dict(paper_id=fid, assessor=w, prompt_sha256=hashlib.sha256(p.encode()).hexdigest(), answer=res if ok else None, error=None if ok else (err or 'incomplete'), call=meta)
    with LOCK, open(fn, 'a') as fo: fo.write(json.dumps(rec, ensure_ascii=False) + '\n')
    print(fid, w, tag.split('@')[1], 'ok' if ok else 'FAIL ' + str(rec['error'])[:100], meta.get('seconds'), flush=True); return ok
def amap(r): return {x['item']: x for x in r['answer']['items']}
W = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 8
stage = sys.argv[1]
if stage == 'run':
    fn = os.path.join(OUT, 'calls_run.jsonl'); done = load(fn); jobs = []
    for fid in studies():
        for w in ('claude', 'codex'):
            if (fid, w) not in done: jobs.append((fid, w))
    print('calls', len(jobs), flush=True)
    with cf.ThreadPoolExecutor(W) as ex: r = list(ex.map(lambda j: call(j[0], j[1], prompt(CR.render(j[0])), f'{j[0]}@tripod-run', fn), jobs))
    print('done', sum(r), 'ok', len(r) - sum(r), 'failed')
elif stage == 'reconcile':
    A = load(os.path.join(OUT, 'calls_run.jsonl')); fn = os.path.join(OUT, 'calls_reconcile.jsonl'); done = load(fn); jobs = []
    for fid in studies():
        if (fid, 'claude') not in A or (fid, 'codex') not in A: continue
        a, b = amap(A[fid, 'claude']), amap(A[fid, 'codex'])
        diff = [c for c in CODES if a[c]['status'] != b[c]['status']]
        if not diff: continue
        txt = '\n'.join(f"- {c}: reviewer A = {a[c]['status']} (IDs {', '.join(a[c]['evidence_ids']) or '-'}; {a[c]['rationale']}) | reviewer B = {b[c]['status']} (IDs {', '.join(b[c]['evidence_ids']) or '-'}; {b[c]['rationale']})" for c in diff)
        p = (HEAD.replace('ITEMS (answer every item exactly once, in this order)', 'Two reviewers disagreed on the items below. Read the cited parts and the whole report again and give your final status for EVERY item listed in ITEMS; for the items that were agreed, repeat the agreed status.\n\nDISAGREEMENTS\n' + txt + '\n\nITEMS (answer every item exactly once, in this order)')
             + '\n'.join(f'- {c}: {d}' for c, d in ITEMS) + '\n\nAGREED: ' + '; '.join(f"{c} = {a[c]['status']}" for c in CODES if c not in diff) + '\n\nREPORT\n' + CR.render(fid))
        for w in ('claude', 'codex'):
            if (fid, w) not in done: jobs.append((fid, w, p))
    print('reconcile calls', len(jobs), flush=True)
    with cf.ThreadPoolExecutor(W) as ex: r = list(ex.map(lambda j: call(j[0], j[1], j[2], f'{j[0]}@tripod-reconcile', fn), jobs))
    print('done', sum(r), 'ok', len(r) - sum(r), 'failed')
elif stage in ('resolve1', 'resolve2'):
    # user 2026-12-13: stage 1 claude-opus-5-5 + gpt-6.2-sol each pick the 3 closest already-agreed cases of the same item and decide;
    # stage 2 (still different) claude-fable-5-2 + gpt-6.2-astra decide with those 6 precedents. Logs are append-only.
    A = load(os.path.join(OUT, 'calls_run.jsonl')); R1 = load(os.path.join(OUT, 'calls_resolve1.jsonl'))
    tok = lambda t: set(re.findall(r'[a-z]{3,}', t.lower()))
    POOL = collections.defaultdict(list)
    for (fid, w), r in A.items():
        if w != 'claude' or (fid, 'codex') not in A: continue
        a, b = amap(r), amap(A[fid, 'codex'])
        for c in CODES:
            if a[c]['status'] == b[c]['status']: POOL[c].append((fid, a[c]['status'], a[c]['rationale'] + ' ' + b[c]['rationale']))
    def cands(c, fid, text, chosen):
        t = tok(text); sc = sorted(POOL[c], key=lambda x: -len(t & tok(x[2])) / (1 + len(t | tok(x[2]))))
        out, seen = [], collections.Counter()
        for x in sc:   # keep the closest cases, at most 12 per status, preferring the statuses the coders chose
            if x[0] == fid or seen[x[1]] >= (12 if x[1] in chosen else 4): continue
            out.append(x); seen[x[1]] += 1
            if len(out) >= 30: break
        return out
    PS = {'type': 'object', 'additionalProperties': False, 'required': ['precedent', 'why_similar'], 'properties': {'precedent': S, 'why_similar': S}}
    SCH2 = {'type': 'object', 'additionalProperties': False, 'required': ['items'], 'properties': {'items': {'type': 'array', 'items': {
        'type': 'object', 'additionalProperties': False, 'required': ['item', 'status', 'evidence_ids', 'rationale', 'nearest_precedents'],
        'properties': {'item': {'type': 'string', 'enum': CODES}, 'status': {'type': 'string', 'enum': STAT}, 'evidence_ids': {'type': 'array', 'items': S}, 'rationale': S,
                       'nearest_precedents': {'type': 'array', 'items': PS}}}}}}
    DEF = dict(ITEMS)
    if stage == 'resolve2':
        RUN.SCREENERS['claude'] = dict(model='claude-fable-5-2', effort='high'); RUN.SCREENERS['codex'] = dict(model='gpt-6.2-astra', effort='high')
    fn = os.path.join(OUT, f'calls_{stage}.jsonl'); done = load(fn); jobs = []; logf = os.path.join(OUT, 'log.jsonl')
    for fid in studies():
        if (fid, 'claude') not in A or (fid, 'codex') not in A: continue
        a, b = amap(A[fid, 'claude']), amap(A[fid, 'codex'])
        diff = [c for c in CODES if a[c]['status'] != b[c]['status']]
        if stage == 'resolve2':
            if (fid, 'claude') not in R1 or (fid, 'codex') not in R1: continue
            r1a, r1b = {x['item']: x for x in R1[fid, 'claude']['answer']['items']}, {x['item']: x for x in R1[fid, 'codex']['answer']['items']}
            diff = [c for c in diff if r1a[c]['status'] != r1b[c]['status']]
        if not diff: continue
        blocks = []
        for c in diff:
            blk = f"ITEM {c}: {DEF[c]}\n  Reviewer A: {a[c]['status']} (IDs {', '.join(a[c]['evidence_ids']) or '-'}) {a[c]['rationale']}\n  Reviewer B: {b[c]['status']} (IDs {', '.join(b[c]['evidence_ids']) or '-'}) {b[c]['rationale']}"
            if stage == 'resolve1':
                cs = cands(c, fid, a[c]['rationale'] + ' ' + b[c]['rationale'], {a[c]['status'], b[c]['status']})
                blk += '\n  Already-decided cases of this item (both reviewers agreed):\n' + '\n'.join(f"   {x[0]}: {x[1]} -- {x[2][:260]}" for x in cs)
            else:
                for lab, rr in (('C', r1a), ('D', r1b)):
                    blk += f"\n  Second-round reviewer {lab}: {rr[c]['status']} (IDs {', '.join(rr[c]['evidence_ids']) or '-'}) {rr[c]['rationale']}\n    precedents chosen: " + '; '.join(
                        f"{pp['precedent']} [{next((x[1] for x in POOL[c] if x[0] == pp['precedent'].split()[0].strip(':')), '?')}] {pp['why_similar']}" for pp in rr[c]['nearest_precedents'])
            blocks.append(blk)
        task = ('For each item below two reviewers disagreed. First pick the 3 already-decided cases that are closest to this report on this item (give their study IDs in nearest_precedents with why_similar), '
                'compare the report with them, then give your final status for the item with evidence IDs.' if stage == 'resolve1' else
                'For each item below, four reviewers have not agreed. Use the six precedents the second-round reviewers found (their agreed status is in brackets) and the whole report, and give the final status; '
                'in nearest_precedents list the precedents you relied on.')
        p = (HEAD.split('ITEMS (answer')[0] + task + ' Answer only the items listed.\n\n' + '\n\n'.join(blocks) + '\n\nREPORT\n' + CR.render(fid))
        for w in ('claude', 'codex'):
            if (fid, w) not in done: jobs.append((fid, w, p, diff))
    print(stage, 'calls', len(jobs), flush=True)
    def one(j):
        fid, w, p, diff = j
        res, err, meta = RUN.text_call(w, p, SCH2, f'{fid}@tripod-{stage}')
        ok = res is not None and set(diff) <= {x.get('item') for x in res.get('items', [])}
        rec = dict(paper_id=fid, assessor=w, model=RUN.SCREENERS[w]['model'], items=diff, prompt_sha256=hashlib.sha256(p.encode()).hexdigest(), answer=res if ok else None,
                   error=None if ok else (err or 'incomplete'), call=meta, time=__import__('time').strftime('%Y-%m-%d %H:%M:%S'))
        with LOCK, open(fn, 'a') as fo: fo.write(json.dumps(rec, ensure_ascii=False) + '\n')
        print(fid, w, stage, 'ok' if ok else 'FAIL ' + str(rec['error'])[:100], meta.get('seconds'), flush=True); return ok
    with cf.ThreadPoolExecutor(W) as ex: r = list(ex.map(one, jobs))
    print('done', sum(r), 'ok', len(r) - sum(r), 'failed')
else:   # summary -> final.json
    A = load(os.path.join(OUT, 'calls_run.jsonl')); R1 = load(os.path.join(OUT, 'calls_resolve1.jsonl')); R2 = load(os.path.join(OUT, 'calls_resolve2.jsonl'))
    AU = json.load(open(os.path.join(OUT, 'author.json'))) if os.path.exists(os.path.join(OUT, 'author.json')) else {}
    final = {}; C = collections.Counter(); badid = 0; LOGMD = ['# TRIPOD+AI extra items: decision log', '']
    for fid in studies():
        if (fid, 'claude') not in A or (fid, 'codex') not in A: final[fid] = None; C['missing'] += 1; continue
        a, b = amap(A[fid, 'claude']), amap(A[fid, 'codex'])
        g = lambda RR, w: {x['item']: x for x in RR[fid, w]['answer']['items']} if (fid, w) in RR else {}
        r1a, r1b, r2a, r2b = g(R1, 'claude'), g(R1, 'codex'), g(R2, 'claude'), g(R2, 'codex')
        rid = ids_of(CR.render(fid)); out = {}
        for c in CODES:
            if a[c]['status'] == b[c]['status']: st, how, ev = a[c]['status'], 'agreed', a[c]['evidence_ids'] + b[c]['evidence_ids']
            elif c in r1a and c in r1b and r1a[c]['status'] == r1b[c]['status']: st, how, ev = r1a[c]['status'], 'stage 1 (opus + sol, precedents)', r1a[c]['evidence_ids'] + r1b[c]['evidence_ids']
            elif c in r2a and c in r2b and r2a[c]['status'] == r2b[c]['status']: st, how, ev = r2a[c]['status'], 'stage 2 (fable + astra)', r2a[c]['evidence_ids'] + r2b[c]['evidence_ids']
            elif f'{fid}|{c}' in AU: st, how, ev = AU[f'{fid}|{c}'], 'author', []
            else: st, how, ev = 'coders differ', 'to author', []
            if how != 'agreed':
                LOGMD.append(f"- {fid} item {c}: run {a[c]['status']} / {b[c]['status']}; stage 1 {r1a.get(c, {}).get('status', '-')} / {r1b.get(c, {}).get('status', '-')}; "
                             f"stage 2 {r2a.get(c, {}).get('status', '-')} / {r2b.get(c, {}).get('status', '-')} -> **{st}** ({how})")
            bad = [e for e in ev if e not in rid]; badid += bool(bad)
            if st in ('reported', 'partial') and ev and len(bad) == len(ev): st, how = 'coders differ', 'evidence IDs not found'
            out[c] = dict(status=st, how=how, evidence_ids=sorted(set(ev) - set(bad))); C[how] += 1
        final[fid] = out
    json.dump(dict(items=ITEMS, final=final), open(os.path.join(OUT, 'final.json'), 'w'), indent=1)
    open(os.path.join(OUT, 'log.md'), 'w').write('\n'.join(LOGMD[:2] + ['| how | items |', '|---|---|'] + [f'| {k} | {v} |' for k, v in C.items()] + [''] + LOGMD[2:]))
    print(dict(C), 'items with an unknown cited ID:', badid)
