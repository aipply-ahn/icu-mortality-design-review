"""Compile the source-verified corrections of the 2026-10-23 cross-check into results/derived/prompt131_review/audit_overrides.json.
Inputs: the auditors' result files (verify_result_*.json, one object per checked study-field with verdict, correct value, quote, line).
Decisions recorded here: REJECT (borderline or outside the codebook definition), category mapping, training-fit and availability codes."""
import json, re, sys, io, contextlib, collections as co
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / 'tools'))
S = Path(sys.argv[1])
R2E = json.loads((R / 'results/derived/prompt132_review/r_to_study_id.json').read_text())   # Study # -> internal id (saved from the study table; no import of the sync module)
res = []
for k in ('scaling_a', 'scaling_b', 'missing', 'metrics', 'design', 'w_missing_cohort', 'w_calib_valid',
          'w2_train_a', 'w2_train_b', 'w2_avail_a', 'w2_avail_b', 'w2_auprc_a', 'w2_auprc_b', 'w2_misc'):   # third round: the remaining weak candidates
    for r in json.load(open(S / f'verify_result_{k}.json')):
        if r['field'] == 'Scaling or coding': r['field'] = 'Scaling / coding'
        if r['field'] == 'AUPRC with the death rate': r['field'] = 'AUPRC context'
        res.append(r)
wrong = [r for r in res if r['verdict'] == 'ours wrong']
REJECT = {('Scaling / coding', 'R152'), ('Value availability', 'R77'), ('Alert evaluation', 'R54'), ('Missing values', 'R8'), ('Missing values', 'R9'), ('Validation', 'R21')} | \
         {('Calibration', s) for s in ('R65', 'R66', 'R68', 'R82', 'R100', 'R116', 'R128', 'R143', 'R156', 'R166', 'R167', 'R177')} | \
         {('Training-only fitting', 'R150')} | {('Value availability', s) for s in ('R168', 'R33', 'R180', 'R27', 'R114')} | \
         {('AUPRC context', s) for s in ('R23', 'R25', 'R52', 'R71', 'R136', 'R72', 'R106', 'R124', 'R168', 'R176', 'R154', 'R24')}   # third-round borderline calls
def tx(v): return ' '.join(v) if isinstance(v, list) else str(v)
def scal(v):
    v = tx(v); out = []
    if re.search(r'normal|standard', v, re.I): out.append('Numeric normalization')
    if re.search(r'one[- ]hot', v, re.I): out.append('Categorical one-hot / presence coding')
    if re.search(r'binn', v, re.I): out.append('Numeric discretization / severity categories')
    return out
def miss(v):
    v = tx(v); out = []
    if re.search(r'carry|forward(?!-backward linear)|hold|preceding|closest', v, re.I): out.append('Carry-forward')
    if re.search(r'mean|median|mode', v, re.I): out.append('Mean / median / group imputation')
    if re.search(r'fixed|zero|normal value|missing.? category|separate discrete|-1,?000|\bnone\b', v, re.I): out.append('Fixed value / missing category')
    if re.search(r'interpol|backward', v, re.I): out.append('Backward fill / interpolation')
    if re.search(r'learn|multiple|MICE|KNN|GAIN|\bEM\b|copula|network', v, re.I): out.append('Learned / multiple imputation')
    if re.search(r'flag|mask|indicator', v, re.I): out.append('Mask / missingness indicator')
    return out
FAM = {'R6': ['Tree / boosting / forest'], 'R85': ['Graph'], 'R91': ['Attention / transformer', 'Clinical score', 'Linear / logistic', 'Tree / boosting / forest'], 'R142': ['Recurrent'], 'R168': ['Recurrent', 'Clinical score']}
COH = {'R32': ['only admissions recorded in the MetaVision system'], 'R154': ['analysed by care unit: MICU, CCU, CVICU, SICU subsets'], 'R160': ['at least 2 visits; more than 10 visits excluded'],
       'R176': ['first ICU admission only'], 'R181': ['most recent ICU admission per patient', 'patients with missing diagnosis or procedure codes excluded'],
       'R28': ['ICU stay >= 4 h and <= 30 d', 'required measurements: MAP and PaO2 or SpO2'], 'R37': ['patients with few visits or high missing rate excluded'], 'R59': ['required vital-sign measurements'],
       'R92': ['adult patients only', 'required measurements: 20 to 100 time steps'], 'R164': ['at least two hospital admissions'], 'R166': ['ICU stay >= 24 h'], 'R167': ['ICU stay >= 24 h'],
       'R172': ['required measurements: at least 3 vitals or labs in the last 16 h']}
