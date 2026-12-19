"""Tests for extract_schema_v13.json and schema_design_v13.py (rule v13, 2026-12-14).
Run: python -I test_schema_v13.py   (or pytest test_schema_v13.py)
Fixtures (schema_v13_fixtures.json) express all 42 variants of supp_design_v13_math.VAR and all cases of design_rules_v12.TESTS
as extraction records; each is validated, derived, and compared with the expected design, structure and flags."""
import copy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design_rules_v12 as DR
import supp_design_v13_math as M
import schema_design_v13 as SD

with open(os.path.join(HERE, 'schema_v13_fixtures.json'), encoding='utf-8') as fh:
    CASES = json.load(fh)['cases']
BY_ID = {c['id']: c for c in CASES}


def R(cid):
    return copy.deepcopy(BY_ID[cid]['record'])


def W(sa, so, ea, eo, modality='all', task_level=True, nominal=False, truncated=False):
    return dict(modality=modality, start=dict(anchor=sa, offset_hours=so), end=dict(anchor=ea, offset_hours=eo),
                nominal=nominal, truncated_by_end=truncated, task_level=task_level)


def ok(r):
    errs = SD.validate(r)
    assert not errs, errs
    return SD.derive(r)


# ---------------------------------------------------------------- fixtures: 42 VAR + all TESTS
def test_fixture_coverage():
    assert {c['id'] for c in CASES if c['source'].endswith('VAR')} == {v[0] for v in M.VAR} and len(M.VAR) == 42
    assert sum(c['source'].endswith('TESTS') for c in CASES) == len(DR.TESTS)


def test_fixture_expectations_match_rule_program():
    """Expected values in the fixture file equal classify() on the original facts (no drift between files)."""
    var = {v[0]: v[3] for v in M.VAR}
    for i, (case, facts, exp, fl) in enumerate(DR.TESTS, 1):
        c = BY_ID[f'R{i:02d}']
        assert c['case'] == case and c['expected']['design'] == exp
        assert c['expected']['structure'] == DR.classify(copy.deepcopy(facts))[1]
    for vid, facts in var.items():
        d, s, fl = DR.classify(copy.deepcopy(facts))
        assert BY_ID[vid]['expected'] == dict(design=d, structure=s, flags=fl), vid


def test_fixtures_validate_and_derive():
    bad = []
    for c in CASES:
        errs = SD.validate(c['record'])
        if errs: bad.append((c['id'], 'invalid', errs[:3])); continue
        d, x = SD.derive(c['record']), c['expected']
        if (d['design'], d['structure']) != (x['design'], x['structure']) or not set(x['flags']) <= set(d['flags']):
            bad.append((c['id'], c['case'], d['design'], d['structure'], d['flags'], x))
    assert not bad, bad


def test_end_offset_history_is_not_whole_stay():
    for cid in ('C6', 'R23'):
        d = ok(R(cid))
        assert d['design'] == 'End-anchored' and d['structure'] == 'end-relative' and 'whole stay' not in d['flags']


# ---------------------------------------------------------------- R07-R10 exceptions on the extracted operations
def test_end_used_but_not_placing():
    assert ok(R('A9'))['design'] == 'Start-anchored'            # nominal start window truncated by the end
    assert ok(R('B3'))['design'] == 'Within-stay'               # sampled from the completed stay
    assert ok(R('B11'))['design'] == 'Within-stay'              # last 6 h excluded from evaluation
    r = R('R01'); r['F10']['end'] = dict(anchor='T', offset_hours=0)      # outcome window ending at the end
    r['F11'] = [dict(quantity='icu_los', operator='>=', value_hours=48, anchor='S', scope='both')]   # eligibility on later stay
    assert ok(r)['design'] == 'Start-anchored'


