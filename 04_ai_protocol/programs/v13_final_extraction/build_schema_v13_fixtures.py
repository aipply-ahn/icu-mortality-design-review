"""Builds tools/paper621/schema_v13_fixtures.json: every VAR case of supp_design_v13_math and every TESTS case of design_rules_v12
expressed as an extraction record, with the expected design/structure/flags taken from classify on the original facts."""
import copy, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import design_rules_v12 as DR
import supp_design_v13_math as M

FIELDS = ['F01', 'F02', 'F03', 'F04', 'F05_F06', 'F07', 'F08a', 'F08b', 'F09', 'F10', 'F11', 'F12']


def P(a, o): return {'anchor': a, 'offset_hours': o}
def RG(fa, fo, ta, to): return {'from': P(fa, fo), 'to': P(ta, to)}
def W(sa, so, ea, eo, modality='all', nominal=False, truncated=False, task_level=True):
    return dict(modality=modality, start=P(sa, so), end=P(ea, eo), nominal=nominal, truncated_by_end=truncated, task_level=task_level)
def SEL(kind='all', off=None, excl=None): return dict(kind=kind, offset_hours=off, exclude_last_hours=excl)


def base():
    return dict(
        study_id='FIXTURE', task_id='T01', evaluation_id='E01',
        F01=dict(kind='icu_admission', label='ICU admission'),
        F02=dict(kind='icu_end', time_source='recorded_discharge'),
        F03=dict(operation='not_reported', anchor='not_reported', offset_hours=None, interval_hours=None, clock_time=None,
                 clock_period_hours=None, sampling_range=None, independent_experiments=None,
                 outcome_conditioned=dict(applies='no', decedents=None, survivors=None)),
        F04=dict(reported_prediction_time=None, acquisition_bound_hours=None),
        F05_F06=[],
        F07=dict(kind='none', range=None, n_records=1),
        F08a=SEL(), F08b=SEL(), F09=dict(kind='none'),
        F10=dict(start=P('t', 0), end=None, scope='hospital', censoring=None, outcome_type='binary'),
        F11=[], F12=dict(end_dependent_inputs=[], post_prediction_processing=[], result_time_used='not_reported'),
        F13=[dict(field='F03', quote='(fixture)', location_id='fixture')],
        F14={f: dict(evidence_type='explicit', status='yes') for f in FIELDS},
        result='numeric')


def rec(f3=None, wins=(), f07=None, f08b=None, f08a=None, f09=None, f12=None, f11=None, f04=None, ev=None, result='numeric', oc=None,
        status=None):
    r = base()
    if f3: r['F03'].update(f3)
    if oc: r['F03']['outcome_conditioned'] = dict(applies='yes', decedents=oc[0], survivors=oc[1])
    r['F05_F06'] = list(wins)
    if not wins: r['F14']['F05_F06'] = dict(evidence_type='insufficient', status='not_reported')
    if f07: r['F07'].update(f07)
    if f08b: r['F08b'] = f08b
    if f08a: r['F08a'] = f08a
    if f09: r['F09'] = dict(kind=f09)
    if f12: r['F12'].update(f12)
    if f11: r['F11'] = f11
    if f04: r['F04'].update(f04)
    if ev:
        for f in ('F03', 'F05_F06'): r['F14'][f]['evidence_type'] = ev
        if ev == 'insufficient':
            for f in ('F03', 'F05_F06'): r['F14'][f]['status'] = 'unclear'
    for k, v in (status or {}).items(): r['F14'][k]['status'] = v
    if result is None: r.pop('result')
    else: r['result'] = result
    return r


def ins(r, **fields):
    """Evidence insufficient with the given status for each field (facts the report does not state)."""
    for f, st in fields.items(): r['F14'][f] = dict(evidence_type='insufficient', status=st)
    return r


