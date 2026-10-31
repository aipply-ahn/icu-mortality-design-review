"""v5.73 (user 2026-10-23): apply the source-verified corrections of the independent cross-check (Codex extraction leads + re-reading).

An independent extraction (paper_backup/2026-10_additional_file_1_codex_independent_check/Additional_File_1_Codex_independent_DRAFT.xlsx) located candidate passages for fields we had coded as
not stated. Every candidate was re-read in the source text against our codebook; only explicit statements were accepted, each with a
verbatim quote and line number (results/derived/prompt131_review/audit_overrides.json). This script applies them to the ledgers:
  - results/derived/prompt82_review/inputs.json            (first input of the study: missing-value and scaling tags, training fit, availability)
  - results/derived/prompt82_review/model_inputs.json      (algorithm families not coded before)
  - results/derived/prompt81_correction/continuation/source_reviews.json (cohort restriction rules)
  - results/derived/prompt86b_review/analysis/report_table.json (calibration, AUPRC with the death rate, validation route, database, age limit)
Idempotent: the first run keeps a pristine copy (*.pre_audit131.json) of the first three files and every run rebuilds them from it; the study
table is rewritten by tools/analyse_prompt86b.py on each build, so this script runs right after it.
Usage: python tools/apply_audit_overrides_131.py"""
from pathlib import Path
import json, shutil
R = Path(__file__).resolve().parents[1]
OV = json.loads((R / 'results/derived/prompt131_review/audit_overrides.json').read_text())['studies']
def pristine(p):
    q = p.with_name(p.stem + '.pre_audit131.json')
    if not q.exists(): shutil.copy2(p, q)
    return json.loads(q.read_text())

# inputs: the study's first input configuration is the one every figure reads (tools/analyse_prompt114.py, FIRST)
PI = R / 'results/derived/prompt82_review/inputs.json'; I = pristine(PI); first = {}
for x in I: first.setdefault(x['study_id'], x)
n_in = 0
for s, o in OV.items():
    x = first.get(s)
    if x is None: continue
    tags = list(x['operation_tags'])
    for t in o.get('add_operation_tags', []):
        if t not in tags: tags.append(t); n_in += 1
    for t in o.get('remove_operation_tags', []):
        if t in tags: tags.remove(t); n_in += 1
    x['operation_tags'] = tags
    for k, v in (o.get('input_set') or {}).items(): x[k] = v; n_in += 1   # AF1 review loop: form of the first input, grid width
    if o.get('training_fit'): x['training_fit'] = o['training_fit']; n_in += 1
    if o.get('availability'): x['availability'] = o['availability']; n_in += 1
PI.write_text(json.dumps(I, indent=1, ensure_ascii=False))

# model families
PM = R / 'results/derived/prompt82_review/model_inputs.json'; MI = pristine(PM); n_mi = 0
for s, o in OV.items():
    for f in o.get('add_model_families', []):
        MI.append({'study_id': s, 'model': f'audit131:{f}', 'model_family': f, 'pipeline_id': None, 'input_form': None, 'form_code': None,
                   'evaluation_indices': [], 'evidence_ids': ['audit131']}); n_mi += 1
for s, o in OV.items():   # AF1 review loop: model family reassigned or model record dropped (source re-read)
    fam_set = o.get('set_model_family') or {}; drop = set(o.get('drop_models') or []); dfam = set(o.get('drop_families') or [])
    if not (fam_set or drop or dfam): continue
    MI[:] = [m for m in MI if not (m['study_id'] == s and (m['model'] in drop or m['model_family'] in dfam))]
    for m in MI:
        if m['study_id'] == s and m['model'] in fam_set: m['model_family'] = fam_set[m['model']]; n_mi += 1
    have = {m['model'] for m in MI if m['study_id'] == s}
    for mdl, f_ in fam_set.items():   # a model that has AUROC rows but no family record yet
        if mdl not in have: MI.append({'study_id': s, 'model': mdl, 'model_family': f_, 'pipeline_id': None, 'input_form': None, 'form_code': None, 'evaluation_indices': [], 'evidence_ids': ['af1_loop']}); n_mi += 1
PM.write_text(json.dumps(MI, indent=1, ensure_ascii=False))

