# Eligibility definition v2.1 (fixed 2026-11-09): v2.0 text unchanged + refinement rules

This file is the single source of the eligibility criteria.
- The screening prompts include its text unchanged.
- The Methods summarises it.
- The author applies it when adjudicating.

The criteria follow the PICOTS framework that CHARMS recommends for systematic reviews of prediction models. A criterion on study type is added.

## Review question
How are prediction experiments designed and reported in studies that use machine learning to predict death in general or mixed adult ICU cohorts from structured, event- and observation-based electronic health record (EHR) data?

## Criteria (PICOTS)

**P – Population**
- Patients in general or mixed adult ICU cohorts.
- Adults are defined by any of the following:
  - the source database's adult definition (lower age limit 14 to 18 years);
  - a stated age limit;
  - a stated adult care unit.
- Also eligible:
  - broad unit types, such as medical, surgical or mixed ICUs;
  - general cohorts in which subgroups are also analysed;
  - cohorts that mix adults and children.

**I – Index model**
- A model that predicts death for individual patients, developed or evaluated in the study.
- At least one model must be developed with a machine-learning method. This includes:
  - supervised learners, such as tree ensembles, neural networks, support vector machines and k-nearest neighbours;
  - learned representations that feed a regression, such as latent-state models, topic models and embeddings.
- Input data:
  - The model input must include structured, patient-level EHR data representing clinical events or observations recorded in relation to ICU care: vital signs, laboratory measurements, medication administrations, procedures, diagnoses, admissions, transfers and other structured clinical records.
  - These data may be represented as admission-time measurements, summaries over a defined observation window, or longitudinal sequences of events and observations. The temporal representation is characterised during data extraction; it is not an eligibility restriction.
  - Studies combining structured EHR data with other modalities (physiological waveforms, clinical text, medical images) are eligible, provided that structured event or observation data are used as model inputs for the mortality prediction.
  - Studies whose inputs are only physiological waveforms, unstructured clinical text, medical images, or a combination of these without structured event or observation data, are not eligible. A value recorded in the EHR from a monitor (for example heart rate) is structured data; the raw waveform is not.
  - Using the EHR only to identify patients or outcomes does not count: the structured data must be model inputs.

**C – Comparator**
- No comparator is required.

**O – Outcome**
- Death, survival or time to death, over any horizon.
- Decompensation, defined as death within the next 24 hours, is eligible.
- A composite outcome is eligible only when either:
  - every component is death; or
  - results for death alone are reported.

**T – Timing**
- Any prediction time and any prediction horizon.

**S – Setting**
- The intensive care unit.

**Study type**
- Peer-reviewed original research reports:
  - journal articles;
  - full papers in conference proceedings.
- Studies whose main contribution is a method, such as a new metric, calibration method or architecture, are eligible when they perform and report an ICU mortality prediction task that meets the criteria above.
- Short papers, brief reports and research letters are eligible like any other original report. Neither page count nor the absence of an abstract is a reason for exclusion. Book chapters are eligible when they report original analyses, as papers in conference proceedings published as book series do.
- The study must report results of the mortality prediction (for example discrimination, calibration or other performance results). Reporting a particular metric is not required. Missing details on data splitting, validation, tuning or evaluation are not reasons for exclusion; they are coded as not reported.
- Abstract-only presentations are not eligible, even when they report results. This includes meeting abstracts, poster summaries and extended abstracts submitted as abstracts.
- Reports must be written in English. The language is that of the report itself, not of its abstract: the full text when it was obtained, otherwise the language recorded by Crossref or PubMed, shown on the report's page, or evident from the script of its title. This is checked before full-text assessment; it is not judged by the screening models.
- There is no limit on date.

## Exclusion reasons (one code per excluded record)
| Code | Meaning |
|---|---|
| NOT_ORIGINAL | Review, systematic review, meta-analysis, editorial, letter or comment without original results, protocol, erratum, retraction, or a narrative or textbook book chapter |
| NOT_PEER_REVIEWED | Preprint, thesis or dissertation, or abstract-only presentation (meeting abstract, poster summary, extended abstract) |
| PAEDIATRIC | Paediatric or neonatal patients only |
| SINGLE_CONDITION | Cohort restricted to one disease or condition (for example sepsis, AKI, COVID-19, stroke, cardiac arrest), one procedure (for example cardiac surgery) or one specialty unit (for example cardiac, neurological or burn ICU) |
| NOT_ICU | Patients are not ICU patients (for example emergency department, general wards or outpatients only) |
| NOT_PATIENT_EHR | Model inputs include no structured patient-level ICU EHR event or observation data (for example claims only, aggregate statistics, research assays only, or only waveforms, images or clinical text) |
| NO_DEATH_OUTCOME | No death, survival or time-to-death outcome is predicted (for example length of stay, readmission or sepsis onset only) |
| NOT_ML | The only models are conventional regression on hand-specified variables, or existing severity scores (for example SOFA, APACHE or SAPS) |
| NOT_PREDICTION | Association, causal or descriptive analysis with no individual risk prediction, or a model proposal or study plan without prediction results |

