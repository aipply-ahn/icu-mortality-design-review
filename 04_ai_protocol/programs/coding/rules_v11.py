"""Coding rule revision v11 (author decision 2026-12-10; author text kept as screening_ft/adjudication/versions/
프롬프트_v11_결정검토의견.txt, copy in rewrite/round11/00_strategy/). Applied to the existing coding by v11/restore_unresolved.py,
tools/paper621/post_info.py and tools/paper621/task_group.py; no study was re-coded from scratch. The original coding rule
(rules_v10.py) is kept unchanged for reproducibility; this file records the revised ANALYSIS rules.
1. Design = temporal construction of the evaluated input window. The v10 subtype end_dependent_other is withdrawn.
   Information known only at or after the end of the stay (total length of stay, discharge diagnoses, 'during the stay'
   event indicators, a value or image selected at the end, the discharge note, post-discharge information) is recorded on
   its own axis, POST-PREDICTION INPUT, as '[post-prediction input: <items>]' after the design head. A fixed admission window
   plus such items keeps its admission-anchored design (single_time_point) with the tag; it does not mean that the full
   model input was available at the prediction time. Inputs whose measured data are summarised over the stay to its end, or
   placed relative to death or discharge, are end_anchored (whole_stay / fixed_history), with the tag when such items are
   added. When no window of the measured input is stated, the task is unclassified (missing).
2. Preprocessing that may use data after the prediction time (e.g. missing values filled with whole-stay means) does not
   change the design; it is noted with the task. Unclear imputation scope is not counted as established leakage.
3. Analysis prediction task: coded tasks of a study that differ only in input variables or modalities, feature selection,
   algorithm, dataset or cohort, preprocessing or evaluation split are variants of one analysis task; different design,
   input window or prediction time, input history, or mortality outcome (event, horizon) are different analysis tasks. The
   coded task inventory is kept; the analysis-task ID links its variants.
4. A design field left unresolved by a re-review is settled per task: tasks that both blind codings and the reconciled
   coding classify alike (with no checker objection to that task) are used; the others are 'unclassified (coders differ)'."""
RULES_V11 = __doc__