# cohort restriction rules
PS = R / 'results/derived/prompt81_correction/continuation/source_reviews.json'; SR = pristine(PS); n_sr = 0
bys = {x['study_id']: x for x in SR}
for s, o in OV.items():
    if 'set_restrictions' in o:   # AF1 review loop: restriction list as reported (adjudicated)
        if s not in bys: bys[s] = {'study_id': s, 'cohorts': [{}]}; SR.append(bys[s])
        cs = bys[s].setdefault('cohorts', [{}]) or [{}]
        for i_, c_ in enumerate(cs): c_['restrictions'] = list(o['set_restrictions']) if i_ == 0 else []
        bys[s]['cohorts'] = cs; n_sr += 1
    if o.get('remove_rule_categories'):   # AF1 review loop: drop the restrictions that make a cohort-rule category (same keyword rules as analyse_prompt115)
        import re as _re
        RX_ = {'one_stay': r'first\s*(qualifying\s*)?icu|first\s*admission|most\s*recent\s*(hospital/)?icu|random(ly)?\s*(chosen)?\s*(one)?\s*icu\s*admission|random\s*one\s*admission|single[- ]?stay|single\s*icu\s*per|singlehospitaladmission|no\s*multiple\s*icu\s*stays|exclude\s*(icu\s*readmission|multiple\s*icu|icu/ward\s*transfers\s*and\s*multiple)|nomultipleicustays|noicutransfers/multiple',
               'min_stay': r'(icu\s*stay|icustay|hospital\s*stay|hospitalstay|hospitali[sz]ed|^\s*stay|\bstay|los|losknown|icu|expected\s*icu|anticipated)\s*(known\s*)?(>=|>|\d)|anticipated\s*>=|admission\s*1|\d+h\s*–\s*\d+d\s*los',
               'measure': r'observ|measure|\brecords?\b|\d\s*records|note|vital(?!\s*status)|waveform|signal|cxr|x-ray|predictor|variable|available|present|missing(?!\s*(icu\s*discharge|labels))|complete|saps|apache|sofa|\bdata\b|h\s*data|series|chart|\blab\b|/lab|\bhr\b|hr/|\bbp\b|map\s*first|\bmap\b|drug|bg\s*readings|covariate|modalit',
               'icu_type': r'csru|micu|sicu|nicu|picu|stepdown|cardiac\s*icu|neuro/trauma'}
        for c_ in (bys.get(s) or {}).get('cohorts', []):
            r_ = c_.get('restrictions') or []; r_ = [r_] if isinstance(r_, str) else list(r_)
            c_['restrictions'] = [x for x in r_ if not any(_re.search(RX_[k], x, _re.I) for k in o['remove_rule_categories'] if k in RX_)]
        n_sr += 1
    rules = [] if 'set_restrictions' in o else o.get('add_cohort_rules', [])   # a full restriction list replaces the earlier added rules
    if not rules: continue
    if s not in bys: bys[s] = {'study_id': s, 'cohorts': [{}]}; SR.append(bys[s])   # studies of the update search have no source review entry
    x = bys[s]; c = (x.get('cohorts') or x.setdefault('cohorts', [{}]) or [{}])[0]
    r = c.get('restrictions') or []; r = [r] if isinstance(r, str) else list(r)
    c['restrictions'] = r + [f'[audit] {t}' for t in rules]; n_sr += len(rules)
PS.write_text(json.dumps(SR, indent=1, ensure_ascii=False))

# study table (rewritten by analyse_prompt86b.py on every build)
from study_table_overrides_132 import patch_rows
PR = R / 'results/derived/prompt86b_review/analysis/report_table.json'; RT = json.loads(PR.read_text()); n_rt = patch_rows(RT)
PR.write_text(json.dumps(RT, indent=1, ensure_ascii=False))

# AF1 review loop: reporting items verified in the source (e.g. AUROC reported)
PRP = R / 'results/derived/prompt81_correction/continuation/reporting_panel_assignments.json'; RPA = pristine(PRP)
for a_ in RPA:
    v = (OV.get(a_['study_id']) or {}).get('reporting_items', {}).get(a_['item'])
    if v is not None: a_['verified_any_use'] = v
