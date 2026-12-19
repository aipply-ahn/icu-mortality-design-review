"""Rule v12 (2026-12-14): the temporal design of an evaluated task is derived from extracted facts by a fixed decision sequence
(Supplementary Figure S3B). AI systems extract the facts; this function decides the design. The test cases below are the boundary
cases agreed for v12 (external review 프롬프트_v28, section 11, plus the R07/R08 and sampling contrasts); `python -I design_rules_v12.py`
fails if any case returns a design other than the expected one. Supplementary Table S8 is written from TESTS.

Facts of one evaluated task (all optional except evidence):
  evidence        'explicit' | 'structural' | 'protocol' | 'insufficient'   evidence for the placement of the evaluated records (R05)
  protocol        'independent_landmark' | 'updating' | 'sampling' | None   rule that places the records (R02, R06)
  windows         list of window anchors of the record's observation windows: each item is a pair (start_anchor, end_anchor)
                  with anchors 'start' (start event), 'record' (the record time), 'end' (observed end of the stay)
  eval_selection  'all' | 'regular_subset' | 'patient_summary' | 'single_landmark' | 'last_before_end' | 'last_k_before_end'
                  | 'exclude_last_k' | 'not_reported'      which records of the protocol enter the reported performance (R11)
  sampling_range  'whole_stay' | 'end_relative' | None    range a sampled time is drawn from (R09)
  outcome_conditioned  True when decedents and survivors are placed by different rules (R10)
  appended_end_items   stay-level items known at or after the end appended to the record (LOS, discharge diagnoses, last image) (R08)
  truncated_by_end     True when a prespecified start window is cut short by death or discharge (R09)
  result          'numeric' | 'figure_or_qualitative' | 'none'   what the report gives for this evaluation (R01)
Window anchors: 'start' (start event), 'record' (the record time), 'end' (the observed end itself), 'end_offset' (a fixed time before
the end, e.g. 12 h before death); a window ('start', 'end') is the whole stay, ('start', 'end_offset') is an end-relative expanding history.
eval_selection 'coverage_not_stated' = records of the updating protocol were evaluated but which ones is not stated (within-stay);
'not_reported' = it is not known which records were evaluated at all (unclassified) (R11).
end_dependent_input True when an input is fixed only by the observed end (total LOS) whether or not its placement is known (R08).
Rule v13 (2026-12-14): 'patient_max' / 'patient_mean' summarize several update times (within-stay); 'patient_last' takes the
last risk before the end (end-anchored) (R11).
Returns (design, subtype, flags); the six subtypes (round 29): Start-anchored: at start | start-relative;
Within-stay: sampled time(s) | repeated updates; End-anchored: end-relative | whole stay."""
DESIGNS = ('Start-anchored', 'Within-stay', 'End-anchored', 'Unclassified (missing)', 'Other structure', 'Not an evaluated task')


def classify(f):
    flags = []
    if f.get('appended_end_items'): flags.append('post-prediction input')
    if f.get('truncated_by_end'): flags.append('start window truncated by the end')
    if f.get('eval_selection') == 'exclude_last_k': flags.append('end-based exclusion from evaluation')
    if f.get('eval_selection') in ('patient_summary', 'patient_max', 'patient_mean'): flags.append('patient-level score summary')
    # author rule decision 2026-12-15 (after step 5): 'yes' only when an input is known to depend on the end; unknown availability -> unclear
    if f.get('end_dependent_input') == 'unclear': flags.append('end-dependent input (unclear)')
    elif f.get('end_dependent_input'): flags.append('end-dependent input')
    if f.get('result') == 'figure_or_qualitative': flags.append('no numeric result')
    if f.get('result') == 'none':                                     # R01: listed, not an evaluated task
        return 'Not an evaluated task', None, flags
    if f.get('evidence', 'insufficient') == 'insufficient' or f.get('eval_selection') == 'not_reported':   # Q1 (R05, R11)
        return 'Unclassified (missing)', None, flags
    win = f.get('windows') or []
    ENDS = ('end', 'end_offset')
    end_window = any(a in ENDS for w in win for a in w)
    whole_stay = any(w == ('start', 'end') for w in win)
    if whole_stay: flags.append('whole stay')
    # author rule decision 2026-12-15 (after step 5): mixed only when a window of known range is not end-bounded;
    # a non-end window whose range is unknown ('unknown_windows': its indexes) gives 'mixed window (unclear)'
    unk = set(f.get('unknown_windows') or ())
    if end_window:
        other = [i for i, w in enumerate(win) if not any(a in ENDS for a in w)]
        if any(i not in unk for i in other): flags.append('mixed window')
        elif other: flags.append('mixed window (unclear)')
    if f.get('outcome_conditioned'): flags.append('outcome-conditioned')
    # Q2 (R07, R10, R11): the observed end places an evaluated record or bounds one of its windows
    if (f.get('eval_selection') in ('last_before_end', 'last_k_before_end', 'patient_last') or f.get('sampling_range') == 'end_relative'
            or f.get('outcome_conditioned') or end_window):
        return 'End-anchored', ('whole stay' if whole_stay and not any(w != ('start', 'end') for w in win) else 'end-relative'), flags
    at_start = bool(win) and all(w == ('start', 'start') for w in win)
    if f.get('eval_selection') == 'single_landmark':                 # R11: one landmark of an updating model
        return 'Start-anchored', 'start-relative', flags
    p = f.get('protocol')
    if p == 'independent_landmark':                                   # Q3 (R06, R12)
        return 'Start-anchored', ('at start' if at_start else 'start-relative'), flags
    if p in ('updating', 'sampling'):                                 # Q4 (R06, R09)
        if f.get('eval_selection') == 'coverage_not_stated': flags.append('evaluation coverage not stated')
        return 'Within-stay', ('sampled time(s)' if p == 'sampling' else 'repeated updates'), flags
    if p is None and not win:
        return 'Unclassified (missing)', None, flags
    return 'Other structure', None, flags


