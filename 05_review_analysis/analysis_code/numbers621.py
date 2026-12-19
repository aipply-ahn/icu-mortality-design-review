"""Numbers of the JAMIA manuscript recomputed from the 621-study coding (search v3, coding v2; 2026-11-25, user: keep the
previous manuscript and figures and substitute the numbers). Source: results/derived/search_v3/coding_v1/runs/v2/
analysis_items.jsonl (field-level analysis export; pending fields are excluded) and perf_rows_analysis.jsonl.

Unit. The previous version counted prediction tasks coded in one table. The v2 coding records each item per task inside the
item (unit labels), so tasks are not aligned across items. Design counts are given for tasks (task.design entries) and for
studies; every other characteristic is counted per study within a design group (a study with tasks of two designs is in both
groups; a value is assigned to the group whose task label it matches, or to all of the study's groups when no label
matches). Categories are read mechanically from the coded values (regular expressions below); values that match no category
are 'other stated'.
Output: paper/src/generated621/numbers621.json"""
import numpy as np
import collections, csv, hashlib, json, math, os, random, re, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = '/data2/project/ahnbi_c2/paper_EHR_survival_review'
CV = os.path.join(ROOT, 'results/derived/search_v3/coding_v1'); R2 = os.path.join(CV, 'runs/v2')
OUTD = os.path.join(ROOT, 'paper/src/generated621'); os.makedirs(OUTD, exist_ok=True)
DES = ('single_time_point', 'repeated', 'end_anchored')
GN = {'single_time_point': 'Single-time-point prognosis', 'repeated': 'Repeated prediction', 'end_anchored': 'End-anchored prediction'}

A = [json.loads(l) for l in open(os.path.join(R2, 'analysis_items.jsonl'))]
# v10 review (2026-11-26): labels of experiments that failed an eligibility criterion (task_scope.py, both AIs) are removed
DROP = json.load(open(os.path.join(R2, 'task_scope_drop.json'))) if os.path.exists(os.path.join(R2, 'task_scope_drop.json')) else {}
SCOPE_DROPPED = collections.Counter()
for o in A:
    d = set(DROP.get(o['paper_id'], []))
    if not d: continue
    for k in ('task_values', 'values'):
        if o.get(k):
            keep = [t for t in o[k] if (t.get('unit') or '').strip() not in d]; SCOPE_DROPPED[o['item']] += len(o[k]) - len(keep); o[k] = keep
# v12 review (2026-11-30, item 4): design groups resting only on mixed / unjudged eligibility labels were read again
# (mixed_scope_check.py); values that both AIs said come from an ineligible experiment with a different value are removed,
# and a study leaves a design group when both say no eligible experiment has a task of that design.
# mixed_scope_check.py sets NUMBERS621_NO_MS so that its targets come from the design groups before its own earlier drops
MS = json.load(open(os.path.join(OUTD, 'mixed_scope_check.json'))) if os.path.exists(os.path.join(OUTD, 'mixed_scope_check.json')) and not os.environ.get('NUMBERS621_NO_MS') else []
MS_VAL = {(r['paper_id'], v['item'], v['unit'], v['value']) for r in MS for v in r['drop_values']}
GROUP_DROP = {(r['paper_id'], r['design']) for r in MS if r['drop_group']}
MS_DROPPED = 0
for o in A:
    if o.get('task_values'):
        keep = [t for t in o['task_values'] if (o['paper_id'], o['item'], t.get('unit') or '', t['value']) not in MS_VAL]
        MS_DROPPED += len(o['task_values']) - len(keep); o['task_values'] = keep
# v10 review item 3: categories of coded values by both AIs (value_classify.py); regex below only where the AIs differ
VC = json.load(open(os.path.join(OUTD, 'value_cats.json'))) if os.path.exists(os.path.join(OUTD, 'value_cats.json')) else {}
VC_USED = collections.Counter()
FALLBACK = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))


# round 3 (v11 review, 2026-11-27): unresolved values read with the whole report, per study (value_source_check.py)
VS = {}
if os.path.exists(os.path.join(OUTD, 'value_source_check.jsonl')):
    for _l in open(os.path.join(OUTD, 'value_source_check.jsonl')):
        _o = json.loads(_l); VS[(_o['paper_id'], _o['item'], _o['design'], _o['value'])] = _o
DIFFER = 'Coders differ (not classified)'
# 2026-12-13 (differ_resolve.py): the unresolved figure cases (value classification differ, end-anchored record check differ,
# field-level pending) settled by two AI rounds (both models the same figure labels) or by the author (판독결과_불일치.json ->
# 'author'; author decisions are read last and win). Cases not in the file keep DIFFER / Pending as before.
# Also settled the same way (user, 2026-12-13): task designs left 'coders differ' (unclassified), post-prediction input
# 'coders differ', the post_info input window 'differ', the end_subtype end 'differ', and every field-level pending row.
RES_V, RES_ER, RES_P, RES_D, RES_PI, RES_W, RES_ES = {}, {}, {}, {}, {}, {}, {}
_RSP = os.path.join(OUTD, 'differ_resolution.json')
if os.path.exists(_RSP) and not os.environ.get('NUMBERS621_NO_RESOLVE'):
    _R = json.load(open(_RSP))
    for _x in _R.get('ai', []) + _R.get('author', []):
        if _x['kind'] == 'value': RES_V[(_x['paper_id'], _x['item'], _x['design'], _x['value'])] = _x
        elif _x['kind'] == 'er': RES_ER[(_x['paper_id'], _x['k'])] = _x
        elif _x['kind'] == 'design': RES_D[(_x['paper_id'], _x['unit'], _x['value'])] = _x
        elif _x['kind'] == 'postinfo': RES_PI[(_x['paper_id'], _x['unit'], _x['value'])] = _x
        elif _x['kind'] == 'window': RES_W[(_x['paper_id'], _x['index'])] = _x
        elif _x['kind'] == 'endsub': RES_ES[_x['paper_id']] = _x
        else: RES_P[(_x['paper_id'], _x['item'], _x['design'])] = _x
RES_DESIGN_STUDIES = {k[0] for k in RES_D}
for _o in A:   # task design values: the settled design replaces the 'coders differ' text (the earlier text is kept after it)
    if _o['item'] != 'task.design': continue
    for _t in _o.get('task_values') or []:
        _k = (_o['paper_id'], _t.get('unit') or '', _t['value'])
        if _k in RES_PI:
            _its = RES_PI[_k]['labels'].get('items') or []
            _t['value'] = _t['value'].replace('[post-prediction input: coders differ]', f"[post-prediction input: {', '.join(_its)}]" if _its else '[post-prediction input settled: none]')
        if _k in RES_D:
            _c = RES_D[_k]['labels']['*'][0]; _old = _t['value'].replace('coders differ', 'coders had differed').replace('other structure', 'other-structure')
            if _c in ('single_time_point', 'repeated', 'end_anchored'): _t['value'] = f"{_c} [settled 2026-12-13, {RES_D[_k]['stage']}] {_old}"; _t['task_class'] = 'established'
            elif _c == 'unclassified: other structure': _t['value'] = f"unclassified (other structure; settled 2026-12-13, {RES_D[_k]['stage']}) {_old}"
            else: _t['value'] = f"unclassified (missing: input placement not established; settled 2026-12-13, {RES_D[_k]['stage']}) {_old}"


def pend_res(f, item, test=None):
    """Reporting class of a pending field settled by differ_resolve.py, or None."""
    xs = [x for (a, b, _), x in RES_P.items() if a == f and b == item]
    if not xs: return None
    labs = [l for x in xs for l in x['labels']['*']]
    if test is fit_all_train: return labs[0] if labs else 'not stated'
    return 'stated' if any(l != 'not stated' for l in labs) else 'not stated'


def vc(item, v, d, f=None, fn=None):
    r = VC.get(item, {}).get(d, {}).get(v)
    if not r: VC_USED[item, 'not classified'] += 1; return None
    if r.get('unresolved'):
        o = VS.get((f, item, d, v))
        # agreement is judged on what the figure shows: the same labels from both answers (2026-11-29; hours or stay limits
        # that a category does not use, e.g. hours given with 'relative_to_end_of_stay', no longer count as a difference)
        if o and (o['agree'] or (o['claude']['cats'] and all(ai_labels(item, g, o['claude'], d) == ai_labels(item, g, o['codex'], d)
                                                             for g in ({fn, 'min_stay', 'max_stay'} if item == 'task.later_event_selection' else {fn})))):
            VC_USED[item, 'classified with the report (round 3)'] += 1; return dict(o['claude'], round=3)
        x = RES_V.get((f, item, d, v))
        if x: VC_USED[item, f"resolved ({x['stage']})"] += 1; return dict(cats=[], resolved=x['labels'], round='resolved', how=x['stage'])
        VC_USED[item, 'coders differ'] += 1; return 'differ'
    VC_USED[item, 'classified'] += 1; return r
BY = collections.defaultdict(dict)
for o in A: BY[o['paper_id']][o['item']] = o
STUDIES = sorted(BY)
meta = {}
for l in open(os.path.join(ROOT, 'results/derived/search_v3/screening_ft/ft_input.jsonl')):
    x = json.loads(l); meta[x['id']] = x
IDS = {r['paper_id']: r for r in csv.DictReader(open(os.path.join(ROOT, 'results/derived/search_v3/fulltext_structured/paper_ids.csv')))}


def est(o):
    return [t for t in (o or {}).get('task_values', []) if t['task_class'] == 'established'] if o and o['class'] in ('usable', 'unclear') else []


def first_cat(text, cats):
    low = text.lower(); h = [(low.find(c), c) for c in cats if c in low]
    return min(h)[1] if h else None


def toks(s): return set(re.findall(r'[a-z0-9]+', (s or '').lower())) - {'all', 'tasks', 'models', 'the', 'of', 'in', 'h', 'data', 'mortality'}


# ---------------------------------------------------------------- design per task and per study
TASKS = {}   # study -> list of (design, unit)
TASKV = {}   # study -> list of (design, unit, value), same order (round 11: input of task_group.py)
for f in STUDIES:
    TASKS[f] = []; TASKV[f] = []
    for t in est(BY[f].get('task.design')):
        c = first_cat(t['value'], DES)
        if c and (f, c) not in GROUP_DROP:
            TASKS[f].append((c, (t.get('unit') or '') + ' ' + t['value'][:80])); TASKV[f].append((c, (t.get('unit') or '').strip(), t['value']))
# round 11 item 3 (2026-12-10): analysis prediction tasks (task_group.py, common refinement of both AIs' partitions); coded
# tasks of a study that pose the same prediction question share one analysis task. Missing or stale entry -> each coded task
# is its own analysis task.
_TGP = os.path.join(OUTD, 'task_group.json')
TG = json.load(open(_TGP)) if os.path.exists(_TGP) and not os.environ.get('NUMBERS621_NO_TG') else {}
ATASK = {}   # study -> list of analysis-task numbers (1-based) parallel to TASKS[f]
TG_STALE = []
for f in STUDIES:
    n = len(TASKS[f]); g = TG.get(f)
    if g and g.get('key') == hashlib.sha256(json.dumps(TASKV[f]).encode()).hexdigest()[:16]:
        m = {i: k + 1 for k, grp in enumerate(g['groups']) for i in grp}; ATASK[f] = [m[i + 1] for i in range(n)]
    else:
        ATASK[f] = list(range(1, n + 1))
        if n > 1: TG_STALE.append(f)