## Decision rules

**Title/abstract**
- **Full text needed.** The record may meet all criteria. This includes every record where the title and abstract are not enough to decide.
- **Exclude.** The title or abstract clearly shows that at least one criterion fails. Record the exclusion code and quote the text that shows the failure.
- A record goes to full-text assessment if either model still classifies it as "full text needed" after at most three consensus rounds.
- Screening uses the title and the abstract. For a work without an abstract (for example a short paper or a letter), the opening of its text is used in place of the abstract.
- Records for which neither an abstract nor any text could be obtained are judged on the title alone. They are excluded only if the title clearly shows that a criterion fails, with the corresponding exclusion code. Otherwise they are recorded as SCREENING_INFORMATION_UNAVAILABLE. This is a status, not an exclusion reason: such records are counted separately from ineligible records and are not sent to full-text assessment.

**Full text**
- **Include.** Every criterion is met.
- **Exclude.** At least one criterion fails. Give one exclusion code and quote the evidence, with its page or section.
- **Uncertain.** The report does not allow a decision.
- Disagreements and "uncertain" decisions go through at most three consensus rounds. Reports still unresolved after that are adjudicated by the author.

**Reports that cannot be located**
- A report without full text is set aside as inaccessible before full-text assessment when no page of the report itself can be found: no DOI landing page, no publisher, repository, proceedings or PubMed Central page, and none found by a title search. An entry in a bibliographic index such as PubMed does not by itself count as a page of the report.

**Information the report does not give (full text)**
- Population: when the report states no age limit, no adult definition of its source database and no adult care unit, the cohort is eligible unless the report shows that it is paediatric or neonatal only (PAEDIATRIC).
- Input: when the report does not describe the inputs in detail, patient-level ICU EHR data used as model inputs are taken to be structured unless the report shows that only waveforms, images or clinical text were used.
- Otherwise, details the report does not give are not by themselves a reason for "uncertain": decide each criterion from what the report shows. "Uncertain" is kept for a report whose text does not allow a decision on a criterion, for example when the relevant part of the text is missing or unreadable.

## Version history
- v2.0 (2026-11-07): used for the whole selection from title/abstract screening onwards. Compared with v1.x:
  - input data: structured event- and observation-based ICU EHR data must be among the model inputs; admission-time, window-summary and longitudinal representations are all eligible; studies using only waveforms, clinical text or images are not;
  - the rules for information a report does not give, the English-language requirement and the handling of reports that cannot be located are part of the definition from the start.
- v1.0–v1.4 (2026-11-03 to 2026-11-07): earlier versions used in a first screening run that was superseded; kept outside the repository.

## Refinement rules (added after round 1 of full-text assessment) — v2.1, fixed 2026-11-09 (= draft 11)

These rules were written after round 1 of full-text assessment (v2.0), from the borderline reports met in that round.
The criteria above are unchanged. The rules state how the criteria are applied; they add no exclusion code. Rules R-S1
to R-S4, R-I0 and R-I3 make the setting, timing and input criteria stricter than their v2.0 reading (v2.0 allowed any
prediction time; R-S1 requires an ICU mortality prediction experiment and excludes prediction begun at or after ICU discharge) and are reported as a refinement
made after round 1, not as part of the original definition.

Scope as refined by the author: studies that predict, at ICU admission or during the ICU stay (before ICU discharge)
and from the data available up to that time, whether an ICU patient will die (future risk); in cohorts defined by ICU admission, not
broad hospital-admission cohorts; using structured EHR data, mainly time-stamped structured clinical records, as the
main model input. Some hospitals or datasets record only monitor heart-rate signals or charting text without
structured records; studies based on such data are not within scope.

The rules must be applied from the report's methods (cohort construction, tables and variables used, prediction time,
results), not from words in the title, abstract, keywords or database name.

