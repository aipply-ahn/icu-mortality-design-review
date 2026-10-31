# D25 일관성 점검: '적격 여부 확인 불가' 기준을 포함 연구 전체에 적용

작성일: 2026-10-24 · 대상: 포함 연구 183편 (paper/Additional_File_1_studies_and_tasks.xlsx, Studies/Tasks 시트) · 원문: additional_file_review/source_map.json이 가리키는 텍스트(줄 번호는 그 파일 기준), 텍스트가 없는 경우 references/pdf의 PDF 쪽 번호.

이 문서 말고는 아무 파일도 고치지 않았습니다.

---

## 1. 적용한 기준

적격 기준(paper/main.tex 75행): 일반 또는 혼합 성인 ICU 코호트, 반복 측정된 EHR 값 또는 정해진 이력 기간에 대한 요약값, 사망·생존·사망까지 시간 예측, 동료 심사를 거친 원저.

**D25 기준(R142에 적용한 기준을 그대로 일반화):** 아래 두 가지를 모든 사망 과제에서 보고서로 확인할 수 없으면 '확인 불가'로 판정합니다. 둘 중 하나라도 확인되지 않으면 그 과제는 확인되지 않은 것으로 봅니다.

- **(A) 모집단:** 분석한 표본이 성인 ICU 환자 또는 ICU 체류라는 점.
- **(B) 입력:** 모델 입력이 EHR 측정값(활력징후, 검사값 등의 반복 측정 또는 그 요약)이라는 점.

연구 하나는 사망 과제가 하나라도 (A)와 (B)를 모두 충족하면 통과합니다. 모든 사망 과제가 결과 수치 말고는 기술되지 않았을 때만 탈락합니다.

판정 규칙:

1. **보고가 빈약한 것만으로는 탈락하지 않습니다.** 코호트 크기나 포함 규칙이 없고 설계가 Unclassified라도, (A)와 (B)를 알 수 있으면 통과합니다.
2. **(A)는 공개 ICU 데이터베이스 이름만으로도 충족될 수 있습니다.** MIMIC-II/III/IV, eICU-CRD, HiRID, AmsterdamUMCdb, PhysioNet 2012 같은 데이터베이스를 ICU 자료로 기술된 그대로 쓴 경우가 여기에 해당합니다. 예: ICU stay, ICU 입실 후 처음 48시간, chartevents의 시간별 활력징후, 이 데이터베이스들의 ICU 벤치마크 과제.
3. **보고서의 기술이 ICU 모집단과 어긋나면 예외입니다.** 분석 표본을 'hospitalized samples/patients'라고만 부르면서 ICU 언급이 없거나, 표본 수와 사망률이 그 데이터베이스의 ICU 모집단 규모를 크게 넘는 경우입니다. 이때는 데이터베이스 이름만으로 (A)가 충족되지 않습니다. 참고로 MIMIC-IV v2.2의 ICU 체류는 73,181건입니다(R103 EHM097 395행이 이 값을 인용).
4. **이 기준은 '보고서로 판정할 수 없는' 경우만 다룹니다.** 기술이 충분하고 다른 기준(질환 하위코호트, 방문 단위 코드 시퀀스 등)에 걸리는 경우는 D25 판정 대상이 아닙니다. 이런 연구는 §5에 따로 적었습니다.

## 2. 선별 방법

1. **워크북 신호로 1차 선별(183편 전체).** 아래 신호 가운데 하나라도 있는 연구를 후보로 뽑았습니다.
   - Largest cohort가 공란
   - Cohort rules가 'No cohort rule stated'
   - Form of the EHR data가 'Not stated'
   - Unclassified 과제만 있음
   - 과제 0개('No experiment identified', R142 하나뿐)
2. **원문 전체를 자동으로 훑기(183편).** `ICU|intensive care|critical care|critically ill`이 나오는 횟수를 셌습니다.
   - 8회 미만인 30편은 해당 문장을 확인했습니다.
   - 0회는 R118(텍스트 추출 실패)과 R137 두 편입니다.
   - R72는 1회뿐인데, 그 1회도 참고문헌(950행)입니다.
