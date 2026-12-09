"""Round 11 item 5 (author decision 2026-12-10, 프롬프트_v11_결정검토의견.txt): the ten design fields that the v10 re-review left
unresolved kept the earlier coding for the whole study. They are now settled per task.
- A task is restored when both blind codings and the reconciled coding give it the same design (head and subtype) and no
  checker objection concerns that task's design; the reconciled value is used. Where the author decision of round 11 settles
  the disagreement by rule (item 2: whole-stay imputation does not change the design), the rule is applied and noted.
- Tasks whose design the coders still give differently are coded 'unclassified (coders differ: <A> vs <B>)'.
- Task-name mismatches of the mechanical inventory check are resolved by matching the blind units to the reconciled units
  (listed per study below); input-set variants that a checker wanted split (FT0279 complete text, FT0398 metadata variants,
  FT0830 in-hospital principal+comorbidity) follow round 11 item 3: kept as coded tasks, grouped later into analysis tasks.
- End-anchored tasks restored with an end_dependent_other subtype, or with a subtype disagreement (FT0830), go to the
  round-11 post-prediction check (post_info.py), which decides the input-window design.
No new AI call. Every decision below was checked by reading the blind codings, the reconciled coding and the checker notes in
runs/v2/structure_v10.jsonl. Backup: runs/v2/final_items_before_v11.jsonl.
Usage: python -I v11/restore_unresolved.py [--apply]"""
import json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R2 = os.path.join(HERE, 'runs/v2')
sys.path.insert(0, HERE)
import analysis_export as AE
ST10 = {json.loads(l)['paper_id']: json.loads(l) for l in open(os.path.join(R2, 'structure_v10.jsonl')) if json.loads(l)['item'] == 'task.design'}


def P(f, i): return ST10[f]['proposed']['values'][i]['value']


IMP = ("; preprocessing note: missing vital values were filled with the patient's stay mean (P0014; 'entire ICU stay', P0028); "
       "whether the reduced frames used whole-stay means is not stated (round 11 item 2: imputation does not change the design)")