AGE = {'R28': 18, 'R59': 18, 'R176': 18}
ALL, PART, OUT = 'All preprocessing explicitly training-only', 'Training-only operation; full pipeline unresolved', 'Explicit operation fitted outside training'
TF = {**{s: ALL for s in ('R100', 'R129', 'R152', 'R159', 'R175', 'R182')}, **{s: PART for s in ('R24', 'R46', 'R53', 'R71', 'R130', 'R162')}, 'R169': OUT}
AV = {'R51': 'Explicit time-of-use exclusion / safeguard', 'R176': 'Explicit time-of-use exclusion / safeguard', 'R108': 'Future or record-end information; intended-use concern'}
O = co.defaultdict(lambda: {'evidence': []}); acc = co.Counter()
for r in wrong:
    f, s = r['field'], r['study']
    if (f, s) in REJECT: continue
    o = O[R2E[s]]; o['study'] = s
    if f == 'Scaling / coding': t = scal(r['correct_value']); assert t, (s, r['correct_value']); o.setdefault('add_operation_tags', []).extend(t)
    elif f == 'Missing values': t = miss(r['correct_value']); assert t, (s, r['correct_value']); o.setdefault('add_operation_tags', []).extend(t)
    elif f == 'Calibration': o['calibration'] = True
    elif f == 'AUPRC context': o['auprc_prevalence'] = True
    elif f == 'Validation': o['add_validation_routes'] = ['Other site / database'] if re.search(r'site|external|database', tx(r['correct_value']), re.I) else ['Internal']
    elif f == 'Algorithms': o['add_model_families'] = FAM[s]
    elif f == 'Databases': o['databases'] = ['MIMIC-III']
    elif f == 'Cohort restrictions':
        o['add_cohort_rules'] = COH[s]
        if s in AGE: o['lower_age_limit'] = AGE[s]
    elif f == 'Training-only fitting': o['training_fit'] = TF.get(s) or {'all': ALL, 'partial': PART, 'beyond training': OUT}[tx(r['correct_value']).strip().lower()]
    elif f == 'Value availability': o['availability'] = AV.get(s) or {'safeguard': 'Explicit time-of-use exclusion / safeguard', 'future information': 'Future or record-end information; intended-use concern'}[tx(r['correct_value']).strip().lower()]
    elif f == 'Alert evaluation': o['alarm_burden'] = True   # R169: alert volumes at four thresholds (supplement); simulation and warning time stay no
    else: continue
    acc[f] += 1; o['evidence'].append({'field': f, 'quote': r.get('quote', ''), 'line': r.get('line'), 'note': r.get('note', '')})
for s, f, extra, note in (('R129', 'Missing values', {'add_operation_tags': ['Learned / multiple imputation']}, 'MICE named in the methods (auditor side finding)'),
                          ('R37', 'Calibration', {'calibration': True}, 'calibration plot, EHM024 line 707 (auditor side finding)')):
    o = O[R2E[s]]; o['study'] = s
    for k, v in extra.items():
        if isinstance(v, list): o.setdefault(k, []).extend(v)
        else: o[k] = v
    o['evidence'].append({'field': f, 'quote': '', 'line': None, 'note': note}); acc[f + ' (side finding)'] += 1
# Additional File 1 rev02 (2026-10-23): decisions of the second reading of the borderline calls (results/derived/prompt132_review/rev02_decisions.json)
_RV = R / 'results/derived/prompt132_review/rev02_decisions.json'
for d in (json.loads(_RV.read_text())['decisions'] if _RV.exists() else []):
    o = O[R2E[d['study']]]; o['study'] = d['study']
    if 'set_restrictions' in d['set']: o.pop('remove_rule_categories', None); o.pop('add_cohort_rules', None)   # a full restriction list replaces earlier rule edits
    for t_ in d['set'].get('add_operation_tags', []):
        if t_ in o.get('remove_operation_tags', []): o['remove_operation_tags'].remove(t_)   # a later round adds back a removed tag
    for f_ in d['set'].get('add_model_families', []):   # a later round adds back a dropped family
        if f_ in o.get('drop_families', []): o['drop_families'].remove(f_)
    for f_ in d['set'].get('drop_families', []):
        if f_ in o.get('add_model_families', []): o['add_model_families'].remove(f_)
    for t_ in d['set'].get('remove_operation_tags', []):
        if t_ in o.get('add_operation_tags', []): o['add_operation_tags'].remove(t_)
    for k, v in d['set'].items():
        if isinstance(v, list) and (k.startswith('set_') or k == 'databases'): o[k] = list(v)   # a full list replaces the earlier one (later rounds win)
        elif isinstance(v, list): o.setdefault(k, []).extend(v)
        elif isinstance(v, dict): o.setdefault(k, {}).update(v)
        else: o[k] = v
    o['evidence'].append({'field': d['field'], 'quote': '', 'line': None, 'note': d.get('round', 'rev02') + ': ' + d['why'], 'rev02_evidence': d['evidence']}); acc[d['field'] + ' (' + d.get('round', 'rev02') + ')'] += 1
for o in O.values():
    if 'add_operation_tags' in o: o['add_operation_tags'] = sorted(set(o['add_operation_tags']))
    if 'remove_operation_tags' in o: o['remove_operation_tags'] = sorted(set(o['remove_operation_tags']))
(R / 'results/derived/prompt131_review').mkdir(parents=True, exist_ok=True)
json.dump({'rule': 'Only explicit statements in the source text, judged against the codebook definitions; each correction has a verbatim quote and line number. A Brier score alone is not counted as calibration.',
           'rejected': sorted(f'{f}: {s}' for f, s in REJECT), 'accepted_by_field': dict(acc), 'studies': dict(O)},
          open(R / 'results/derived/prompt131_review/audit_overrides.json', 'w'), indent=1, ensure_ascii=False)
print(dict(acc)); print('studies changed', len(O))
