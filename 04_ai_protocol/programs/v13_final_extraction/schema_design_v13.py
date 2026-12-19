"""Rule v13 (2026-12-14): fact-extraction schema (extract_schema_v13.json) -> facts -> temporal design.

An AI system fills one record per evaluated task with time operations and anchors (F01-F14); it never writes a design label.
This module
  validate(record)   checks the record against extract_schema_v13.json (jsonschema if installed, else the minimal checker below);
  to_facts(record)   turns the record into the facts of design_rules_v12.classify, applying the exceptions of R07-R10;
  derive(record)     returns design, structure, flags and the derived quantities (L, lag, g_o, h, k, selection on later
                     information, post-prediction input);
  fixed_clock_index  the latest clock time tau = c + mP with S + L <= tau <= T - g (C1-b), or None.
Time points are (base, offset_hours) with base 'S' (start event), 'T' (observed end) or 't' (record time).
Described in SCHEMA_v13.md; tested by test_schema_v13.py."""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design_rules_v12 as DR

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(HERE, 'extract_schema_v13.json')
with open(SCHEMA_PATH, encoding='utf-8') as fh:
    SCHEMA = json.load(fh)

PLACEMENT_FIELDS = ('F03', 'F05_F06')                       # evidence for the placement of the evaluated records (R05)
EVIDENCE_ORDER = ('explicit', 'protocol', 'structural', 'insufficient')   # strongest -> weakest


# ---------------------------------------------------------------- validation
try:
    import jsonschema as _js
    VALIDATOR = 'jsonschema'
except ImportError:                                         # the web_segmentation env has no jsonschema (2026-12-14)
    _js = None
    VALIDATOR = 'minimal'

_ANNOT = {'$schema', '$id', 'title', 'description', '$comment', '$defs', 'default', 'examples'}
_TYPES = {'object': dict, 'array': list, 'string': str, 'boolean': bool, 'null': type(None)}


def _is_type(x, t):
    if t == 'number': return isinstance(x, (int, float)) and not isinstance(x, bool)
    if t == 'integer': return isinstance(x, int) and not isinstance(x, bool)
    return isinstance(x, _TYPES[t])


def _check(x, s, path, root, errs):
    """Minimal draft 2020-12 checker for the keywords used in extract_schema_v13.json; unknown keywords raise."""
    for k in s:
        if k not in _ANNOT and k not in ('$ref', 'type', 'enum', 'const', 'properties', 'required', 'additionalProperties',
                                         'patternProperties', 'items', 'minItems', 'maxItems', 'minimum', 'maximum',
                                         'pattern', 'minLength', 'anyOf', 'oneOf', 'allOf'):
            raise ValueError(f'minimal checker: unsupported keyword {k} at {path}')
    if '$ref' in s:
        ref = s['$ref']
        assert ref.startswith('#/'), ref
        node = root
        for part in ref[2:].split('/'): node = node[part]
        _check(x, node, path, root, errs)
    if 'type' in s:
        ts = s['type'] if isinstance(s['type'], list) else [s['type']]
        if not any(_is_type(x, t) for t in ts):
            errs.append(f'{path}: {x!r} is not of type {ts}'); return
    if 'enum' in s and not any(x == e and type(x) is type(e) for e in s['enum']):
        errs.append(f'{path}: {x!r} is not one of {s["enum"]}')
    if 'const' in s and x != s['const']: errs.append(f'{path}: {x!r} != {s["const"]!r}')
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        if 'minimum' in s and x < s['minimum']: errs.append(f'{path}: {x} < {s["minimum"]}')
        if 'maximum' in s and x > s['maximum']: errs.append(f'{path}: {x} > {s["maximum"]}')
    if isinstance(x, str):
        if 'minLength' in s and len(x) < s['minLength']: errs.append(f'{path}: shorter than {s["minLength"]}')
        if 'pattern' in s and not re.search(s['pattern'], x): errs.append(f'{path}: {x!r} does not match {s["pattern"]}')
    if isinstance(x, dict):
        for r in s.get('required', []):
            if r not in x: errs.append(f'{path}: missing required {r}')
        props, pats = s.get('properties', {}), s.get('patternProperties', {})
        for k, v in x.items():
            matched = False
            if k in props: _check(v, props[k], f'{path}/{k}', root, errs); matched = True
            for p, ps in pats.items():
                if re.search(p, k): _check(v, ps, f'{path}/{k}', root, errs); matched = True
            if not matched and 'additionalProperties' in s:
                ap = s['additionalProperties']
                if ap is False: errs.append(f'{path}: unexpected property {k}')
                elif isinstance(ap, dict): _check(v, ap, f'{path}/{k}', root, errs)
    if isinstance(x, list):
        if 'minItems' in s and len(x) < s['minItems']: errs.append(f'{path}: fewer than {s["minItems"]} items')
        if 'maxItems' in s and len(x) > s['maxItems']: errs.append(f'{path}: more than {s["maxItems"]} items')
        if 'items' in s:
            for i, v in enumerate(x): _check(v, s['items'], f'{path}/{i}', root, errs)
    for k in ('anyOf', 'oneOf'):
        if k in s:
            n = sum(1 for sub in s[k] if not _sub_errs(x, sub, path, root))
            if (k == 'anyOf' and n == 0) or (k == 'oneOf' and n != 1):
                errs.append(f'{path}: {x!r} fails {k} ({n} branches match)')
    for sub in s.get('allOf', []): _check(x, sub, path, root, errs)


