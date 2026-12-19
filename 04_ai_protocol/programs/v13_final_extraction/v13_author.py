"""Author decisions of a v13 validation step, applied after the AI adjudication (v13_compare).
Reads coding_v1/v13_validation/author_step<STEP>.json:
  {"decisions": {item key: {"choice": "A" | "B" | "other" | null, "note": text, "patch": {...}}}}
Item keys are those of 판독요청_v13_step<STEP>.html: f|task, f|task|status, f|label_id, f|task#n|field.
A = Opus candidate, B = Sol candidate (the latest stage that handled the task, as in v13_adjudicate.candidates).
'other' needs a patch; null (held) leaves the item open.
Task patch: base ('claude'|'codex'; default = the chosen model), keep [1-based evaluation numbers], copy {model, eval, fields},
set {dotted path: value} (F05_F06[0].start style indexes allowed; set_on [evaluation numbers] limits it), sets [{on: [evaluation numbers], set: {...}}]
(per-evaluation sets), f11_quantity {old: new}, rename {old task: new task}. note_only: guidance without a record change (C...|author items).
split [{from, set}] writes several evaluations from one record.
Field patch: value (the key-fact value as v13_validate.key gives it).
The design is never set here: it is derived from the patched record by schema_design_v13.derive."""
import copy, json, os

MODEL = {'A': 'claude', 'B': 'codex'}


def load(Q, step):
    fn = os.path.join(Q.OUT, f'author_step{step}.json')
    return json.load(open(fn))['decisions'] if os.path.exists(fn) else {}


def crosswalk(Q, step):
    """{study: {member task ID: canonical task ID}} (author_step<STEP>.json 'crosswalk'): R01 merges of tasks that evaluate the
    same records (e.g. modality ablations); applied to the reference after the decisions and to both models as aliases."""
    fn = os.path.join(Q.OUT, f'author_step{step}.json')
    return json.load(open(fn)).get('crosswalk', {}) if os.path.exists(fn) else {}


def variants(Q, step):
    """{study: {task ID: text}}: tasks that rescore the same predictions (sensitivity analyses); kept, and marked so that the main
    counts can leave them out (R01, 2026-12-17)."""
    fn = os.path.join(Q.OUT, f'author_step{step}.json')
    return json.load(open(fn)).get('variants', {}) if os.path.exists(fn) else {}


def aliases(Q, step):
    """{study: {model: {model task ID: canonical task ID}}} (author_step<STEP>.json 'aliases', plus the crosswalk for both models)."""
    fn = os.path.join(Q.OUT, f'author_step{step}.json')
    out = json.load(open(fn)).get('aliases', {}) if os.path.exists(fn) else {}
    for f, cw in crosswalk(Q, step).items():
        for w in Q.MODELS:
            m = out.setdefault(f, {}).setdefault(w, {})
            for t, c in cw.items(): m.setdefault(t, c)
    return out


def apply_crosswalk(ref, cw):
    """Members -> canonical in the reference: labels (deduplicated; one task -> one_task), status, records."""
    for l, v in list(ref['labels'].items()):
        if not v or v[0] == 'open': continue
        ts = tuple(sorted({cw.get(t, t) for t in v[1]}))
        sc = 'one_task' if v[0] == 'several_tasks' and len(ts) == 1 else v[0]
        ref['labels'][l] = (sc, ts)
    for t, c in cw.items():
        recs = sorted(k for k in ref['records'] if k[0] == t)
        if recs and not any(k[0] == c for k in ref['records']):
            for k in recs: ref['records'][(c, k[1])] = ref['records'].pop(k)
        for k in recs:
            ref['records'].pop(k, None)
        ref['status'][t] = 'duplicate_of_other_task'
        ref['status'][c] = 'evaluated'


def remap(recs, amap):
    """Records with task IDs mapped to canonical IDs (one simultaneous lookup)."""
    if not amap: return recs
    out = []
    for r in recs:
        if r['task_id'] in amap:
            r = dict(r, task_id=amap[r['task_id']])
        out.append(r)
    return out


def remap_labels(lm, amap):
    if not amap: return lm
    return {l: (v[0], tuple(sorted(amap.get(t, t) for t in v[1]))) for l, v in lm.items()}


