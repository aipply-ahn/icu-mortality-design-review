"""TRIPOD+AI items 1 (title) and 2 (abstract) by the elements of the TRIPOD+AI adherence scoring rules (de Kanter 2026;
references/methodology/deKanter2026_TRIPOD_AI_adherence_scoring_rules.xlsx): title i-iv, abstract i-xviii, Y/N/NA. Same procedure as
tripod_extra.py. (Derived from tripod_extra.py.) TRIPOD+AI items without a codebook item (user request 2026-12-13: 'code what is needed' for the grey rows of Figure 5).
Same input and isolation as coding_run.py (coding_render.render: the whole report with citable IDs; text-only calls), two
independent coders (latest models: claude-opus-5-5, gpt-6.2-sol), item wording from the TRIPOD+AI 2024 expanded checklist.
Status per element: yes | no | not_applicable, with evidence IDs.
Stage run:       both coders code every report independently.
Stage reconcile: where the two statuses differ, each coder sees both answers and the report again and gives a final status;
                 still different -> 'coders differ' (shown dotted). Cited IDs are checked against the report.
Usage: python -I tripod_extra.py run|reconcile|summary [--workers N] [FT... for a subset]"""
import json, os, re, sys, hashlib, threading, concurrent.futures as cf, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('CODING_ITEMS', 'v2')
import coding_run as RUN, coding_render as CR
RUN.SCREENERS['claude'] = dict(model='claude-opus-5-5', effort='medium'); RUN.SCREENERS['codex'] = dict(model='gpt-6.2-sol', effort='high')
OUT = os.path.join(HERE, 'tripod_abstract'); os.makedirs(os.path.join(OUT, 'raw'), exist_ok=True); RUN.RAW = os.path.join(OUT, 'raw')
LOCK = threading.Lock()
ITEMS = [
 ('Ti', "TITLE: The words developing/development and/or evaluation/evaluating (or synonyms) are reported in the title. (Y/N)"),
 ('Tii', "TITLE: The words prediction, risk prediction, prediction model, risk models, prognostic models, prognostic indices, risk scores (or synonyms) are reported in the title. (Y/N)"),
 ('Tiii', "TITLE: The target population is reported in the title. (Y/N)"),
 ('Tiv', "TITLE: The outcome to be predicted is reported in the title. (Y/N)"),
 ('Ai', "ABSTRACT: A brief explanation of the healthcare context is provided in the abstract. (Y/N)"),
 ('Aii', "ABSTRACT: Rationale for developing or evaluating the performance of all models is provided in the abstract. (Y/N)"),
 ('Aiii', "ABSTRACT: The study objectives, including whether the study describes model development, evaluation, or both, are specified in the abstract. (Y/N)"),
 ('Aiv', "ABSTRACT: Sources of data are reported in the abstract. E.g. Prospective cohort, registry data, RCT data. (Y/N)"),
 ('Av', "ABSTRACT: The eligibility criteria are reported in the abstract. E.g. patients with suspicion of certain disease, patients with a specific disease, or general eligibility criteria. (Y/N)"),
 ('Avi', "ABSTRACT: The setting is reported in the abstract. E.g. Primary care, secondary care, general population, adult care, or paediatric care. The setting should be reported for both the development and evaluation datasets, if applicable. (Y/N)"),
 ('Avii', "ABSTRACT: The outcome is reported in the abstract, including time horizon of predictions in case of prognostic models in the abstract. (Y/N)"),
 ('Aviii', "ABSTRACT: The type of model is reported in the abstract. For evaluation studies, score Not applicable. (Y/N/NA)"),
 ('Aix', "ABSTRACT: A summary of the model-building steps is reported in the abstract. For evaluation studies, score Not applicable. (Y/N/NA)"),
 ('Ax', "ABSTRACT: The method of internal evaluation is reported in the abstract. For evaluation studies, score Not applicable. (Y/N/NA)"),
 ('Axi', "ABSTRACT: Measures used to assess model performance are reported in the abstract. E.g. discrimination, calibration, clinical utility. (Y/N)"),
 ('Axii', "ABSTRACT: The number of participants is reported in the abstract. (Y/N)"),
 ('Axiii', "ABSTRACT: The number of outcome events (or % outcome together with overall sample size) is reported in the abstract.  If a continuous outcome was studied, score Not applicable. (Y/N/NA)"),
 ('Axiv', "ABSTRACT: Predictors included in the final model are reported in the abstract. Broad descriptions are sufficient, e.g. \u2018all information from patient history and physical examination\u2019. Check in the main text whether all predictors of the final model are indeed reported in the abstract. For evaluation studies, score Not applicable. (Y/N)"),
 ('Axv', "ABSTRACT: Estimates for model discrimination (with confidence intervals) are reported in the abstract. This should be reported separately for development and evaluation if a study includes both development and validation. (Y/N)"),
 ('Axvi', "ABSTRACT: Estimates for model calibration (with confidence intervals) are reported in the abstract. This should be reported separately for development and evaluation if a study includes both development and evaluation. (Y/N)"),
 ('Axvii', "ABSTRACT: Overall interpretation of main results are reported in the abstract. In publications addressing both model development and evaluation, there is no need for separate conclusions for both; one conclusion is sufficient. (Y/N)"),
 ('Axviii', "ABSTRACT: Registration number and name of registry or repository are reported in the abstract. (Y/N)"),
]
CODES = [c for c, _ in ITEMS]; STAT = ['yes', 'no', 'not_applicable']
S = {'type': 'string'}
SCH = {'type': 'object', 'additionalProperties': False, 'required': ['items'], 'properties': {'items': {'type': 'array', 'items': {
    'type': 'object', 'additionalProperties': False, 'required': ['item', 'status', 'evidence_ids', 'rationale'],
    'properties': {'item': {'type': 'string', 'enum': CODES}, 'status': {'type': 'string', 'enum': STAT}, 'evidence_ids': {'type': 'array', 'items': S}, 'rationale': S}}}}}
HEAD = """You are one of two independent reviewers assessing a research report against the title and abstract elements of the
TRIPOD+AI 2024 reporting guideline (as operationalised in the TRIPOD+AI adherence scoring rules), for a methodological
systematic review of machine-learning models that predict mortality of intensive care unit patients from electronic health
records. Below the elements is the whole report, each piece with its ID in square brackets. Judge TITLE elements on the
title only and ABSTRACT elements on the abstract only (the abstract section of the report); use the main text only where an
element says so (xiv). yes = the title or abstract states it (cite the ID); no = it does not; not_applicable = only where
the element allows NA (e.g. model-development elements in a pure evaluation study). Judge reporting, not quality. Cite IDs
exactly as printed, without brackets; rationale: one sentence.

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
            if st in ('yes',) and ev and len(bad) == len(ev): st, how = 'coders differ', 'evidence IDs not found'
            out[c] = dict(status=st, how=how, evidence_ids=sorted(set(ev) - set(bad))); C[how] += 1
        final[fid] = out
    json.dump(dict(items=ITEMS, final=final), open(os.path.join(OUT, 'final.json'), 'w'), indent=1)
    open(os.path.join(OUT, 'log.md'), 'w').write('\n'.join(LOGMD[:2] + ['| how | items |', '|---|---|'] + [f'| {k} | {v} |' for k, v in C.items()] + [''] + LOGMD[2:]))
    print(dict(C), 'items with an unknown cited ID:', badid)