3. **코호트 크기를 데이터베이스의 ICU 규모와 비교했습니다.** 이 비교로 R72, R87(MIMIC-IV 366,504명), R147(MIMIC-IV 232,263 hospital visits)을 찾았습니다.
4. **후보마다 원문의 자료 기술 부분을 읽었습니다.** 데이터셋, 코호트, 입력, 레이블을 다룬 절입니다.

## 3. R142 (Xie et al. 2025, EHM138) 재확인: 탈락

원문: results/derived/prompt81_correction/source_text/EHM138.txt (PDF references/pdf/xie2025evidence.pdf, SHA-256 2713b479…)

- 초록의 사망 언급은 이것 하나입니다. 41–43행: "Evaluated on MIMIC-III, ChineseEMR-50, and CMDC datasets, ED-KEMR achieves state-of-the-art performance, improving mortality prediction AUROC to 0.912". 초록에는 MIMIC-III라고 적혀 있습니다.
- 본문의 사망 결과도 하나뿐입니다. 593–609행, Table II "MULTI-DISEASE PREDICTION PERFORMANCE OF ED-KEMR ON PUBLIC BENCHMARKS": "Mortality Prediction | MIMIC-IV | AUROC | 0.867 (TabPF) | 0.912". 여기서는 데이터베이스가 MIMIC-IV입니다.
- 원문 전체에서 'MIMIC-IV'는 이 표의 604–605행에만 나옵니다. 사망(mortality)이라는 말도 42행과 602행에만 나옵니다.
- 데이터셋 절(645–695행, "A. Datasets and Preprocessing")은 실험 자료를 "four representative real-world EMR datasets"라고 하고 네 가지를 듭니다.
  - MIMIC-III-50: 656–661행 "This study analyzed discharge summaries corresponding to the 50 most frequent diagnostic labels (21,828 valid records) … raw text underwent standard NLP preprocessing". 진단 분류용 퇴원요약 텍스트입니다.
  - ChineseEMR-50 (663–670행)
  - CMDC-2024 (672–677행)
  - Huawei Cloud Cup 대회 자료 (679–688행)
- 이 목록에는 MIMIC-IV가 없습니다. Table II의 eICU-CRD(612–613행, 재원기간 과제)도 없습니다.
- ICU라는 말은 1041행에만 나옵니다. Table VI 배포 계획의 "Pilot | ICU (N=50) | Diagnostic latency" 행으로, 향후 계획입니다.

**판정 (A)·(B) 모두 확인 불가.** 사망 과제의 코호트, 모집단, 입력 자료, 예측 시점, 레이블 정의가 어디에도 없습니다. 데이터베이스도 초록(MIMIC-III)과 표(MIMIC-IV)가 서로 다르고, 기술된 MIMIC-III 자료는 진단 분류용 퇴원요약입니다. D25 판정을 확인합니다.

## 4. 후보 연구별 판정

### 4.1 탈락: R142와 같은 처리 대상

#### R87: Li et al. 2023 (MVIRA, Int J Med Inform; EHM073)
**탈락 ((A)·(B) 모두 확인 불가). R142와 가장 가까운 사례입니다.**

- 자료 기술은 이것이 전부입니다. 424–426행: "we evaluate the proposed model in this paper on two publicly available medical datasets, MIMIC-III and MIMIC-IV. The basic statistical information of the datasets is shown in Table 1."
- Table 1(395–416행)에는 수치만 있습니다. "patients of MIMIC-III 46288 / visits of MIMIC-III 419746 / patients of MIMIC-IV 366504 / visits of MIMIC-IV 1725642", 그리고 visit sequence 길이입니다.
- 사망 과제 정의는 이것뿐입니다. 133–134행: "we view the mortality risk prediction of patients as a binary classification task, i.e. y(n) ∈{0,1}". 레이블 시점과 범위가 없습니다.
- 입력 변수, 측정값, 포함 규칙이 없습니다. 원문에서 ICU는 서론(69, 71행)과 관련연구(751–761행)에서 다른 연구를 소개할 때만 나옵니다.
- 표본 수가 ICU 모집단과 어긋납니다. MIMIC-IV 366,504명은 MIMIC-IV의 ICU 규모(ICU 체류 73,181건)의 몇 배입니다. MIMIC-III 46,288명은 MIMIC-III 환자 전체 규모로, 신생아까지 포함하는 크기입니다. 같은 저자군의 R72에도 같은 표가 있습니다.
- 워크북 현재 값: R87-T01, Unclassified, 'No cohort rule stated', 코호트 366504.

