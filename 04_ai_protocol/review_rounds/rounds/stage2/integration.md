# Framework revision stage 2 (rev32, version 6.05, 2026-10-24)

Author decisions applied: D27=C, D33=B, D34=B2, D35=C, D36=B, D37=B, D38=B2 (stage 1), D39=C.

- D27: Figure 6C category renamed 'Everything since admission (ICU or hospital)'; Table 1 observed line 'since admission'.
- New extraction fields (tools/af1_extraction_fields.py, data additional_file_review/framework/):
  Tasks '6A. Later-event selections' (130 tasks), '6C. History start' (33: ICU 25, hospital 3, not stated 5), 'E. Another method: detail';
  Studies 'Another method: detail' (33 studies); AUROC_records 'Value type' (551 rows; main 1619, ablation 353, external 125, sensitivity re-run 90, other 73), 'Model composition' (R23, R31).
- Figure rows: 6A 'multiple ICU stays or transfers excluded' (D35=C); 5E 'another method' / 'of which backward fill' (D39=C).
- Evidence sheet: D34 limited cells (tools/af1_loop/build_evidence_d34.py) + D38 stage-1 element rows (142 studies x 18 elements).
- Cell changes from stage-2 adjudication (framework/stage2_adjudication.json; rounds/stage2/changes.json, verified 11/11):
  R167 IHM24 Hybrid: subgroup values 0.84/0.91/0.88 removed (G16), 0.773 removed (G2 vs 0.758);
  R183 IHM48 Attention: D21 re-runs 0.889, 0.89, 0.882, 0.882, 0.89, 0.887 added;
  R24-T01, R24-T03, R57-T01, R135-T01: 6A 'Chosen by what happened after that time' (multiple ICU stays or transfers excluded; G13/OI-667); R57-T01 Reporting A Stated.
  Text: Figure 6A rule not stated (76, 17); Figure 8 A stated 218.
- Methods: extraction-field / analysis-category mapping sentences (EN, KO). Figure 5 height limited to the page.
- Open for the author (5103 app): D40 input-processing Fully rule, D41 evaluation Fully rule, D42 database version, D43 R167 per-hospital values, D44 'primary' external evaluation, D45 D33 definition extensions.
- D38 mismatches independent of the rule (about 72 cells, 60 studies) wait for D40-D42 and are applied together.