# Round 19 (2026-12-12): the analysis-task grouping rule did not include eligibility. Of the 13 analysis tasks whose members had
# different coded eligibility, 3 combined cohorts with genuinely different selection rules; these members get their own analysis
# task (Task IDs as in Additional File 1, sheet Tasks). The other 10 differ only in how much of one shared cohort rule was
# attached to each member, or only in the dataset. Record: rewrite/round19/README.md.
ATASK_SPLIT = {'FT0686': [['T21', 'T22', 'T23'], ['T25', 'T26', 'T27']],   # alive at hour 6; minimum 24-h stay (vs no minimum stay)
               'FT1052': [['T12'], ['T10']]}                               # 'no eventual brain death'; 'only one ICU stay'
for f, groups in ATASK_SPLIT.items():
    raw = (BY[f].get('task.design') or {}).get('task_values') or []; ests = {id(t) for t in est(BY[f].get('task.design'))}
    pos = {}; k = 0
    for n, t in enumerate(raw, 1):
        if id(t) in ests and first_cat(t['value'], DES) and (f, first_cat(t['value'], DES)) not in GROUP_DROP:
            pos[f'T{n:02d}'] = k; k += 1
    assert k == len(TASKS[f]), f
    for grp in groups:
        new_id = max(ATASK[f]) + 1
        for tid in grp: ATASK[f][pos[tid]] = new_id
G = {f: sorted({d for d, _ in TASKS[f]}) for f in STUDIES}
pending_design = [f for f in STUDIES if BY[f].get('task.design', {}).get('class') == 'pending']


# ---------------------------------------------------------------- task linkage (V1 switch, 2026-12-14)
# Re-adjudication plan step 02 (rewrite/round29/00_strategy, sections 2.2 and 10.2): values and AUROC rows are linked to
# tasks by their unit label. Up to V0 (v28) the candidates were only the CLASSIFIED tasks, so a value or AUROC row of an
# unclassified (or not counted) task of the same study was attached to a classified task, and a label that matched no task
# fell back to every design group of the study.
#   NUMBERS621_LINKAGE=v0  -> the old behaviour, unchanged (reproduces data version V0)
#   NUMBERS621_LINKAGE=v1  -> (default) every coded task of the study, classified or not, is a candidate:
#     - a value stays with the task(s) its label matches best; if that best match includes an unclassified / not-counted
#       task, or tasks of different designs, or no task at all, the value is NOT linked (recorded in LINK_LOG, not counted);
#     - explicit study-wide labels apply to every design group: a label with no task-specific word (empty, 'all tasks',
#       'all models', see toks; unchanged rule) and a label whose task part is 'all tasks' (coders' 'task | model | dataset'
#       form, e.g. 'all tasks | LSTM | MIMIC-III': in V0 these fell to the label-match fallback; in V1 their model or dataset
#       words must not link them to one task); in a study whose coded tasks are ALL classified with ONE design, every
#       value belongs to that design (there is no other task to receive it);
#     - AUROC rows: same linkage, but a study-wide label is not used to give an AUROC row a design (a performance row is
#       task-specific); rows linked to an unclassified task or ambiguous get no design (left out of Figure 4A and of
#       levels 2/3, recorded as unattributed); exact duplicates of one source result are counted once (ladder621.rows_ok).
LINKAGE = os.environ.get('NUMBERS621_LINKAGE', 'v1').lower()
assert LINKAGE in ('v0', 'v1', 'v3'), LINKAGE
ALLT = {}   # study -> every coded task.design entry, in Task-ID order (af1_build621 'Tasks'): tid, design (None if not classified), label, k
for f in STUDIES:
    o = BY[f].get('task.design') or {}; ests = {id(t) for t in est(o)}; k = 0; ALLT[f] = []
    for n, t in enumerate(o.get('task_values') or [], 1):
        c = first_cat(t['value'], DES); cl = id(t) in ests and c is not None and (f, c) not in GROUP_DROP
        ALLT[f].append(dict(tid=f'{f}-T{n:02d}', design=c if cl else None, tu=(t.get('unit') or '') + ' ' + t['value'][:80], k=k if cl else None))
        if cl: k += 1
    assert k == len(TASKS[f]), f
LINK_LOG = collections.Counter()   # (study, label, reason) -> calls, for the record (V1 only)

# ---------------------------------------------------------------- data version V3 (2026-12-20, NUMBERS621_LINKAGE=v3)
# Designs come from the rule-v13 coding (coding_v1/v3/tasks_v3.jsonl: two-AI fact extraction, code-derived designs, author
# decisions). Every evaluated task is its own analysis task (duplicates are already merged in V3). Values of the temporal
# items and the Figure 4 AUROC rows are linked to tasks by the V3 reference linkage (v13 labels L*, rows R<idx>); other values
# keep the label rule of V1 over the V3 task designs.
V3D = {'Start-anchored': 'single_time_point', 'Within-stay': 'repeated', 'End-anchored': 'end_anchored'}
if LINKAGE == 'v3': DIFFER = 'Not stated'   # final round 2026-12-20: a coding disagreement left after the AI rounds is closed as not stated
V3T, V3VL, V3AR, V3TIDX, V3VAR = {}, {}, {}, {}, set()
if LINKAGE == 'v3':
    _V3 = os.path.join(CV, 'v3')
    for _l in open(os.path.join(_V3, 'tasks_v3.jsonl')):
        _t = json.loads(_l)
        if _t['status'] == 'evaluated':
            V3T.setdefault(_t['study'], {})[_t['task']] = V3D.get(_t['design'])
            if _t['variant']: V3VAR.add((_t['study'], _t['task']))   # sensitivity variants: design kept for linkage, not a task of their own
    _Z = json.load(open(os.path.join(CV, 'v13_validation', 'results_step7.json')))
    for _r in _Z['linkage_rows']:
        if _r['kind'] == 'value label': V3VL[_r['study'], _r['label'].strip()] = (_r['reference_scope'], _r['reference_tasks'])
    for _l in open(os.path.join(_V3, 'auroc_v3.jsonl')):
        _r = json.loads(_l); V3AR.setdefault((_r['study'], _r['label'].strip()), set()).update(_r['tasks'] if _r['scope'] in ('one_task', 'several_tasks') else ['?'])
    del _Z
    for f in STUDIES:
        old = {x['tid']: x['tu'] for x in ALLT[f]}; ts = V3T.get(f, {})
        ALLT[f] = []; TASKS[f] = []; V3TIDX[f] = {}
        for tid in sorted((t for t in ts if (f, t) not in V3VAR), key=lambda t: (t.startswith('NEW'), t)):
            d = ts[tid]; k = len(TASKS[f]) if d else None
            ALLT[f].append(dict(tid=tid if '-' in tid else f'{f}-{tid}', design=d, tu=old.get(tid, ''), k=k))
            if d: V3TIDX[f][tid] = k; TASKS[f].append((d, old.get(tid, tid)))
        ATASK[f] = list(range(1, len(TASKS[f]) + 1)); G[f] = sorted({d for d, _ in TASKS[f]})


def v3_designs(f, tids):
    """Designs of V3 tasks; None in the result when a task is not classified or not an evaluated task."""
    return {V3T.get(f, {}).get(t) for t in tids}



def best_tasks(f, unit):
    """V1: coded tasks (all, classified or not) whose label best matches the value label (Jaccard of toks > 0); [] if none."""
    u = toks(unit); sc = [(len(u & toks(x['tu'])) / (len(u | toks(x['tu'])) or 1), x) for x in ALLT[f]]
    m = max([j for j, x in sc] or [0])
    return [x for j, x in sc if j == m and j > 0]


def study_wide_label(unit):
    """V1: explicitly study-wide value label (see the switch comment above)."""
    return not toks(unit) or bool(re.match(r'\s*all tasks\s*(\||$)', unit or '', re.I))


def link_v1(f, unit, study_wide=True):
    """V1: (design groups, reason). reason in task | single_design_study | study_wide | no_match | unclassified_task | ambiguous."""
    gs = G[f]
    if not gs: return [], 'no_classified_task'
    if len(gs) == 1 and all(x['design'] for x in ALLT[f]): return gs, 'single_design_study'
    if study_wide_label(unit): return (gs, 'study_wide') if study_wide else ([], 'study_wide_label_not_used')
    hits = best_tasks(f, unit)
    if not hits: return [], 'no_match'
    ds = {x['design'] for x in hits}
    if ds == {None}: return [], 'unclassified_task'
    if None in ds or len(ds) > 1: return [], 'ambiguous'
    return sorted(ds), 'task'


def atask_of(f, unit):
    """(design, analysis-task number) of the coded task whose label best matches a performance-row task label, or None."""
    if not TASKS[f]: return None
    if LINKAGE == 'v3':
        tids = V3AR.get((f, (unit or '').strip()))
        if tids is None:
            if len(ALLT[f]) == 1 and ALLT[f][0]['design']: return TASKS[f][0][0], ATASK[f][0]
            return None
        if len(tids) != 1: return None
        t = next(iter(tids)); d = V3T.get(f, {}).get(t)
        return (d, V3TIDX[f][t] + 1) if d and t in V3TIDX[f] else None
    if LINKAGE == 'v1':
        if len(ALLT[f]) == 1: return TASKS[f][0][0], ATASK[f][0]   # the study's only coded task
        hits = best_tasks(f, unit)
        if not hits or any(x['design'] is None for x in hits): return None   # no match, or an unclassified task is (also) the best match
        ids = {(x['design'], ATASK[f][x['k']]) for x in hits}
        return ids.pop() if len(ids) == 1 else None
    if len(TASKS[f]) == 1: return TASKS[f][0][0], ATASK[f][0]
    u = toks(unit); sc = [(len(u & toks(tu)) / (len(u | toks(tu)) or 1), k) for k, (d, tu) in enumerate(TASKS[f])]
    m = max(sc)[0]; ks = [k for j, k in sc if j == m and j > 0]
    if not ks: return None
    ids = {(TASKS[f][k][0], ATASK[f][k]) for k in ks}
    return ids.pop() if len(ids) == 1 else None


def groups_of(f, unit, study_wide=True):
    if LINKAGE == 'v3':
        k = (f, (unit or '').strip())
        if k in V3VL:
            scope, tids = V3VL[k]
            if scope == 'all_tasks': gs = G[f] if study_wide else []
            else:
                ds = v3_designs(f, tids); gs = sorted(ds) if ds and None not in ds else []
            if not gs and G[f]: LINK_LOG[(f, k[1], 'v3: ' + scope)] += 1
            return gs
        gs, why = link_v1(f, unit, study_wide)
        if not gs and G[f]: LINK_LOG[(f, (unit or '').strip(), why)] += 1
        return gs
    if LINKAGE == 'v1':
        gs, why = link_v1(f, unit, study_wide)
        if not gs and G[f]: LINK_LOG[(f, (unit or '').strip(), why)] += 1
        return gs
    gs = G[f]
    if len(gs) <= 1: return gs
    u = toks(unit); best = []
    for d, tu in TASKS[f]:
        j = len(u & toks(tu)) / (len(u | toks(tu)) or 1)
        best.append((j, d))
    m = max(best)[0]
    return sorted({d for j, d in best if j == m and j > 0}) or gs


