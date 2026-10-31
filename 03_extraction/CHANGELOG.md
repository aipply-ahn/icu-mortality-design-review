# Additional File 1 revisions

## rev01 (manuscript 5.74, 2026-10-23)

Baseline after the three-round Codex cross-check. Inputs of the re-inspection: inputs_from_reviewers/claude_20261023 (253 cells) and inputs_from_reviewers/gpt_20261023 (283 cells).

## rev02 (manuscript 5.75, 2026-10-23)

Re-inspection of the Claude and GPT re-review lists: 6 source re-reading batches (per-task AUROC of shared task keys, 21 disputed cells, 19 cohort contradictions, units of 102 cohorts, 60 borderline calls). Applied: largest AUROC of 15 tasks, cohort size of 8 studies, 14 coded values; new column Largest cohort unit; codebook text for Death window and Sources disagree. 23 ambiguous items left open (open_items.json).

- File: revisions/rev02_v5.75/Additional_File_1_rev02.xlsx (SHA-256 b77bcb1b04de87ab...)
- Cells changed against rev01_v5.74: 244 (changes_vs_previous.csv)
- Open items: 23; resolved in this revision: 25; highlighted cells in the review copy: 109

## rev03 (manuscript 5.76, 2026-10-23)

Round 1 (R1-R20 plus open items): Claude and GPT reviews (294 and 303 proposals) adjudicated against the sources: 405 cells accepted, 123 rejected, 194 left open (87 rule questions). New ledger channels: task fields, entry rule, AUROC ledger rows, model families, restriction lists, validation routes, model-comparison steps. Rebuild now follows the canonical analysis order; hard-coded design totals replaced by computed ones. Text EN/KO updated (repeated 47, unclassified 31; 140 studies compared models; AUROC levels 0.030 / 0.051 / 0.064).

- File: revisions/rev03_v5.76/Additional_File_1_rev03.xlsx (SHA-256 a235a3e5c1700f35...)
- Cells changed against rev02_v5.75: 529 (changes_vs_previous.csv)
- Open items: 106; resolved in this revision: 10; highlighted cells in the review copy: 308

## rev04 (manuscript 5.77, 2026-10-23)

Round 2 (R21-R40) and the rule decisions G1-G23 for the round-1 questions: 68 rule decisions applied (structural task changes held), 120 accepted review cells (Claude 59, GPT 61). Repeated 48, unclassified 30; 143 studies compared models; AUROC levels 0.030 / 0.053 / 0.062; 1 fully specified experiment.

- File: revisions/rev04_v5.77/Additional_File_1_rev04.xlsx (SHA-256 ba70ecfd4d7d8955...)
- Cells changed against rev03_v5.76: 384 (changes_vs_previous.csv)
- Open items: 47; resolved in this revision: 93; highlighted cells in the review copy: 246

## rev05 (manuscript 5.78, 2026-10-23)

Round 3 (R41-R60): Claude 123 and GPT 306 proposals adjudicated; 164 cells applied (structural redesigns held). New rule: one ICU stay per admission is not one per patient. Model-comparison removal channel (R47, R57). AUROC levels 0.030 / 0.053 / 0.066; 144 studies compared models.

- File: revisions/rev05_v5.78/Additional_File_1_rev05.xlsx (SHA-256 c86228d338f62acf...)
- Cells changed against rev04_v5.77: 305 (changes_vs_previous.csv)
- Open items: 104; resolved in this revision: 0; highlighted cells in the review copy: 274

## rev06 (manuscript 5.79, 2026-10-23)

Round 4 (R61-R80): Claude 96 and GPT 365 proposals adjudicated; 173 cells and 30 AUROC cells applied (structural held). New: whole-cell AUROC channel, list decisions replace earlier ones, keyword false positives fixed (R69, R138, R73), text_check.py (manuscript numbers vs AF1; found the deep-learning count missed in round 3). 141 studies compared models; AUROC levels 0.030 / 0.053 / 0.065.

- File: revisions/rev06_v5.79/Additional_File_1_rev06.xlsx (SHA-256 43ec1312cf20064c...)
- Cells changed against rev05_v5.78: 339 (changes_vs_previous.csv)
- Open items: 182; resolved in this revision: 0; highlighted cells in the review copy: 302

## rev07 (manuscript 5.80, 2026-10-23)

Round 5 (R81-R100): Claude 138 and GPT 361 proposals adjudicated; 150 cells and 17 AUROC cells applied (structural held). AUROC reported now follows a printed task AUROC automatically. AUROC levels 0.030 / 0.053 / 0.066.