# operation helpers
def landmark(n, ind=None): return dict(operation='fixed_offset', anchor='S', offset_hours=n, independent_experiments=ind)
def endoff(o): return dict(operation='fixed_offset', anchor='T', offset_hours=o)
def hourly(ind=None): return dict(operation='periodic_update', anchor='S', offset_hours=0, interval_hours=1, independent_experiments=ind)
def rand(rg): return dict(operation='random_sampling', anchor='S' if rg['from']['anchor'] == 'S' else 'T', sampling_range=rg)
WHOLE = dict(operation='whole_period', anchor='S', offset_hours=0)
SNAP = [W('t', -24, 't', 0)]
F07R = lambda n=1: dict(kind='random', n_records=n)
F07H = dict(kind='regular', n_records='hourly')
LOS = dict(end_dependent_inputs=[dict(name='length of stay', availability='at_end')])
HR = dict(f3=hourly(), wins=SNAP, f07=F07H)

VAR = {
 'A3': rec(landmark(0), [W('S', -24, 'S', 0)]),
 'A4': rec(landmark(48), [W('S', 24, 'S', 48)]),
 'A5': rec(landmark(168), [W('S', 0, 'S', 168)]),
 'A6': rec(dict(operation='first_observation', anchor='S'), [W('S', 0, 'S', 24, nominal=True)], f07=dict(kind='observation_order'),
           f04=dict(reported_prediction_time=dict(value_hours=24, anchor='S', kind='acquisition_bound', printed=True), acquisition_bound_hours=24)),
 'A7': rec(dict(operation='observation_count', anchor='S'), [W('S', 0, 'S', None)], f07=dict(kind='observation_order', n_records=1)),
 'A8': rec(landmark(24, True), [W('S', 0, 'S', 24)]),
 'A9': rec(landmark(48), [W('S', 0, 'S', 48, nominal=True, truncated=True)]),
 'A10': rec(landmark(24), [W('S', 0, 'S', 24)], f12=LOS),
 'A11': rec(**HR, f08b=SEL('start_landmark', 24)),
 'A13': rec(dict(operation='fixed_offset', anchor='S', offset_hours=6), [W('S', 0, 'S', 6)], ev='protocol'),
 'A12': ins(rec(None, [W('S', 0, 'S', 24)], f08b=SEL('unknown')), F03='not_reported', F08b='not_reported'),   # rule 2026-12-17
 'B3': rec(rand(RG('S', 0, 'T', 0)), SNAP, f07=F07R()),
 'B4': rec(rand(RG('S', 0, 'T', 0)), SNAP, f07=F07R(5)),
 'B5': rec(**HR),
 'B6': rec(hourly(), [W('S', 0, 't', 0)], f07=F07H),
 'B7': rec(dict(operation='fixed_clock', anchor='calendar', clock_time='08:00', clock_period_hours=24), SNAP, f07=dict(kind='fixed_clock', n_records='daily')),
 'B8': rec(dict(operation='event_update', anchor='record'), SNAP, f07=dict(kind='event', n_records='per laboratory result')),
 'B9': rec(**HR, f08b=SEL('subset_random')),
 'B10': rec(**HR, f09='max'),
 'B11': rec(**HR, f08b=SEL('exclude_last_hours', excl=6)),
 'B12': rec(**HR, f08b=SEL('coverage_not_stated'), ev='structural'),
 'C3': rec(endoff(0), [W('t', 0, 't', 0)]),
 'C4': rec(endoff(0), [W('T', -24, 'T', 0)]),
 'C5': rec(endoff(-12), [W('T', -36, 'T', -12)]),
 'C6': rec(endoff(-12), [W('S', 0, 'T', -12)]),
 'C7': rec(dict(operation='fixed_clock', anchor='T', offset_hours=-6, clock_time='00:00', clock_period_hours=24), SNAP, f07=dict(kind='fixed_clock')),
 'C8': rec(rand(RG('T', -1, 'T', 0)), SNAP, f07=F07R()),
 'C9': rec(endoff(0), [W('t', None, 't', 0)]),
 'C10': rec(endoff(0), [W('S', 0, 'S', 24), W('T', -24, 'T', 0, task_level=False)]),
 'C11': rec(endoff(0), [W('T', -24, 'T', 0)], oc=('before death', 'at another time')),
 'C12': rec(**HR, f08b=SEL('end_relative_last')),
 'C13': rec(WHOLE, [W('S', 0, 'T', 0)]),
 'C14': rec(None, [W('S', 0, 'S', 24)], f08b=SEL('end_relative_last', -12)),
 'C15': rec(dict(operation='fixed_offset', anchor='T', offset_hours=-10), [W('t', -5, 't', 0)], f08b=SEL('unknown'), ev='structural'),
 'C16': rec(dict(operation='observation_count', anchor='T'), [W('t', -8, 't', 0)]),
 'C17': rec(**HR, f08b=SEL('end_relative_range'), ev='structural'),
 'U1': rec(ev='insufficient', f12=LOS),
 'U2': rec(ev='insufficient'),
 'U3': rec(dict(operation='first_observation', anchor='T'), ev='insufficient'),
 'U4': rec(**HR, f08b=SEL('unknown'), ev='structural', status={'F08b': 'not_reported'}),
 'U5': ins(rec(None, [W('S', 0, 'S', 24)], f08b=SEL('unknown')), F03='not_reported', F05_F06='unclear', F08b='not_reported'),
 'N1': rec(rand(RG('S', 0, 'T', 0)), SNAP, f07=F07R(), result='none'),
}