# v12 review (2026-11-30): the 2026-11-29 rule that read 'one record per stay' of an end-anchored task as 'only the record
# before the end' is withdrawn (a count is not a placement). For the end-anchored group, evaluation and training records come
# from end_record_check.py (both AIs read the report, count and placement separately); different answers -> coders differ.
ER = json.load(open(os.path.join(OUTD, 'end_record_check.json'))) if os.path.exists(os.path.join(OUTD, 'end_record_check.json')) else {}
ER_LAB = {'task.evaluation_records': ('evaluation', {'single_record_placed_before_end': 'Only the record before the end of the stay',
                                                     'several_records_placed_before_end': 'Several records placed before the end of the stay',
                                                     'one_record_placement_not_stated': 'One record per ICU stay, placement not stated',
                                                     'one_record_placed_otherwise': 'Another stated selection', 'every_prediction_time': 'Every prediction time',
                                                     'other_selection': 'Another stated selection', 'not_stated': 'Not stated'}),
          'task.training_records': ('training', {'only_records_placed_before_end': 'Records selected relative to the end of the ICU stay',
                                                 'records_before_end_and_other_records': 'Records before the end and other records'})}


# v13 review (2026-12-01): outcome-conditioned record selection (outcome_conditioned.py): decedents' evaluation records placed
# before death, survivors' placed by another rule. Counted as its own evaluation-record category of the end-anchored group.
# v10 review (2026-12-09): end-anchored input subtype per study (end_subtype.py; both AIs, same set -> subtypes, else coders differ)
_ESP = os.path.join(OUTD, 'end_subtype.json')
ES = json.load(open(_ESP)) if os.path.exists(_ESP) else {}
_OCP = os.path.join(OUTD, 'outcome_conditioned.json')
OC = json.load(open(_OCP)) if os.path.exists(_OCP) else {'evaluation': [], 'training': []}
OC_LAB = 'Decedents placed before death, survivors otherwise'


def er_override(item, f, d):
    """Labels of the end-anchored record check for study f, or None when the check does not apply."""
    if d != 'end_anchored' or item not in ER_LAB or f not in ER: return None
    k, m = ER_LAB[item]; r = ER[f][k]
    if f in OC[k]: return [OC_LAB]   # priority: outcome-conditioned > coders differ > count and placement (one category per study)
    if not r['agree']:
        x = RES_ER.get((f, k))
        return list(x['labels']['*']) if x else [DIFFER]
    return list(dict.fromkeys(m[c] for c in r['cats'] if c in m))


STUDY_SETS = collections.defaultdict(dict)


def per_group(item, classify, notstated='Not stated'):
    """{design: Counter(category -> n studies)}, denominators = studies in the group."""
    out = {d: collections.Counter() for d in DES}
    for f in STUDIES:
        if not G[f]: continue
        seen = collections.defaultdict(set); src = collections.defaultdict(set)
        o = BY[f].get(item)
        for t in est(o):
            for d in groups_of(f, t.get('unit')):
                if er_override(item, f, d) is not None: continue
                r = vc(item, t['value'], d, f, classify.__name__)
                cs = [DIFFER] if r == 'differ' else ai_labels(item, classify.__name__, r, d) if r else classify(t['value'], d)
                for c in cs or []: seen[d].add(c); src[d, c].add('ai' if r else 'keyword')
        for d in G[f]:
            eo = er_override(item, f, d)
            if eo is not None:
                for c in eo:
                    if c != 'Not stated': seen[d].add(c); src[d, c].add('ai')
            px = RES_P.get((f, item, d)) if (o or {}).get('class') == 'pending' else None
            if px:
                for c in px['labels']['*']: seen[d].add(c); src[d, c].add('ai')
            STUDY_SETS[(item, classify.__name__)][f, d] = set(seen[d])   # per-study categories (reconcile621.py)
            if seen[d]:
                for c in seen[d]:
                    out[d][c] += 1
                    if src[d, c] == {'keyword'}: FALLBACK[item][d][c] += 1   # study counted in c only through the keyword rules
            else: out[d]['Pending' if (o or {}).get('class') == 'pending' and not px else notstated] += 1
    return out


def ai_labels(item, fn, r, d):
    """Labels of numbers621 from the AI categories of value_classify.py."""
    if r.get('resolved') is not None: return list(r['resolved'].get(fn if item == 'task.later_event_selection' else '*', []))
    c = set(r['cats']); h = r.get('hours'); g = lambda x: f'{float(x):g}'
    if item == 'task.risk_set':
        m = {'alive_in_icu_at_prediction': 'Alive and in the ICU at the prediction time', 'selected_by_information_after_prediction': 'Selected by information after the prediction time',
             'selected_relative_to_end_of_stay': 'Selected relative to the end of the stay', 'other_rule': 'Another rule'}
        return [m[x] for x in r['cats'] if x in m]
    if item == 'task.later_event_selection':
        if fn == 'min_stay': return [f"minimum ICU stay >={g(r['min_stay_h'])} h"] if r.get('min_stay_h') is not None else []
        if fn == 'max_stay': return [f"maximum ICU stay <={g(r['max_stay_h'])} h"] if r.get('max_stay_h') is not None else []
        return ['Selected by information after the prediction time'] if 'selects_by_later_information' in c else []
    if item == 'task.prediction_time':
        if d == 'repeated': return []
        if d == 'end_anchored':
            if 'at_end_of_stay' in c: return ['At the end of the ICU stay (0 h)']
            if 'hours_before_end_of_stay' in c and h is not None: return [f'{g(h)} h before the end of the ICU stay']
            return ['Another stated placement'] if c - {'not_stated'} else []
        if 'at_icu_admission' in c: return ['At ICU admission']
        if 'hours_after_icu_admission' in c and h is not None: return [f'{g(h)} h after ICU admission']
        if 'other_time_origin' in c: return ['Another time origin']
        if 'several_or_range' in c: return ['Several times or a range']
        return []
    if item == 'task.schedule':
        if d != 'repeated': return []
        if 'fixed_interval' in c and h is not None: return [f'every {g(h)} h']
        if 'fixed_interval' in c or 'fixed_interval_length_not_stated' in c: return ['Fixed interval, length not stated']
        if 'at_events_or_continuously' in c: return ['At events or continuously']
        if 'selected_landmarks' in c: return ['At selected landmark times']
        return []
    if item == 'task.end_gap':
        if d != 'end_anchored': return []
        if 'at_end_of_stay' in c: return ['At the end of the ICU stay (0 h)']
        if 'hours_before_end_of_stay' in c and h is not None: return [f'{g(h)} h before the end of the ICU stay']
        return ['Another stated placement'] if 'other_placement' in c else []
    if item == 'task.history':
        out = []
        if 'fixed_window' in c and h is not None: out.append(f'{g(h)} h')
        if 'everything_since_icu_admission' in c: out.append('Everything since ICU admission')
        if 'data_before_icu_admission' in c and not out: out.append('Data from before ICU admission')
        if 'other_history' in c and not out: out.append('Another stated history')
        return out
    if item == 'outcome.event_scope':
        m = {'death_before_icu_discharge': 'Before ICU discharge', 'death_before_hospital_discharge': 'Before hospital discharge', 'death_within_fixed_days': 'Within a fixed number of days',
             'death_any_place': 'Death at any place', 'other_definition': 'Another definition'}
        return [m[x] for x in r['cats'] if x in m][:1]
    if item == 'outcome.horizon':
        return [f'Within {g(h)} h of the prediction'] if 'window_after_prediction' in c and h is not None and h <= 72 else []
    if item == 'task.evaluation_records':
        m = {'one_record_per_stay': 'One record per ICU stay', 'every_prediction_time': 'Every prediction time', 'selected_prediction_times': 'Selected prediction times',
             'one_summary_per_patient': 'One summary per patient', 'only_record_before_end_of_stay': 'Only the record before the end of the stay', 'other_selection': 'Another stated selection'}
        return list(dict.fromkeys(m[x] for x in r['cats'] if x in m))
    if item == 'task.record_clock_time':
        m = {'fixed_clock_time': 'A fixed clock time', 'end_of_stay': 'The end of the ICU stay', 'every_available_time': 'Every available time point', 'icu_admission': 'ICU admission', 'other_anchor': 'Another stated anchor'}
        return [m[x] for x in r['cats'] if x in m]
    if item == 'task.training_records':
        return ['Records selected relative to the end of the ICU stay'] if 'relative_to_end_of_stay' in c else []
    return None


def hours(text):
    t = text.lower().replace('–', '-')
    m = re.search(r'(\d+(?:\.\d+)?)\s*(?:-|to)?\s*(h\b|hr|hour)', t)
    if m: return float(m.group(1))
    m = re.search(r'(\d+(?:\.\d+)?)\s*(?:-|to)?\s*(d\b|day)', t)
    if m: return float(m.group(1)) * 24
    if re.search(r'first day|day 1\b|day-1|first 24', t): return 24.
    return None


# A who is included at the prediction time
def risk(v, d):
    t = v.lower(); c = []
    if re.search(r'alive|still in the icu|remain(ed|ing)? in the icu|landmark|at risk|survivors? (at|to)', t): c.append('Alive and in the ICU at the prediction time')
    if re.search(r'relative to (the )?(end|death|discharge)|before (death|discharge|the end)', t): c.append('Selected relative to the end of the stay')
    if re.search(r'stay|length of stay|los\b|at least \d|longer than|shorter than|< ?\d+ ?h|future|complete', t) and not c: c.append('Selected by information after the prediction time')
    return c or ['Another rule']


def later(v, d):
    t = v.lower()
    if re.search(r'^\s*(none|no |not_reported)', t): return []
    return ['Selected by information after the prediction time']


# Round 18 (2026-12-12): 'Selected by information after the prediction time' = studies in which either task.risk_set or
# task.later_event_selection carries the category (union by study; it was max(count A_risk, count A_later) before). Of the
# 8 studies counted only through task.risk_set, these 3 end-anchored studies were decided not to select on later information:
# their only such entry is a minimum stay that the evaluated history itself requires (completed-history eligibility) or
# landmark survival (FT0108, FT0284: stay >= 48 h for a 48 h window before the end; FT0496: alive and in hospital at 48 h).
A_AFTER_EXCLUDE = {('end_anchored', 'FT0108'), ('end_anchored', 'FT0284'), ('end_anchored', 'FT0496')}
A_AFTER_STUDIES = {}


def risk_combined():
    a = per_group('task.risk_set', risk); b = per_group('task.later_event_selection', later, notstated='__none')
    L = 'Selected by information after the prediction time'
    SR = STUDY_SETS[('task.risk_set', 'risk')]; SL = STUDY_SETS[('task.later_event_selection', 'later')]
    out = {}
    for d in DES:
        u = {f for (f, dd), x in SR.items() if dd == d and L in x} | {f for (f, dd), x in SL.items() if dd == d and L in x}
        u = {f for f in u if (d, f) not in A_AFTER_EXCLUDE}; A_AFTER_STUDIES[d] = sorted(u)
        c = collections.Counter({k: v for k, v in a[d].items()}); c[L] = len(u)
        out[d] = c
    return out


def min_stay(v, d):
    t = v.lower()
    m = re.search(r'(?:at least|>=|≥|minimum of)\s*(\d+)\s*(h|hour|d|day)', t)   # v10: 'longer/shorter than' can be a maximum or a minimum -> AI only
    if m and re.search(r'stay|icu|admi|los', t):
        h = float(m.group(1)) * (24 if m.group(2).startswith('d') else 1)
        return [f'minimum ICU stay >={h:g} h']
    return []