- File: revisions/rev07_v5.80/Additional_File_1_rev07.xlsx (SHA-256 7e334c7390eaf411...)
- Cells changed against rev06_v5.79: 263 (changes_vs_previous.csv)
- Open items: 264; resolved in this revision: 0; highlighted cells in the review copy: 334

## rev08 (manuscript 5.81, 2026-10-23)

Round 6 (R101-R120): Claude 139 and GPT 459 proposals adjudicated; 134 cells and 36 AUROC cells applied (structural held). Eight studies with printed baseline/ablation AUROCs now count as model comparisons. R84 stacking AUROCs restored as Other (task maximum 0.853). Text check extended to CIs and the external-validation split. AUROC levels 0.030 / 0.052 / 0.065.

- File: revisions/rev08_v5.81/Additional_File_1_rev08.xlsx (SHA-256 d4855aecb33e84f4...)
- Cells changed against rev07_v5.80: 290 (changes_vs_previous.csv)
- Open items: 373; resolved in this revision: 0; highlighted cells in the review copy: 384

## rev09 (manuscript 5.82, 2026-10-23)

Round 7 (R121-R140): Claude 154 and GPT 510 proposals adjudicated; 232 cells and 45 AUROC cells applied (structural held). Rules R22-R29. Author decision D01 = C recorded. Hospital-stay limits no longer count as a minimum ICU stay (classifier, rule R2); later decisions now override earlier tag and restriction edits. KO PDF built with xelatex: validation 14/14.

- File: revisions/rev09_v5.82/Additional_File_1_rev09.xlsx (SHA-256 557dacefa0d9c223...)
- Cells changed against rev08_v5.81: 315 (changes_vs_previous.csv)
- Open items: 495; resolved in this revision: 15; highlighted cells in the review copy: 432

## rev10 (manuscript 5.83, 2026-10-23)

Round 8 + structural step + author decisions D01-D17 (329 tasks; 50 end-anchored)

- File: revisions/rev10_v5.83/Additional_File_1_rev10.xlsx (SHA-256 3faa9029fbf3337a...)
- Cells changed against rev09_v5.82: 483 (changes_vs_previous.csv)
- Open items: 545; resolved in this revision: 1; highlighted cells in the review copy: 506

## rev11 (manuscript 5.84, 2026-10-23)

Round 9 + rounds 2-8 missing changes (329 tasks: 206/50/49/24)

- File: revisions/rev11_v5.84/Additional_File_1_rev11.xlsx (SHA-256 6d5f681f2e199f55...)
- Cells changed against rev10_v5.83: 291 (changes_vs_previous.csv)
- Open items: 586; resolved in this revision: 0; highlighted cells in the review copy: 546

## rev12 (manuscript 5.85, 2026-10-23)

Round 10 (R181-R183); first full pass over 183 studies complete

- File: revisions/rev12_v5.85/Additional_File_1_rev12.xlsx (SHA-256 75a4399ca81a907e...)
- Cells changed against rev11_v5.84: 20 (changes_vs_previous.csv)
- Open items: 589; resolved in this revision: 0; highlighted cells in the review copy: 548

## rev13 (manuscript 5.86, 2026-10-23)

Round 11 cleanup (changed cells + recent open items); 329 tasks 207/49/49/24

- File: revisions/rev13_v5.86/Additional_File_1_rev13.xlsx (SHA-256 60f3382b59f6bc8a...)
- Cells changed against rev12_v5.85: 112 (changes_vs_previous.csv)
- Open items: 544; resolved in this revision: 77; highlighted cells in the review copy: 545

## rev14 (manuscript 5.87, 2026-10-23)

Round 12 cleanup (rev13 changed cells + rev02-rev05 open items)

- File: revisions/rev14_v5.87/Additional_File_1_rev14.xlsx (SHA-256 5fbaa33910c93ecb...)
- Cells changed against rev13_v5.86: 23 (changes_vs_previous.csv)
- Open items: 458; resolved in this revision: 92; highlighted cells in the review copy: 498

## rev15 (manuscript 5.88, 2026-10-23)

Round 13 cleanup (rev14 changed cells + rev06-rev07 open items)

- File: revisions/rev15_v5.88/Additional_File_1_rev15.xlsx (SHA-256 5ef1fd5f87ca6a6e...)
- Cells changed against rev14_v5.87: 7 (changes_vs_previous.csv)
- Open items: 321; resolved in this revision: 139; highlighted cells in the review copy: 456