#### R72: Li et al. 2022 (MTSSP, IJCNN; EHM059)
**탈락 ((A) 확인 불가. (B)는 확인됨).**

- (B) 입력은 확인됩니다. 539–545행: "(1) MIMIC-III: Including 46288 hospitalized samples, each sample contains several time steps at intervals of days, and each time step has several physical measurement characteristics of the patient … dynamic features such as blood pressure, blood oxygen content, etc., including a total of 63 features."
- (A) 모집단은 확인되지 않습니다.
  - 548–552행: "(2) MIMIC-IV: … a total of 366,504 hospitalized samples. For the hospital mortality label, the ratio between 8356 cases (death) and 358148 cases (survival) was approximately 1:42.8."
  - 28–29행은 자료를 "the real-world emergency MIMIC-III dataset and MIMIC-IV dataset"라고 부릅니다.
  - 원문에서 ICU라는 말은 참고문헌 950행에 한 번 나올 뿐입니다. 코호트, 연령, ICU 제한은 기술되지 않았습니다.
- 표본 수와 사망률이 ICU 모집단과 맞지 않습니다. MIMIC-IV 366,504명에 사망률 2.3%는 병원 전체 입원 규모와 사망률에 가깝습니다. MIMIC-III 46,288명은 신생아를 포함한 MIMIC-III 전체 환자 규모입니다(R99 EHM094 174–177행: "53423 hospital admissions of adult patients … and 7870 newborns"). 그래서 공개 ICU 데이터베이스라는 이름만으로는 (A)가 충족되지 않습니다(§1 규칙 3).
- 워크북 현재 값: R72-T01, Single-time-point, 'No cohort rule stated', 코호트 366504, unit 'not stated'.

#### R118: Ji 2025 (EHR Forecasting via Implicit Neural ODEs; references/pdf/ji2025ehr.pdf)
**탈락 ((A) 확인 불가. 보고서 기술은 병원 입원 전체를 가리킴).**

원문 텍스트 파일 EHM115.txt는 빈 줄 14개뿐입니다. PDF 글꼴 때문에 텍스트 추출이 실패했습니다. 아래 인용은 PDF 쪽 이미지에서 옮겨 적었고, 위치는 쪽 번호입니다.

- p.1 초록: "This study employs the MIMIC-IV dataset … focusing on predicting Length of Stay (LoS) and In-Hospital Mortality (IHM) … captures the temporal dynamics of vital signs and lab results … In terms of mortality prediction, it also showed advantages, with AUC reaching 0.785". 입력은 (B)로 볼 수 있지만, 본문에서 실제로 보이는 특징은 진단군·나이·성별입니다(p.10 Figure 9 상관 히트맵).
- p.6: "MIMIC-IV … comprises electronic health records of over 256,000 patients who received intensive care or emergency department services … more than 257,000 unique patients, constituting 524,000 hospital admissions."
- p.7 Data processing: "some data that is not relevant to this prediction is removed …, such as outpatients … Some patients come for repeated consultations, and will default to the last one and delete the previous visit record."
- 같은 쪽: "some important information (such as whether to enter the ICU, whether to be in the neurosurgical intensive care unit, etc.) is added to the table." ICU 입실 여부는 코호트 제한이 아니라 변수로 쓰였습니다.
- p.7 Figure 6은 인종별 입원 환자 수입니다(White 약 272,000명). p.8 Figure 7은 입원 유형으로 EU observation, observation admit, surgical same day admission, ambulatory observation 등을 보여 줍니다. 병원 입원 전체의 분포입니다.
- p.13: "The CEM-LNODE model predicted the length of hospital stay and mortality of hospitalized patients, respectively, and was validated on the MIMIC-IV. dataset."
- ICU 코호트나 ICU 체류 단위의 표본은 어디에도 기술되지 않았습니다.
- 워크북 현재 값: R118-T01, Unclassified, 'Another rule only'(Remove outpatients; keep last consultation), 코호트 공란, 'Events in the order recorded'.
- 사유 선택: 보고서가 병원 입원 환자라고 직접 말하고 있으므로, 기존 사유 'Ineligible cohort: hospital admissions, not ICU stays'(Sardar et al. 2026 선례)도 쓸 수 있습니다. §6에 두 안을 적었습니다.