# B when the prediction is made
def ptime(v, d):
    t = v.lower()
    if d == 'single_time_point':
        if re.search(r'at (icu )?admission|admission time|upon admission|at entry|0 h after', t): return ['At ICU admission']
        h = hours(t)
        if h is not None and h <= 24 * 14: return [f'{h:g} h after ICU admission']
        return ['Another stated time']
    if d == 'repeated':
        for w, n in (('thirty', '30'), ('two', '2'), ('four', '4'), ('six', '6'), ('one', '1'), ('twelve', '12')): t = re.sub(r'\b' + w + r'\b', n, t)
        if re.search(r'fixed_repeated|interval: ', t):
            m = re.search(r'(\d+(?:\.\d+)?)\s*-?\s*(min|minute|h\b|hour|day|d\b)', t)
            if m:
                n = float(m.group(1)); u = m.group(2)
                return [f"every {n / 60 if u.startswith('min') else n * 24 if u.startswith('d') else n:g} h"]
            if re.search(r'hourly|each (one )?hour|1 hour', t): return ['every 1 h']
            if re.search(r'daily|each day|every day', t): return ['every 24 h']
            return ['Fixed interval, length not stated']
        if 'event_triggered' in t: return ['At events or continuously']
        if 'selected_landmarks' in t: return ['At selected landmark times']
        if not re.search(r'every|hourly|daily|continuous', t): return []
        m = re.search(r'every\s*(\d+(?:\.\d+)?)?\s*-?\s*(min|minute|h\b|hour|day|d\b)', t)
        if m:
            n = float(m.group(1) or 1); u = m.group(2)
            hh = n / 60 if u.startswith('min') else n * 24 if u.startswith('d') else n
            return [f'every {hh:g} h']
        if re.search(r'hourly|each hour', t): return ['every 1 h']
        if re.search(r'daily|each day|every day|per day', t): return ['every 24 h']
        if re.search(r'event|new (measurement|observation)|whenever|continuous', t): return ['At events or continuously']
        return []
    if d == 'end_anchored':
        if re.search(r'\b0 ?h|at (the )?(end|death|discharge)|time of (death|discharge)', t): return ['At the end of the ICU stay (0 h)']
        h = hours(t)
        if h is not None: return [f'{h:g} h before the end of the ICU stay']
        return ['Another stated placement']
    return []


def max_stay(v, d): return []


def ptime_item(v, d):
    if d == 'repeated': return []
    return ptime(v, d)


# C history
def hist(v, d):
    t = v.lower()
    if re.search(r'all (available )?data|entire (stay|record|icu)|whole (stay|icu)|since (icu )?admission|up to the prediction|from admission (to|until)|cumulative|all previous|full (stay|history)', t): return ['Everything since ICU admission']
    if re.search(r'before (icu )?admission|pre-icu|emergency|prior (admission|history)', t) and not hours(t): return ['Data from before ICU admission']
    h = hours(t)
    if h is not None: return [f'{h:g} h']
    return ['Another stated history']


# D what counts as death
def death(v, d):
    t = v.lower()
    if 'icu_death' in t or re.search(r'icu mortality|in-icu|death in (the )?icu|during the icu', t): return ['Before ICU discharge']
    if 'in_hospital_death' in t or re.search(r'in-hospital|hospital mortality|before hospital discharge', t): return ['Before hospital discharge']
    if re.search(r'\b(28|30|60|90|180|365)[- ]day|1[- ]year|one[- ]year', t): return ['Within a fixed number of days']
    if 'death_any_place' in t: return ['Death at any place']
    return ['Another definition']


def horizon(v, d):
    t = v.lower()
    if re.search(r'no fixed horizon|not_reported|not reported', t): return []
    h = hours(t)
    if h is not None and h <= 72: return [f'Within {h:g} h of the prediction']
    return []


def death_combined():
    a = per_group('outcome.event_scope', death)
    b = per_group('outcome.horizon', horizon, notstated='__none')
    out = {}
    for d in DES:
        c = collections.Counter(a[d])
        if d == 'repeated':
            for k, v in b[d].items():
                if k.startswith('Within'): c[k] = v
        out[d] = c
    return out


# E records used to compute the AUROC
def evalrec(v, d):
    t = v.lower()
    if 'summary of repeated predictions' in t or re.search(r'maximum|per-patient summary|any alert', t): return ['One summary per patient']
    if d == 'single_time_point' and re.search(r'one per|by design|single', t): return ['One record per ICU stay']
    if re.search(r'every (prediction|record|time|hour|window)|all (prediction|time|record|window)s|each (prediction|time|hour|window)|pooled', t): return ['Every prediction time']
    if re.search(r'relative to (the )?(end|death|discharge)|before (death|discharge|the end)|end-anchored|last record', t): return ['Only the record before the end of the stay']
    if re.search(r'selected|landmark|at (24|48|72)|specific time', t): return ['Selected prediction times']
    if re.search(r'one per', t): return ['One record per ICU stay']
    return ['Another stated selection']


# F what sets the time of the evaluation records
def clock(v, d):
    t = v.lower()
    if not t.startswith('evaluation') and 'evaluation' not in t[:40]: return []
    if re.search(r'fixed clock|midnight|\b\d{1,2}:\d{2}\b|same clock|o\'clock|\b(am|pm)\b', t): return ['A fixed clock time']
    if re.search(r'end of the stay|death|discharge', t): return ['The end of the ICU stay']
    if re.search(r'every available|every time|each time point|all time', t): return ['Every available time point']
    if 'admission' in t: return ['ICU admission']
    return ['Another stated anchor']


def train_end(v, d):
    t = v.lower()
    if re.search(r'relative to (the )?(end|death|discharge)|before (death|discharge|the end)|end-anchored', t): return ['Records selected relative to the end of the ICU stay']
    return []


# ---------------------------------------------------------------- reporting (study level, all studies with a classified design or not)
def reported(item):
    n = sum(1 for f in STUDIES if BY[f].get(item, {}).get('class') == 'usable' or est(BY[f].get(item)))
    return n


def status_share(item, test=None, studies=None):
    c = collections.Counter()
    for f in (STUDIES if studies is None else studies):
        o = BY[f].get(item, {}); vs = ' '.join(t['value'] for t in est(o)).lower()
        if o.get('class') == 'pending':
            x = pend_res(f, item, test)
            c['pending' if x is None else x] += 1
        elif test and vs: c[test(vs)] += 1
        elif vs: c['stated'] += 1
        else: c['not stated'] += 1
    return dict(c)


def fit_all_train(vs):
    tr = len(re.findall(r'training (data|set|fold|split)? ?only|fitted on (the )?training|train(ing)?-only|within (each )?training fold|training set statistics|on the training', vs))
    out = len(re.findall(r'whole (data|dataset|cohort)|entire (data|dataset|cohort)|before (the )?split|all data|full (data|dataset)|including (the )?test', vs))
    ns = len(re.findall(r'not_stated|not stated|not_reported', vs))
    if out: return 'a step fitted on data outside the training set'
    if tr and not ns: return 'every step on training data only'
    if tr: return 'at least one step on training data only'
    return 'not stated'


# ---------------------------------------------------------------- AUROC
AU = lambda m: bool(re.search(r'auroc|\bauc\b|roc|c-?statistic', m, re.I)) and not re.search(r'pr|precision', m, re.I)


def num(s):
    m = re.search(r'\d*\.\d+|\d+', str(s or '').replace('·', '.').replace(',', '.'))
    if not m: return None
    v = float(m.group()); v = v / 100 if v > 1 else v
    return v if 0.4 <= v <= 1 else None


FAM_RE = ['tree_ensemble', 'gradient_boosting', 'neural_network_feedforward', 'recurrent', 'convolutional', 'transformer_attention', 'graph', 'logistic_regression', 'svm', 'knn', 'naive_bayes', 'decision_tree', 'linear', 'survival', 'other']


def families(f):
    fam = {}
    for t in est(BY[f].get('model.algorithms')):
        v = t['value']; low = v.lower(); fc = first_cat(low, FAM_RE) or first_cat(low, ['lstm', 'gru', 'cnn', 'xgboost', 'random forest', 'lightgbm', 'mlp', 'bert'])
        names = re.findall(r'"([^"]{2,60})"', v) + [t.get('unit') or ''] + [v.split('(')[0].split(':')[0]]
        for nm in names:
            nm = nm.strip().lower()
            if nm and fc: fam[nm] = fc
    return fam


NORM = {'lstm': 'recurrent', 'gru': 'recurrent', 'cnn': 'convolutional', 'xgboost': 'tree_ensemble', 'random forest': 'tree_ensemble', 'lightgbm': 'tree_ensemble',
        'gradient_boosting': 'tree_ensemble', 'mlp': 'neural_network_feedforward', 'bert': 'transformer_attention', 'decision_tree': 'tree_ensemble'}
DEEP = {'neural_network_feedforward', 'recurrent', 'convolutional', 'transformer_attention', 'graph'}


def fam_of(model, F):
    m = (model or '').lower().strip()
    if m in F: return NORM.get(F[m], F[m])
    for k, v in F.items():
        if k and (k in m or m in k) and len(k) > 2: return NORM.get(v, v)
    for k, fam in [('xgb', 'tree_ensemble'), ('random forest', 'tree_ensemble'), ('lightgbm', 'tree_ensemble'), ('catboost', 'tree_ensemble'), ('gbm', 'tree_ensemble'),
                   ('boost', 'tree_ensemble'), ('lstm', 'recurrent'), ('gru', 'recurrent'), ('rnn', 'recurrent'), ('transformer', 'transformer_attention'), ('attention', 'transformer_attention'),
                   ('bert', 'transformer_attention'), ('cnn', 'convolutional'), ('conv', 'convolutional'), ('mlp', 'neural_network_feedforward'), ('neural', 'neural_network_feedforward'),
                   ('logistic', 'logistic_regression'), ('lasso', 'logistic_regression'), ('svm', 'svm'), ('support vector', 'svm'), ('knn', 'knn'), ('nearest', 'knn'), ('bayes', 'naive_bayes'),
                   ('decision tree', 'tree_ensemble'), ('graph', 'graph'), ('gnn', 'graph')]:
        if k in m: return fam
    return None


SCORES = re.compile(r'saps|apache|sofa|oasis|mews|news\b|lods|mpm|sapsii|qsofa', re.I)


def auroc_data():
    rows = [json.loads(l) for l in open(os.path.join(R2, 'perf_rows_analysis.jsonl'))]
    best = collections.defaultdict(dict)   # (study, task) -> family -> largest AUROC
    for x in rows:
        if x.get('dup_drop') or not AU(x['metric']) or x['subgroup'] or x['metric_kind'] != 'estimate' or x['analysis'] not in ('main', 'comparator'): continue
        if SCORES.search(x['model'] or ''): continue
        v = num(x['estimate'] or x['value'])
        if v is None: continue
        F = FAMS.setdefault(x['paper_id'], families(x['paper_id'])); fam = fam_of(x['model'], F)
        if not fam: continue
        k = (x['paper_id'], x['task']); best[k][fam] = max(best[k].get(fam, 0), v)
    return best