S, R, E, EO = 'start', 'record', 'end', 'end_offset'
TESTS = [  # (case, facts, expected design, expected flags subset)
 ('First 24 h after ICU admission', dict(evidence='explicit', protocol='independent_landmark', windows=[(S, R)]), 'Start-anchored', []),
 ('48 to 72 h after admission, independent prognostic assessment', dict(evidence='explicit', protocol='independent_landmark', windows=[(S, R)]), 'Start-anchored', []),
 ('First 24, 48 and 72 h as separate experiments (one task each)', dict(evidence='explicit', protocol='independent_landmark', windows=[(S, R)]), 'Start-anchored', []),
 ('Risk updated at 24, 48 and 72 h for the same patients', dict(evidence='explicit', protocol='updating', windows=[(S, R)], eval_selection='all'), 'Within-stay', []),
 ('Same model every hour, all hours evaluated', dict(evidence='explicit', protocol='updating', windows=[(R, R)], eval_selection='all'), 'Within-stay', []),
 ('A different model at each hour, one update protocol', dict(evidence='explicit', protocol='updating', windows=[(R, R)], eval_selection='all'), 'Within-stay', []),
 ('One random time during the stay', dict(evidence='explicit', protocol='sampling', sampling_range='whole_stay', windows=[(R, R)]), 'Within-stay', []),
 ('Several random times during the stay', dict(evidence='explicit', protocol='sampling', sampling_range='whole_stay', windows=[(R, R)]), 'Within-stay', []),
 ('Every day at 08:00', dict(evidence='explicit', protocol='updating', windows=[(R, R)], eval_selection='all'), 'Within-stay', []),
 ('Hourly model evaluated only at 24 h after admission', dict(evidence='explicit', protocol='updating', windows=[(R, R)], eval_selection='single_landmark'), 'Start-anchored', []),
 ('Hourly model evaluated only on the record before the end', dict(evidence='explicit', protocol='updating', windows=[(R, R)], eval_selection='last_before_end'), 'End-anchored', []),
 ('Hourly risk, patient-level AUROC from the maximum', dict(evidence='explicit', protocol='updating', windows=[(R, R)], eval_selection='patient_summary'), 'Within-stay', ['patient-level score summary']),
 ('Hourly model, only the last 6 h before the end evaluated', dict(evidence='explicit', protocol='updating', windows=[(R, R)], eval_selection='last_k_before_end'), 'End-anchored', []),
 ('Hourly model, the last 6 h before the end excluded', dict(evidence='explicit', protocol='updating', windows=[(R, R)], eval_selection='exclude_last_k'), 'Within-stay', ['end-based exclusion from evaluation']),
 ('Hourly records evaluated, which hours not stated', dict(evidence='structural', protocol='updating', windows=[(R, R)], eval_selection='coverage_not_stated'), 'Within-stay', ['evaluation coverage not stated']),
 ('Hourly model, unknown which records were evaluated', dict(evidence='structural', protocol='updating', windows=[(R, R)], eval_selection='not_reported'), 'Unclassified (missing)', []),
 ('Values at ICU admission only', dict(evidence='explicit', protocol='independent_landmark', windows=[(S, S)]), 'Start-anchored', []),
 ('Independent assessment on day 7 after admission', dict(evidence='explicit', protocol='independent_landmark', windows=[(S, R)]), 'Start-anchored', []),
 ('Experiment described, results not shown', dict(evidence='explicit', protocol='sampling', sampling_range='whole_stay', windows=[(R, R)], result='none'), 'Not an evaluated task', []),
 ('Evaluation shown only as a figure', dict(evidence='explicit', protocol='independent_landmark', windows=[(S, R)], result='figure_or_qualitative'), 'Start-anchored', ['no numeric result']),
 ('Whole ICU stay as a time series', dict(evidence='explicit', windows=[(S, E)]), 'End-anchored', ['whole stay']),
 ('Whole-stay mean, minimum and maximum', dict(evidence='explicit', windows=[(S, E)]), 'End-anchored', ['whole stay']),
 ('Admission to 12 h before the end', dict(evidence='explicit', windows=[(S, EO)]), 'End-anchored', []),
 ('Last 24 h before death or discharge', dict(evidence='explicit', windows=[(E, E)]), 'End-anchored', []),
 ('One random time within the last 24 h before the end', dict(evidence='explicit', protocol='sampling', sampling_range='end_relative', windows=[(R, R)]), 'End-anchored', []),
 ('First 24 h plus the last 24 h', dict(evidence='explicit', windows=[(S, R), (E, E)]), 'End-anchored', ['mixed window']),
 ('First 24 h plus the mean blood pressure of the last 24 h', dict(evidence='explicit', windows=[(S, R), (E, E)]), 'End-anchored', ['mixed window']),
 ('First 24 h plus a vector of the last value of every vital sign', dict(evidence='explicit', windows=[(S, R), (E, E)]), 'End-anchored', ['mixed window']),
 ('Record made only of the last blood pressure', dict(evidence='explicit', windows=[(E, E)]), 'End-anchored', []),
 ('First 24 h plus one last blood pressure value', dict(evidence='explicit', protocol='independent_landmark', windows=[(S, R)], appended_end_items=['last blood pressure']), 'Start-anchored', ['post-prediction input']),
 ('First 24 h plus length of stay', dict(evidence='explicit', protocol='independent_landmark', windows=[(S, R)], appended_end_items=['length of stay']), 'Start-anchored', ['post-prediction input']),
 ('First 24 h, missing values imputed from the whole stay', dict(evidence='explicit', protocol='independent_landmark', windows=[(S, R)], appended_end_items=['imputation over the whole stay']), 'Start-anchored', ['post-prediction input']),
 ('First 48 h, shorter for those who die or leave earlier', dict(evidence='explicit', protocol='independent_landmark', windows=[(S, R)], truncated_by_end=True), 'Start-anchored', ['start window truncated by the end']),
 ('Only length of stay known; other inputs not placed', dict(evidence='insufficient', end_dependent_input=True), 'Unclassified (missing)', ['end-dependent input']),
 ('"Data collected during the ICU stay" only', dict(evidence='insufficient'), 'Unclassified (missing)', []),
 ('Last blood pressure with other variables of unknown range', dict(evidence='insufficient'), 'Unclassified (missing)', []),
 ('Decedents before death, survivors at a random time', dict(evidence='explicit', windows=[(E, E)], outcome_conditioned=True), 'End-anchored', ['outcome-conditioned']),
 ('Decedents and survivors: last 24 h of their own stay', dict(evidence='explicit', windows=[(E, E)]), 'End-anchored', []),
 ('Different numbers of decedents and survivors, all first 24 h', dict(evidence='explicit', protocol='independent_landmark', windows=[(S, R)]), 'Start-anchored', []),
 ('First value within the first 24 h (rule v13 case)', dict(evidence='explicit', protocol='independent_landmark', windows=[(S, R)]), 'Start-anchored', []),
 ('Mortality task uses the first 48 h; a 400-observation limit applies to other tasks only', dict(evidence='explicit', protocol='independent_landmark', windows=[(S, R)]), 'Start-anchored', []),
 ('48 h of EHR plus a 10-s ECG segment from that window', dict(evidence='explicit', protocol='independent_landmark', windows=[(S, R)]), 'Start-anchored', []),
 ('Minimum stay 72 h; decedents before death, survivors at matched pseudo-times', dict(evidence='explicit', windows=[(E, E)], outcome_conditioned=True), 'End-anchored', ['outcome-conditioned']),
 ('One random time 0 to 1 h before death or discharge', dict(evidence='explicit', protocol='sampling', sampling_range='end_relative', windows=[(R, R)]), 'End-anchored', []),
 ('"Final available observation", range in which it was sought not stated', dict(evidence='insufficient'), 'Unclassified (missing)', []),
 ('Clinical notes over the whole admission; diagnosis codes of unknown timing', dict(evidence='explicit', windows=[(S, E)]), 'End-anchored', ['whole stay']),
 ('Total length of stay among inputs; range of the measurements not stated', dict(evidence='insufficient', end_dependent_input=True), 'Unclassified (missing)', ['end-dependent input']),
 ('Hourly risk, patient-level AUROC from the mean risk', dict(evidence='explicit', protocol='updating', windows=[(R, R)], eval_selection='patient_mean'), 'Within-stay', ['patient-level score summary']),
 ('Hourly risk, patient-level AUROC from the last risk before the end', dict(evidence='explicit', protocol='updating', windows=[(R, R)], eval_selection='patient_last'), 'End-anchored', []),
 ('Last 24 h plus a window of unknown range', dict(evidence='explicit', windows=[(R, R), (E, E)], unknown_windows=[0]), 'End-anchored', ['mixed window (unclear)']),
]


def run_tests():
    bad = []
    for case, facts, exp, fl in TESTS:
        d, sub, flags = classify(facts)
        if d != exp or not set(fl) <= set(flags): bad.append((case, d, flags, exp, fl))
        if 'Admission to 12 h' in case and 'whole stay' in flags: bad.append((case, 'whole stay flag on an end-offset history'))
    return bad


if __name__ == '__main__':
    bad = run_tests()
    for b in bad: print('FAIL', b)
    print(f'{len(TESTS) - len(bad)}/{len(TESTS)} cases pass')
    raise SystemExit(1 if bad else 0)