def test_end_placing():
    assert ok(R('C5'))['design'] == 'End-anchored'              # window bounded by T
    assert ok(R('C7'))['design'] == 'End-anchored'              # record placed from T (fixed clock)
    assert ok(R('C11'))['design'] == 'End-anchored'             # outcome-conditioned
    r = R('C3'); r['F05_F06'] = []                              # record placed from T without a window
    assert ok(r)['design'] == 'End-anchored'
    assert ok(R('C8'))['design'] == 'End-anchored'              # sampling range defined from T


def test_independent_experiments_flag():
    r = R('R01'); r['F03']['independent_experiments'] = False; r['F03']['operation'] = 'periodic_update'; r['F03']['interval_hours'] = 24
    assert (ok(r)['design'], ok(r)['structure']) == ('Within-stay', 'repeated updates')
    r = R('R01'); r['F03']['independent_experiments'] = True
    assert (ok(r)['design'], ok(r)['structure']) == ('Start-anchored', 'start-relative')


# ---------------------------------------------------------------- derived quantities
def test_derived_quantities_start():
    r = R('R01')                                                # W = [S, S+18], t = S+24, outcome (t+6, t+30]
    r['F05_F06'] = [W('S', 0, 'S', 18)]
    r['F10']['start'] = dict(anchor='t', offset_hours=6); r['F10']['end'] = dict(anchor='t', offset_hours=30)
    d = ok(r)
    assert d['prediction_time'] == ('S', 24)
    w = d['windows'][0]
    assert (w['L'], w['lag'], w['g_o'], w['h'], w['k']) == (18, 6, 6, 24, None)


def test_derived_quantities_end():
    d = ok(R('C5'))                                             # W = [T-36, T-12], t = T-12
    w = d['windows'][0]
    assert d['prediction_time'] == ('T', -12) and (w['L'], w['lag'], w['k']) == (24, 0, 12)
    assert ok(R('C13'))['windows'][0]['L'] is None              # whole stay: L = T - S is patient-specific
    assert ok(R('C13'))['k'] == 0
    assert ok(R('C9'))['windows'][0]['L'] is None               # last value: look-back not fixed
    assert ok(R('C7'))['k'] is None and ok(R('C7'))['k_range'] == (6, 30)     # fixed clock: g <= k < g + P
    assert ok(R('C8'))['k_range'] == (0, 1)                     # range 0-1 h before death, not an exact gap
    assert ok(R('B5'))['update_interval'] == 1 and ok(R('B5'))['windows'][0]['L'] == 24


def test_acquisition_bound_not_prediction_time():
    d = ok(R('A6'))                                             # first value within 24 h (R14)
    assert d['prediction_time'] is None and d['acquisition_bound_hours'] == 24
    assert d['windows'][0]['lag'] is None


# ---------------------------------------------------------------- multiple windows (R17)
def test_first_and_last_24h():
    d = ok(R('C10'))
    assert (d['design'], d['structure']) == ('End-anchored', 'end-relative') and 'mixed window' in d['flags']
    assert [w['L'] for w in d['windows']] == [24, 24]


def test_antibiotics_and_saps():
    r = R('R01')
    r['F03']['offset_hours'] = 48
    r['F05_F06'] = [W('S', -48, 'S', 48, modality='antibiotics', task_level=False), W('S', 0, 'S', 24, modality='SAPS II', task_level=False)]
    d = ok(r)
    assert (d['design'], d['structure']) == ('Start-anchored', 'start-relative') and 'mixed window' not in d['flags']
    assert [(w['L'], w['lag']) for w in d['windows']] == [(96, 0), (24, 24)]


def test_ehr_48h_and_ecg_10s():
    d = ok(R('R42'))
    assert (d['design'], d['structure']) == ('Start-anchored', 'start-relative')
    assert d['task_level_history'] == 48                       # Figure 3C counts the task-level EHR history
    ecg = [w for w in d['windows'] if w['modality'] == 'ECG'][0]
    assert abs(ecg['L'] - 10 / 3600) < 1e-9 and ecg['lag'] == 0