## rev16 (manuscript 5.89, 2026-10-23)

Round 14 cleanup (rev15 changed cells + rev08 open items)

- File: revisions/rev16_v5.89/Additional_File_1_rev16.xlsx (SHA-256 5019385f4f7c9c1b...)
- Cells changed against rev15_v5.88: 6 (changes_vs_previous.csv)
- Open items: 248; resolved in this revision: 74; highlighted cells in the review copy: 434

## rev17 (manuscript 5.90, 2026-10-24)

Round 15 cleanup (rev16 changed cells + rev09 open items); R70 stay scope

- File: revisions/rev17_v5.90/Additional_File_1_rev17.xlsx (SHA-256 d6da10b264ba3475...)
- Cells changed against rev16_v5.89: 8 (changes_vs_previous.csv)
- Open items: 137; resolved in this revision: 111; highlighted cells in the review copy: 402

## rev18 (manuscript 5.91, 2026-10-24)

Round 16 (rev17 changed cells + non-author open items); R96-T04 band

- File: revisions/rev18_v5.91/Additional_File_1_rev18.xlsx (SHA-256 51f1dfaa7530b3c4...)
- Cells changed against rev17_v5.90: 3 (changes_vs_previous.csv)
- Open items: 133; resolved in this revision: 4; highlighted cells in the review copy: 401

## rev19 (manuscript 5.92, 2026-10-24)

Round 17 convergence check; R5 SVM AUROC rows (per-task keys)

- File: revisions/rev19_v5.92/Additional_File_1_rev19.xlsx (SHA-256 eb2ba0bc16de2d44...)
- Cells changed against rev18_v5.91: 15 (changes_vs_previous.csv)
- Open items: 133; resolved in this revision: 1; highlighted cells in the review copy: 401

## rev20 (manuscript 5.93, 2026-10-24)

Round 18 convergence check; R35 Tree ensemble cell, R108 AUROC reported, R35-T03 J

- File: revisions/rev20_v5.93/Additional_File_1_rev20.xlsx (SHA-256 07733287e78712d4...)
- Cells changed against rev19_v5.92: 3 (changes_vs_previous.csv)
- Open items: 134; resolved in this revision: 0; highlighted cells in the review copy: 401

## rev21 (manuscript 5.94, 2026-10-24)

Round 19 convergence check; R19, R118-T01, R31-T02; OI-774 kept

- File: revisions/rev21_v5.94/Additional_File_1_rev21.xlsx (SHA-256 8c30703e158b27c3...)
- Cells changed against rev20_v5.93: 13 (changes_vs_previous.csv)
- Open items: 133; resolved in this revision: 1; highlighted cells in the review copy: 401

## rev22 (manuscript 5.95, 2026-10-24)

Round 20 convergence check; R7 AUROC conflict (G2)

- File: revisions/rev22_v5.95/Additional_File_1_rev22.xlsx (SHA-256 01308a5a9375f5e7...)
- Cells changed against rev21_v5.94: 6 (changes_vs_previous.csv)
- Open items: 134; resolved in this revision: 0; highlighted cells in the review copy: 401

## rev23 (manuscript 5.96, 2026-10-24)

Round 21 convergence check; R34 G2, R143/R145 mode imputation, R92 fit

- File: revisions/rev23_v5.96/Additional_File_1_rev23.xlsx (SHA-256 951531d6339c39c3...)
- Cells changed against rev22_v5.95: 15 (changes_vs_previous.csv)
- Open items: 134; resolved in this revision: 0; highlighted cells in the review copy: 401

## rev24 (manuscript 5.97, 2026-10-24)

Round 22 second full pass batch 1 (20 studies)

- File: revisions/rev24_v5.97/Additional_File_1_rev24.xlsx (SHA-256 92646920fc89e050...)
- Cells changed against rev23_v5.96: 28 (changes_vs_previous.csv)
- Open items: 135; resolved in this revision: 0; highlighted cells in the review copy: 406

## rev25 (manuscript 5.98, 2026-10-24)

Round 23 second pass batch 2; R31, R40, R42, R43; D31 (R45) to author

- File: revisions/rev25_v5.98/Additional_File_1_rev25.xlsx (SHA-256 81f080288f515c52...)
- Cells changed against rev24_v5.97: 17 (changes_vs_previous.csv)
- Open items: 137; resolved in this revision: 0; highlighted cells in the review copy: 408

## rev26 (manuscript 5.99, 2026-10-24)