def align(la, lb, min_j=0.8):
    """Task-ID alignment from label co-assignment: {B task ID: A task ID} for tasks of model B whose assigned labels match
    another task of model A (Jaccard >= min_j, one-to-one) better than the task with the same ID (Jaccard < 0.5).
    la, lb: lab_map results {label_id: (scope, task_ids)}."""
    def sets(lm):
        out = {}
        for l, (_, ts) in lm.items():
            for t in ts: out.setdefault(t, set()).add(l)
        return out
    A, B = sets(la), sets(lb); J = lambda x, y: len(x & y) / len(x | y) if x | y else 0
    out = {}
    for tb, sb in B.items():
        best = max(A, key=lambda ta: J(A[ta], sb), default=None)
        if best is None or best == tb: continue
        if not (tb.startswith('NEW') or best.startswith('NEW')): continue   # two coded IDs: a real linkage question, not an alias
        if best in B and J(A[best], B[best]) >= 0.5: continue   # model B already has this task under the same ID: tb is another task (2026-12-17)
        if J(A[best], sb) >= min_j and J(A.get(tb, set()), sb) < 0.5: out[tb] = best
    return out if len(set(out.values())) == len(out) else {}


def _set(rec, path, value):
    cur, parts = rec, path.split('.')
    for p in parts[:-1]:
        if '[' in p:
            name, i = p[:-1].split('['); cur = cur[name][int(i)]
        else: cur = cur[p]
    cur[parts[-1]] = copy.deepcopy(value)


def _get(rec, path):
    cur = rec
    for p in path.split('.'): cur = cur[p]
    return cur


# key facts the author can pick per evaluation, and the record fields they come from (derived facts are recomputed)
FACT_FIELDS = {'start': ['F01'], 'end': ['F02'], 'generation': ['F03'], 'sampling_range': ['F03.sampling_range', 'F07'], 'windows': ['F05_F06'],
               'train': ['F08a'], 'evaluation': ['F08b'], 'aggregation': ['F09'], 'outcome': ['F10'], 'eligibility': ['F11'],
               'post_prediction': ['F12'], 'evidence': ['F14']}


def records(Q, AJ, f, t, d, A, RC):
    p = d.get('patch') or {}
    w = p.get('base') or MODEL.get(d['choice'])
    cand, _ = AJ.candidates(f, t, A, RC)
    recs = [copy.deepcopy(x) for x in cand[w]]
    if p.get('keep'): recs = [x for i, x in enumerate(recs, 1) if i in p['keep']]
    if p.get('split'):                                        # several evaluations written from one record: [{from, set}]
        src_, recs = recs, []
        for s_ in p['split']:
            x = copy.deepcopy(src_[s_['from'] - 1])
            for path, v in s_['set'].items(): _set(x, path, v)
            recs.append(x)
    if p.get('copy'):
        src = cand[p['copy']['model']][p['copy']['eval'] - 1]
        for r in recs:
            for fld in p['copy']['fields']: _set(r, fld, _get(src, fld))
    other = {'claude': 'codex', 'codex': 'claude'}[w]; ob = Q.by_eval(cand[other])
    for nf, pick in (d.get('facts') or {}).items():          # per-fact choices of the page: 'n|fact' -> 'A' / 'B'
        n_, fact = nf.split('|'); src = MODEL[pick]
        if src == w: continue
        r = next((x for i, x in enumerate(recs, 1) if i == int(n_)), None); o = ob.get((t, int(n_)))
        if r is None or o is None: raise ValueError(f'{f} {t}: per-fact choice {nf} has no record in both candidates')
        for fld in FACT_FIELDS[fact]: _set(r, fld, _get(o, fld))
    for i, r in enumerate(recs, 1):
        if not p.get('set_on') or i in p['set_on']:
            for path, v in (p.get('set') or {}).items(): _set(r, path, v)
        for s_ in p.get('sets') or []:
            if i in s_['on']:
                for path, v in s_['set'].items(): _set(r, path, v)
        for x in r['F11']:
            x['quantity'] = (p.get('f11_quantity') or {}).get(x['quantity'], x['quantity'])
        for old, new in (p.get('rename') or {}).items():
            if r['task_id'] == old:
                r['task_id'] = new; r['evaluation_id'] = (r.get('evaluation_id') or '').replace(old, new, 1)
    for r in recs:
        e = Q.SD.validate(Q.clean(r))
        if e: raise ValueError(f'{f} {t}: patched record fails the schema: {e[:3]}')
    return recs