### 4.2 통과: 빈약하지만 (A)·(B)를 알 수 있음

과제 설계 약어: IHM = 원내 사망(in-hospital mortality), IHM48 = 입실 후 48시간 자료로 예측하는 원내 사망.

| 연구 | 워크북 신호 | (A) 근거 | (B) 근거 | 판정 |
|---|---|---|---|---|
| R3 Joshi & Szolovits 2012 (EHM211, 한 줄 HTML) | 코호트 공란, 규칙 없음, Unclassified만 | 1행 19151자 부근: "We studied a previously preprocessed dataset [10] of approximately ten thousand patients with a million chart events from the MIMIC II database. Each patient's ICU stay is represented as multiple chart events or data records at an hourly time interval" | 같은 문장. 1행 19663자 부근에 Table 1의 장기별 검사 변수(Creatinine, BUN 등) | 통과 |
| R99 Li et al. 2024 (EHM094) | 코호트 공란, 규칙 없음, Unclassified만 | 19행 "conducted experiments using ICU-STAY patients' data from the MIMIC-III database". 174–176행 "adult patients (16 years old or older) admitted to the intensive care unit" | 320–321행 LabEvents·ChartEvents로 시계열 구성. 1332–1336행 사망 레이블. 1461행 "In 24 hours"/"In 48 hours" | 통과 |
| R108 Adebayo 2025 (EHM103) | 코호트 공란, 규칙 없음, 형식 Not stated, Unclassified만 | 655–657행 "publicly available ICU datasets such as MIMIC-III or MIMIC-IV, which contain comprehensive EHR data for ICU patients". 658–666행 MIMIC-III 표 목록(chartevents, icustays, labevents …). 925행 "The ICU patient data was extracted" | 692–696행 "value_num - A numeric value of a physiological or lab measurement … obtained from the chart events". 22,246 instances(668행) | 통과. MIMIC-III와 IV를 'or'로 적어 데이터베이스가 모호하지만 둘 다 ICU 데이터베이스임 |
| R112 Bhavani et al. 2025 (EHM109) | 코호트 공란, 규칙 없음, 형식 Not stated, Unclassified만 | 395–397행 "the MIMIC-III dataset, which contains intricate clinical data from over 40,000 ICU hospitalizations". 49행(초록) "MIMIC-IV ICU dataset" | 397–400행 "Demographic data, vital signs, laboratory test results … Binary mortality indicators (1: deceased, 0: survived) are derived from discharge results" | 통과. 초록(IV)과 방법(III)이 어긋나지만 둘 다 ICU 데이터베이스이고, 자료가 기술되어 있음(R142와 다름) |
| R134 Sk & Thirupura Sundari 2025 (EHM128) | 코호트 공란, 규칙 없음, 형식 Not stated, Unclassified만 | 21–22행 "survival or mortality of ICU patients based on clinical time-series data of the MIMIC-III data repository". 135–136행 "more than 40,000 ICU admissions" | 23–24행 "(patient demographics, vital signs, laboratory test result …)". 322–325행 "heart rate, blood pressure, and oxygen levels … on a time-step basis" | 통과 |
| R137 Sun 2025 (EHM131) | 코호트 공란, 규칙 없음, Unclassified만. ICU 언급 0회 | 262–264행 "We evaluate MedCali-FM on the MIMIC-IV dataset … In-hospital Mortality Prediction". 271–272행 25개 phenotype 과제(ICU 벤치마크 과제와 같은 구성). 표본 수가 없어 어긋나는 기술도 없음 | 273–275행 "We extract vital signs (heart rate, BP, respiratory rate, temp, SpO2) and lab values … re-sampled to hourly intervals" | 통과(경계). ICU라는 말은 없지만, 공개 ICU 데이터베이스의 시간별 차트 활력징후와 ICU 벤치마크형 과제를 썼고 어긋나는 기술이 없음(규칙 2). R72와 다른 점은 어긋나는 표본 기술이 없다는 것 |
| R74 Liu et al. 2022b (EHM060) | 코호트 공란, 규칙 없음 | 544–546행 "MIMIC-III is one of the largest publicly available ICU datasets". 549–555행 "In-hospital mortality (24/36/48 hours after ICU admission)" | 252행 vital signs, 575행 feature 표 | 통과 |
| R105 Verma et al. 2024 (EHM099) | 코호트 공란, 규칙 없음, 형식 Not stated | 471–473행 "We use the eICU Collaborative Research Database … over 200,000 ICU stays". 516행 "MODEL EVALUATION ON THE EICU IHM TASK" | 474–475행 "diagnoses, lab results, treatment plans, and vital sign measurements" | 통과 |
| R111 Arivazhagi et al. 2025 (EHM108) | 형식 Not stated, Unclassified만 | 369행 "MIMIC-III Critical Care: 38,597 adult ICU admissions" | 370행 "with 380 laboratory measurements and vital sign parameters" | 통과 |
| R114 Cifci et al. 2025 (EHM112) | 규칙 없음, Unclassified만 | 428행 "eICU Collaborative Research Database v2.0". 179행 "more than 200,000 ICU admissions" | 56행 "vital signs and laboratory results". 430행 이하 temporal sequences | 통과 |
| R119 Koneru et al. 2025 (EHM116) | 코호트 공란, Unclassified만 | 240–245행 MIMIC-III "over 61,000 intensive care admissions". 327–328행 "48-hour mortality: death within 48 hours after ICU admission" | 249–251행 "47 structured characteristics, encompassing vital signs … laboratory results" | D25 기준은 통과. 다만 Sepsis-3 코호트(246–249행)라 §5 참조 |
| R131 Reddy et al. 2025 (EHM124) | 코호트 공란, 규칙 없음, 형식 Not stated | 117행 "MIMIC-III dataset, comprising thousands of ICU admissions" | 14–15행 "multivariate time-series data including vital signs, laboratory results". 118–119행 LSTM "throughout a patient's ICU stay" | 통과 |
| R139 Wang 2025 (EHM136) | 코호트 공란, 규칙 없음 | 47–48행 "MIMIC-IV Demo dataset … first 24 hours of an ICU stay" | 144–145행 "6 vital signs and 4 laboratory tests, aggregated hourly to form a 24-hour × 10-feature matrix" | 통과 |
| R151 Bibi et al. 2026 (ETM149, 2단 혼합 텍스트) | 코호트 공란, 형식 Not stated | 216–217행 "The MIMIC-IV dataset comprises data from 18,281 ICU patients". 261행 "only the first ICU admission for each adult" | 250–254행 vital signs, laboratory results, chartevents, labevents | 통과 |
| R153 Doan et al. 2026 (EHM151) | 코호트 공란, 규칙 없음 | 182–184행 MIMIC-III "patients admitted to the Intensive Care Unit (ICU)". 197–200행 MIMIC-Extract | 143–144행 "first 24 h of each patient's vital signs. Each hour …" | 통과 |
| R183 Zhang et al. 2026 (EHM181) | 코호트 공란, 규칙 없음 | 248–249행 "MIMIC-IV (v1.0)". 49행 "death during ICU stay" | 135–143행 "structured physiological and laboratory measurements during his/her ICU stay … vital signs … laboratory" | 통과 |
| R136 Sui et al. 2025 (EHM130) | 형식 Not stated | 594행 Harutyunyan 벤치마크를 따름. 709행 "the first 48 h of ICU data to predict in-hospital" | 같은 벤치마크 | 통과 |
| R88 Lin et al. 2023 (EHM074) | 규칙 없음, 형식 Not stated | 27행 "open-source ICU database MIMIC-III". 95행 Harutyunyan et al. 정의 | 같은 벤치마크 | 통과 |
| R91 Yan et al. 2023 (EHM082) / R93 Zhang et al. 2023 (EHM084) | 형식 Not stated | R91 963행 "ICU time series data from MIMIC-". R93 425행 "intensive care unit (ICU) research data, MIMIC-III" | IHM48 벤치마크 | 통과 |
| R157 Hong et al. 2026 (ETM156) | 규칙 없음, 형식 Not stated | 114행 "MIMIC-IV and eICU ICU mortality benchmarks" | 같은 벤치마크 | 통과 |
| R16, R38, R80, R94, R95, R98, R103, R144, R165 | 규칙 없음 | MIMIC-III/IV ICU 벤치마크(IHM48 또는 In-ICU 사망). 예: R80 697–704행 "In-ICU Mortality", R103 699행 "the first 48 hours of a patient's ICU stay", R144 844행, R16 78행 | 벤치마크 시계열 | 통과 |
| R90, R100, R127, R130, R133, R150, R152, R154, R175, R177 | 규칙 없음 | eICU, MIMIC, HiRID, BlendedICU, PhysioNet 2012의 ICU 자료로 기술됨. 예: R100 17행, R127 380행, R150 265행, R152 173·188행 "contains adult ICU admissions", R177 818행 | 시계열 측정값 | 통과 |

