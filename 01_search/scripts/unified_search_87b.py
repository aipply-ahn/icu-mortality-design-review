"""Prompt87b / v5.27: one search, one flow. Combines the logged flow of the 12-14 September 2026 runs
(results/derived/prompt84_review/search_reconciliation_counts.json, full deduplication) with the 397 records first found on
25 September 2026 (results/derived/prompt85_review/search_rerun/summary.json) and their screening ledger
(results/derived/prompt86b_review/screening/). Per-database counts of the new records are the records unique within each
database, from the logged source combinations; records found by more than one database are cross-database duplicates.
Full-text exclusion reasons of the new records are mapped onto the original categories (MAP). Writes
results/derived/prompt87b_review/unified_flow.json. Usage: python tools/unified_search_87b.py
v5.28 (prompt88): the flow is also split into the two PRISMA 2020 columns. The logged duplicate count includes the 5 citation
records already in the database records, so database-only duplicates = duplicates - 5 and the 3 new citation records go through
their own sought/assessed/included boxes (their fate is read from the included-report list).
v5.30 (prompt90): one-column PRISMA. The full-text exclusions are regrouped per record in eligibility order (population, data and
design, outcome, publication type) from the two exclusion ledgers (READER_FT); the record coded "insufficient information" and the
record coded "no primary prognostic model" are assigned to the criterion their ledger finding names. The 14 reports not retrieved
are identified from the ledgers (NOT_RETRIEVED). Title/abstract exclusion reasons were not kept per record for the 12-14 September
records, so no category counts are given for that step (TA_BASIS).
v5.32 (prompt92): eligibility consistency check (results/derived/prompt92_review/eligibility/readjudication_92.json, READJ).
Alshwaheen et al. 2020 (ETM018), included until v5.31, predicts only a composite of sudden ICU transfer or death and is excluded at
full text (no eligible mortality outcome), as Heo et al. 2026; Huang et al. 2024 moves from the outcome to the longitudinal-data
criterion (post-discharge death is eligible); the three one-record cohort sub-reasons are shown as 'other ineligible population'.
"""
from pathlib import Path
import json, csv, re
import collections as co
R = Path(__file__).resolve().parents[1]
O84 = R / 'results/derived/prompt84_review'; SR = R / 'results/derived/prompt85_review/search_rerun'; SCR = R / 'results/derived/prompt86b_review/screening'
OUT = R / 'results/derived/prompt87b_review'
DB_OF = {'EPMC_A': 'Europe PMC', 'EPMC_B': 'Europe PMC', 'PubMed_initial': 'PubMed', 'OpenAlex': 'OpenAlex', 'PubMed_supplementary_no_limit': 'PubMed supplementary'}
# ledger reason codes -> original full-text categories (E1 and E6: no ICU patient-time construction with longitudinal data)
MAP = {'E1': 'No eligible mortality experiment', 'E6': 'No eligible mortality experiment', 'E4': 'Ineligible mortality outcome or task',
       'E7': 'Ineligible publication type', 'E5': 'No primary prognostic model', 'E2': 'Selected clinical subcohort',
       'EI': 'Insufficient information to confirm eligibility'}

def read(p): return json.loads(Path(p).read_text())
READJ = read(R / 'results/derived/prompt92_review/eligibility/readjudication_92.json')['decisions']
NEW_EXC = {d['id']: d['after']['code'] for d in READJ if d['before']['decision'].startswith('INCLUDE') and d['after']['decision'] == 'EXCLUDE'}
CODE_OVERRIDE = {d['id']: d['after']['code'] for d in READJ if d['after']['decision'] == 'EXCLUDE'}

# v5.30: reader-facing full-text exclusion criteria in eligibility order; each record is assigned from its ledger code and finding
FT_ORDER = [('population', 'Cohort not a general or mixed adult ICU cohort'), ('data', 'No within-stay longitudinal data used by the model'),
            ('outcome', 'No eligible mortality outcome'), ('publication', 'Not peer-reviewed original research')]