# ---------------------------------------------------------------- F08a / F08b, F09 vs F08
def test_training_vs_evaluation_selection():
    r = R('B5'); r['F08a'] = dict(kind='all', offset_hours=None, exclude_last_hours=None)
    r['F08b'] = dict(kind='end_relative_last', offset_hours=None, exclude_last_hours=None)
    d = ok(r)
    assert (d['design'], d['structure']) == ('End-anchored', 'end-relative')
    assert d['training_selection'] == 'all' and d['evaluation_selection'] == 'end_relative_last'
    r['F08a'], r['F08b'] = r['F08b'], r['F08a']                 # trained on the last record, evaluated hourly
    d = ok(r)
    assert d['design'] == 'Within-stay' and d['training_selection'] == 'end_relative_last'


def test_aggregation_max_vs_last_record():
    d = ok(R('B10'))
    assert d['design'] == 'Within-stay' and 'patient-level score summary' in d['flags'] and d['aggregation'] == 'max'
    d = ok(R('C12'))
    assert d['design'] == 'End-anchored' and d['aggregation'] == 'none'
    r = R('B10'); r['F09'] = dict(kind='last')                  # "last record" is a selection (F08), not an aggregation
    assert SD.validate(r)
    r = R('B10'); r['F09'] = dict(kind='median')
    assert ok(r)['design'] == 'Within-stay' and 'patient-level score summary' in ok(r)['flags']


# ---------------------------------------------------------------- unknown preservation (R19)
def test_unknown_preserved():
    d = ok(R('R46'))                                            # whole admission; diagnosis-code timing unknown
    assert d['design'] == 'End-anchored'                        # an unclear secondary fact does not withhold the design
    assert d['post_prediction_input']['inputs'][0]['post_prediction'] == 'unclear'
    assert 'F12: unclear' in d['unknowns']
    d = ok(R('U1'))                                             # LOS known, prediction time unknown (R08, R13)
    assert d['design'] == 'Unclassified (missing)' and 'end-dependent input' in d['flags']
    assert d['post_prediction_input']['inputs'][0]['post_prediction'] == 'unclear'
    assert 'post-prediction input' not in d['flags']
    r = R('U2'); r['F11'] = [dict(quantity='icu_los', operator='>=', value_hours=48, anchor='S', scope='both')]
    assert ok(r)['selection_later_information'][0]['later_information'] == 'unclear'
    r = R('C11'); r['F03']['outcome_conditioned']['applies'] = 'unclear'
    d = ok(r)
    assert 'outcome-conditioned' not in d['flags'] and 'outcome-conditioned placement: unclear' in d['unknowns']
    d = ok(R('U4'))                                             # evaluated records unknown: unclassified, protocol kept
    assert d['design'] == 'Unclassified (missing)' and d['facts']['protocol'] == 'updating'


def test_coders_differ_withholds_design():
    r = R('R01'); r['F14']['F03']['status'] = 'coders_differ'
    d = ok(r)
    assert d['design'] == 'Unclassified (missing)' and 'coders differ on placement' in d['flags']


def test_schema_rejects():
    r = R('R01'); r['F03']['operation'] = 'independent_landmark'     # design labels are not operations
    assert SD.validate(r)
    r = R('R01'); r['F03']['operation'] = 'end_relative'
    assert SD.validate(r)
    r = R('R01'); r['F12']['result_time_used'] = False               # unknown must not be a boolean No
    assert SD.validate(r)
    r = R('R01'); del r['F14']['F07']['status']                      # evidence type and status both required
    assert SD.validate(r)
    r = R('R01'); r['F14']['F07']['evidence_type'] = 'not_reported'  # status values are not evidence types
    assert SD.validate(r)
    r = R('R01'); del r['F08a']
    assert SD.validate(r)
    r = R('C7'); r['F03']['clock_time'] = '24:00'
    assert SD.validate(r)
    r = R('R01'); r['F05_F06'][0]['start']['anchor'] = 'end'
    assert SD.validate(r)