TESTS = [
 rec(landmark(24), [W('S', 0, 'S', 24)]),
 rec(landmark(72), [W('S', 48, 'S', 72)]),
 rec(landmark(24, True), [W('S', 0, 'S', 24)]),
 rec(dict(operation='periodic_update', anchor='S', offset_hours=24, interval_hours=24, independent_experiments=False), [W('S', 0, 't', 0)]),
 rec(**HR),
 rec(hourly(False), SNAP, f07=F07H),
 rec(rand(RG('S', 0, 'T', 0)), SNAP, f07=F07R()),
 rec(rand(RG('S', 0, 'T', 0)), SNAP, f07=F07R(5)),
 rec(dict(operation='fixed_clock', anchor='calendar', clock_time='08:00', clock_period_hours=24), SNAP),
 rec(**HR, f08b=SEL('start_landmark', 24)),
 rec(**HR, f08b=SEL('end_relative_last')),
 rec(**HR, f09='max'),
 rec(**HR, f08b=SEL('end_relative_range', 6)),
 rec(**HR, f08b=SEL('exclude_last_hours', excl=6)),
 rec(**HR, f08b=SEL('coverage_not_stated'), ev='structural'),
 rec(**HR, f08b=SEL('unknown'), ev='structural', status={'F08b': 'not_reported'}),
 rec(landmark(0), [W('S', 0, 'S', 0)]),
 rec(landmark(168), [W('S', 144, 'S', 168)]),
 rec(rand(RG('S', 0, 'T', 0)), SNAP, f07=F07R(), result='none'),
 rec(landmark(24), [W('S', 0, 'S', 24)], result='figure_or_qualitative'),
 rec(WHOLE, [W('S', 0, 'T', 0)]),
 rec(WHOLE, [W('S', 0, 'T', 0)]),
 rec(endoff(-12), [W('S', 0, 'T', -12)]),
 rec(endoff(0), [W('T', -24, 'T', 0)]),
 rec(rand(RG('T', -24, 'T', 0)), SNAP, f07=F07R()),
 rec(endoff(0), [W('S', 0, 'S', 24), W('T', -24, 'T', 0, task_level=False)]),
 rec(endoff(0), [W('S', 0, 'S', 24), W('T', -24, 'T', 0, modality='blood pressure (mean)', task_level=False)]),
 rec(endoff(0), [W('S', 0, 'S', 24), W('t', None, 't', 0, modality='vital signs (last value)', task_level=False)]),
 rec(endoff(0), [W('t', None, 't', 0, modality='blood pressure (last value)')]),
 rec(landmark(24), [W('S', 0, 'S', 24)], f12=dict(end_dependent_inputs=[dict(name='last blood pressure', availability='at_end')])),
 rec(landmark(24), [W('S', 0, 'S', 24)], f12=LOS),
 rec(landmark(24), [W('S', 0, 'S', 24)], f12=dict(post_prediction_processing=['imputation over the whole stay'])),
 rec(landmark(48), [W('S', 0, 'S', 48, nominal=True, truncated=True)]),
 rec(ev='insufficient', f12=LOS),
 rec(ev='insufficient'),
 rec(dict(operation='first_observation', anchor='T'), ev='insufficient'),
 rec(endoff(0), [W('T', -24, 'T', 0)], oc=('before death', 'at a random time')),
 rec(endoff(0), [W('T', -24, 'T', 0)]),
 rec(landmark(24), [W('S', 0, 'S', 24)]),
 rec(dict(operation='first_observation', anchor='S'), [W('S', 0, 'S', 24, nominal=True)], f07=dict(kind='observation_order'),
     f04=dict(acquisition_bound_hours=24)),
 rec(landmark(48), [W('S', 0, 'S', 48)]),
 rec(landmark(48), [W('S', 0, 'S', 48), W('S', 48 - 10 / 3600, 'S', 48, modality='ECG', task_level=False)]),
 rec(endoff(0), [W('T', -24, 'T', 0)], oc=('before death', 'matched pseudo-times'),
     f11=[dict(quantity='icu_los', operator='>=', value_hours=72, anchor='S', scope='both')]),
 rec(rand(RG('T', -1, 'T', 0)), SNAP, f07=F07R()),
 rec(dict(operation='other', anchor='T'), ev='insufficient'),
 rec(WHOLE, [W('S', 0, 'T', 0)], f12=dict(end_dependent_inputs=[dict(name='diagnosis codes', availability='unknown')]), status={'F12': 'unclear'}),
 rec(ev='insufficient', f12=LOS),
 rec(**HR, f09='mean'),
 rec(**HR, f08b=SEL('end_relative_last')),
 rec(endoff(0), [W('other', None, 'other', None, modality='notes', task_level=False), W('T', -24, 'T', 0)]),
]
assert len(TESTS) == len(DR.TESTS), (len(TESTS), len(DR.TESTS))
assert set(VAR) == {v[0] for v in M.VAR}