이 밖에 코호트 크기만 공란이고 포함 규칙(최소 체류, 연령 하한 등)은 적은 연구들도 확인했습니다. R7, R21, R23, R33, R35, R36, R45, R46, R57, R59, R60, R86, R101, R141, R156, R167이 여기에 해당하고, 규칙 자체가 ICU 코호트 기술이어서 모두 통과입니다. 확인한 근거의 예:

- R23: EHM025 519–528행
- R45: EHM032 318–323행
- R21: EHM202 36행

ICU 언급 횟수가 적었던 나머지 연구(R13, R25, R30, R37, R39, R43, R53, R61, R63, R70, R71, R77, R85, R97, R107, R117, R122)도 해당 문장에서 ICU 자료나 ICU 벤치마크라는 기술을 확인했습니다. D25 기준으로는 모두 통과입니다.

## 5. D25 범위 밖이지만 일관성 검토가 필요한 연구 (판정하지 않음)

아래 연구들은 자료가 기술되어 있어서 '확인 불가'는 아닙니다. 다만 기술된 내용이 다른 적격 기준에 걸릴 수 있어, 따로 결정할 것을 권합니다. 이번에 깊이 읽지는 않았습니다.

- **R164 Li & Law 2026 (EHM162):** 383–385행 "inputs were constructed directly from the diagnosis codes recorded for each admission … Only patients with at least two hospital admissions were included; no age restriction was applied". 435–437행은 마지막 입원의 원내 사망을 진단코드 시퀀스로 예측합니다. 선례 Hu et al. 2025('No within-stay longitudinal data': 방문 단위 코드 시퀀스)와 같은 유형이고, 성인 제한도 없습니다.
- **R147 Zhu et al. 2025 (EHM144):** 506–510행 "Our cohort consists of 123,488 unique patients with 232,263 hospital visits … This reflects the real-world distribution of ICU patient trajectories". ICU라고 적었지만, 이 수는 MIMIC-IV v2.2의 ICU 규모를 넘습니다. 516–529행은 다음 방문의 사망을 예측하는 방문 간 설계입니다. 결국 모집단은 병원 방문 전체로 보이고 설계는 방문 단위입니다.
- **R160 Jeon et al. 2026 (EHM159):** 방문이 2회 이상인 환자의 다음 방문 사망을 예측하는 방문 간 설계입니다(376행 각주 "Single-visit patients are excluded"). 코호트를 정의하면서 ICU 제한을 적지 않았습니다.
- **R119 Koneru et al. 2025:** 246–249행 "a carefully selected sample of sepsis patients who met the Sepsis-3 clinical criteria". 워크북 'Cohort restrictions as reported'에 이미 "Sepsis-selected; ascertainment disputed"로 기록되어 있습니다. 질환 하위코호트 선례(13건)와의 일관성을 점검해야 합니다.