# ---------------------------------------------------------------- selection on later information (R18) and post-prediction input (R08)
def _elig(cid, value, quantity='icu_los', offset=None):
    r = R(cid)
    if offset is not None: r['F03']['offset_hours'] = offset; r['F05_F06'] = [W('S', 0, 'S', offset)]
    r['F11'] = [dict(quantity=quantity, operator='>=', value_hours=value, anchor='S', scope='both')]
    return ok(r)['selection_later_information'][0]['later_information']


def test_later_information():
    assert _elig('R01', 48, offset=24) == 'yes'                # predict at 24 h, minimum LOS 48 h
    assert _elig('R01', 48, offset=48) == 'no'                 # predict at 48 h, minimum LOS 48 h
    assert _elig('R01', 12, offset=24) == 'no'                 # ICU LOS 12 h at a 24-h prediction
    assert _elig('R01', 24, quantity='ehr_coverage', offset=24) == 'no'
    assert _elig('R01', 48, quantity='age', offset=24) == 'no'
    assert _elig('A6', 48) == 'unclear'                        # no design prediction time
    assert _elig('C5', 72) == 'yes'                            # t = T - 12: some eligible stays have t - S < 72
    assert _elig('C13', 72) == 'no'                            # t = T
    assert _elig('B5', 4) == 'yes'                             # hourly from admission: early records precede 4 h


def test_post_prediction_input():
    d = ok(R('A10'))
    assert d['post_prediction_input']['inputs'][0]['post_prediction'] == 'yes' and 'post-prediction input' in d['flags']
    r = R('C13'); r['F12']['end_dependent_inputs'] = [dict(name='length of stay', availability='at_end')]
    assert ok(r)['post_prediction_input']['inputs'][0]['post_prediction'] == 'no'      # A(x) = T = t
    r['F12']['end_dependent_inputs'] = [dict(name='discharge summary', availability='after_end')]
    assert ok(r)['post_prediction_input']['inputs'][0]['post_prediction'] == 'yes'     # A(x) > T = t
    d = ok(R('R32'))
    assert d['post_prediction_input']['processing'][0]['post_prediction'] == 'yes' and 'post-prediction input' in d['flags']


# ---------------------------------------------------------------- fixed-clock selection (C1-b with eligibility)
def test_fixed_clock_index_review_example():
    S, T = 14.0, 14.0 + 32                                     # ICU admission 14:00 on day 1, stay 32 h
    tau = SD.fixed_clock_index(S, T, g=12, c='00:00', P=24, L=6)
    assert tau == 24.0 and T - tau == 22                        # midnight of day 2, 22 h before the end
    assert T - 12 == 34                                          # exact gap places the record 12 h before the end


def test_fixed_clock_index_no_record():
    assert SD.fixed_clock_index(14, 46, g=12, c=0, P=24, L=12) is None     # midnight falls inside the required history
    assert SD.fixed_clock_index(2, 20, g=6, c=0, P=24) is None             # only midnight before admission qualifies
    assert SD.fixed_clock_index(14, 30, g=12, c=0, P=24) is None           # T - g = 18 h on day 1: no midnight in [S, T - g]
    assert SD.fixed_clock_index(0, 30, g=6, c=0, P=24) == 24               # boundary tau = T - g is eligible
    assert SD.fixed_clock_index(14, 80, g=6, c='08:00', P=24, L=0) == 56   # 08:00 on day 3


# ---------------------------------------------------------------- author rule decision 2026-12-17: fixed initial window (R05, R14)
def _initial(n=24, **kw):
    r = R('A5')
    r['F03'].update(operation='not_reported', anchor='not_reported', offset_hours=None, independent_experiments=None)
    r['F14']['F03'] = dict(evidence_type='insufficient', status='not_reported')
    r['F05_F06'] = [W('S', 0, 'S', n)]
    r['F08b'] = dict(kind='unknown', offset_hours=None, exclude_last_hours=None)
    for k, v in kw.items(): r[k] = v
    return r