def _sub_errs(x, s, path, root):
    e = []
    _check(x, s, path, root, e)
    return e


def validate(record):
    """Return a list of error messages (empty = valid)."""
    if _js is not None:
        v = _js.Draft202012Validator(SCHEMA)
        return [f'/{"/".join(map(str, e.absolute_path))}: {e.message}' for e in v.iter_errors(record)]
    return _sub_errs(record, SCHEMA, '', SCHEMA)


# ---------------------------------------------------------------- facts (R05-R11)
def _placed_from_T(f3):
    """The record itself is placed from the observed end (exact gap, fixed clock before the end, last observation)."""
    return f3['anchor'] == 'T' and f3['operation'] in ('fixed_offset', 'fixed_clock', 'first_observation', 'observation_count', 'other')


def _protocol(f3):
    op, ind = f3['operation'], f3.get('independent_experiments')
    if _placed_from_T(f3) or op in ('whole_period', 'other', 'not_reported'): return None
    if op == 'random_sampling': return 'sampling'
    if op in ('periodic_update', 'event_update'): return 'updating'
    if op == 'fixed_clock': return 'independent_landmark' if ind is True else 'updating'
    if op in ('fixed_offset', 'first_observation', 'observation_count'):
        return 'updating' if ind is False else 'independent_landmark'
    return None


def _bound(p, side, f3):
    """Map one window bound to a design_rules_v12 anchor (R07, R09)."""
    a, o = p['anchor'], p['offset_hours']
    if a == 'T':                                             # R07: the end bounds the window
        return 'end' if side == 'start' or not o else 'end_offset'
    if a == 't':
        if _placed_from_T(f3):                                # R07: the record time itself is placed from T
            if side == 'start': return 'end'
            tot = (f3['offset_hours'] or 0) + (o or 0)
            return 'end' if tot == 0 else 'end_offset'
        return 'record'
    if a == 'S':
        if side == 'start': return 'start'
        return 'record' if (o is None or o > 0) else 'start'
    return 'record'                                          # 'other' anchor: neither start nor end


def _sampling_range(rec):
    f3 = rec['F03']
    if f3['operation'] != 'random_sampling': return None
    rg = f3['sampling_range'] or rec['F07']['range']
    if not rg: return None
    if rg['from']['anchor'] == 'T': return 'end_relative'    # R09: range defined relative to the end
    if rg['to']['anchor'] == 'T': return 'whole_stay'         # R09: end only bounds the range (completed stay)
    return None