def apply(Q, AJ, step, REF, OPEN, FOPEN, A, RC):
    """Applies the decisions in place; returns (counter by kind, held item keys)."""
    import collections
    D = load(Q, step); n = collections.Counter(); held = []
    order = sorted(D.items(), key=lambda kv: (kv[0].count('#'), kv[0]))   # tasks before fields
    for key, d in order:
        parts = key.split('|'); f = parts[0]
        if parts[-1] == 'author':                         # check of an earlier author decision: recorded, no record change
            if d.get('choice') is None: held.append(key)
            else: n['author_check'] += 1
            continue
        if f not in REF: continue
        ref = REF[f]
        if d.get('choice') is None: held.append(key); continue
        w = MODEL.get(d['choice'])
        if len(parts) == 2 and parts[1] in ref['labels']:
            ref['labels'][parts[1]] = Q.lab_map(A[f, w]).get(parts[1]) if w else (d['patch']['value'][0], tuple(sorted(d['patch']['value'][1]))); n['label'] += 1
        elif len(parts) == 3 and parts[2] == 'status':
            t = parts[1]
            ref['status'][t] = ({x['task_id']: x['status'] for x in A[f, w]['reference_task_review']}.get(t, 'open') if w else d['patch']['value'])
            OPEN[f] = [x for x in OPEN[f] if x != t + ' (status)']; n['status'] += 1
        elif len(parts) == 3 and parts[2] == 'evaluations':   # identity item (v13_program P1): the evaluations listed by one model only
            t = parts[1]; cand, _ = AJ.candidates(f, t, A, RC); m = max((k[1] for k in ref['records'] if k[0] == t), default=0)
            if w and len(cand[w]) > m:                     # the chosen model lists more evaluations: the missing ones are added
                import v13_program as PG
                P, ra, rb = PG.pair(Q, cand['claude'], cand['codex'])
                for i in (ra if w == 'claude' else rb):
                    m += 1; x = copy.deepcopy(cand[w][i]); ref['records'][t, m] = dict(record=x, alt=x, keys=Q.key(x), source='author ' + d['choice'])
            n['identity'] += 1
        elif len(parts) == 3:
            t, ev = parts[1].rsplit('#', 1); c = parts[2]; k = (t, int(ev))
            if k in ref['records']:
                if 'value' in (d.get('patch') or {}): v = copy.deepcopy(d['patch']['value'])   # written out also for A/B (evaluations may be paired by content)
                else:
                    cand, _ = AJ.candidates(f, t, A, RC); v = Q.key(Q.by_eval(cand[w])[k])[c]
                ref['records'][k]['keys'][c] = v
            FOPEN[f] = [x for x in FOPEN[f] if not (x['task'] == t and x['n'] == int(ev) and x['field'] == c)]; n['field'] += 1
        else:
            t = parts[1]; recs = records(Q, AJ, f, t, d, A, RC)
            tgt = (d.get('patch') or {}).get('rename', {}).get(t, t)
            for k in [k for k in ref['records'] if k[0] in (t, tgt)]: del ref['records'][k]
            for k, x in Q.by_eval(recs).items():
                ref['records'][k] = dict(record=x, alt=x, keys=Q.key(x), source='author ' + (d['choice'] or ''))
            for nc, v in ((d.get('patch') or {}).get('keys') or {}).items():   # final round 2026-12-20: a fact the schema cannot hold
                n_, c = nc.split('|')                                          # (e.g. post-prediction use unclear for a processing step)
                if (tgt, int(n_)) in ref['records']: ref['records'][tgt, int(n_)]['keys'][c] = copy.deepcopy(v)
            OPEN[f] = [x for x in OPEN[f] if x not in (t, tgt, t + ' (status)', tgt + ' (status)')]
            FOPEN[f] = [x for x in FOPEN[f] if x['task'] not in (t, tgt)]
            ws = w or (d.get('patch') or {}).get('base')
            st = {x['task_id']: x['status'] for x in A[f, ws]['reference_task_review']}
            if ref['status'].get(t) == 'open' or tgt not in ref['status']:
                ref['status'][tgt] = st.get(t, ref['status'].get(tgt, 'open'))
            if tgt != t: ref['status'].pop(t, None)
            n['task'] += 1
    for f, cw in crosswalk(Q, step).items():
        if f in REF: apply_crosswalk(REF[f], cw); n['crosswalk'] += len(cw)
    return n, held