def test_initial_window_rule():
    d = ok(_initial(24))                                        # "first 24 h of ICU data to predict mortality"
    assert (d['design'], d['structure']) == ('Start-anchored', 'start-relative'), d['design']
    assert d['prediction_time'] == ('S', 24) and d['prediction_time_source'] == 'initial window'
    assert d['reported_prediction_time'] is None and d['records_per_stay'] == 'unknown' and d['facts']['evidence'] == 'structural'
    d = ok(_initial(48))                                        # first 48 h as one time series into an LSTM
    assert d['design'] == 'Start-anchored' and d['prediction_time'] == ('S', 48)
    r = _initial(24); r['F03'].update(operation='fixed_offset', anchor='S', offset_hours=24)
    r['F14']['F03'] = dict(evidence_type='structural', status='yes')
    d2 = ok(r)                                                  # the same facts with the placement written out give the same design
    assert (d2['design'], d2['prediction_time'], d2['facts']['evidence']) == ('Start-anchored', ('S', 24), 'structural')
    r = _initial(24); r['F05_F06'] = [W('S', 0, 'S', 24), W('S', 0, 'S', 1, task_level=False), W('other', None, 'other', None, task_level=False)]
    assert ok(r)['prediction_time'] == ('S', 24)               # task window plus one input of unknown timing
    r = _initial(24); r['F05_F06'] = [W('S', 0, 'S', 24, modality='urine output', task_level=False)]
    assert SD.initial_window(r) is None and ok(r)['design'] != 'Start-anchored'   # window of one variable only (R17)
    r = _initial(24); r['F05_F06'] = [W('S', 0, 'S', 1), W('S', 0, 'S', None)]
    assert SD.initial_window(r) is None                         # "first ICU day" is not converted to 24 h (R14)
    for n in (6, 12, 24, 48):                                   # separate experiments at 6, 12, 24, 48 h: one start-anchored task each
        r = _initial(n); r['F03'].update(operation='fixed_offset', anchor='S', offset_hours=n, independent_experiments=True)
        r['F14']['F03'] = dict(evidence_type='explicit', status='yes')
        assert ok(r)['design'] == 'Start-anchored'


def test_initial_window_exceptions():
    r = _initial(24); r['F03'].update(operation='periodic_update', anchor='S', offset_hours=1, interval_hours=1)
    r['F14']['F03'] = dict(evidence_type='explicit', status='yes'); r['F05_F06'] = [W('S', 0, 't', 0)]
    r['F08b'] = dict(kind='all', offset_hours=None, exclude_last_hours=None)
    assert ok(r)['design'] == 'Within-stay'                     # hourly risk updates within the first 24 h
    r = _initial(24); r['F05_F06'] = [W('t', -24, 't', 0)]
    assert SD.initial_window(r) is None                         # moving window of up to 24 h: placed by the evaluation records
    r = _initial(24); r['F08b'] = dict(kind='end_relative_last', offset_hours=-12, exclude_last_hours=None)
    r['F14']['F03'] = dict(evidence_type='explicit', status='yes')
    assert SD.initial_window(r) is None and ok(r)['design'] == 'End-anchored'   # evaluation record 12 h before death
    r = _initial(24); r['F14']['F05_F06'] = dict(evidence_type='insufficient', status='unclear')
    assert ok(r)['design'] == 'Unclassified (missing)'          # first 24 h named only for training; evaluation structure not reported
    r = _initial(24); r['F05_F06'] = []; r['F14']['F05_F06'] = dict(evidence_type='insufficient', status='not_reported')
    r['F07'] = dict(kind='none', range=dict(**{'from': dict(anchor='S', offset_hours=0), 'to': dict(anchor='S', offset_hours=24)}), n_records=1)
    assert ok(r)['design'] == 'Unclassified (missing)'          # first 24 h given only as the data collection range


