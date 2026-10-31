# Prompt 130: JAMIA final edit (rev36, 2026-10-24)
- Verified and fixed stale reporting values in all four manuscripts (main, main_ko, JAMIA EN/KO): history 84%, death 76%, EHR form 93%,
  validation 93%, inclusion 65%, prediction time 70% (were 87/78/96/97/67/73: text_check divided by a hard-coded 324 tasks; now the computed total);
  every preprocessing step training-only 17 (was 14); same-database level 2 0.042 (was 0.041). New text checks cover these in all four files.
- Additional File 1: tools/af1_jamia_numbering.py renumbers figure/section references in Columns, Reproduce and PRISMA_flow to the JAMIA layout;
  Reproduce study-level counts recomputed (144/23/17/10/2; 1; 6, 5, 3); Scope row describes the Evidence sheet.
- Figures: removed cross-references inside figures ("questions of Figure 6", "Figure 2C").
- JAMIA Background and Significance rewritten around earlier reviews (Yang 2022 JAMIA added, Pungitore 2023, Carrasco-Ribelles 2023) and the
  gap (prediction-record generation and evaluation-record selection); Discussion: reusable pipeline paragraph, reference designs stated as proposals;
  interpretive sentences removed from Results. Same changes in the Korean translation.
- Not changed (author decision needed): Table 1 Observed lines (the author asked for them; reviewer suggests removing), phone number, code release.