### Setting: an ICU mortality prediction experiment
- R-S1. ICU mortality prediction experiment. The study must actually conduct a machine-learning experiment that
  predicts death for patients of an ICU-defined cohort from structured clinical records of their ICU care, and report
  mortality-specific prediction results. Judge this from the cohort construction, the inputs and when they were
  recorded, the observation window, the death label and the results; not from the words "ICU" or "mortality
  prediction" in the title or introduction. Mortality prediction need not be the article's main stated aim: studies of
  feature selection, laboratory-test importance, missing-data handling, representation learning, explainability or
  other methodological questions are eligible when such an experiment is conducted. Neither prospective deployment nor
  a stated early-warning application is required.
- R-S1a. Prediction time not reported. An explicitly stated prediction time is not required when the task is otherwise
  established (for example an ICU-stay cohort with first-24-h or first-48-h data, PhysioNet 2012, eICU stays). Neither
  "uncertain" nor exclusion follows from the missing time; it is coded as not reported during data extraction.
- R-S1b. Use of later information. When the task is established but the analysis uses observations from after the
  stated or intended prediction time (for example data up to ICU discharge or death, or whole-stay summaries), the
  study is eligible. This is coded during data extraction as a temporal design limitation.
- R-S1c. End-anchored sampling. Studies that build their prediction samples by anchoring observation windows to ICU
  discharge or death (for example the 48 h before discharge or death) are eligible when the models use structured
  clinical EHR observations recorded during ICU care to predict death. End-anchored sampling is a characteristic of
  the evaluation design, not evidence that prediction was made at or after ICU discharge: the time at which the
  predictors are observed is distinguished from the reference event used to select the windows. Outcome-dependent
  window selection, the availability of predictors at the simulated prediction time and how well the sampled windows
  represent routine ICU monitoring are coded during data extraction.
- R-S1d. What is not an ICU mortality prediction experiment. Not eligible:
  - comparisons of variables between survivors and non-survivors, or association analyses, without an individual
    mortality prediction model (NOT_PREDICTION);
  - classification of outcomes of completed general hospital episodes, or from finalized discharge, administrative or
    billing records (NOT_ICU when the cohort or task is not ICU-defined; NOT_PATIENT_EHR when the inputs are only such
    codes, R-I3);
  - analyses that the report itself presents only as retrospective outcome association (for example a regression of
    death on whole-trajectory summaries offered as validation of a representation), with no mortality prediction model
    evaluated as such.
  An ICU-defined cohort whose models classify death from structured clinical records of the ICU stay is eligible even
  when the records cover the whole stay or end at death or discharge (R-S1b, R-S1c); the timing is coded during data
  extraction. The input source is judged separately under R-I6.
- R-S1e. Prediction after ICU care. Prediction begun at ICU discharge or after it (post-ICU, ward or post-discharge risk
  assessment, ICU readmission risk at discharge) is not eligible, even when every patient was in the ICU: NOT_ICU.
- R-S1f. Outcome period. The prediction time and the period in which death is ascertained are judged separately. Death
  may be ascertained after ICU discharge: ICU mortality, in-hospital mortality (including deaths on the ward after ICU
  discharge) and mortality over a stated horizon (for example 30 or 90 days) are all eligible.
- R-S1g. Retrospective studies are eligible; prospective or real-time deployment is not required.
- R-S1h. Hospital-admission windows. When the cohort is defined by ICU admission and the task predicts death during ICU
  care, an observation window counted from hospital admission (for example the first 48 h of the hospital stay) does
  not by itself exclude the study; the anchor is coded during data extraction. Do not assume that hospital and ICU
  admission coincide; the report must show the ICU-defined cohort and the ICU-care task.
- Meaning of NOT_ICU under these rules: either the patients are not ICU patients, or the report does not establish an
  ICU-care prediction task. The reviewer's reason must say which of the two applies.
- R-S2. Mortality prediction in a general hospital-admission cohort is NOT_ICU, even when some or all patients received
  ICU care, unless results for an ICU-defined cohort are reported separately.
- R-S3. Using a database that contains ICU data (for example MIMIC-III or MIMIC-IV) does not by itself establish an ICU
  prediction setting. A cohort of hospital admissions from such a database without an ICU-anchored prediction task is
  NOT_ICU. The word "ICU" in the title or text does not by itself establish it either.
- R-S4. Predicting death at a later hospital admission from earlier admissions (visit-to-visit prediction) is NOT_ICU
  unless the prediction is anchored to an ICU stay.