## 6. 최종 제외 목록과 Fulltext_exclusions 행 제안

**제외 대상: R142, R87, R72, R118 (4편).** R118은 사유 두 안 가운데 하나를 고르면 됩니다.

새 'Reason (Figure 3)' 값: **Eligibility not verifiable**(한국어 표기 '적격 여부 확인 불가').

| Reason (Figure 3) | Reason detail | Report | Year | DOI or PMID | Finding | Page | Note |
|---|---|---|---|---|---|---|---|
| Eligibility not verifiable | Eligibility not verifiable: mortality analysis reported only as a result | Xie et al. 2025 | 2025 | 10.1109/cme67420.2025.11239058 | Only mortality evidence is one Table II row (MIMIC-IV, AUROC 0.912) and an abstract sentence; no cohort, ICU population, data form or label is described | Table II; Abstract; Sec. III.A | Abstract names MIMIC-III and Table II names MIMIC-IV; the datasets section lists MIMIC-III-50 discharge summaries for diagnosis classification, ChineseEMR-50, CMDC-2024 and a competition corpus, none described for mortality. |
| Eligibility not verifiable | Eligibility not verifiable: mortality analysis reported only as a result | Li et al. 2023 | 2023 | 10.1016/j.ijmedinf.2023.105191 | Data described only by patient and visit counts (MIMIC-III 46,288; MIMIC-IV 366,504); no ICU population, input variables or label definition | Sec. 2.1; Sec. 3.1, Table 1 | Counts exceed the ICU population of MIMIC-IV and match all MIMIC-III patients including neonates; ICU appears only in cited work. |
| Eligibility not verifiable | Eligibility not verifiable: ICU population not identifiable | Li et al. 2022 | 2022 | 10.1109/ijcnn55064.2022.9892806 | 'Hospitalized samples' from MIMIC-III (46,288) and MIMIC-IV (366,504, death 1:42.8); no ICU or adult restriction stated | Sec. IV, Table I | Inputs are day-interval physical measurements; sample counts and death rate correspond to all hospital patients rather than ICU stays; ICU appears only in the references. |
| (안 1) Eligibility not verifiable / (안 2) Ineligible cohort | (안 1) Eligibility not verifiable: ICU population not identifiable / (안 2) Ineligible cohort: hospital admissions, not ICU stays | Ji 2025 | 2025 | 10.61173/a83zas36 | MIMIC-IV hospitalized patients after removing outpatients; ICU entry used as a variable, not a cohort restriction; mortality reported only as AUC 0.785 | pp. 1, 6–8, 13 | Report states it predicted 'mortality of hospitalized patients'; admission types include observation and same-day surgical admissions; PDF text layer not extractable (quotes from page images). |