CD = 'unclassified (coders differ: {})'
# study -> list of (unit, value, why)
DEC = {
 'FT0048': [
  ('in-hospital mortality, entire ICU stay', P('FT0048', 0), 'both blinds + reconciled: whole_stay; checker agrees'),
  *[(u, P('FT0048', i) + IMP, 'Claude blind + reconciled single_time_point; Codex blind/checker end_dependent_other only through stay-mean imputation -> round 11 item 2')
    for i, u in ((1, 'in-hospital mortality, first 4 hours'), (2, 'in-hospital mortality, first 24 hours'), (3, 'in-hospital mortality, first 72 hours'), (4, 'in-hospital mortality, first 1 week'))]],
 'FT0279': [
  *[(ST10['FT0279']['proposed']['values'][i]['unit'], P('FT0279', i), 'both blinds + reconciled: single_time_point') for i in range(8)],
  ('in-hospital mortality, first 48 h, time-series + all clinical notes, complete text (chunked)',
   'single_time_point (explicit): first-48-hour time series with the entire text of all clinical notes in the first 48 h, "segmenting them into chunks and taking the average" (P0026, P0022)',
   'both checkers: separate complete-text input; same 48-h window'),
 ],
 'FT0398': [
  *[(ST10['FT0398']['proposed']['values'][i]['unit'], P('FT0398', i), 'both blinds + reconciled: fixed_history before discharge') for i in (21, 22, 23)],
  *[(ST10['FT0398']['proposed']['values'][i]['unit'], P('FT0398', i), 'both blinds + reconciled: end_anchored through the discharge note -> post_info.py') for i in (2, 4, 5, 6, 9, 11, 12, 13)],
  *[(ST10['FT0398']['proposed']['values'][i]['unit'], CD.format("end_anchored, last observation at discharge (Claude blind) vs unclassified, reference point of the 'final available observation' not stated (Codex blind, reconciled)"),
     'MIMIC-IV final timepoint without the note: blinds differ') for i in (0, 1, 3, 7, 8, 10)],
  *[(ST10['FT0398']['proposed']['values'][i]['unit'], P('FT0398', i), 'both blinds + reconciled: unclassified (missing)') for i in range(14, 21)],
 ],
 'FT0510': [
  ('ICU mortality, RDW and other covariates | Model A (MixRFb)', P('FT0510', 0), 'both blinds + reconciled: repeated; checkers agree'),
  ('ICU mortality, RDW and other covariates | Model C (Classical RF)', CD.format('repeated, same daily records as Model A (Claude blind, checker) vs unclassified, construction of the classical-RF input not stated (Codex blind, reconciled)'), 'blinds differ'),
  ('ICU mortality, SAPS', P('FT0510', 2), 'both blinds + reconciled: unclassified (missing)'),
  ('ICU mortality, age alone', CD.format('repeated, daily records (Claude blind) vs unclassified, placement of the age-only input not stated (Codex blind, reconciled)'), 'blinds differ'),
  ('ICU mortality, RDW alone', CD.format('repeated, daily records (Claude blind) vs unclassified, placement of the RDW-only input not stated (Codex blind, reconciled)'), 'blinds differ'),
  ('ICU mortality, age, gender, days in ICU, and RDW | RNN', P('FT0510', 5), 'both blinds + reconciled: unclassified (missing)'),
  ('ICU mortality, input unspecified | simple mixed model', CD.format('repeated, daily records (Claude blind) vs unclassified, input construction not stated (Codex blind, reconciled)'), 'blinds differ'),
 ],
 'FT0623': [
  ('in-hospital mortality, first 48 h of ICU data | all models | MIMIC-III, MIMIC-IV', P('FT0623', 0).split(': ', 1)[1], 'both blinds + reconciled: single_time_point; rejected only by the name check'),
  ('COVID-19 mortality | all models | CDSL', CD.format("single_time_point, 'first 48 h of ICU data' (Codex blind) vs unclassified, CDSL input placement not stated (Claude blind, reconciled)"), 'blinds differ'),
 ],
 'FT0631': [
  ('in-hospital mortality, ICU admission data | GBM | all datasets', CD.format('single_time_point, inputs placed at ICU admission (Claude blind, reconciled) vs unclassified, window of the complete input (SAPS3adj, ICU weight) not stated (Codex blind, both checkers)'), 'blinds differ'),
 ],
 'FT0638': [
  ('24-h in-hospital mortality prediction', CD.format("single_time_point, 'once per ICU stay (i.e., at 24h ... into the stay)' (Claude blind, reconciled) vs repeated, 'one prediction will be made each hour' (Codex blind)"), 'blinds differ'),
  ('48-h in-hospital mortality prediction', CD.format("single_time_point, 'once per ICU stay (i.e., at ... 48h into the stay)' (Claude blind, reconciled) vs repeated, 'one prediction will be made each hour' (Codex blind)"), 'blinds differ'),
 ],
 'FT0688': [
  *[(ST10['FT0688']['proposed']['values'][i]['unit'], P('FT0688', i), 'both blinds + reconciled: whole_stay (Claude blind as one task with the complete set); checkers agree') for i in (0, 1, 2)],
  *[(ST10['FT0688']['proposed']['values'][i]['unit'], P('FT0688', i), 'Codex blind + reconciled: unclassified (missing); Claude blind did not split') for i in (3, 4)],
 ],
 'FT0830': [
  *[(ST10['FT0830']['proposed']['values'][i]['unit'], P('FT0830', i), 'both blinds + reconciled: single_time_point') for i in (0, 1, 2)],
  *[(ST10['FT0830']['proposed']['values'][i]['unit'], P('FT0830', i), 'both blinds + reconciled: end_anchored (subtype differs) -> post_info.py') for i in (3, 4, 5, 8, 9, 10, 11, 12)],
  *[(ST10['FT0830']['proposed']['values'][i]['unit'], CD.format('unclassified, timing of the principal diagnoses not stated (Claude blind) vs end_anchored whole_stay through the Elixhauser categories (Codex blind, reconciled)'), 'blinds differ') for i in (6, 7)],
  ('in-hospital mortality, principal and comorbidity diagnosis categories', CD.format('unclassified, timing of the principal diagnoses not stated (Claude blind) vs end_anchored whole_stay through the Elixhauser categories (Codex blind)'), 'task added by the checker; blinds differ'),
  *[(ST10['FT0830']['proposed']['values'][i]['unit'], CD.format('end_anchored, diagnoses during the hospital admission (Claude blind) vs unclassified, collection period of the MMI diagnoses not stated (Codex blind, reconciled)'), 'blinds differ') for i in (13, 14, 15)],
  *[(ST10['FT0830']['proposed']['values'][i]['unit'], P('FT0830', i), 'both blinds + reconciled: unclassified (missing)') for i in range(16, 25)],
 ],
 'FT0898': [
  ('W24 tasks: exp 1-16 x {O, BOW, W2V, O+BOW, O+W2V}', CD.format('single_time_point, window from ICU admission implied (Claude blind) vs unclassified, placement of the 24-hour window not stated (Codex blind, reconciled)'), 'blinds differ'),
  ('W48 tasks: exp 17-23 x {O, BOW, W2V, O+BOW, O+W2V}', CD.format('single_time_point, window from ICU admission implied (Claude blind) vs unclassified, placement of the 48-hour window not stated (Codex blind, reconciled)'), 'blinds differ'),
  ('Wall tasks: exp 24-29 x {O, O+BOW, O+W2V}', P('FT0898', 2), 'both blinds + reconciled: whole_stay'),
  ('Wall tasks: exp 24-29 x {BOW, W2V}', 'end_anchored [whole_stay; end: hospital stay] (explicit): "all data for the entire hospitalization time" (P0049), the observation period of the all-data experiments, which P0050 and P0056 link to all five feature combinations including the note-only inputs',
   'both blinds + checker: whole_stay; reconciled left the note span open'),
 ],
}
FLAGS = ('v6_flag', 'design_flag', 'v9_flag', 'v10_flag')