def _eval_selection(rec):
    k = rec['F08b']['kind']
    agg = rec['F09']['kind']
    if k == 'unknown': return 'not_reported'
    if k == 'end_relative_last': return 'last_before_end'
    if k == 'end_relative_range': return 'last_k_before_end'
    if k == 'exclude_last_hours': return 'exclude_last_k'
    if k == 'start_landmark': return 'single_landmark'
    if k == 'coverage_not_stated': return 'coverage_not_stated'
    if agg in ('max', 'mean'): return 'patient_' + agg
    if agg in ('min', 'median', 'other'): return 'patient_summary'
    if k in ('subset_random', 'subset_regular', 'eligibility_restricted'): return 'regular_subset'
    return 'all'


END_SELECTIONS = ('end_relative_last', 'end_relative_range', 'exclude_last_hours')


def initial_window(rec):
    """Author rule decision 2026-12-17 (R05, R14): a fixed initial window used as the prediction input, with no other rule that
    places the evaluated records, places the record at the window end: W = [S + a, S + n], t_design = S + n, evidence
    structural. A statement of one prediction per stay is not required; the reported prediction time (F04) and the number of
    evaluated records per stay (F08b) are kept as reported. Returns n, or None when the rule does not apply:
    - F03 states another placement (updates, sampling, clock times, first or n-th observation, whole period, end-relative);
    - a window of known range is bounded by the end or by the record time, or its end is not a stated time after the start
      event (windows of wholly unknown range are ignored, as in classify), or no window is the input window of the task (R17);
    - F05_F06 does not state the input window of this task (a data collection range alone is not a prediction input);
    - the evaluated records are selected relative to the end, or decedents and survivors are placed differently."""
    f3, f14 = rec['F03'], rec['F14']
    if f3['operation'] not in ('not_reported', 'fixed_offset'): return None
    if f3['operation'] == 'fixed_offset' and f3['anchor'] != 'S': return None
    if (f3.get('outcome_conditioned') or {}).get('applies') == 'yes': return None
    if rec['F08b']['kind'] in END_SELECTIONS: return None
    if f14['F05_F06']['evidence_type'] == 'insufficient' or f14['F05_F06']['status'] != 'yes': return None
    # windows whose range is wholly unknown ('other' at both ends) do not place the record (as in classify); every window of known
    # range must be a fixed window ending at a stated time after S, and one of them must be the input window of the task: the
    # window of one variable or modality is not the window of the task (R17)
    known = [w for w in rec['F05_F06'] if not (w['start']['anchor'] == 'other' and w['end']['anchor'] == 'other')]
    if not known: return None
    if any(w['end']['anchor'] != 'S' or w['end']['offset_hours'] is None for w in known): return None
    if any(w['start']['anchor'] not in ('S', 'other') or (w['start']['anchor'] == 'S' and w['start']['offset_hours'] is None) for w in known): return None
    if not any(w['start']['anchor'] == 'S' and w['task_level'] for w in known): return None
    n = max(w['end']['offset_hours'] for w in known)
    if n < 0: return None
    if f3['operation'] == 'fixed_offset' and f3['offset_hours'] is not None and f3['offset_hours'] != n: return None
    return n


def placement_stated(f3):
    """F03 itself places the evaluated record at a stated time from S or T (R11, 2026-12-17). Which of the eligible stays were scored
    is then coverage, not placement (AUROC at 10 h before death). An updating or sampling protocol does not say which of its records
    were evaluated, so it is not included."""
    if f3['anchor'] not in ('S', 'T') or f3['operation'] not in ('fixed_offset', 'first_observation', 'observation_count'): return False
    return f3['anchor'] == 'T' or f3.get('independent_experiments') is not False


def _evidence(rec):
    f14, worst, differ = rec['F14'], 'explicit', False
    used = [f for f in PLACEMENT_FIELDS if f14[f]['status'] != 'not_applicable']
    if not used: return 'insufficient', False
    iw = initial_window(rec) is not None
    for f in used:
        e = f14[f]['evidence_type']
        if f14[f]['status'] == 'coders_differ': e, differ = 'insufficient', True
        elif f == 'F03' and iw and e == 'insufficient': e = 'structural'     # placement derived from the initial window (2026-12-17)
        if EVIDENCE_ORDER.index(e) > EVIDENCE_ORDER.index(worst): worst = e
    return worst, differ