권고: R118은 보고서가 병원 입원 환자라고 직접 말하므로 안 2(Sardar et al. 2026과 같은 사유)가 더 구체적입니다. 그러나 사망 과제의 코호트를 명시적으로 정의한 문장은 없습니다. D25 사유로 묶으려면 안 1을 고르면 됩니다.

### 반영 시 영향 (참고, 반영하지 않음)

- PRISMA_flow:
  - Reports excluded at full text: 34 → 38
  - Reports included: 185 → 181(네 연구 모두 단일 보고)
  - Studies included: 183 → 179
  - Studies with a coded prediction task: 182 → 179(R142는 과제 0개)
  - Prediction tasks: 330 → 327(R72-T01, R87-T01, R118-T01)
- AUROC_records와 AUROC_pairs, Largest AUROC 분포에서 R72(0.9871), R87(0.988), R118(0.785)의 값이 빠집니다.
- Figure 3의 사유 범주가 하나 늘어납니다. R118을 안 2로 하면 'Ineligible cohort'에 들어갑니다.
- main.tex 75행 인근의 "Full-text exclusions were recorded with reasons" 문단에 '적격 여부를 보고서로 확인할 수 없는 경우' 규칙을 한 문장 추가해야 합니다. 이것이 PRISMA 16b(제외 사유)와의 일관성 문제입니다.
- 지금 '0과제 연구 1편'을 설명하는 본문 3.1절의 문장(PRISMA_flow note "One study gave no codable task (Section 3.1)")도 함께 고쳐야 합니다.