FT_SUB = {'SELECTED_CLINICAL_SUBCOHORT': ('population', 'selected disease or procedure cohort'),
          'NO_ELIGIBLE_PATIENT_TIME_CONSTRUCTION': ('data', None), 'TASK_NOT_MORTALITY': ('outcome', None), 'SURROGATE_TASK_NO_DIRECT_MORTALITY_MODEL': ('outcome', None),
          'OUTCOME_OUTSIDE_SCOPE': ('outcome', None), 'COMPOSITE_OUTCOME_NOT_SEPARABLE': ('outcome', None), 'OUTCOME_NOT_DIRECTLY_MORTALITY': ('outcome', None),
          'INELIGIBLE_PUBLICATION_TYPE': ('publication', None),   # OUTCOME_OUTSIDE_SCOPE no longer used (v5.32: Huang et al. 2024 -> longitudinal data)
          # ETM080 (coded no primary prognostic model): its only model example is a neonatal cohort (ledger finding)
          'NO_PRIMARY_PROGNOSTIC_MODEL': ('population', 'neonatal cohort'),
          'E1': ('population', 'hospital admissions, not ICU stays'), 'E6': ('data', None), 'E4': ('outcome', None), 'E7': ('publication', None),
          # RR0204 (coded insufficient information): records sampled from all of MIMIC-III, no age limit or cohort stated
          'EI': ('population', 'sample includes neonatal ICU records')}
OTHER_POP = 'other ineligible population'   # v5.32: the one-record cohort sub-reasons are grouped (details in Supplementary Table S4)
def reader_fulltext():
    E = [r for r in csv.DictReader(open(R / 'results/derived/dataset_construction_taxonomy_v1_2/excluded_40_fulltext_readjudication.csv')) if r['revised_decision'] == 'EXCLUDE']
    N = [r for r in csv.DictReader(open(R / 'results/derived/prompt86b_review/screening/screening_ledger.csv')) if r['ft_decision'] == 'EXCLUDE']
    recs = [(r['study_id'], CODE_OVERRIDE.get(r['study_id'], r['revised_reason'])) for r in E] + [(r['id'], CODE_OVERRIDE.get(r['id'], r['ft_reason_code'])) for r in N]
    recs += [(rid, code) for rid, code in NEW_EXC.items()]
    cats = {k: [] for k, _ in FT_ORDER}
    for rid, code in recs: c, sub = FT_SUB[code]; cats[c].append((rid, sub))
    grp = lambda sb: sb if sb == 'selected disease or procedure cohort' else OTHER_POP
    out = [{'key': k, 'label': lab, 'n': len(cats[k]), 'sub': dict(co.Counter(grp(sb) for _, sb in cats[k] if sb)),
            'sub_detail': dict(co.Counter(sb for _, sb in cats[k] if sb)), 'records': [r for r, _ in cats[k]]} for k, lab in FT_ORDER]
    return out, len(recs)
def _included_reports():
    """v5.47: the included reports of the PRISMA flow (185): the live list plus the two conference papers that
    tools/merge_conference_107.py grouped with their journal versions (kept in the file's meta)."""
    j = read(O84 / 'included_reports.json'); return j['reports'] + j['meta'].get('grouped_reports_prompt107', [])
def not_retrieved_records():
    """The 14 reports sought but not retrieved: 8 of the 217 sought in the 12-14 September flow (neither included nor excluded at full
    text) and 6 of the 25 September records; for every one the ledger records that no full text could be obtained."""
    M = list(csv.DictReader(open(R / 'results/derived/temporal_mortality_candidate_manifest.csv')))
    INC = _included_reports()
    norm = lambda x: re.sub(r'[^a-z0-9]', '', (x or '').lower())
    keys = {norm(str(r.get(k))) for r in INC for k in ('doi', 'pmid', 'title') if r.get(k)} | {str(r.get('legacy_study_id')) for r in INC}
    exc = {r['study_id'] for r in csv.DictReader(open(R / 'results/derived/dataset_construction_taxonomy_v1_2/excluded_40_fulltext_readjudication.csv')) if r['revised_decision'] == 'EXCLUDE'} | set(NEW_EXC)
    old = [x for x in M if x['study_id'] not in exc and not (x['study_id'] in keys or norm(x['doi']) in keys or norm(x['title']) in keys)]
    assert all(x['pdf_available'] == 'No' for x in old), [x['study_id'] for x in old]
    ids = set(read(SCR / 'screening_summary.json')['not_retrieved_ids']); new = [r for r in csv.DictReader(open(SCR / 'screening_ledger.csv')) if r['id'] in ids]; assert len(new) == len(ids)
    return [{'id': x['study_id'], 'note': x['reviewer_note']} for x in old] + [{'id': r['id'], 'note': r['fulltext_source']} for r in new]
