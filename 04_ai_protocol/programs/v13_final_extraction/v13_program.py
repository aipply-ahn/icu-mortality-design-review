"""Program settlement of open items whose facts agree (author instruction 2026-12-17, review 프롬프트_20261217). Runs in v13_compare
after the AI stages and before the author decisions; no model calls. Only open tasks are touched, never a settled one, and never an
item the review put on hold (program_hold_20261217.json).
P1 evaluation identity (R01): evaluations of a task are paired by content, not by their order. An evaluation listed by one model
   only is a question of its own ('identity' item); it no longer keeps the facts of the paired evaluations open.
P2 input of unstated timing (R08, R19): one model lists inputs whose availability is unknown, the other lists none and itself marks
   F12 unclear or not reported -> the listed inputs stay, post-prediction input unclear. An empty list is not a confirmed no. When
   the other model states yes or no, or an input is known to be fixed by the end, the item stays open.
P3 shared protocol evidence (R05): both models record the same placement and windows for an evaluation, one with sufficient
   evidence; the other marks it insufficient but gives sufficient evidence for the same placement and windows elsewhere in the
   study -> evidence 'protocol'.
P4 labels assigned to all tasks by both models: the list of task IDs is filled from the final task set.
P5 truncation of a start window by the end (R09; review of 2026-12-20, the flag is computed, not chosen): when the models differ,
   the window is truncated only when the report states it (a quote on the windows or the placement says the window ends at death
   or discharge, or that shorter stays were kept) or a stated minimum stay is shorter than the window; otherwise it is not.
P6 task window mark: both models give the same windows and only one marks the input window of the task -> that mark is used."""
import re
import copy, itertools, json, os

# Field rules (second review 2026-12-17, section 3), open non-design fields of settled tasks only:
# F1 outcome: the models differ only in the lower bound and one does not find it stated -> endpoint and scope kept, lower bound not reported.
# F2 a random split of patients is not a random selection of records: training 'all' against 'subset_random' is 'all' when both models
#    record that every generated record of the evaluation partition was evaluated.
# F3 training coverage: 'all' against 'coverage_not_stated' -> coverage_not_stated (a partition definition does not state coverage).
# F4 first update of an updating protocol: an anchor, offset or clock time that one model does not find stated is not stated; cadence kept.
# F5 end event: not_applicable when no placement, window, outcome bound, input or eligibility condition uses the end; else not_reported.

DL = ('design', 'structure', 'flags', 't', 'k', 'k_range', 'history')


def hold(Q):
    fn = os.path.join(Q.OUT, 'program_hold_20261217.json')
    return set(json.load(open(fn))['keys']) if os.path.exists(fn) else set()


def pair(Q, a, b):
    """One-to-one pairing of the evaluations of one task with the most equal key facts (ties: the given order).
    Returns (pairs [(i, j)], rest of a, rest of b)."""
    if not a or not b: return [], list(range(len(a))), list(range(len(b)))
    ka, kb = [Q.key(x) for x in a], [Q.key(x) for x in b]
    sc = [[sum((3 if c in DL else 1) for c in Q.KEYS if x[c] == y[c]) for y in kb] for x in ka]
    m, n = len(a), len(b)
    if max(m, n) <= 6:
        if m <= n: best = max(itertools.permutations(range(n), m), key=lambda p: sum(sc[i][j] for i, j in enumerate(p))); P = list(enumerate(best))
        else: best = max(itertools.permutations(range(m), n), key=lambda p: sum(sc[i][j] for j, i in enumerate(p))); P = sorted((i, j) for j, i in enumerate(best))
    else:
        P, ui, uj = [], set(), set()
        for s, i, j in sorted(((-sc[i][j], i, j) for i in range(m) for j in range(n))):
            if i not in ui and j not in uj: P.append((i, j)); ui.add(i); uj.add(j)
        P.sort()
    return P, [i for i in range(m) if i not in {p[0] for p in P}], [j for j in range(n) if j not in {p[1] for p in P}]


TRUNC = re.compile(r'(?i)shorter|fewer than|less than|truncat|until (death|discharge)|(died|death) or (were )?discharg|discharg\w* or (died|death)|before (death|discharge)|or until|whichever|up to discharge')


def _window_end(r):
    return max((w['end']['offset_hours'] for w in r['F05_F06'] if w['start']['anchor'] == 'S' and w['end']['anchor'] == 'S' and w['end']['offset_hours'] is not None), default=None)