### Input: structured clinical records available during care
- R-I0. Structured clinical records (R-I1, R-I2) must be a substantive input of the mortality model. Not sufficient:
  demographics alone (age, sex, ethnicity) or administrative fields (admission type, insurance, discharge disposition,
  length of stay) added to another model; structured data used only to select the cohort or to define the outcome.
  Studies combining substantive structured clinical records with waveforms, text or images remain eligible.
- R-I0a. Excluded as NOT_PATIENT_EHR: models using only device signals (monitor heart-rate streams, ECG or other
  waveforms, or features derived from them such as heart-rate variability), only charting or clinical text, only
  images, or a combination of these, with no substantive structured clinical records.
- R-I0b. The representation of the structured records is not restricted: values at ICU admission, summaries over an
  observation window (for example first-24-h minimum, maximum and mean in a tree ensemble) and longitudinal sequences
  are all eligible; the representation is coded during data extraction.
- R-I1. Eligible inputs are structured clinical records made during care: vital signs, laboratory measurements,
  medication administrations, procedures, treatments and other interventions, and diagnoses or problems recorded
  during the stay. A model using only vital signs and laboratory values charted in the EHR (time-stamped records, for example
  MIMIC CHARTEVENTS and LABEVENTS) is eligible; a device signal that is not charted is not (R-I0a).
- R-I2. Codes recorded during the ICU stay and linked to it (for example eICU diagnosis and treatment entries linked to
  the unit stay) are eligible structured clinical records.
- R-I3. Codes are judged by when and where they are generated, not by their name.
  - Eligible: diagnoses or problems, medications, procedures and other coded events documented during clinical care and
    linked to the ICU prediction setting (for example entries made during the ICU stay).
  - Not eligible by themselves: hospital-discharge diagnosis or procedure codes, diagnosis-related groups (DRG) and
    billing or claims records that are generated or finalized after the clinical prediction time.
  - A study whose only clinical inputs are such retrospective discharge or billing codes is NOT_PATIENT_EHR, even in an
    ICU-defined cohort.
  - When eligible structured clinical records are combined with information not available at the prediction time, the
    study is eligible; potential temporal leakage is coded during data extraction (R-T1).
- R-I4. Time-stamped laboratory observations, test-order events and abnormal-result flags recorded during clinical care
  (for example tests ordered in the first 24 h of the ICU stay) are eligible structured records. Summaries derived
  retrospectively from a whole hospital admission do not by themselves establish an ICU-anchored prediction setting or
  show that the information was available at the stated prediction time.
- R-I5. Clinical text is not structured data; a model using codes (R-I3) and clinical text only is not eligible.
- R-I6. Structured ICU clinical data and source. Eligible when the ML mortality models use substantive patient-level
  structured clinical observations or events recorded in relation to ICU care: routinely recorded vital signs,
  laboratory measurements, medications, procedures, treatments, clinical diagnoses and other structured clinical
  information, as admission-time values, summaries over observation windows (for example worst values in the first
  24 h) or longitudinal records.
  - Eligible sources include established public ICU databases (for example MIMIC, eICU-CRD, HiRID, AmsterdamUMCdb,
    WiDS/GOSSIS, PhysioNet challenge data), institution-specific hospital clinical data sets, multicentre ICU data sets
    and clinical registries (for example NICE, ICNARC, ANZICS APD, JIPAD). Neither a named EHR system nor a well-known
    public database is required when the report shows that the models use structured clinical information recorded
    during ICU care. Variables of a severity-score data set (for example the APACHE or SAPS physiological and
    laboratory values) are such structured clinical information.
  - Not eligible (NOT_PATIENT_EHR) when, without substantive structured clinical observations or events, the inputs are
    only: unstructured clinical text or language-model representations of it; physiological waveforms or features
    derived from them; medical images; existing severity scores or their predicted probabilities (for example an
    APACHE score or SAPS probability as the input, as distinct from the variables that make up the score);
    administrative claims or finalized discharge records (R-I3); or measurements and forms collected only for research
    (for example study-specific biomarker assays, research case-report forms on adverse events).
  - When the report says only that ICU patient data were used and the model inputs cannot be identified at all, the
    input default of the decision rules applies.
  - The data source type, data set name, single- or multicentre origin, representation, modality and how fully the
    source is described are coded during data extraction, not used for exclusion.

### Timing of information
- R-T1. Information not available at the stated prediction time (temporal leakage) is not by itself a reason for
  exclusion when an eligible ICU-anchored task is established; it is coded during data extraction.