def to_facts(record):
    """Facts dict of design_rules_v12.classify (R07-R10 exceptions applied here, not in classify)."""
    rec, f3 = record, record['F03']
    ev, _ = _evidence(rec)
    wins = [(_bound(w['start'], 'start', f3), _bound(w['end'], 'end', f3)) for w in rec['F05_F06']]
    if _placed_from_T(f3) and not any(a in ('end', 'end_offset') for w in wins for a in w):
        wins.append(('record', 'end' if not f3['offset_hours'] else 'end_offset'))   # record placed from T, no window given
    facts = dict(evidence=ev, protocol=_protocol(f3), windows=wins, eval_selection=_eval_selection(rec),
                 sampling_range=_sampling_range(rec))
    n = initial_window(rec)
    if n is not None:                                                             # author rule decision 2026-12-17
        facts['protocol'] = 'independent_landmark'; facts['initial_window'] = n
        if facts['eval_selection'] == 'not_reported': facts['eval_selection'] = 'all'   # one fixed window per stay; F08b kept as reported
    elif facts['eval_selection'] == 'not_reported' and ev != 'insufficient' and placement_stated(f3):
        facts['eval_selection'] = 'coverage_not_stated'                           # R11, 2026-12-17: placement established, coverage not stated
    oc = f3.get('outcome_conditioned') or {}
    if oc.get('applies') == 'yes': facts['outcome_conditioned'] = True          # R10
    if any(w['truncated_by_end'] for w in rec['F05_F06']): facts['truncated_by_end'] = True   # R09: stays start-anchored
    pp = post_prediction(rec)
    appended = [x['name'] for x in pp['inputs'] if x['post_prediction'] == 'yes'] + list(rec['F12']['post_prediction_processing'])
    if appended: facts['appended_end_items'] = appended                         # R08
    edi = rec['F12']['end_dependent_inputs']                                      # author rule decision 2026-12-15
    if edi: facts['end_dependent_input'] = True if any(x['availability'] != 'unknown' for x in edi) else 'unclear'
    unk = [i for i, w in enumerate(rec['F05_F06']) if 'other' in (w['start']['anchor'], w['end']['anchor'])]
    if unk: facts['unknown_windows'] = unk                                        # window range unknown -> mixed window unclear
    if rec.get('result') in ('numeric', 'figure_or_qualitative', 'none'): facts['result'] = rec['result']
    return facts


# ---------------------------------------------------------------- time arithmetic
def prediction_time(rec):
    """Design prediction time t as (base, offset) or None (R14). F03 first, then an exact reported time, then a common window end."""
    f3, op = rec['F03'], rec['F03']['operation']
    if op == 'fixed_offset' and f3['anchor'] in ('S', 'T') and f3['offset_hours'] is not None:
        return (f3['anchor'], f3['offset_hours'])
    # a record at the last observation L = max{observation time} <= T has no known distance to T: t = L is not written as T (2026-12-17)
    rp = rec['F04']['reported_prediction_time']
    if rp and rp['kind'] == 'exact' and rp['anchor'] in ('S', 'T') and rp['value_hours'] is not None:
        return (rp['anchor'], rp['value_hours'])
    n = initial_window(rec)
    if n is not None: return ('S', n)                         # author rule decision 2026-12-17: t_design = S + n
    if op in ('fixed_offset', 'whole_period', 'other', 'not_reported') and rec['F05_F06']:
        ends = {(w['end']['anchor'], w['end']['offset_hours']) for w in rec['F05_F06']}
        if len(ends) == 1:
            a, o = next(iter(ends))
            if a in ('S', 'T') and o is not None: return (a, o)
    return None