def truncation(x, y):
    """P5 on one pair of records (changed in place); True when applied."""
    tx, ty = any(w['truncated_by_end'] for w in x['F05_F06']), any(w['truncated_by_end'] for w in y['F05_F06'])
    if tx == ty: return False
    n = _window_end(x) if _window_end(x) is not None else _window_end(y)
    stated = any(e['field'] in ('F03', 'F05_F06', 'F11') and TRUNC.search(e['quote'] or '') for r in (x, y) for e in r['F13'])
    short = n is not None and any(c['quantity'] in ('icu_los', 'hospital_los') and c['operator'] in ('>=', '>') and c['value_hours'] is not None and c['value_hours'] < n
                                  for r in (x, y) for c in r['F11'])
    v = bool(stated or short)
    for r in (x, y):
        for w in r['F05_F06']:
            w['truncated_by_end'] = v and w['start']['anchor'] == 'S' and w['end']['anchor'] == 'S'
    return True


def task_mark(x, y):
    """P6 on one pair of records (changed in place); True when applied."""
    co = lambda r: sorted((json.dumps(w['start'], sort_keys=True), json.dumps(w['end'], sort_keys=True)) for w in r['F05_F06'])
    mx, my = [w['task_level'] for w in x['F05_F06']], [w['task_level'] for w in y['F05_F06']]
    if co(x) != co(y) or any(mx) == any(my) or not x['F05_F06']: return False
    src, dst = (x, y) if any(mx) else (y, x)
    marks = {(json.dumps(w['start'], sort_keys=True), json.dumps(w['end'], sort_keys=True)) for w in src['F05_F06'] if w['task_level']}
    for w in dst['F05_F06']: w['task_level'] = (json.dumps(w['start'], sort_keys=True), json.dumps(w['end'], sort_keys=True)) in marks
    return True


def unclear_input(x, y):
    """P2 on one pair of records (changed in place); True when applied."""
    X, Y = x['F12']['end_dependent_inputs'], y['F12']['end_dependent_inputs']
    if bool(X) == bool(Y): return False
    src, dst = (x, y) if X else (y, x)
    if any(z['availability'] != 'unknown' for z in src['F12']['end_dependent_inputs']): return False
    if dst['F14']['F12']['status'] not in ('unclear', 'not_reported', 'not_assessed'): return False
    if src['F12']['post_prediction_processing'] != dst['F12']['post_prediction_processing'] and \
            bool(src['F12']['post_prediction_processing']) != bool(dst['F12']['post_prediction_processing']): return False
    dst['F12']['end_dependent_inputs'] = copy.deepcopy(src['F12']['end_dependent_inputs']); dst['F14']['F12'] = dict(dst['F14']['F12'], status='unclear')
    return True


def shared_evidence(Q, x, y, allx, ally):
    """P3 on one pair of records (changed in place); True when applied."""
    ex, ey = Q.SD._evidence(x)[0], Q.SD._evidence(y)[0]
    if (ex == 'insufficient') == (ey == 'insufficient'): return False
    weak, others = (x, allx) if ex == 'insufficient' else (y, ally)
    sig = lambda r: (Q.key(r)['generation'], Q.key(r)['windows'])
    if sig(x) != sig(y) or not sig(x)[1]: return False
    if not any(sig(r) == sig(weak) and Q.SD._evidence(r)[0] != 'insufficient' for r in others if r is not weak): return False
    for f in ('F03', 'F05_F06'):
        e = weak['F14'][f]
        if e['evidence_type'] == 'insufficient' and e['status'] != 'not_applicable': weak['F14'][f] = dict(evidence_type='protocol', status='yes')
    return True


def settle(Q, AJ, REF, OPEN, FOPEN, A, RC, decided, skip=()):
    """Applies P1-P3 to the open tasks in place. Returns (counter, log rows, identity items {study: [...]})."""
    import collections
    H = hold(Q); n = collections.Counter(); log = []; IDN = collections.defaultdict(list)
    for f in list(OPEN):
        if f in skip or f not in REF or OPEN[f] == ['audit missing']: continue
        A_all = [copy.deepcopy(x) for t in {x['task_id'] for x in A[f, 'claude']['reference_records']} | {x['task_id'] for x in (RC.get((f, 'claude')) or {'records': []})['records']} for x in AJ.candidates(f, t, A, RC)[0]['claude']]
        B_all = [copy.deepcopy(x) for t in {x['task_id'] for x in A[f, 'codex']['reference_records']} | {x['task_id'] for x in (RC.get((f, 'codex')) or {'records': []})['records']} for x in AJ.candidates(f, t, A, RC)[0]['codex']]
        for t in [t for t in OPEN[f] if not t.endswith(' (status)')]:
            if f'{f}|{t}' in decided or f'{f}|{t}' in H: continue
            c, _ = AJ.candidates(f, t, A, RC); a, b = copy.deepcopy(c['claude']), copy.deepcopy(c['codex'])
            P, ra, rb = pair(Q, a, b); used = []
            for i, j in P:
                if unclear_input(a[i], b[j]): used.append('P2')
                if shared_evidence(Q, a[i], b[j], A_all, B_all): used.append('P3')
                if truncation(a[i], b[j]): used.append('P5')
                if task_mark(a[i], b[j]): used.append('P6')
            ks = [(Q.key(a[i]), Q.key(b[j])) for i, j in P]
            if any(x[q] != y[q] for x, y in ks for q in DL): n['still open'] += 1; continue
            for k in [k for k in REF[f]['records'] if k[0] == t]: del REF[f]['records'][k]
            FOPEN[f] = [x for x in FOPEN[f] if x['task'] != t]
            for no, ((i, j), (x, y)) in enumerate(zip(P, ks), 1):
                keys = {q: (x[q] if x[q] == y[q] else '<open>') for q in Q.KEYS}
                for q in Q.KEYS:
                    if x[q] != y[q]: FOPEN[f].append(dict(task=t, n=no, field=q, a=x[q], b=y[q]))
                REF[f]['records'][t, no] = dict(record=a[i], alt=b[j], keys=keys, source='program ' + ('+'.join(sorted(set(used))) or 'P1'))
            if ra or rb or not P:
                IDN[f].append(dict(task=t, paired=len(P), only='claude' if ra else 'codex', index=[i + 1 for i in (ra or rb)])); used.append('P1')
            elif not used: used.append('P1')
            OPEN[f] = [x for x in OPEN[f] if x != t]
            for u in set(used): n[u] += 1
            n['settled'] += 1; log.append(dict(study=f, task=t, rules=sorted(set(used)), paired=len(P), extra=len(ra) + len(rb)))
    return n, log, dict(IDN)