Round 24 second pass batch 3; R66, R67, R82, R84 6A; R80 cohort; R82 G2

- File: revisions/rev26_v5.99/Additional_File_1_rev26.xlsx (SHA-256 e0865826d52089f5...)
- Cells changed against rev25_v5.98: 19 (changes_vs_previous.csv)
- Open items: 138; resolved in this revision: 0; highlighted cells in the review copy: 408

## rev27 (manuscript 6.00, 2026-10-24)

Round 25 second pass batch 4; R91/R101/R106 6A, R87, R85, R93, R67

- File: revisions/rev27_v6.00/Additional_File_1_rev27.xlsx (SHA-256 a18f20c0247ff9ca...)
- Cells changed against rev26_v5.99: 18 (changes_vs_previous.csv)
- Open items: 139; resolved in this revision: 0; highlighted cells in the review copy: 409

## rev28 (manuscript 6.01, 2026-10-24)

Round 26 second pass batch 5; R120, R128, R136, R115, R110

- File: revisions/rev28_v6.01/Additional_File_1_rev28.xlsx (SHA-256 aa2852f0982e8fdd...)
- Cells changed against rev27_v6.00: 8 (changes_vs_previous.csv)
- Open items: 142; resolved in this revision: 0; highlighted cells in the review copy: 410

## rev29 (manuscript 6.02, 2026-10-24)

Round 27 second pass batch 6; R145-T07 end-anchored split (D15), R140, R110

- File: revisions/rev29_v6.02/Additional_File_1_rev29.xlsx (SHA-256 23aa1314155721be...)
- Cells changed against rev28_v6.01: 14 (changes_vs_previous.csv)
- Open items: 143; resolved in this revision: 0; highlighted cells in the review copy: 405

## rev30 (manuscript 6.03, 2026-10-24)

Round 28 (second pass complete); Table 1 observed shares

- File: revisions/rev30_v6.03/Additional_File_1_rev30.xlsx (SHA-256 23aa1314155721be...)
- Cells changed against rev29_v6.02: 0 (changes_vs_previous.csv)
- Open items: 144; resolved in this revision: 0; highlighted cells in the review copy: 406

## rev31 (manuscript 6.04, 2026-10-24)

Author decisions D18-D31 applied (335 tasks); age detail column

- File: revisions/rev31_v6.04/Additional_File_1_rev31.xlsx (SHA-256 d4d035a0202113ca...)
- Cells changed against rev30_v6.03: 220 (changes_vs_previous.csv)
- Open items: 99; resolved in this revision: 45; highlighted cells in the review copy: 406

## rev32 (manuscript 6.05, 2026-10-24)

framework revision stage 2 (D27, D33-D39); stage-2 adjudication changes

- File: revisions/rev32_v6.05/Additional_File_1_rev32.xlsx (SHA-256 5cfecf5543f9b007...)
- Cells changed against rev31_v6.04: 879 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev33 (manuscript 6.05, 2026-10-24)

specification judgements under D40-D42 (verified); JAMIA version

- File: revisions/rev33_v6.05/Additional_File_1_rev33.xlsx (SHA-256 7759fc18492e4329...)
- Cells changed against rev32_v6.05: 67 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev34 (manuscript 6.06, 2026-10-24)

D46-D48; figure palette A; Table 1 portrait

- File: revisions/rev34_v6.06/Additional_File_1_rev34.xlsx (SHA-256 aa1cd6caed59e4b9...)
- Cells changed against rev33_v6.05: 9 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev35 (manuscript 6.06, 2026-10-24)

folder restructure; JAMIA style, KO translation, cover letter; abstract 0.051

- File: revisions/rev35_v6.06/Additional_File_1_rev35.xlsx (SHA-256 3a63a82bccd70a88...)
- Cells changed against rev34_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev36 (manuscript 6.06, 2026-10-24)

prompt130 JAMIA final edit: reporting values, intro, AF1 numbering

- File: revisions/rev36_v6.06/Additional_File_1_rev36.xlsx (SHA-256 c465cd1afbd20420...)
- Cells changed against rev35_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev37 (manuscript 6.06, 2026-10-24)

prompt131: number audit fixes, longitudinal introduction

- File: revisions/rev37_v6.06/Additional_File_1_rev37.xlsx (SHA-256 c127efd5c7ba8744...)
- Cells changed against rev36_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev38 (manuscript 6.06, 2026-10-24)

lower age limit corrections (R50, R78, R116, R163, R167)