FAMS = {}


def task_design(f, task):
    if LINKAGE == 'v3':
        tids = V3AR.get((f, (task or '').strip()))
        if tids is None: return None
        ds = v3_designs(f, tids)
        return ds.pop() if len(ds) == 1 else None
    gs = groups_of(f, task, study_wide=False) if LINKAGE == 'v1' else groups_of(f, task)   # V1: no study-wide design for a performance row
    return gs[0] if len(gs) == 1 else None


def boot_median(pairs, cluster, B=2000, seed=1):
    by = collections.defaultdict(list)
    for v, c in zip(pairs, cluster): by[c].append(v)
    keys = list(by); rnd = random.Random(seed); meds = []
    for _ in range(B):
        s = [v for k in (rnd.choice(keys) for _ in keys) for v in by[k]]
        meds.append(st.median(s))
    meds.sort(); return st.median(pairs), meds[int(.025 * B)], meds[int(.975 * B) - 1], meds


def ladder(best):
    lvl1, c1 = [], []; famv = collections.defaultdict(list)
    for (f, task), fm in best.items():
        d = task_design(f, task)
        if len(fm) >= 2:
            fs = sorted(fm); a, b = fs[0], fs[1]; lvl1.append(abs(fm[a] - fm[b])); c1.append(f)
        for fam, v in fm.items(): famv[fam].append((f, d, v))
    # one pair per study for level 1: first pair per study
    seen = set(); L1 = []; C1 = []
    for v, f in zip(lvl1, c1):
        if f not in seen: seen.add(f); L1.append(v); C1.append(f)
    # level 2/3: same family, two studies, same setting (single vs monitoring) or different; one value per study and family (largest)
    per = collections.defaultdict(dict)
    for fam, xs in famv.items():
        for f, d, v in xs:
            if d is None: continue
            setting = 'single' if d == 'single_time_point' else 'monitoring'
            k = (fam, f); per[fam][f] = (setting, max(v, per[fam].get(f, (None, 0))[1]))
    L2, C2, L3, C3 = [], [], [], []
    for fam, sv in per.items():
        fs = sorted(sv)
        for i in range(len(fs)):
            for j in range(i + 1, len(fs)):
                a, b = sv[fs[i]], sv[fs[j]]
                (L2 if a[0] == b[0] else L3).append(abs(a[1] - b[1])); (C2 if a[0] == b[0] else C3).append(fs[i] + '|' + fs[j])
    return (L1, C1), (L2, C2), (L3, C3)


def v3_eval_records():
    """Figure 3E categories per study and design from the V3 evaluations. End-anchored: one category per study in the order
    outcome-dependent placement > several end-relative records > one record > not stated (as before)."""
    V = os.path.join(CV, 'v3'); T = {(t['study'], t['task']): t for t in map(json.loads, open(os.path.join(V, 'tasks_v3.jsonl')))}
    Z = json.load(open(os.path.join(CV, 'v13_validation', 'results_step7.json')))['reference']
    SUM = ('max', 'mean', 'min', 'median', 'other')
    sets = collections.defaultdict(set)
    for e in map(json.loads, open(os.path.join(V, 'evaluations_v3.jsonl'))):
        t = T[e['study'], e['task']]
        if t['status'] != 'evaluated' or t['variant'] or t['design'] not in V3D: continue
        d = V3D[t['design']]; r = Z[e['study']]['records'][f"{e['task']}#{e['n']}"]['record']; sel = r['F08b']['kind']; agg = r['F09']['kind']
        if sel in ('coverage_not_stated', 'unknown', 'not_reported'): c = 'Not stated'
        elif d == 'single_time_point': c = 'One summary per patient' if agg in SUM else 'One record per ICU stay' if sel in ('all', 'start_landmark', 'eligibility_restricted') else 'Another stated selection'
        elif d == 'repeated': c = 'One summary per patient' if agg in SUM else 'Every prediction time' if sel in ('all', 'eligibility_restricted') else 'Selected prediction times' if sel.startswith('subset') else 'Another stated selection'
        else:
            c = (OC_LAB if 'outcome-conditioned' in e['flags'] else 'One summary per patient' if agg in SUM
                 else 'Several records placed before the end of the stay' if sel == 'end_relative_range' else 'Only the record before the end of the stay')
        sets[e['study'], d].add(c)
    order = [OC_LAB, 'Several records placed before the end of the stay', 'One summary per patient', 'Only the record before the end of the stay', 'Not stated']
    for k in list(sets):
        if k[1] == 'end_anchored': sets[k] = {min(sets[k], key=order.index)}
    P = {d: collections.Counter() for d in DES}
    for (f, d), cs in sets.items():
        for c in cs: P[d][c] += 1
    return P, dict(sets)


def v3_block():
    """V3 (rule-v13) study-level facts by design: structures, flags (code-derived from the extracted facts of every evaluation),
    reasons an evaluation stays unclassified, and the PhysioNet 2012 audit. Variant tasks (sensitivity analyses) are left out."""
    V = os.path.join(CV, 'v3'); T = {(t['study'], t['task']): t for t in map(json.loads, open(os.path.join(V, 'tasks_v3.jsonl')))}
    E = [e for e in map(json.loads, open(os.path.join(V, 'evaluations_v3.jsonl'))) if T[e['study'], e['task']]['status'] == 'evaluated' and not T[e['study'], e['task']]['variant']]
    Z = json.load(open(os.path.join(CV, 'v13_validation', 'results_step7.json')))['reference']
    out = {}
    for d, key in (('Start-anchored', 'single_time_point'), ('Within-stay', 'repeated'), ('End-anchored', 'end_anchored')):
        fl, stc = collections.defaultdict(set), collections.defaultdict(set)
        for e in E:
            if T[e['study'], e['task']]['design'] != d: continue
            for x in e['flags']: fl[x].add(e['study'])
            stc[e['structure'] or 'none'].add(e['study'])
        out[key] = dict(studies=len({e['study'] for e in E if T[e['study'], e['task']]['design'] == d}),
                        flags={k: len(v) for k, v in sorted(fl.items())}, structures={k: len(v) for k, v in sorted(stc.items())})
    allf = collections.defaultdict(set)
    for e in E:
        for x in e['flags']: allf[x].add(e['study'])
    out['all_flags'] = {k: len(v) for k, v in sorted(allf.items())}
    def why(e):
        r = Z[e['study']]['records'][f"{e['task']}#{e['n']}"]['record']; ws = r['F05_F06']
        if r['F03']['operation'] in ('not_reported', 'other'):
            if not ws: return 'prediction time and input window not reported'
            if all(w['start']['anchor'] == 'other' and w['end']['anchor'] == 'other' for w in ws): return 'prediction time and window range not reported'
            return 'prediction time not reported; window stated for some inputs only'
        return 'placement stated but not supported by a quotation'
    un = [e for e in E if e['design'] == 'Unclassified (missing)']
    out['unclassified_evaluations'] = dict(collections.Counter(why(e) for e in un))
    noc = [f for f in STUDIES if not G[f]]
    order = ['prediction time and input window not reported', 'prediction time and window range not reported', 'prediction time not reported; window stated for some inputs only', 'placement stated but not supported by a quotation']
    def swhy(f):   # the most informative reason over the study's unclassified evaluations
        rs = {why(e) for e in un if e['study'] == f}
        if not rs: return 'other structure or evaluations differ'
        return max(rs, key=order.index)
    out['unclassified_studies'] = dict(collections.Counter(swhy(f) for f in noc))
    out['studies_with_task'] = sum(bool(G[f]) for f in STUDIES)
    return out


