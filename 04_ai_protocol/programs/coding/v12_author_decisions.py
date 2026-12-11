"""Round 12b (2026-12-12, 프롬프트_v12b_28편저자판정의견.txt): author decisions on the counterexample audit conflicts, made from
the report text (no new AI call). Criterion: the evaluated model's complete input list is identified, and the placement of
its inputs together with the single application of the model establishes one admission-anchored input window
(structural); a few dated variables alone are not enough. Decisions for all 28 cases are recorded in
paper/src/generated621/unclassified_audit_decisions.json; the three classified studies are rewritten here.
Usage: python -I v12/author_decisions.py [--apply]"""
import json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R2 = os.path.join(HERE, 'runs/v2')
DEC = {
 'FT0161': ('in-hospital mortality (death before hospital discharge) | classification tree',
            'single_time_point (structural): one tree applied once per ICU admission, whose splits are GCS, admission type, "urine production over the first 24 hours", '
            '"Mech. ventilation at 24 h after admission", lowest bicarbonate, urea, lowest systolic blood pressure and lowest pH (F01-B2..B21, P0010, P0022); the data are those '
            'recorded "to calculate the Glasgow Coma Scale (GCS), APACHE II, SAPS II, and MPM II scores" (P0009), i.e. admission and first-24-h values; no updating during the stay '
            '(round 12 author decision)', ['P0009', 'P0010', 'P0012', 'P0022', 'F01']),
 'FT0839': ('hospital mortality in ICU patients aged 80years and older',
            'single_time_point (structural): temporal validation of the same TM80+ tree, applied once per admission (P0023, P0024); its leaves use GCS, admission type, '
            '"24h urine production", urea, bicarbonate, systolic blood pressure and "mechanical ventilation 24 h after adm" (P0022, T03), recorded in the NICE registry (P0023); '
            'no updating during the stay (round 12 author decision)', ['P0022', 'P0023', 'P0024', 'T03']),
 'FT0631': ('in-hospital mortality, ICU admission data | GBM | all datasets',
            'single_time_point (structural): every GBM input is a baseline or ICU-admission variable: age, CCI, performance status, previous steroid use, BMI (first weight), '
            '"LOS before ICU admission", "temperature at ICU admission", sepsis "present or absent at the time of ICU admission", and SAPS3adj, the SAPS3 admission score after removing '
            'the points for comorbidities, age, LOS before ICU admission and temperature at ICU admission (P0011-P0013, P0017); the model is fitted once (round 12 author decision)',
            ['P0011', 'P0012', 'P0013', 'P0017']),
}
KEEP = {  # the other 25: kept without a classified task, with the reason
 'FT0962': 'complete input list (80 features) not given; only the top features are dated (first 24 h or first hour)',
 'FT1113': 'complete input list (77 columns) not given; only the top features are dated (first 24 h, APACHE)',
 'FT0460': 'eligibility confirmed earlier (mixed surgical ICU cohort); window of the averaged preoperative records not stated, and inputs such as ARDS complications are undated',
 'FT0183': "prediction timing described ('within the first 24 hours of ICU stay') but the evaluated input construction not established",
 'FT1019': "prediction timing described ('after the first 24 hours') but the evaluated input construction not established",
 'FT1156': 'the report says records contain the first 48 h (P0012) and more than 48 h (P0050); the input window of the evaluated LSTM is not established',
}


def main(apply):
    rows = [json.loads(l) for l in open(os.path.join(R2, 'final_items.jsonl'))]; n = 0
    for r in rows:
        if r['item'] != 'task.design' or r['paper_id'] not in DEC: continue
        u, v, ev = DEC[r['paper_id']]; old = r['final']
        r['v12b_author'] = dict(old=old)
        r['final'] = dict(item='task.design', status='reported', values=[dict(unit=u, value=v, kind='judged')], evidence_ids=sorted(set((old or {}).get('evidence_ids') or []) | set(ev)),
                          rationale='Round 12 author decision after the counterexample audit (conflicting checks).', inconsistency='none', inconsistency_note='')
        n += 1
    assert n == 3
    if apply:
        with open(os.path.join(R2, 'final_items.jsonl'), 'w') as fo:
            for r in rows: fo.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('rewritten', n, 'apply' if apply else 'dry')


if __name__ == '__main__':
    main('--apply' in sys.argv)