def test_placement_and_coverage():
    """2026-12-17 (R11): a stated placement decides the design; unstated coverage does not withhold it."""
    d = ok(R('C15'))
    assert d['design'] == 'End-anchored' and d['prediction_time'] == ('T', -10) and d['records_per_stay'] == 'unknown'
    assert ok(R('C15'))['windows'][0]['L'] == 5
    r = R('C15'); r['F14']['F03'] = dict(evidence_type='insufficient', status='unclear')
    assert ok(r)['design'] == 'Unclassified (missing)'          # the placement itself is not established
    r = R('C15'); r['F03'].update(operation='periodic_update', anchor='S', offset_hours=1, interval_hours=1)
    assert ok(r)['design'] == 'Unclassified (missing)'          # hourly updates alone do not say which records were evaluated


def test_last_observation_is_not_the_end():
    d = ok(R('C16'))                                            # t = L <= T: end-anchored, no gap of 0 h
    assert d['design'] == 'End-anchored' and d['prediction_time'] is None and d['k'] is None and d['task_level_history'] == 8


def test_program_rules():
    import v13_program as PG
    class Q:                                                    # minimal stand-in for v13_validate
        pass
    Q.SD = SD; Q.key = staticmethod(lambda r: dict(generation=[r['F03'][k] for k in ('operation', 'anchor', 'offset_hours')], windows=[[w['start'], w['end']] for w in r['F05_F06']]))
    cod = dict(name='comorbidity codes', availability='unknown')
    a, b = R('A13'), R('A13'); a['F12']['end_dependent_inputs'] = [cod]; b['F14']['F12'] = dict(evidence_type='insufficient', status='unclear')
    assert PG.unclear_input(a, b) and b['F12']['end_dependent_inputs'] == [cod] and 'end-dependent input (unclear)' in ok(b)['flags']
    assert ok(b)['design'] == 'Start-anchored'                  # the flag does not change the design
    a, b = R('A13'), R('A13'); a['F12']['end_dependent_inputs'] = [cod]; b['F14']['F12'] = dict(evidence_type='explicit', status='no')
    assert not PG.unclear_input(a, b) and not b['F12']['end_dependent_inputs']    # a confirmed no is a factual disagreement
    a, b = R('A13'), R('A13'); a['F12']['end_dependent_inputs'] = [dict(name='length of stay', availability='at_end')]
    b['F14']['F12'] = dict(evidence_type='insufficient', status='unclear')
    assert not PG.unclear_input(a, b)
    a, b, c = R('A13'), R('A13'), R('A13')                      # b: same placement, evidence not repeated for this evaluation
    for f in ('F03', 'F05_F06'): b['F14'][f] = dict(evidence_type='insufficient', status='unclear')
    assert not PG.shared_evidence(Q, a, b, [a], [b])            # no sufficient evidence anywhere in that model's records
    assert PG.shared_evidence(Q, a, b, [a], [b, c]) and ok(b)['design'] == 'Start-anchored' and ok(b)['facts']['evidence'] == 'protocol'



def test_fraction_of_completed_stay_is_end_placement():
    d = ok(R('C17'))                                            # 2026-12-17 (R07, R11): last 30% of the records of each stay
    assert d['design'] == 'End-anchored' and d['prediction_time'] is None
    r = R('C17'); r['F08b']['kind'] = 'all'
    assert ok(r)['design'] == 'Within-stay'


def test_one_value_per_meaning():
    import v13_validate as Q
    a, b = R('A13'), R('A13'); a['F10']['end'] = None; b['F10']['end'] = dict(anchor='not_reported', offset_hours=None)
    assert Q.key(a)['outcome'] == Q.key(b)['outcome']
    b['F10']['end'] = dict(anchor='T', offset_hours=0); assert Q.key(a)['outcome'] != Q.key(b)['outcome']
    a, b = R('C13'), R('C13'); a['F03'].update(anchor='T', offset_hours=None); b['F03'].update(anchor='T', offset_hours=0)
    assert Q.key(a)['t'] == ['T', 0] and Q.key(a)['generation'] == Q.key(b)['generation']
    a = R('B6'); a['F03']['sampling_range'] = {'from': dict(anchor='S', offset_hours=0), 'to': dict(anchor='T', offset_hours=0)}
    assert Q.key(a)['sampling_range'] is None and Q.key(R('B3'))['sampling_range'] is not None
    x = Q.swap_ids(dict(records=[dict(task_id='X-T01', evaluation_id='X-T01-E1'), dict(task_id='X-T02', evaluation_id='X-T02-E1')], labels=[dict(task_ids=['X-T02'])]), {'X-T01': 'X-T02', 'X-T02': 'X-T01'})
    assert x == dict(records=[dict(task_id='X-T02', evaluation_id='X-T02-E1'), dict(task_id='X-T01', evaluation_id='X-T01-E1')], labels=[dict(task_ids=['X-T01'])])