def _t_source(rec, t):
    """How the design prediction time was obtained: 'F03' (stated placement), 'reported' (F04 exact time), 'initial window'
    (author rule 2026-12-17), 'common window end', or None."""
    if t is None: return None
    f3 = rec['F03']
    if initial_window(rec) is not None and rec['F14']['F03']['evidence_type'] != 'explicit': return 'initial window'
    if f3['operation'] in ('fixed_offset', 'first_observation', 'observation_count') and f3['anchor'] in ('S', 'T') and \
            (f3['operation'] != 'fixed_offset' or f3['offset_hours'] is not None) and rec['F14']['F03']['evidence_type'] != 'insufficient':
        return 'F03'
    rp = rec['F04']['reported_prediction_time']
    if rp and rp['kind'] == 'exact' and (rp['anchor'], rp['value_hours']) == tuple(t): return 'reported'
    if initial_window(rec) is not None: return 'initial window'
    return 'common window end'


def _resolve(p, t):
    if p is None or p[1] is None: return None
    if p[0] == 't':
        if t is None: return p                                # stays relative to t
        return (t[0], t[1] + p[1])
    return p if p[0] in ('S', 'T') else None


def diff(x, y, t=None):
    """x - y in hours when both points share a base after resolving t; else None."""
    x, y = _resolve(x, t), _resolve(y, t)
    if x is None or y is None or x[0] != y[0]: return None
    return x[1] - y[1]


def _t_vs_T(rec, t):
    """'before' when every evaluated record lies before T, 'at' when t = T, None when unknown."""
    op = rec['F03']['operation']
    if t is not None:
        if t[0] == 'S': return 'before'                       # a record at S + n requires the stay to continue to S + n
        if t[0] == 'T': return 'before' if t[1] < 0 else 'at'
    if op in ('periodic_update', 'event_update', 'random_sampling'): return 'before'
    if op == 'fixed_clock' and rec['F03']['anchor'] == 'T' and (rec['F03']['offset_hours'] or 0) < 0: return 'before'
    return None


def post_prediction(rec):
    """P(x) = 1{A(x) > t}; end-dependent inputs have A(x) >= T (R08, review 3.3). Unknown -> unclear."""
    t = prediction_time(rec)
    rel = _t_vs_T(rec, t)
    out = []
    for x in rec['F12']['end_dependent_inputs']:
        a = x['availability']
        if a == 'unknown' or rel is None: r = 'unclear'
        elif rel == 'before': r = 'yes'
        else: r = 'yes' if a == 'after_end' else 'no'
        out.append(dict(name=x['name'], availability=a, post_prediction=r))
    return dict(inputs=out, processing=[dict(name=p, post_prediction='yes') for p in rec['F12']['post_prediction_processing']],
                result_time_used=rec['F12']['result_time_used'])


def _min_t_since_S(rec, t):
    """Smallest t - S over the evaluated records as ('S', h) or ('T', o) form; None when unknown."""
    f3 = rec['F03']
    if t is not None: return t
    if f3['operation'] in ('periodic_update', 'event_update', 'fixed_clock') and f3['anchor'] == 'S' and f3['offset_hours'] is not None:
        return ('S', f3['offset_hours'])
    if f3['operation'] == 'fixed_clock' and f3['anchor'] == 'T' and f3['offset_hours'] is not None:
        return ('T', f3['offset_hours'])
    rg = f3['sampling_range'] or rec['F07']['range']
    if f3['operation'] == 'random_sampling' and rg and rg['from']['offset_hours'] is not None:
        return (rg['from']['anchor'], rg['from']['offset_hours']) if rg['from']['anchor'] in ('S', 'T') else None
    return None


def later_information(rec):
    """Per eligibility condition: does it use information after the prediction time? L_min > t - S -> yes (R18)."""
    t = prediction_time(rec)
    m = _min_t_since_S(rec, t)
    out = []
    for c in rec['F11']:
        q, v = c['quantity'], c['value_hours']
        if q in ('age', 'alive_at_t'): r = 'no'
        elif q == 'other': r = 'unclear'
        elif v is None or m is None: r = 'unclear'
        elif m[0] == 'S': r = 'yes' if v > m[1] else 'no'
        else: r = 'yes' if m[1] < 0 else 'no'                  # t = T + o: some eligible stays have t - S < L_min iff o < 0
        out.append(dict(quantity=q, operator=c['operator'], value_hours=v, scope=c['scope'], later_information=r))
    return out


