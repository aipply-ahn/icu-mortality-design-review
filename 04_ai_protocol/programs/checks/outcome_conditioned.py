"""Outcome-conditioned record selection among the end-anchored studies (v13 review, 2026-12-01, item 1).
A study has it when the records of patients who died are placed by their death (a set time before death) while the records
of survivors are placed by another rule (ICU admission, a random time, a pseudo-reference point). The input time is then
chosen with the outcome, which a prospective prediction cannot do.

No new AI run (the review asked for candidates from the existing evidence, then a source check of the candidates only):
1. candidates = end-anchored studies whose evaluation or training answer in end_record_check.json is not
   'single record before the end' / 'only records before the end' (13 of 34), plus any study whose quotes mention a
   survivor-specific placement (regular expression below; adds none);
2. each candidate's two coder quotes were read; a study is counted when both coders' quotes describe a different placement
   rule for decedents and survivors, and the quoted passage is found in the study's transcribed report (checked here);
3. evaluation and training are judged separately; in numbers621 the category takes priority over coders differ and over count and
   placement, so every end-anchored study has exactly one evaluation-record and at most one training-record category.
Output: paper/src/generated621/outcome_conditioned.json
Usage: CODING_ITEMS=v2 python -I outcome_conditioned.py"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numbers621 as M
sys.path.insert(0, M.CV)
import coding_render as CR

ER = json.load(open(os.path.join(M.OUTD, 'end_record_check.json')))
RX = re.compile(r'(surviv|alive|negative|control)[^.;]{0,80}(admission|random|first \d+|pseudo)|(admission|random|first \d+)[^.;]{0,80}(surviv|alive|negative)', re.I)

# decisions after reading both coders' quotes; each passage must occur in the transcribed report
DEC = {
    'FT0151': dict(evaluation=True, training=True, decedents='12 h window ending 1, 2, 4 or 8 h before death',
                   survivors='12 h window at a random time in the admission', passages=['at random for each patient', 'TP hours before the onset', 'Mortality is defined as the patient', 'Death during ICU stay'],
                   note='v14 review: the report predicts nine conditions; mortality (death in the ICU, 213 of 1,137 admissions, own AUROC in Tables 3-4) is one of them, and the '
                        'same sampling rule (positive: window TP h before onset = death; negative: random window) applies to it (P0015, P0026, T02, T03)'),
    'FT0180': dict(evaluation=True, training=True, decedents='late deaths: 24 h window starting 3, 7 or 14 days before death',
                   survivors='first 24 h after admission (also early deaths)', passages=['always the first 24 h after admission', 'their time of death was set as the end time']),
    'FT0242': dict(evaluation=True, training=True, note='survivors\' reference times matched to the decedents\' distribution of time since admission (a design that reduces, but does not remove, outcome-dependent placement)', decedents='window ending immediately before death',
                   survivors='pseudo-reference point sampled from the decedents’ end-point distribution, not discharge',
                   passages=['pseudo-reference point rather than the discharge time', 'ended immediately before this point']),
    'FT0513': dict(evaluation=True, training=True, decedents='48 h window ending a random offset before death',
                   survivors='first 48 h after ICU admission', passages=['within 48 h after admission to the ICU is used as a negative sample', 'death time']),
    'FT1266': dict(evaluation=True, training=False, decedents='window ending 0, 4, 8, 16 or 24 h before death (evaluation only)',
                   survivors='random window in the stay; training used a random window for every patient',
                   passages=['random time window during their ICU stay was used', 'before mortality']),
}
NOT = {'FT0116': 'decedents and survivors both placed within the hour before death or discharge (evaluation); training random for all',
       'FT0154': 'both placed before death or discharge', 'FT0379': 'both placed before the end',
       'FT0398': 'both placed before the end', 'FT0636': 'both placed before death or discharge', 'FT0667': 'both placed before death or discharge',
       'FT1151': 'evaluation at the last step for all; training every step for all',
       # v9 (2026-12-02): FT0365 is no longer end-anchored after the v9 re-review; FT0647 became a candidate (coders differ on
       # the evaluation count) and is not counted: decedents and survivors both enter with their full history to the end of the stay
       'FT0647': 'full history up to death or discharge for every patient (evaluation and training)'}


def main():
    clean = lambda r: r['evaluation']['agree'] and r['evaluation']['cats'] == ['single_record_placed_before_end'] and r['training']['agree'] and r['training']['cats'] == ['only_records_placed_before_end']
    quotes = lambda r: ' '.join(r[p][w]['quote'] for p in ('evaluation', 'training') for w in ('claude', 'codex'))
    cand = sorted(f for f, r in ER.items() if not clean(r) or RX.search(quotes(r)))
    assert set(cand) == set(DEC) | set(NOT), sorted(set(cand) ^ (set(DEC) | set(NOT)))
    for f, d in DEC.items():
        t = re.sub(r'\s+', ' ', CR.render(f))
        d['passages_found'] = all(p in t for p in d['passages']); assert d['passages_found'], f
    out = dict(n_end_anchored=len(ER), candidates=cand, n_candidates=len(cand), studies=DEC, not_counted=NOT,
               evaluation=sorted(f for f, d in DEC.items() if d['evaluation']), training=sorted(f for f, d in DEC.items() if d['training']))
    json.dump(out, open(os.path.join(M.OUTD, 'outcome_conditioned.json'), 'w'), indent=1, ensure_ascii=False)
    print('candidates', len(cand), '| evaluation', out['evaluation'], '| training', out['training'])


if __name__ == '__main__':
    main()