def main():
    N = {}
    # design
    tcount = collections.Counter(d for f in STUDIES for d, _ in TASKS[f])
    N['studies'] = len(STUDIES); N['tasks_classified'] = sum(tcount.values()); N['tasks_by_design'] = dict(tcount)
    N['studies_by_design'] = {d: sum(d in G[f] for f in STUDIES) for d in DES}
    N['studies_design_combo'] = dict(collections.Counter(' + '.join(G[f]) if G[f] else 'none classified' for f in STUDIES))
    N['tasks_per_study_by_design'] = {d: dict(median=st.median([sum(x == d for x, _ in TASKS[f]) for f in STUDIES if d in G[f]]), max=max([sum(x == d for x, _ in TASKS[f]) for f in STUDIES if d in G[f]])) for d in DES}
    N['studies_no_classified_design'] = sum(not G[f] for f in STUDIES); N['design_pending_studies'] = len(pending_design)
    N['studies_multi_design'] = sum(len(G[f]) > 1 for f in STUDIES)
    N['tasks_unclassified'] = sum(1 for f in STUDIES for t in BY[f].get('task.design', {}).get('task_values', []) if first_cat(t['value'], DES + ('unclassified',)) == 'unclassified')
    N['studies_only_unclassified'] = sum(1 for f in STUDIES if not G[f] and BY[f].get('task.design', {}).get('class') != 'pending')
    tasks_per_study = collections.Counter(min(len(TASKS[f]), 3) for f in STUDIES if TASKS[f]); N['tasks_per_study'] = dict(tasks_per_study)
    # why a study has no classified task (v9 re-review, 2026-12-02): 'other structure' (the input placement is given but fits
    # none of the three designs, e.g. whole-stay input) > 'missing' (the time placement of the input is not given); a v9 design
    # the two coders did not settle keeps the earlier coding ('coders differ'); a pending design field is 'pending'
    # v10 (2026-12-09): a design the v10 re-review did not settle (v10_flag) also keeps the earlier coding -> 'coders differ'
    F9 = {r['paper_id']: r.get('v10_flag') or r.get('v9_flag') for r in map(json.loads, open(os.path.join(R2, 'final_items.jsonl'))) if r['item'] == 'task.design'}
    def why(f):
        d = BY[f].get('task.design', {})
        if d.get('class') == 'pending': return 'pending'
        if F9.get(f) == 'design_unresolved' and f not in RES_DESIGN_STUDIES: return 'coders differ'
        vals = [(t.get('value') or '').lower() for t in d.get('task_values', [])]
        if any('coders differ' in v for v in vals): return 'coders differ'   # round 11: per-task disagreement
        if any('other structure' in v for v in vals): return 'other structure'
        return 'missing'
    N['unclassified_reason'] = dict(collections.Counter(why(f) for f in STUDIES if not G[f]))
    if LINKAGE == 'v3':   # V3: reasons from the rule-v13 designs (other structure > missing); no 'coders differ' is left
        _raw = collections.defaultdict(list)
        for _l in open(os.path.join(CV, 'v3', 'tasks_v3.jsonl')):
            _t = json.loads(_l)
            if _t['status'] == 'evaluated' and not _t['variant']: _raw[_t['study']].append(_t['design'])
        N['unclassified_reason'] = dict(collections.Counter('other structure' if 'Other structure' in _raw[f] else 'missing' for f in STUDIES if not G[f]))
        N['tasks_unclassified'] = sum(d not in V3D and d != 'Not an evaluated task' for f in STUDIES for d in _raw[f])   # v33: 5 'not an evaluated task' rows are not tasks
        N['tasks_evaluated_v3'] = N['tasks_unclassified'] + sum(d in V3D for f in STUDIES for d in _raw[f])
        N['unclassified_reason_tasks'] = dict(collections.Counter('other structure' if d == 'Other structure' else 'evaluations differ' if d == 'differs by evaluation' else 'missing' for f in STUDIES for d in _raw[f] if d not in V3D and d != 'Not an evaluated task'))
    # round 12b (author request 2026-12-12): among studies whose input placement could not be established ('missing'),
    # separate those where at least one model, in its independent counterexample search (unclassified_audit.py), reported
    # a timing statement for an input or proposed a design ('timing partly described, input construction not established')
    # from those with no timing information at all
    _UA = os.path.join(OUTD, 'unclassified_audit.json')
    if os.path.exists(_UA):
        ua = json.load(open(_UA)); NS = re.compile(r'^\s*(not stated|not reported|none|n/?a|unknown|unclear|not specified|not given)', re.I)
        def partly(f):
            for w in ('claude', 'codex'):
                for t in ((ua.get(f) or {}).get(w) or {}).get('tasks', []):
                    if t['design'] != 'not_identifiable' or not NS.match(t['input_start'] or '') or not NS.match(t['input_end'] or ''): return True
            return False
        N['unclassified_missing_split'] = dict(collections.Counter('timing partly described' if partly(f) else 'no timing information'
                                                                   for f in STUDIES if not G[f] and why(f) == 'missing'))
    N['unclassified_reason_tasks'] = dict(collections.Counter(
        'coders differ' if 'coders differ' in (t.get('value') or '').lower() else 'other structure' if 'other structure' in (t.get('value') or '').lower() else 'missing' if 'missing' in (t.get('value') or '').lower() else 'other'
        for f in STUDIES for t in BY[f].get('task.design', {}).get('task_values', []) if first_cat(t['value'], DES + ('unclassified',)) == 'unclassified'))
    # years, databases, venue
    yrs = {f: int(meta.get(IDS[f]['record_id'], {}).get('year') or 0) for f in STUDIES}
    per = lambda y: 'to 2015' if y <= 2015 else '2016-2020' if y <= 2020 else '2021-2023' if y <= 2023 else '2024-2026'
    N['period_studies'] = dict(collections.Counter(per(y) for y in yrs.values()))
    N['since2021'] = sum(y >= 2021 for y in yrs.values())
    N['period_monitoring'] = {p: dict(studies=sum(per(yrs[f]) == p for f in STUDIES), monitoring=sum(per(yrs[f]) == p and bool(set(G[f]) & {'repeated', 'end_anchored'}) for f in STUDIES)) for p in ('to 2015', '2016-2020', '2021-2023', '2024-2026')}
    conf = lambda f: bool(re.search(r'conference|proceedings|symposium|workshop|congress|lecture notes|ieee international|acm', (meta.get(IDS[f]['record_id'], {}).get('journal') or ''), re.I))
    # Cochran-Armitage trend test (scores 1-4 for the periods; v12 review: computed here from the counts)
    pm = [N['period_monitoring'][p] for p in ('to 2015', '2016-2020', '2021-2023', '2024-2026')]
    nn = [x['studies'] for x in pm]; rr = [x['monitoring'] for x in pm]; sc = [1, 2, 3, 4]; NT = sum(nn); pbar = sum(rr) / NT
    T = sum(s_ * (r_ - n_ * pbar) for s_, r_, n_ in zip(sc, rr, nn))
    V = pbar * (1 - pbar) * (sum(n_ * s_ * s_ for s_, n_ in zip(sc, nn)) - sum(n_ * s_ for s_, n_ in zip(sc, nn)) ** 2 / NT)
    z = T / math.sqrt(V); N['period_trend'] = dict(z=round(z, 3), p=round(math.erfc(abs(z) / math.sqrt(2)), 3), shares=[round(r_ / n_, 3) for r_, n_ in zip(rr, nn)])
    N['conference'] = sum(conf(f) for f in STUDIES); N['journal'] = len(STUDIES) - N['conference']
    db = lambda f: ' '.join(t['value'] for t in est(BY[f].get('data_source.databases'))).lower()
    N['mimic'] = sum('mimic' in db(f) for f in STUDIES); N['eicu'] = sum('eicu' in db(f) for f in STUDIES)
    N['own_data'] = sum(bool(re.search(r'hospital|institution|private|local|university|medical center|centre', db(f))) for f in STUDIES)
    N['own_data_only'] = sum(bool(re.search(r'hospital|institution|private|local|university|medical center|centre', db(f))) and not re.search(r'mimic|eicu|hirid|amsterdam|sicdb|pic\b|physionet|zigong', db(f)) for f in STUDIES)
    # validation route (strongest per study)
    route = lambda f: ' '.join(t['value'] for t in est(BY[f].get('validation.route'))).lower()
    def strongest(f):
        xs = [x for (a, b, _), x in RES_P.items() if a == f and b == 'validation.route']
        if xs and xs[-1]['labels']['*']: return xs[-1]['labels']['*'][0]
        r = route(f)
        if re.search(r'other_database|geographic_or_other_site', r): return 'another site or database'
        if 'temporal' in r: return 'later period'
        if re.search(r'random_split|cross_validation|bootstrap', r): return 'internal only'
        if 'apparent' in r: return 'apparent only'
        return 'not stated'
    N['route_strongest'] = dict(collections.Counter(strongest(f) for f in STUDIES))
    ho = collections.Counter(BY[f]['validation.route'].get('holdout_method') for f in STUDIES if BY[f].get('validation.route', {}).get('holdout_method'))
    N['holdout_method'] = dict(ho)
    # panels A-F
    P = {}
    P['A'] = risk_combined(); P['A_minstay'] = per_group('task.later_event_selection', min_stay, notstated='__none')
    P['A_maxstay'] = per_group('task.later_event_selection', max_stay, notstated='__none')
    P['B'] = per_group('task.prediction_time', ptime_item)
    sch = per_group('task.schedule', lambda v, d: ptime(v, d) if d == 'repeated' else [])
    P['B']['repeated'] = sch['repeated']
    eg = per_group('task.end_gap', lambda v, d: ptime(v, d) if d == 'end_anchored' else [])
    P['B']['end_anchored'] = eg['end_anchored'] + collections.Counter({k: v for k, v in P['B']['end_anchored'].items() if k not in eg['end_anchored'] and k != 'Not stated'}) if eg['end_anchored'] else P['B']['end_anchored']
    P['C'] = per_group('task.history', hist)
    P['D'] = death_combined()
    P['E'] = per_group('task.evaluation_records', evalrec)
    if LINKAGE == 'v3':   # V3: evaluation records from the rule-v13 facts (F08b selection, F09 summary, outcome-conditioned placement)
        P['E'], STUDY_SETS[('task.evaluation_records', 'evalrec')] = v3_eval_records()
    P['E_train'] = per_group('task.training_records', train_end, notstated='__none')
    P['F'] = per_group('task.record_clock_time', clock)
    # Table 1 row 'How the EHR data enter the model' (v11, 2026-11-26): grid width and filling method from the coded values
    def grid(v, d=None):
        t = v.lower()
        m = re.search(r'(\d+(?:\.\d+)?)\s*-?\s*(min(?:ute)?s?|h(?:ours?|r)?|days?)\b', t)
        if not m or 'not_reported' in t[:m.start()]: return []
        n = float(m.group(1)); u = m.group(2); h = n / 60 if u.startswith('min') else n * 24 if u.startswith('d') else n
        return [f'{h:g} h grid']
    def filling(v, d=None):
        t = v.lower(); out = []
        if re.search(r'carry|forward.?fill|last observ|most recent', t): out.append('carry forward')
        if re.search(r'\b(mean|median|average)', t) and not re.search(r'model-based|multiple imput|chained', t): out.append('mean or median')
        if re.search(r'model-based|multiple imput|chained|mice|nearest neighbo|knn|regression imput|missforest|autoencoder', t): out.append('model-based imputation')
        if re.search(r'normal.value|reference value|normal range', t): out.append('normal value')
        if re.search(r'interpolat', t): out.append('interpolation')
        if re.search(r'complete.case', t): out.append('complete-case exclusion')
        return out
    P['repr_grid'] = per_group('predictors.grid_width', grid); P['repr_fill'] = per_group('processing.missing_values', filling)
    N['panels'] = {k: {d: dict(v[d].most_common()) for d in DES} for k, v in P.items()}
    N['group_n'] = N['studies_by_design']
    N['time_of_day_discussed'] = sum(bool(est(BY[f].get('task.time_of_day_discussed'))) and 'yes' in ' '.join(t['value'] for t in est(BY[f].get('task.time_of_day_discussed'))).lower()[:5] for f in STUDIES)
    N['time_of_day_discussed_end'] = sum(f in [g for g in STUDIES if 'end_anchored' in G[g]] and 'yes' in ' '.join(t['value'] for t in est(BY[f].get('task.time_of_day_discussed'))).lower()[:5] for f in STUDIES)
    # reporting (study level)
    rep = {}
    for k, it in [('risk_set', 'task.risk_set'), ('prediction_time', 'task.prediction_time'), ('history', 'task.history'), ('death', 'outcome.event_scope'),
                  ('representation', 'predictors.representation'), ('route', 'validation.route'), ('evaluation_records', 'task.evaluation_records'),
                  ('availability', 'processing.availability_at_prediction')]:
        rep[k] = status_share(it)
    rep['fit_scope'] = status_share('processing.fit_scope', fit_all_train)
    rep['comparison_test'] = status_share('performance.comparison_test', lambda vs: 'yes' if vs.startswith('yes') else 'no')
    rep['calibration'] = status_share('performance.calibration', lambda vs: 'no' if vs.strip().startswith('no') else 'yes')
    rep['auprc_prev'] = status_share('performance.auprc_prevalence', lambda vs: 'AUPRC with prevalence' if re.search(r'auprc: yes.*prevalence[^;]*: printed', vs) else 'AUPRC without prevalence' if 'auprc: yes' in vs else 'no AUPRC')
    rep['auroc'] = status_share('performance.auroc', lambda vs: 'yes' if vs.startswith('yes') else 'no')
    N['reporting'] = rep
    # round 25 (프롬프트 2026-12-13): Figure 5 as TRIPOD+AI items x design; same study-level rule within the studies of each design
    # (a study counts as reporting an item when any of its eligible tasks states it), plus the stated purpose of the prediction timing (3b)
    RB = {}
    for d in DES + ('all',):
        SS = STUDIES if d == 'all' else [f for f in STUDIES if d in G[f]]
        r = {k: status_share(it, studies=SS) for k, it in [('risk_set', 'task.risk_set'), ('prediction_time', 'task.prediction_time'), ('history', 'task.history'),
             ('death', 'outcome.event_scope'), ('representation', 'predictors.representation'), ('route', 'validation.route'),
             ('evaluation_records', 'task.evaluation_records'), ('availability', 'processing.availability_at_prediction'), ('purpose', 'task.design_purpose')]}
        r['fit_scope'] = status_share('processing.fit_scope', fit_all_train, SS)
        r['comparison_test'] = status_share('performance.comparison_test', lambda vs: 'yes' if vs.startswith('yes') else 'no', SS)
        r['calibration'] = status_share('performance.calibration', lambda vs: 'no' if vs.strip().startswith('no') else 'yes', SS)
        r['auprc_prev'] = status_share('performance.auprc_prevalence', lambda vs: 'AUPRC with prevalence' if re.search(r'auprc: yes.*prevalence[^;]*: printed', vs) else 'AUPRC without prevalence' if 'auprc: yes' in vs else 'no AUPRC', SS)
        r['auroc'] = status_share('performance.auroc', lambda vs: 'yes' if vs.startswith('yes') else 'no', SS)
        RB[d] = dict(n=len(SS), items=r)
    assert all(RB['all']['items'][k] == rep[k] for k in rep), 'reporting_by_design all != reporting'
    N['reporting_by_design'] = RB
    # round 25b (user 2026-12-13): every TRIPOD+AI item (1-27c) as a row of Figure 5; items with a corresponding codebook field get
    # study-level reporting by design, the others are listed as not coded in this review. 'not done (stated)' counts as reported.
    NOTREP = re.compile(r'\s*(none_stated|not_reported|not reported|not stated|not_stated|unclear)\b')
    def stated_any(vs): return 'stated' if vs and not NOTREP.match(vs) else 'not stated'
    def yes(vs): return 'stated' if re.match(r'\s*(yes|tripod)', vs) else 'not stated'
    TRI = [('1', 'Title', []), ('2', 'Abstract', []), ('3a', 'Healthcare context and rationale', []),
           ('3b', 'Target population and intended purpose', [('Target population', 'participants.population', None), ('Intended use of the model', 'use.intended_use', None), ('Purpose of the prediction timing', 'task.design_purpose', None)]),
           ('3c', 'Health inequalities', []), ('4', 'Objectives', []),
           ('5a', 'Data sources', [('Source database', 'data_source.databases', None), ('Type of data source', 'data_source.type', None)]),
           ('5b', 'Dates of data', [('Data period', 'data_source.period', None)]),
           ('6a', 'Setting', [('Number of centres', 'data_source.centres', None), ('Location', 'data_source.geography', None)]),
           ('6b', 'Eligibility criteria', [('Eligibility criteria', 'participants.eligibility', None), ('Patient eligibility at the prediction time', 'task.risk_set', None)]),
           ('6c', 'Treatments', []),
           ('7', 'Data preprocessing', [('Form of the EHR data', 'predictors.representation', None), ('Preprocessing fitted on training data only', 'processing.fit_scope', 'fit')]),
           ('8a', 'Outcome and time horizon', [('Mortality outcome', 'outcome.event_scope', None), ('Outcome horizon', 'outcome.horizon', None), ('Source of the outcome', 'outcome.definition_source', None)]),
           ('8b', 'Qualifications of outcome assessors', []), ('8c', 'Blinding of outcome assessment', []),
           ('9a', 'Choice of initial predictors', [('Number of candidate inputs', 'predictors.count', None), ('Data-driven input selection', 'predictors.selection', None)]),
           ('9b', 'Predictor definition and timing', [('Prediction time', 'task.prediction_time', None), ('Observation history', 'task.history', None), ('Input availability at the prediction time', 'processing.availability_at_prediction', None)]),
           ('9c', 'Qualifications of predictor assessors', []), ('10', 'Sample size', []),
           ('11', 'Missing data', [('Handling of missing values', 'processing.missing_values', None)]),
           ('12a', 'Use of data for development and evaluation', [('Data split', 'validation.split', None), ('Validation route', 'validation.route', None), ('Evaluation records', 'task.evaluation_records', None)]),
           ('12b', 'Handling of predictors', [('Scaling and coding', 'processing.scaling_coding', None)]),
           ('12c', 'Model type, building and internal validation', [('Algorithms', 'model.algorithms', None), ('Hyperparameter tuning', 'model.tuning', None)]),
           ('12d', 'Heterogeneity', []),
           ('12e', 'Performance measures', [('AUROC', 'performance.auroc', 'yn'), ('AUPRC with the death rate', 'performance.auprc_prevalence', 'auprc'), ('Calibration', 'performance.calibration', 'cal'), ('Brier score', 'performance.brier', 'yn')]),
           ('12f', 'Model updating', [('Recalibration or refitting', 'validation.recalibration', None)]),
           ('12g', 'Calculation of predictions in evaluation', []),
           ('13', 'Class imbalance', [('Class-imbalance handling', 'processing.class_imbalance', None)]),
           ('14', 'Fairness', []),
           ('15', 'Model output', [('Output form', 'outcome.output_form', None)]),
           ('16', 'Development versus evaluation data', [('External evaluation data described', 'validation.external_detail', None)]),
           ('17', 'Ethical approval', []), ('18a', 'Funding', []), ('18b', 'Conflicts of interest', []), ('18c', 'Protocol', []), ('18d', 'Registration', []),
           ('18e', 'Data sharing', [('Data availability', 'reporting.data_availability', None)]),
           ('18f', 'Code sharing', [('Code availability', 'reporting.code_availability', None)]),
           ('19', 'Patient and public involvement', []),
           ('20a', 'Participant flow', [('Participant flow', 'participants.flow', None)]),
           ('20b', 'Participant characteristics', []), ('20c', 'Comparison with development data', []),
           ('21', 'Participants and events in each analysis', [('Number of patients or stays', 'sample_size.cohort', None), ('Number of deaths', 'sample_size.deaths', None), ('Size of each split', 'sample_size.splits', None)]),
           ('22', 'Full model', []),
           ('23a', 'Performance with confidence intervals', [('Uncertainty of performance', 'performance.uncertainty', None), ('Test or CI of model differences', 'performance.comparison_test', 'yn'), ('Subgroup performance', 'performance.subgroups', None)]),
           ('23b', 'Heterogeneity in performance', []), ('24', 'Model updating results', []), ('25', 'Interpretation', []),
           ('26', 'Limitations', [('Limitations about temporal design', 'interpretation.limitations_timing', None)]),
           ('27a', 'Handling of poor or unavailable input data', []), ('27b', 'User interaction and expertise', []), ('27c', 'Future research', [])]
    TST = {None: stated_any, 'yn': yes, 'fit': fit_all_train, 'cal': lambda vs: 'not stated' if vs.strip().startswith('no') else 'stated',
           'auprc': lambda vs: 'stated' if re.search(r'auprc: yes.*prevalence[^;]*: printed', vs) else 'not stated'}
    TB = {}
    for d in ('all',) + DES:
        SS = STUDIES if d == 'all' else [f for f in STUDIES if d in G[f]]
        ORIG = {'task.risk_set', 'task.prediction_time', 'task.history', 'outcome.event_scope', 'predictors.representation', 'validation.route',
                'task.evaluation_records', 'processing.availability_at_prediction', 'task.design_purpose'}   # Figure 5 fields: keep the rule behind the text numbers
        TB[d] = dict(n=len(SS), items={fld: status_share(fld, None if (fld in ORIG and t is None) else TST[t], SS) for _, _, subs in TRI for _, fld, t in subs})
    for k, fld in [('availability', 'processing.availability_at_prediction'), ('risk_set', 'task.risk_set'), ('route', 'validation.route')]: assert TB['all']['items'][fld] == rep[k], k
    # round 25d (user 2026-12-13): TRIPOD+AI items without a codebook item, coded afterwards by two AI systems
    # (results/derived/search_v3/coding_v1/tripod_extra.py; reported | partial | not_reported | not_applicable | coders differ)
    _TX = os.path.join(ROOT, 'results/derived/search_v3/coding_v1/tripod_extra/final.json')
    if os.path.exists(_TX):
        TX = json.load(open(_TX))['final']
        # items 1 and 2 by the TRIPOD+AI adherence scoring rules (tripod_abstract.py: title i-iv, abstract i-xviii; Y/N/NA):
        # title reported when every element is yes; abstract when every element is yes or NA; partly when some are yes
        _TA = os.path.join(ROOT, 'results/derived/search_v3/coding_v1/tripod_abstract/final.json')
        if os.path.exists(_TA):
            TAF = json.load(open(_TA))['final']; N['tripod_abstract_elements'] = collections.Counter()
            for f, o in TAF.items():
                if not o or not TX.get(f): continue
                for code, pre in (('1', 'T'), ('2', 'A')):
                    els = {k: v['status'] for k, v in o.items() if k.startswith(pre)}
                    if any(v == 'coders differ' for v in els.values()): st_ = 'coders differ'
                    elif all(v in ('yes', 'not_applicable') for v in els.values()) and (pre == 'A' or all(v == 'yes' for v in els.values())): st_ = 'reported'
                    elif any(v == 'yes' for v in els.values()): st_ = 'partial'
                    else: st_ = 'not_reported'
                    TX[f][code] = dict(status=st_, how='scoring rules')
                for k, v in o.items():
                    if v['status'] == 'yes': N['tripod_abstract_elements'][k] += 1
        for d in ('all',) + DES:
            SS = STUDIES if d == 'all' else [f for f in STUDIES if d in G[f]]
            XC = {c for f in TX if TX[f] for c in TX[f]}
            for c, nm, subs in TRI:
                if subs and c not in XC: continue
                cnt = collections.Counter()
                for f in SS:
                    tst = ((TX.get(f) or {}).get(c) or {}).get('status', 'missing')
                    cnt[{'reported': 'stated', 'partial': 'partly', 'not_reported': 'not stated', 'not_applicable': 'not applicable', 'coders differ': 'pending'}.get(tst, 'missing')] += 1
                TB[d]['items']['tripod:' + c] = dict(cnt)
        TRI = [(c, nm, subs if not subs else ([({'16': 'Differences between development and evaluation data', '26': 'Limitations of the study (any)'}.get(c, nm), 'tripod:' + c, None)] + subs if 'tripod:' + c in TB['all']['items'] else subs)) if subs else (c, nm, [(nm, 'tripod:' + c, None)]) for c, nm, subs in TRI]
        N['tripod_extra_coded'] = True
    N['tripod'] = dict(items=[dict(code=c, name=nm, subs=[dict(label=l, field=fld) for l, fld, _ in subs]) for c, nm, subs in TRI], by_design=TB)
    # metrics by design (study level)
    N['metrics_by_design'] = {d: dict(n=N['studies_by_design'][d],
                                      auroc=sum(d in G[f] and 'yes' in ' '.join(t['value'] for t in est(BY[f].get('performance.auroc'))).lower()[:4] for f in STUDIES),
                                      auprc_prev=sum(d in G[f] and bool(re.search(r'auprc: yes.*prevalence[^;]*: printed', ' '.join(t['value'] for t in est(BY[f].get('performance.auprc_prevalence'))).lower())) for f in STUDIES),
                                      calibration=sum(d in G[f] and not ' '.join(t['value'] for t in est(BY[f].get('performance.calibration'))).lower().strip().startswith('no') and bool(est(BY[f].get('performance.calibration'))) for f in STUDIES)) for d in DES}
    # deep learning share
    fams_any = {f: {NORM.get(v, v) for v in families(f).values()} for f in STUDIES}
    N['deep_learning_studies'] = sum(bool(fams_any[f] & DEEP) for f in STUDIES)
    # AUROC
    import ladder621 as LD
    LR = LD.compute()
    N['auroc_by_design'] = {d: dict(n=len(v), median=round(st.median(v), 3) if v else None) for d, v in LR['by_design'].items()}
    N['ladder'] = LR['ladder']; N['auroc_comparison_studies'] = LR['studies']; N['auroc_comparison_tasks'] = LR['tasks']; N['ladder_rows_used'] = len(LR['used'])
    N['deep_vs_other'] = dict(pairs=LR['deep']['studies'], deep_higher=LR['deep']['deep_higher'])
    # sensitivity analyses (v11 review, 2026-11-27): family median per cell instead of the largest value; pairs restricted to
    # the same death definition, internal evaluation type and database; per-task median of all families for Fig 4A
    N['auroc_by_design_study'] = {d: dict(n=len(v), median=round(st.median(v), 3), q1=round(float(np.percentile(v, 25)), 3), q3=round(float(np.percentile(v, 75)), 3)) for d, v in LR['by_design_study'].items()}
    N['auroc_by_design_iqr'] = {d: dict(q1=round(float(np.percentile(v, 25)), 3), q3=round(float(np.percentile(v, 75)), 3)) for d, v in LR['by_design'].items()}
    N['auroc_by_design_median_of_families'] = {d: dict(n=len(v), median=round(st.median(v), 3)) for d, v in LR['by_design_median'].items()}
    N['ladder_sensitivity'] = {}
    for name, kw in (('family_median', dict(agg='median')), ('same_outcome', dict(restrict=('outcome',))),
                     ('same_outcome_evaltype', dict(restrict=('outcome', 'evaltype'))), ('same_outcome_evaltype_db', dict(restrict=('outcome', 'evaltype', 'db')))):
        N['ladder_sensitivity'][name] = LD.compute(**kw)['ladder']
    # v12 review (2026-11-30): the same analyses with levels 1-3 on one study set (paired=True in ladder621.compute)
    N['ladder_sensitivity_paired'] = {}
    for name, kw in (('main', {}), ('same_outcome', dict(restrict=('outcome',))), ('same_outcome_evaltype', dict(restrict=('outcome', 'evaltype'))),
                     ('same_outcome_evaltype_db', dict(restrict=('outcome', 'evaltype', 'db')))):
        N['ladder_sensitivity_paired'][name] = LD.compute(paired=True, **kw)['ladder']
    N['auroc_design_pairs'] = LD.design_pairs()   # v33 review: between-study pairs by the three designs (Supplementary Table S5 part C)
    json.dump(dict(by_design={d: v for d, v in LR['by_design'].items()}, by_design_study={d: v for d, v in LR['by_design_study'].items()}, L1=LR['L1'], L2=random.Random(2).sample(LR['L2'], min(len(LR['L2']), 20000)),
                   L3=random.Random(3).sample(LR['L3'], min(len(LR['L3']), 20000)), L2_n=len(LR['L2']), L3_n=len(LR['L3'])), open(os.path.join(OUTD, 'auroc621.json'), 'w'))
    N['mixed_scope'] = dict(groups_checked=len(MS), studies_checked=len({r['paper_id'] for r in MS}), groups_dropped=sorted(map(list, GROUP_DROP)), values_dropped=MS_DROPPED,
                            values_checked=sum(r['n_values'] for r in MS))
    N['outcome_conditioned'] = dict(evaluation=len(OC['evaluation']), training=len(OC['training']), both=len(set(OC['evaluation']) & set(OC['training'])), candidates=OC.get('n_candidates'))
    _es = {f: v for f, v in ES.items() if f in G and 'end_anchored' in G[f]}
    N['end_subtype'] = dict(studies=len(_es), coders_differ=sum(not v['agree'] for v in _es.values()),
                            combos=dict(collections.Counter(' + '.join(v['subtypes']) for v in _es.values() if v['agree'])),
                            any={t: sum(v['agree'] and t in v['subtypes'] for v in _es.values()) for t in ('fixed_history', 'whole_stay')},
                            end=dict(collections.Counter(RES_ES[f]['labels']['*'][0] if v['end'] == 'differ' and f in RES_ES else v['end'] for f, v in _es.items())),
                            not_checked=sorted(f for f in G if 'end_anchored' in G[f] and f not in ES))
    # round 11 item 1: post-prediction input (post_info.py), per task value tag '[post-prediction input: ...]'
    PIRE = re.compile(r'\[post-prediction input: ([^\]]+)\]')
    pi_t = [(f, first_cat(t['value'], DES + ('unclassified',)), PIRE.search(t['value']).group(1)) for f in STUDIES
            for t in BY[f].get('task.design', {}).get('task_values', []) if PIRE.search(t['value'] or '')]
    N['post_info'] = dict(tasks=len(pi_t), studies=len({f for f, _, _ in pi_t}),
                          studies_both_models=len({f for f, _, x in pi_t if x != 'coders differ'}),  # round 15: confirmed by both models
                          studies_by_design={d: len({f for f, c, x in pi_t if c == d and x != 'coders differ'}) for d in DES + ('unclassified',)},
                          coders_differ_tasks=sum(x == 'coders differ' for _, _, x in pi_t),
                          items=dict(collections.Counter(i.strip() for _, _, x in pi_t if x != 'coders differ' for i in x.split(','))),
                          item_studies={k: len({f for f, _, x in pi_t if k in x}) for k in ('total length of stay', 'discharge diagnoses', 'events during the stay', 'measurement or image at the end', 'discharge note', 'post-discharge information', 'other end information')},
                          studies_list=sorted({f for f, _, _ in pi_t}))
    PIJ = os.path.join(OUTD, 'post_info.json')
    if os.path.exists(PIJ):
        pj = json.load(open(PIJ)); allt = [t for v in pj.values() for t in v]
        N['post_info']['checked'] = dict(studies=len(pj), tasks=len(allt), window=dict(collections.Counter(RES_W[(t['study'], t['index'])]['labels']['*'][0] if t['window'] == 'differ' and (t['study'], t['index']) in RES_W else t['window'] for t in allt)))
    # round 11 item 3: analysis prediction tasks
    at = {(f, TASKS[f][k][0], ATASK[f][k]) for f in STUDIES for k in range(len(TASKS[f]))}
    N['analysis_tasks'] = dict(total=len(at), by_design=dict(collections.Counter(d for _, d, _ in at)), stale=TG_STALE,
                               coded_tasks=sum(len(TASKS[f]) for f in STUDIES),
                               max_per_study=max(len({a for a in ATASK[f]}) for f in STUDIES),
                               top5_share=round(sum(sorted((len(set(ATASK[f])) for f in STUDIES), reverse=True)[:5]) / len(at), 3) if at else None,
                               studies_grouped=sum(len(set(ATASK[f])) < len(TASKS[f]) for f in STUDIES))
    _ERR = {k: {lab: c for c, lab in m.items()} for k, (_, m) in ((ER_LAB[i][0], ER_LAB[i]) for i in ER_LAB)}
    _erc = lambda f, k: (' + '.join(_ERR[k].get(l, l) for l in RES_ER[(f, k)]['labels']['*']) or ('not_stated' if k == 'evaluation' else 'records_placed_otherwise')) if (f, k) in RES_ER else 'coders differ'
    N['end_record_check'] = {k: dict(collections.Counter(' + '.join(v[k]['cats']) if v[k]['agree'] else _erc(f, k) for f, v in ER.items())) for k in ('evaluation', 'training')}
    N['scope_dropped_values'] = dict(SCOPE_DROPPED); N['scope_studies_with_drops'] = len([f for f in DROP if DROP[f]])
    N['keyword_only_studies'] = {it: {d: dict(c) for d, c in v.items()} for it, v in FALLBACK.items()}
    N['value_category_source'] = {f'{k[0]}|{k[1]}': v for k, v in sorted(VC_USED.items())}
    N['perf_pairs'] = json.load(open(os.path.join(R2, 'perf_pair_summary.json')))['summary']
    _PR = {(a, b) for a, b, _ in RES_P}
    N['pending_rows_before_resolution'] = sum(o['class'] == 'pending' for o in A); N['pending_studies_before_resolution'] = len({o['paper_id'] for o in A if o['class'] == 'pending'})
    N['pending_rows'] = sum(o['class'] == 'pending' and (o['paper_id'], o['item']) not in _PR for o in A)
    N['pending_studies'] = len({o['paper_id'] for o in A if o['class'] == 'pending' and (o['paper_id'], o['item']) not in _PR})
    _ALLR = [y for x in (RES_V, RES_ER, RES_P, RES_D, RES_PI, RES_W, RES_ES) for y in x.values()]
    N['differ_resolution'] = dict(ai=sum(y['stage'] != 'author' for y in _ALLR), author=sum(y['stage'] == 'author' for y in _ALLR),
                                  by_kind=dict(collections.Counter(f"{y['kind']}|{'author' if y['stage'] == 'author' else 'ai'}" for y in _ALLR)))
    # Round 22 (2026-12-12): purpose the report states for the timing of the prediction (task.design_purpose: early_prognosis,
    # repeated_monitoring, placed_before_end; coded and reconciled like the other items) against the temporal design of the
    # dataset, its evaluation records (Figure 3E) and selection on later information (Figure 3A). Study level, per design.
    PUR = collections.defaultdict(lambda: collections.defaultdict(set))
    for f in STUDIES:
        for t in est(BY[f].get('task.design_purpose')):
            m = re.match(r'\s*([a-z_]+)', t['value'])
            if m and m.group(1) in ('early_prognosis', 'repeated_monitoring', 'placed_before_end'):
                for d in groups_of(f, t.get('unit')): PUR[d][f].add(m.group(1))
    SE = STUDY_SETS[('task.evaluation_records', 'evalrec')]
    pa = {}
    for d in DES:
        pa[d] = {'studies': sum(1 for f in STUDIES if d in G[f]), 'with_stated_purpose': len(PUR[d])}
        for lab in ('early_prognosis', 'repeated_monitoring', 'placed_before_end'):
            fs = [f for f, x in PUR[d].items() if lab in x]
            ev = collections.Counter(c for f in fs for c in (SE.get((f, d)) or {'Not stated'}))
            pa[d][lab] = {'studies': len(fs), 'evaluation_records': dict(ev),
                          'selected_by_later_information': sum(1 for f in fs if f in set(A_AFTER_STUDIES.get(d, [])))}
    N['purpose_alignment'] = pa
    N['purpose_alignment_studies'] = {d: {lab: {f: sorted(SE.get((f, d)) or {'Not stated'}) for f, x in PUR[d].items() if lab in x} for lab in ('early_prognosis', 'repeated_monitoring')} for d in DES}   # v34: study lists for checking
    # V1 (2026-12-14): record of the task linkage (values and AUROC rows left unlinked, duplicates counted once)
    if LINKAGE in ('v1', 'v3'):   # (no key in v0 mode, so that v0 reproduces the V0 file byte for byte)
        N['linkage'] = dict(mode=LINKAGE, unlinked_value_labels_fig3=dict(collections.Counter(w for (f, u, w) in LINK_LOG)), unlinked_studies=len({f for (f, u, w) in LINK_LOG}),
                            auroc_rows_deduplicated=len(LD.DEDUP))
    if LINKAGE == 'v3': N['v3'] = v3_block()
    json.dump(N, open(os.path.join(OUTD, 'numbers621.json'), 'w'), indent=1, ensure_ascii=False)
    json.dump({'tasks': {f: TASKS[f] for f in STUDIES}, 'groups': G}, open(os.path.join(OUTD, 'design_groups621.json'), 'w'), ensure_ascii=False)
    print(json.dumps({k: N[k] for k in ('studies', 'tasks_classified', 'tasks_by_design', 'studies_by_design', 'studies_multi_design', 'tasks_unclassified', 'route_strongest', 'auroc_by_design', 'ladder', 'deep_vs_other')}, indent=1))


if __name__ == '__main__':
    main()