- File: revisions/rev38_v6.06/Additional_File_1_rev38.xlsx (SHA-256 dc4c418a39115f6e...)
- Cells changed against rev37_v6.06: 7 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev39 (manuscript 6.06, 2026-10-24)

prompt132: Table 1 most-common choices; longitudinal introduction

- File: revisions/rev39_v6.06/Additional_File_1_rev39.xlsx (SHA-256 1c78f2dca1906766...)
- Cells changed against rev38_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev40 (manuscript 6.06, 2026-10-24)

Table 1: exact hours in the most-common rows

- File: revisions/rev40_v6.06/Additional_File_1_rev40.xlsx (SHA-256 98799f6867f20553...)
- Cells changed against rev39_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev41 (manuscript 6.06, 2026-10-24)

prompt133: Table 1 without report column; intro split

- File: revisions/rev41_v6.06/Additional_File_1_rev41.xlsx (SHA-256 2b6463e8a57c8218...)
- Cells changed against rev40_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev42 (manuscript 6.06, 2026-10-24)

Figure 1: home / hospital admission / ICU admission labels

- File: revisions/rev42_v6.06/Additional_File_1_rev42.xlsx (SHA-256 d6c6c81fdf9987d1...)
- Cells changed against rev41_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev43 (manuscript 6.06, 2026-10-24)

Figure 1: ICU discharge (by death) label

- File: revisions/rev43_v6.06/Additional_File_1_rev43.xlsx (SHA-256 4d33ea391147d0ee...)
- Cells changed against rev42_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev44 (manuscript 6.06, 2026-10-24)

Figures 3, 4, 6 legibility

- File: revisions/rev44_v6.06/Additional_File_1_rev44.xlsx (SHA-256 d8c827346ecea96a...)
- Cells changed against rev43_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev45 (manuscript 6.06, 2026-10-24)

reader-facing labels in Figures 2, 4, 5, 6

- File: revisions/rev45_v6.06/Additional_File_1_rev45.xlsx (SHA-256 d9ae69b44691e058...)
- Cells changed against rev44_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev46 (manuscript 6.06, 2026-10-24)

reader review: high-priority figure fixes

- File: revisions/rev46_v6.06/Additional_File_1_rev46.xlsx (SHA-256 20f843aa7fdc775c...)
- Cells changed against rev45_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev47 (manuscript 6.06, 2026-10-24)

prompt134: new introduction

- File: revisions/rev47_v6.06/Additional_File_1_rev47.xlsx (SHA-256 b6184ff5105b5f21...)
- Cells changed against rev46_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev48 (manuscript 6.06, 2026-10-25)

PRISMA reports -> grouped -> studies

- File: revisions/rev48_v6.06/Additional_File_1_rev48.xlsx (SHA-256 04edfa7aec0173b1...)
- Cells changed against rev47_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev49 (manuscript 6.06, 2026-10-25)

Table 2 case studies; future work

- File: revisions/rev49_v6.06/Additional_File_1_rev49.xlsx (SHA-256 58cf94fea6b55355...)
- Cells changed against rev48_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev50 (manuscript 6.06, 2026-10-25)

end-anchored 0 h terminal signals

- File: revisions/rev50_v6.06/Additional_File_1_rev50.xlsx (SHA-256 5d1140e0710a273c...)
- Cells changed against rev49_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev51 (manuscript 6.06, 2026-10-25)

calendar-time anchor for end-anchored records

- File: revisions/rev51_v6.06/Additional_File_1_rev51.xlsx (SHA-256 992e62cd4121da55...)
- Cells changed against rev50_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev52 (manuscript 6.06, 2026-10-28)

cite Lee 2024; MIMIC time-of-day check

- File: revisions/rev52_v6.06/Additional_File_1_rev52.xlsx (SHA-256 992e62cd4121da55...)
- Cells changed against rev51_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev53 (manuscript 6.06, 2026-10-28)

time-of-day bias: S3, Table 1, Discussion

- File: revisions/rev53_v6.06/Additional_File_1_rev53.xlsx (SHA-256 99923cd5c4848c85...)
- Cells changed against rev52_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433

## rev54 (manuscript 6.06, 2026-10-28)

time bias main figure; Fig 3 to supplement

- File: revisions/rev54_v6.06/Additional_File_1_rev54.xlsx (SHA-256 7a827b373875269d...)
- Cells changed against rev53_v6.06: 0 (changes_vs_previous.csv)
- Open items: 100; resolved in this revision: 0; highlighted cells in the review copy: 433