def fixed_clock_index(S, T, g, c, P=24.0, L=0.0):
    """Latest tau = c + mP with S + L <= tau <= T - g (hours on one clock; c may be 'HH:MM'); None when no record is made."""
    if isinstance(c, str):
        hh, mm = c.split(':')
        c = int(hh) + int(mm) / 60
    m = math.floor((T - g - c) / P + 1e-9)
    tau = c + m * P
    return tau if tau >= S + L - 1e-9 else None


# ---------------------------------------------------------------- design
def derive(record):
    rec = record
    facts = to_facts(rec)
    design, structure, flags = DR.classify(facts)
    _, differ = _evidence(rec)
    if differ: flags.append('coders differ on placement')
    if rec['F09']['kind'] not in ('none', 'not_reported') and 'patient-level score summary' not in flags:
        flags.append('patient-level score summary')
    oc = (rec['F03'].get('outcome_conditioned') or {}).get('applies')
    unknowns = []
    if oc in ('unclear', 'not_reported', 'coders_differ'): unknowns.append(f'outcome-conditioned placement: {oc}')
    for f, v in rec['F14'].items():
        if v['status'] in ('not_reported', 'unclear', 'not_assessed', 'coders_differ'): unknowns.append(f'{f}: {v["status"]}')

    t = prediction_time(rec)
    f3, f10 = rec['F03'], rec['F10']
    u = (f10['start']['anchor'], f10['start']['offset_hours'])
    v = (f10['end']['anchor'], f10['end']['offset_hours']) if f10['end'] else None
    g_o = diff(u, ('t', 0), t)
    h = diff(v, u, t) if v else None
    k = diff(('T', 0), t, None) if t else None
    k_range = None
    if f3['operation'] == 'fixed_clock' and f3['anchor'] == 'T' and f3['offset_hours'] is not None and f3['clock_period_hours']:
        g = -f3['offset_hours']; k_range = (g, g + f3['clock_period_hours'])       # C1-b: g <= k < g + P
    rg = f3['sampling_range'] or rec['F07']['range']
    if f3['operation'] == 'random_sampling' and rg and rg['from']['anchor'] == 'T' == rg['to']['anchor']:
        k_range = (-rg['to']['offset_hours'], -rg['from']['offset_hours'])
    wins = []
    for w in rec['F05_F06']:
        a = (w['start']['anchor'], w['start']['offset_hours'])
        b = (w['end']['anchor'], w['end']['offset_hours'])
        wins.append(dict(modality=w['modality'], task_level=w['task_level'], L=diff(b, a, t), lag=diff(('t', 0), b, t),
                         g_o=g_o, h=h, k=k))
    task_level = [x['L'] for x in wins if x['task_level']]
    return dict(study_id=rec['study_id'], task_id=rec['task_id'], evaluation_id=rec['evaluation_id'],
                design=design, structure=structure, flags=flags, facts=facts,
                prediction_time=t, prediction_time_source=_t_source(rec, t), reported_prediction_time=rec['F04']['reported_prediction_time'],
                records_per_stay=rec['F08b']['kind'], acquisition_bound_hours=rec['F04']['acquisition_bound_hours'],
                windows=wins, task_level_history=task_level[0] if len(task_level) == 1 else None,
                g_o=g_o, h=h, k=k, k_range=k_range, update_interval=f3['interval_hours'],
                selection_later_information=later_information(rec), post_prediction_input=post_prediction(rec),
                training_selection=rec['F08a']['kind'], evaluation_selection=rec['F08b']['kind'],
                aggregation=rec['F09']['kind'], unknowns=unknowns)


if __name__ == '__main__':
    print(f'validator: {VALIDATOR}')
    for p in sys.argv[1:]:
        with open(p, encoding='utf-8') as fh: r = json.load(fh)
        errs = validate(r)
        print(p, 'INVALID' if errs else 'valid', *errs[:10], sep='\n  ')
        if not errs:
            d = derive(r)
            print(' ', d['design'], d['structure'], d['flags'])