PRP.write_text(json.dumps(RPA, indent=1, ensure_ascii=False))
# AF1 review loop (2026-10-23): task-level fields, entry rule and AUROC ledger rows (results/derived/prompt132_review/)
P132 = R / 'results/derived/prompt132_review'; n_tf = n_te = 0
TFO = json.loads((P132 / 'task_field_overlay.json').read_text()) if (P132 / 'task_field_overlay.json').exists() else {'tasks': {}, 'entry': {}}
PT = R / 'results/derived/prompt83_review/v521_tasks.json'; TK = pristine(PT)
for t in TK:
    for k, v in TFO['tasks'].get(t['adjudicated_task_id'], {}).items(): t[k] = v; n_tf += 1
# AF1 review loop, structural step (author decisions D01-D15; results/derived/prompt132_review/structural_specs.json): delete, redesign and add tasks
SPEC = json.loads((P132 / 'structural_specs.json').read_text()) if (P132 / 'structural_specs.json').exists() else None
if SPEC:
    import copy
    dele = set(SPEC['delete_tasks']); TK[:] = [t for t in TK if t['adjudicated_task_id'] not in dele]
    byid = {t['adjudicated_task_id']: t for t in TK}
    for r_ in SPEC['redesign']['tasks']:
        if r_['adjudicated_id'] in byid: byid[r_['adjudicated_id']].update(r_['fields']); n_tf += 1
    for n_ in SPEC['new_tasks']:
        if n_['new_adjudicated_id'] in byid: continue
        t_ = copy.deepcopy(byid[n_['template_task_id']]); t_.update(n_['fields']); t_['adjudicated_task_id'] = n_['new_adjudicated_id']; t_['task_key'] = n_['task_key']
        TK.append(t_); byid[t_['adjudicated_task_id']] = t_; n_tf += 1
PT.write_text(json.dumps(TK, indent=1, ensure_ascii=False))
PE = R / 'results/derived/prompt83_review/entry_v521.json'; EN = pristine(PE)
_samp = {t['adjudicated_task_id']: t['prediction_time_sampling'] for t in TK}; held = []
for r in EN['rows']:
    ov = TFO['entry'].get(r['task_id'], {})
    if False and ov.get('entry_display') == 'Outcome / death-anchored' and _samp.get(r['task_id']) != 'Outcome / record end': held.append(r['task_id']); continue   # D18=A: hold lifted (kept for reference)
    for k, v in ov.items(): r[k] = v; n_tf += 1
if held: (P132 / 'held_entry_changes.json').write_text(json.dumps(held, indent=1))
if SPEC:
    EN['rows'] = [r for r in EN['rows'] if r['task_id'] not in dele]
    ebyid = {r['task_id']: r for r in EN['rows']}
    for r_ in SPEC['redesign']['tasks']:
        if r_.get('entry') and r_['adjudicated_id'] in ebyid: ebyid[r_['adjudicated_id']].update(r_['entry'])
    for n_ in SPEC['new_tasks']:
        if n_['new_adjudicated_id'] in ebyid: continue
        e_ = copy.deepcopy(ebyid[n_['template_task_id']]); e_.update(n_.get('entry') or {}); e_['task_id'] = n_['new_adjudicated_id']; EN['rows'].append(e_); ebyid[e_['task_id']] = e_
    for t_id, ov in TFO['entry'].items():   # AF1 review loop: entry overlays of new tasks apply after the task is created
        if t_id in ebyid and t_id in {n_['new_adjudicated_id'] for n_ in SPEC['new_tasks']}:
            if False and ov.get('entry_display') == 'Outcome / death-anchored' and _samp.get(t_id) != 'Outcome / record end': continue   # D18=A: hold lifted
            ebyid[t_id].update(ov)
PE.write_text(json.dumps(EN, indent=1, ensure_ascii=False))
import csv, io
TEO = json.loads((P132 / 'typed_eval_overlay.json').read_text()) if (P132 / 'typed_eval_overlay.json').exists() else {'drop': [], 'set': {}, 'add': []}
PC = R / 'results/derived/prompt81_correction/continuation/typed_evaluations.csv'; PCQ = PC.with_name(PC.stem + '.pre_audit131.csv')
if not PCQ.exists(): shutil.copy2(PC, PCQ)
rows = list(csv.DictReader(open(PCQ))); fields = list(rows[0].keys()); out = []
for x in rows:
    if x['evaluation_unit'] in TEO['drop']: n_te += 1; continue
    if x['evaluation_unit'] in TEO['set']:
        sr = json.loads(x['semantic_record']); sr.update(TEO['set'][x['evaluation_unit']]); x['semantic_record'] = json.dumps(sr, ensure_ascii=False); n_te += 1
    out.append(x)