TA_BASIS = 'not a mortality-prediction study from longitudinal records in a general or mixed adult ICU cohort'


def flow():
    S = read(O84 / 'search_reconciliation_counts.json'); FD = S['full_registry_dedup_alternative']
    RS = read(SR / 'summary.json'); U = read(SCR / 'screening_summary.json')
    combos = RS['new_unique_by_source_combination']; n_new = RS['overall_new_unique_after_cross_source_dedup']
    assert sum(combos.values()) == n_new == U['n_records']
    new_db = {k: 0 for k in S['databases']}
    for key, n in combos.items():
        for db in {DB_OF[s] for s in key.split('+')}: new_db[db] += n
    dbs = {k: S['databases'][k] + new_db[k] for k in S['databases']}
    db_total = sum(dbs.values()); cross_dup_new = sum(new_db.values()) - n_new
    dup = FD['duplicates'] + cross_dup_new
    scr = db_total + S['citation'] - dup
    ta_exc = (FD['screened'] - S['sought']) + U['ta_excluded']
    sought = S['sought'] + U['ft_sought']; nr = S['not_retrieved'] + U['ft_not_retrieved']; assessed = S['assessed'] + U['ft_assessed']
    reasons = dict(S['fulltext_exclusions'])
    for code, n in U['ft_excluded_by_reason'].items(): reasons[MAP[code]] = reasons.get(MAP[code], 0) + n
    # v5.32: Huang et al. 2024 moves from the outcome to the data criterion; newly excluded reports are added under their criterion
    reasons['Ineligible mortality outcome or task'] -= 1; reasons['No eligible mortality experiment'] += 1
    for code in NEW_EXC.values():
        assert code == 'COMPOSITE_OUTCOME_NOT_SEPARABLE'; reasons['Ineligible mortality outcome or task'] += 1
    reasons = dict(sorted(reasons.items(), key=lambda kv: (kv[0] == MAP['EI'], -kv[1], kv[0])))
    ft_exc = sum(reasons.values()); inc = assessed - ft_exc
    assert U['ft_uncertain'] == 0 and inc == S['included'] + U['included'] - len(NEW_EXC)
    checks = {'screened': scr == FD['screened'] + n_new, 'identified_minus_duplicates': db_total + S['citation'] - dup == scr,
              'screened_minus_excluded': scr - ta_exc == sought, 'sought_minus_not_retrieved': sought - nr == assessed,
              'assessed_minus_excluded': assessed - ft_exc == inc, 'included_185': inc == 185}
    assert all(checks.values()), checks
    # PRISMA 2020 two-column split (v5.28)
    RC = read(O84 / 'search_reconciliation.json'); loc = RC['deduplication']['citation_5']['locator']
    already = set(re.search(r'5 True: ([^)]*)\)', loc).group(1).split(', ')); assert len(already) == S['citation_dup'] == 5
    CIT = [r for r in csv.DictReader(open(R / 'results/derived/search_completeness_extension_candidates.csv')) if r['status'] == 'ABSENT_BACKWARD_CITATION']
    assert len(CIT) == S['citation']
    key = lambda r: {x.lower() for x in (r['pmid'], r['doi']) if x}
    new_cit = [r for r in CIT if not key(r) & {a.lower() for a in already}]; assert len(new_cit) == S['citation'] - S['citation_dup']
    INC = _included_reports(); inc_keys = {str(x).lower() for r in INC for x in (r.get('doi'), r.get('pmid')) if x}
    cit_inc = [r for r in new_cit if key(r) & inc_keys]
    cit = {'identified': S['citation'], 'already_in_database_records': S['citation_dup'], 'sought': len(new_cit), 'not_retrieved': 0,
           'assessed': len(new_cit), 'excluded': len(new_cit) - len(cit_inc), 'included': len(cit_inc),
           'records': [r['doi'] or ('PMID ' + r['pmid']) for r in new_cit]}
    db = {'identified': db_total, 'duplicates': dup - S['citation_dup'], 'screened': scr - len(new_cit), 'excluded_ta': ta_exc,
          'sought': sought - cit['sought'], 'not_retrieved': nr - cit['not_retrieved'], 'assessed': assessed - cit['assessed'],
          'excluded_ft': ft_exc - cit['excluded'], 'included': inc - cit['included']}
    two = {'database_column': db, 'other_methods_column': cit,
           'checks': {'db_identified_minus_duplicates': db['identified'] - db['duplicates'] == db['screened'], 'db_screened_minus_excluded': db['screened'] - db['excluded_ta'] == db['sought'],
                      'db_sought_minus_not_retrieved': db['sought'] - db['not_retrieved'] == db['assessed'], 'db_assessed_minus_excluded': db['assessed'] - db['excluded_ft'] == db['included'],
                      'cit_sought': cit['identified'] - cit['already_in_database_records'] == cit['sought'], 'cit_assessed': cit['sought'] - cit['not_retrieved'] == cit['assessed'],
                      'cit_included': cit['assessed'] - cit['excluded'] == cit['included'], 'total_included': db['included'] + cit['included'] == inc}}
    assert all(two['checks'].values()), two['checks']
    FTR, nft = reader_fulltext(); assert nft == ft_exc == sum(c['n'] for c in FTR), (nft, ft_exc)
    NRR = not_retrieved_records(); assert len(NRR) == nr, (len(NRR), nr)
    one = {'identified': db_total + S['citation'], 'duplicates': dup, 'screened': scr, 'excluded_ta': ta_exc, 'sought': sought, 'not_retrieved': nr,
           'assessed': assessed, 'excluded_ft': ft_exc, 'included': inc, 'citation_new': cit['sought'],
           'checks': {'identified_minus_duplicates': db_total + S['citation'] - dup == scr, 'screened_minus_excluded': scr - ta_exc == sought,
                      'sought_minus_not_retrieved': sought - nr == assessed, 'assessed_minus_excluded': assessed - ft_exc == inc}}
    assert all(one['checks'].values()), one
    return {'prisma_one_column': one, 'fulltext_exclusions_reader': FTR, 'not_retrieved_records': NRR, 'ta_exclusion_basis': TA_BASIS,
            'prisma_columns': two, 'last_search_date': '25 September 2026', 'last_search_utc': RS['execution']['search_end_utc'],
            'databases': dbs, 'database_total': db_total, 'citation': S['citation'], 'citation_dup': S['citation_dup'],
            'duplicates': dup, 'screened': scr, 'excluded_ta': ta_exc, 'sought': sought, 'not_retrieved': nr, 'assessed': assessed,
            'fulltext_exclusions': reasons, 'excluded_ft': ft_exc, 'included': inc, 'with_task': S['with_task'] + U['included'] - len(NEW_EXC),
            'readjudication_v5_32': {'newly_excluded': NEW_EXC, 'reason_changed': {'ETM092': 'outcome -> longitudinal data', 'RR0204': 'wording: sample includes neonatal ICU records'}},
            'checks': checks,
            'provenance': {'runs': {'12-14 September 2026': {'databases': S['databases'], 'duplicates_full_dedup': FD['duplicates'], 'screened': FD['screened'],
                                                             'excluded_ta': FD['screened'] - S['sought'], 'sought': S['sought'], 'not_retrieved': S['not_retrieved'],
                                                             'assessed': S['assessed'], 'fulltext_exclusions': S['fulltext_exclusions'], 'included': S['included']},
                                    '25 September 2026': {'new_records_per_database_unique_within_database': new_db, 'cross_database_duplicates': cross_dup_new,
                                                          'new_records': n_new, 'screening': {k: U[k] for k in ('ta_excluded', 'ft_sought', 'ft_not_retrieved', 'ft_assessed', 'ft_excluded', 'ft_excluded_by_reason', 'included')}}},
                           'reason_map': MAP, 'note_9_records': RS['new_unique_whose_native_id_was_in_2026_09_12_raw_result_sets']['n'],
                           'sources': ['results/derived/prompt84_review/search_reconciliation_counts.json', 'results/derived/prompt85_review/search_rerun/summary.json',
                                       'results/derived/prompt86b_review/screening/screening_summary.json']}}

if __name__ == '__main__':
    F = flow(); OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'unified_flow.json').write_text(json.dumps(F, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in F.items() if k != 'provenance'}, indent=1, ensure_ascii=False))