### Population
- R-P0. Direction of the cohort, not an age number. PAEDIATRIC applies when the cohort is directed at the younger end
  of life: neonates, infants, children and adolescents, typically patients of paediatric care (a children's hospital;
  paediatric, neonatal or paediatric cardiac ICUs), whatever the stated upper age (for example up to 21 years). A
  cohort directed at adults (young, middle-aged and older adults; an adult ICU), including one whose lower age limit
  admits some older adolescents (for example 15 or 16 years, as in some database adult definitions), is eligible, as in
  the criteria above. Decide from the care setting and the population the study is directed at.
  Rationale: prediction studies in neonates, infants, children and adolescents form a separate field, because illness,
  physiology and outcomes differ at the younger end of life, whereas adult ICU cohorts increasingly carry age-related
  chronic disease; the review follows that division.
  (Added 2026-11-09 by the author at adjudication, for 10.1145/2808719.2808759; no included report has a cohort
  directed at paediatric care.)
- R-P2. A cohort restricted by a monitoring device (for example patients with an arterial line) is not a cohort defined
  by one treatment (R-P1); the restriction is coded during data extraction.
- R-P1. A cohort defined by one treatment (for example insulin therapy, or withdrawal of life support in potential
  organ donors) is SINGLE_CONDITION, like a cohort defined by one disease or procedure.

### Index model
- R-M0. At least one data-driven machine-learning mortality model must be developed or evaluated: tree-based learners
  and ensembles (for example random forest, gradient boosting such as XGBoost, LightGBM, CatBoost), support vector
  machines, nearest-neighbour methods, neural networks and deep-learning architectures, or learned representations
  (latent states, topic models, embeddings, learned temporal patterns) used for the mortality prediction.
- R-M1. Not eligible (NOT_ML): studies limited to conventional regression-based prognostic modelling, including
  standard logistic or Cox regression, stepwise variable selection, penalized regression alone (for example LASSO,
  ridge, elastic net), linear or quadratic discriminant analysis (LDA/QDA, including Gaussian linear or quadratic Bayes
  classifiers) whether alone or within such model building, or traditional clinical risk-score development; and
  studies that only validate existing scores (APACHE, SAPS, SOFA). These are operational boundaries of this review,
  not statements that these methods are never machine learning; naive Bayes and the other learners in R-M0 are
  included by the same operational choice.
- R-M1a. An ML model that appears only as a comparator in a statistical study counts when it is actually developed or
  evaluated for mortality prediction and its mortality results are reported; naming it without results does not.
- R-M2. Clinical scores may be comparators or inputs of an eligible ML model. Eligibility depends on the modelling
  method, not on whether the output is shown as a risk score or whether the model is called interpretable or a black
  box.

### Outcome
- R-O2. Death combined with terminal discharge (for example discharge to hospice for end-of-life care) used as the
  operational death outcome is eligible; the outcome definition is coded during data extraction.
- R-O1. A composite deterioration outcome (for example ventilation, vasopressors or death) with performance reported
  only for the composite: NO_DEATH_OUTCOME. Lead time to death among composite alarms is not a result for death alone.

### Evidence outside the report
- R-E1 is applied by the author at adjudication. The screening reviewers judge from the report text only.
- R-E1. Sources are used in this order and recorded with their level:
  1. the report's own methods and supplements: direct evidence;
  2. the authors' official code for the report: direct evidence;
  3. a companion paper that uses the same cohort or benchmark, with matching numbers or pipeline: supporting evidence,
     recorded as inferred, with the match stated;
  4. a paper by the same group without a confirmed match: context only, not a basis for the decision;
  5. a general description of the database: describes the database, not the study's processing.

### Data extraction (consequence of R-S1a–R-S1c, R-S1f, R-S1h and R-T1)
- Data source items: data_source_type (public / institutional / multicentre / mixed), dataset_name, single- or
  multicentre, data_representation (snapshot / window summary / longitudinal), input_modality (structured EHR only /
  with text / with waveform / multimodal), data_provenance_reported (yes / partial / no),
  observation_window_reported (yes / no).
- Coded as separate items: prediction time (including "not reported"); anchor of the time axis (ICU or hospital
  admission); sampling anchor (admission-anchored, regular during the stay, end-anchored to death or discharge);
  observation window; prediction horizon; outcome-dependent sampling; use of information from after the prediction
  time.
- The prediction time and the mortality endpoint (ICU, in-hospital, fixed horizon from a stated time) are coded as
  separate items, and the availability of each input at the prediction time is coded.