def uses_end(r):
    """Does any fact of the record refer to the end of the stay?"""
    P = [r['F03'], r['F10']['start'], r['F10']['end']] + [w[k] for w in r['F05_F06'] for k in ('start', 'end')] + list(r['F11'])
    for rg in (r['F03'].get('sampling_range'), r['F07'].get('range')):
        if rg: P += [rg['from'], rg['to']]
    return any(p and p.get('anchor') == 'T' for p in P) or any(x['quantity'] not in ('age', 'other') for x in r['F11']) or \
        any(x['availability'] != 'unknown' for x in r['F12']['end_dependent_inputs']) or r['F08b']['kind'] in ('end_relative_last', 'end_relative_range', 'exclude_last_hours')


def field_value(x, rec):
    """(rule, value) for an open field, or None."""
    a, b, c = x['a'], x['b'], x['field']; s = {str(a), str(b)}
    if c == 'outcome' and a[2:] == b[2:] and 'not_reported' in (a[0], b[0]): return 'F1', ['not_reported', None] + list(a[2:])
    if c == 'train' and s == {'all', 'subset_random'} and rec['keys']['evaluation'] == 'all': return 'F2', 'all'
    if c == 'train' and s == {'all', 'coverage_not_stated'}: return 'F3', 'coverage_not_stated'
    if c == 'generation' and a[0] == b[0] and a[0] in ('periodic_update', 'event_update') and a[3] == b[3] and a[5] == b[5]:
        un = ('not_reported', None); an = a[1] if a[1] == b[1] else next((z for z in ('not_reported', 'record') if z in (a[1], b[1])), '?')
        if an == '?' or any(a[i] != b[i] and None not in (a[i], b[i]) for i in (2, 4)): return None
        return 'F4', [a[0], an, a[2] if a[2] == b[2] else None, a[3], a[4] if a[4] == b[4] else None, a[5]]
    if c == 'end' and s == {'not_applicable', 'not_reported'}:
        return 'F5', 'not_reported' if uses_end(rec['record']) or uses_end(rec['alt']) else 'not_applicable'
    return None


def settle_fields(REF, FOPEN, decided, skip=()):
    """Applies F1-F5 in place; keys decided by the author are left to v13_author. Returns (counter, log rows)."""
    import collections
    n = collections.Counter(); log = []
    for f in list(FOPEN):
        if f in skip or f not in REF: continue
        rest = []
        for x in FOPEN[f]:
            k = (x['task'], x['n']); r = REF[f]['records'].get(k); key = f"{f}|{x['task']}#{x['n']}|{x['field']}"
            v = field_value(x, r) if r and key not in decided else None
            if v is None: rest.append(x); continue
            r['keys'][x['field']] = v[1]; n[v[0]] += 1; log.append(dict(item=key, rule=v[0], a=x['a'], b=x['b'], value=v[1]))
        FOPEN[f] = rest
    return n, log


def all_tasks(REF):
    """P4: labels both models assign to all tasks get the final evaluated tasks of the study. Returns the number settled."""
    n = 0
    for f, ref in REF.items():
        ids = tuple(sorted(t for t, s in ref['status'].items() if s == 'evaluated'))
        for l, v in ref['labels'].items():
            if v and v[0] == 'open' and v[1] and v[2] and v[1][0] == v[2][0] == 'all_tasks': ref['labels'][l] = ('all_tasks', ids); n += 1
    return n