if SPEC:   # AUROC rows of the new tasks (cited literature values excluded, R27); R44 and R28 rows already in the ledger are moved, not added
    for n_ in SPEC['new_tasks']:
        for r_ in n_['auroc_rows']:
            if n_['study'] in ('R44',) or (n_['study'] == 'R28' and r_['family'] != 'Clinical score'): continue
            TEO['add'].append({'study_id': n_['study_id'], 'task': n_['task_key'], 'model': r_['model'], 'AUROC': r_['AUROC'], '_family': r_['family']})
    for st_, frm, to_, last in (('EHM199', '90d', '90d_discharge', 14), ('EHM204', 'hourlyIHM', 'hourlyIHM_discharge', 2)):
        idx = [i for i, a_ in enumerate(TEO['add']) if a_['study_id'] == st_ and a_['task'] == frm]
        for i in idx[-last:]: TEO['add'][i] = dict(TEO['add'][i], task=to_)
for i, a_ in enumerate(TEO['add'], 1):
    sr = {'model': a_['model'], 'task': a_['task'], 'AUROC': a_['AUROC'], 'source': 'AF1 review loop (source re-read)'}
    out.append({**{f: '' for f in fields}, 'evaluation_unit': f"AF1R:{a_['study_id']}:evaluation:{i:03d}", 'study_id': a_['study_id'], 'model': a_['model'],
                'semantic_record': json.dumps(sr, ensure_ascii=False), 'evidence_ids': '[]'}); n_te += 1
# AF1 review loop: a whole AUROC cell (study, task key, family) replaced by the adjudicated values in source order
_fam = {(m['study_id'], m['model']): m['model_family'] for m in MI}
for c_ in TEO.get('cells', []):
    out = [x for x in out if not (x['study_id'] == c_['study_id'] and json.loads(x['semantic_record']).get('task') == c_['task'] and _fam.get((x['study_id'], json.loads(x['semantic_record']).get('model'))) == c_['family'])]
    mdl = f"AF1cell:{c_['family']}"
    if (c_['study_id'], mdl) not in _fam and c_['values']:   # an emptied cell (deleted row) adds no family
        MI.append({'study_id': c_['study_id'], 'model': mdl, 'model_family': c_['family'], 'pipeline_id': None, 'input_form': None, 'form_code': None, 'evaluation_indices': [], 'evidence_ids': ['af1_loop cell']}); _fam[(c_['study_id'], mdl)] = c_['family']
    for i_, v_ in enumerate(c_['values'], 1):
        out.append({**{f: '' for f in fields}, 'evaluation_unit': f"AF1C:{c_['study_id']}:{c_['task']}:{c_['family']}:{i_:03d}", 'study_id': c_['study_id'], 'model': mdl,
                    'semantic_record': json.dumps({'model': mdl, 'task': c_['task'], 'AUROC': v_, 'source': c_.get('source', 'AF1 review loop')}, ensure_ascii=False), 'evidence_ids': '[]'}); n_te += 1
_have = {(m['study_id'], m['model']) for m in MI}
for a_ in TEO['add']:
    if a_.get('_family') and (a_['study_id'], a_['model']) not in _have:
        MI.append({'study_id': a_['study_id'], 'model': a_['model'], 'model_family': a_['_family'], 'pipeline_id': None, 'input_form': None, 'form_code': None, 'evaluation_indices': [], 'evidence_ids': ['structural step']}); _have.add((a_['study_id'], a_['model']))
PM.write_text(json.dumps(MI, indent=1, ensure_ascii=False))
with open(PC, 'w', newline='') as f_:
    w = csv.DictWriter(f_, fieldnames=fields); w.writeheader(); w.writerows(out)
print('AF1 loop: task fields', n_tf, 'AUROC ledger rows', n_te)
print('audit131 applied: input changes', n_in, 'model families', n_mi, 'cohort rules', n_sr, 'study-table changes', n_rt)