def test_field_rules():
    import v13_program as PG
    r = R('A13'); rec = lambda ev: dict(keys=dict(evaluation=ev), record=r, alt=r)
    v = lambda c, a, b, ev='all': PG.field_value(dict(field=c, a=a, b=b), rec(ev))
    assert v('outcome', ['S', 0, 'T', 0, 'icu'], ['not_reported', None, 'T', 0, 'icu']) == ('F1', ['not_reported', None, 'T', 0, 'icu'])
    assert v('outcome', ['S', 0, 'T', 0, 'icu'], ['t', 0, 'T', 0, 'icu']) is None and v('outcome', ['S', 0, 'T', 0, 'icu'], ['not_reported', None, 'T', 0, 'hospital']) is None
    assert v('train', 'all', 'subset_random') == ('F2', 'all') and v('train', 'all', 'subset_random', 'coverage_not_stated') is None
    assert v('train', 'all', 'coverage_not_stated') == ('F3', 'coverage_not_stated') and v('train', 'all', 'unknown') is None
    assert v('generation', ['periodic_update', 'S', 36, 1, None, False], ['periodic_update', 'not_reported', None, 1, None, False]) == ('F4', ['periodic_update', 'not_reported', None, 1, None, False])
    assert v('generation', ['periodic_update', 'S', 0, 1, None, False], ['periodic_update', 'S', 0, 24, None, False]) is None
    r['F10'] = dict(start=dict(anchor='S', offset_hours=0), end=dict(anchor='S', offset_hours=720), scope='fixed_days', censoring=None)
    assert v('end', 'not_applicable', 'not_reported')[1] == 'not_applicable'
    r['F11'] = [dict(quantity='icu_los', operator='>=', value_hours=24, anchor='S', scope='both')]
    assert v('end', 'not_applicable', 'not_reported')[1] == 'not_reported'



def test_truncation_and_task_mark():
    import v13_program as PG
    a, b = R('A9'), R('A12')                                    # A9: truncated by the end; A12: same first window, not marked
    b['F05_F06'] = [dict(w) for w in a['F05_F06']]; b['F05_F06'][0]['truncated_by_end'] = False
    assert PG.truncation(a, b) and not any(w['truncated_by_end'] for w in a['F05_F06'] + b['F05_F06'])   # not stated
    a, b = R('A9'), R('A12'); b['F05_F06'] = [dict(w, truncated_by_end=False) for w in a['F05_F06']]
    a['F11'] = [dict(quantity='icu_los', operator='>=', value_hours=12, anchor='S', scope='both', label='stay of 12 h or more')]
    assert PG.truncation(a, b) and all(w['truncated_by_end'] for w in a['F05_F06'] + b['F05_F06'])        # minimum stay < 48 h
    a, b = R('A12'), R('A12'); b['F05_F06'] = [dict(w, task_level=False) for w in b['F05_F06']]
    assert PG.task_mark(a, b) and b['F05_F06'][0]['task_level']


if __name__ == '__main__':
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith('test_') and callable(f)]
    fails = 0
    for n, f in tests:
        try:
            f(); print('ok  ', n)
        except AssertionError as e:
            fails += 1; print('FAIL', n, str(e)[:500])
    print(f'validator: {SD.VALIDATOR}; fixtures: {len(CASES)}; {len(tests) - fails}/{len(tests)} tests pass')
    raise SystemExit(1 if fails else 0)