out = []
for vid, case, _, facts in M.VAR:
    d, s, fl = DR.classify(copy.deepcopy(facts))
    r = copy.deepcopy(VAR[vid]); r['task_id'] = vid; r['evaluation_id'] = vid + '-E01'
    out.append(dict(id=vid, source='supp_design_v13_math.VAR', case=case, record=r, expected=dict(design=d, structure=s, flags=fl)))
for i, ((case, facts, exp, fl_exp), r) in enumerate(zip(DR.TESTS, TESTS), 1):
    d, s, fl = DR.classify(copy.deepcopy(facts))
    assert d == exp; fl = list(fl_exp)   # TESTS: the agreed expected flag subset
    r = copy.deepcopy(r); tid = f'R{i:02d}'; r['task_id'] = tid; r['evaluation_id'] = tid + '-E01'
    out.append(dict(id=tid, source='design_rules_v12.TESTS', case=case, record=r, expected=dict(design=d, structure=s, flags=fl)))
with open(os.path.join(D, 'schema_v13_fixtures.json'), 'w', encoding='utf-8') as fh:
    json.dump(dict(rule='v13', note='Generated by build_schema_v13_fixtures.py from supp_design_v13_math.VAR and design_rules_v12.TESTS; expected = classify(original facts).',
                   cases=out), fh, ensure_ascii=False, indent=1)
print(len(out), 'fixtures')