def main(apply):
    rows = [json.loads(l) for l in open(os.path.join(R2, 'final_items.jsonl'))]; n = 0
    for r in rows:
        if r['item'] != 'task.design' or r['paper_id'] not in DEC: continue
        f = r['paper_id']; vals = [dict(unit=u, value=v, kind='judged') for u, v, _ in DEC[f]]
        est = [v for v in vals if AE.task_class('task.design', v) == 'established']
        old = r['final']; ev = sorted(set((old or {}).get('evidence_ids') or []) | set(ST10[f]['proposed'].get('evidence_ids') or []))
        r['final_before_v11'] = old
        r['final'] = dict(item='task.design', status='reported' if len(est) == len(vals) else 'unclear', values=vals, evidence_ids=ev,
                          rationale='Round 11 item 5: settled per task. ' + ' | '.join(f'{u}: {w}' for u, _, w in DEC[f]),
                          inconsistency='none', inconsistency_note='')
        r['v11_cleared'] = {k: r.pop(k) for k in FLAGS + ('analysis_status',) if k in r}
        r['v11'] = 'restored_per_task'; n += 1
        print(f, 'tasks', len(vals), 'classified', len(est), 'coders differ', sum('coders differ' in v['value'] for v in vals))
    assert n == len(DEC), n
    if apply:
        bk = os.path.join(R2, 'final_items_before_v11.jsonl')
        if not os.path.exists(bk): os.replace(os.path.join(R2, 'final_items.jsonl'), bk)
        with open(os.path.join(R2, 'final_items.jsonl'), 'w') as fo:
            for r in rows: fo.write(json.dumps(r, ensure_ascii=False) + '\n')
        print('applied')


if __name__ == '__main__':
    main('--apply' in sys.argv)
