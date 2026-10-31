# 13라운드 검수 — claude

## 확인한 범위
- 기준 워크북: `revisions/rev14_v5.87/Additional_File_1_rev14.xlsx`. 제안의 current는 모두 이 워크북의 셀 값과 대조했습니다(6건 모두 일치).
- (가) rev14 변경 셀 23개(`target_changed_cells.json`)를 원문과 대조했습니다.
- (나) 미결 항목 160개(`target_open_items.json`, OI-233–OI-392)를 원문, CODING_RULES.md(G1–G23, R1–R35), 저자 결정 D01–D17(choices.json)과 대조했습니다.
- 저자 결정 대기(D18–D25)에 걸린 항목은 제안하지 않고 D 번호만 적었습니다.

## 집계
- 변경 셀 23개: 21개는 원문과 맞습니다. 나머지 2개(R29 AUROC_records)는 바뀐 값 자체는 맞지만, 같은 그림의 값이 빠져 있어 오류 2건을 제안합니다.
- 미결 항목 160개: 수정 제안 4건(오류 1, 애매 3), 현재 값 유지 138건, 저자 결정 대기 18건(D18 1, D19 7, D22 2, D23 8; 이 밖에 R21-T01 6A 세부도 D18 대상).
- JSON 제안은 모두 6건입니다(오류 3, 애매 3).

## 오류(수정 제안)
1. AUROC_records `R29 | day28 | Recurrent network`, Model AUROC records: '0.8382; 0.8451; 0.8505' → '0.8382; 0.8451; 0.8368; 0.8505'. 그림 5에 "LSTM (AUC = 0.8368)"이 인쇄되어 있습니다(EHM015 L764). G17과 R23을 적용합니다. 최대값과 첫 값은 바뀌지 않습니다.
2. AUROC_records `R29 | day28 | Tree ensemble`, Model AUROC records: '0.8282' → '0.8282; 0.8249'. 같은 그림의 "RF (AUC = 0.8249)"(L762-763)입니다. 최대값은 0.8282 그대로입니다.
3. Tasks R31-T01 6A. Detail: 'ICU stay longer than the prediction time' → 'another selection based on later events'(OI-353). 근거는 "4, 590 adult patients with length-of-stay longer than 7 days"(EHM017 L576-577)입니다. ICU 체류로 정의하지 않은 재원기간이므로 R7과 D13=A를 적용합니다. Studies Cohort rules('Another rule only')와도 맞습니다.

## 애매한 값(제안, 통합자 판단 필요)
1. Studies R31 Algorithm families: 'Regression' → 'Deep learning; Regression'(OI-352).
   - 근거: "two-layer LSTM network ... jointly learned with the CNTF model"(EHM017 L457-461), "lasso regularized logistic regression"(L798-803).
   - G7과 G11(학습되는 특징층은 모델의 일부)을 적용하고, R81(CAE+분류기, 'Deep learning' 포함)을 선례로 씁니다.
   - LSTM이 표현을 직접 만들지 않고 정규화 항으로 쓰여서 애매합니다. 2단계 모델의 계열 규칙이 필요하며, 같은 질문이 R81 AUROC_records 하위 계열(OI-311)과 R23 TimeNet-48+LASSO LR(rev14 변경 셀)에도 있습니다.
2. Reporting R52-T01 B. When the prediction is made: 'Not stated' → 'Stated'(OI-285).
   - 근거: "The prediction has to use data available only within 24 h of admission"(EHM038 L29-30, L111-112).
   - D16=B는 설계, 6B, 6E와 Reporting E만 정했고 Reporting B는 다루지 않았습니다. 분류 불가 과제의 B='Stated' 선례로 R59-T01–T03이 있습니다.
   - 병원 입원 기준의 자료 창을 예측 시점의 명시로 볼지 판단이 필요합니다.
3. Studies R83 Largest AUROC: 0.78 → 빈칸(OI-324, OI-766과 같은 질문).
   - R83-T02는 G2 상충(본문 0.789, EHM069 L531-533 대 표 2 0.785, L664)이라 빈칸입니다.
   - 0.78은 같은 과제의 상충 없는 값 0.783(L576, L678)보다 작아 어느 해석으로도 맞지 않습니다.
   - G2와 R114 선례를 따르면 빈칸이고, 남은 칸에서 다시 계산하면 0.783 이상입니다.

## rev14 변경 셀 23개 확인 결과
1. **Studies R23 Algorithm families → 'Deep learning'**: 맞음. LR 값은 다른 논문 [10]에서 옮겨 온 것입니다(R27, R32). 근거: "Here, results of LR and LSTM are taken from [10]"(EHM025 L617-618).
   - 애매한 점: 평가된 TimeNet-48은 사전학습 GRU 특징에 LASSO 로지스틱 분류기를 붙인 2단계 모델입니다("α = 0.0003 for in-hospital mortality classifier", L562-565; "linear classification model such as a logistic regression model", L357).
   - 2단계 모델의 계열을 정하는 규칙은 아직 없습니다(OI-311, OI-352와 같은 질문, D 번호 없음). 이 규칙이 정해지면 'Deep learning; Regression'이 될 수 있습니다. 지금은 제안하지 않습니다.
2. **Tasks R23-T01 G. Algorithm families → 'Deep learning'**: 맞음. 1번과 같은 근거이며, 같은 애매함이 있습니다.
3. **AUROC_records R23 / IHM48 / Linear or logistic regression (row) 삭제**: 맞음. rev14에는 R23 행이 Recurrent 0.852 하나뿐입니다. 근거: "LR 0.848 ... Here, results of LR and LSTM are taken from [10]"(EHM025 L606-618).
4. **Studies R29 Cohort restrictions as reported → 'Age>15 || length of stay>=10 days'**: 맞음. 근거: "with age >15 years and length of stay ≥10 days"(EHM015 L160-161).
   - Cohort rules는 'A lower age limit' 그대로입니다. 재원 기간이 ICU 체류로 정의되지 않았기 때문입니다(R2/R7).
5. **AUROC_records R29 / day28 / Recurrent network, Model AUROC records → '0.8382; 0.8451; 0.8505'**: 0.8505를 넣은 것은 맞습니다. 근거: "The eLSTM model harvests the largest AUROC of 0.8505"(L581-582), 그림 5 "eLSTM (AUC = 0.8505)"(L766).
   - **오류(누락)**: 같은 그림 5에 "LSTM (AUC = 0.8368)"(L764)이 인쇄되어 있는데 들어가지 않았습니다.
   - 제안: '0.8382; 0.8451; 0.8368; 0.8505'(G17, R23). 최대값과 첫 값은 바뀌지 않습니다.
6. **AUROC_records R29 Recurrent AUROC used (largest) → 0.8505**: 맞음. Tasks와 Studies의 최대 AUROC 0.8505와 같습니다.
   - 관련 제안: 같은 그림의 "RF (AUC = 0.8249)"(L762-763)가 Tree ensemble 칸('0.8282')에 없습니다. 제안: '0.8282; 0.8249'. 최대값은 0.8282 그대로입니다.
7. **Studies R32 Missing values filled by → 'Mean or median'**: 맞음. 근거: "We perform mean imputation to fill-in missing values. ... We fit a logistic regression model using the SAPS-II features as the baseline"(EHM201 L638). 주 모델은 "robust to missing data"(L69, L123)라고만 하고 'imputation 없음'을 명시하지 않았습니다. 그래서 'None (stated)'에는 근거가 없습니다.
   - 참고: 비교 모델의 대치를 연구 단위 값에 넣을지는 OI-391(R173)과 같은 질문입니다. Columns 정의 'a study can use several'를 따르면 지금 값이 맞습니다.
8. **Tasks R32-T01 E. Missing values → 'Filled in'**: 맞음. 7번에서 따라오는 값입니다.
9. **Tasks R32-T01 E. Filled by → 'Mean or median'**: 맞음. 7번과 같습니다.
10. **Studies R99 Algorithm families → 'Deep learning'**: 지금 과제 구성에서는 맞습니다. 표 1(h24/h48)에는 Dual-VAE만 있습니다("In 24 h ... 0.876 ... In 48 h ... 0.877", EHM094 L1588-1609). 로지스틱 회귀는 표 5의 별도 벤치마크 실험에만 있습니다("Logistics regression ... 0.848", L2110-2130).
    - **D19**: R99-T03을 추가하면 'Regression'이 다시 들어갑니다. 저자 결정 대기이므로 제안하지 않습니다.
11. **Tasks R99-T01 G. Algorithm families → 'Deep learning'**: 맞음. 표 1에는 Dual-VAE만 있습니다(L1588-1609). 이 값은 D19 결과와 관계없습니다.
12. **Tasks R99-T02 G. Algorithm families → 'Deep learning'**: 맞음. 11번과 같습니다.
13. **Tasks R123-T01 6A. Detail → 'another selection based on later events'**: 맞음. 근거: "excluded admissions with a stay duration of less than one day ... Admissions that lasted more than 100 days were also left out"(EHM120 L1194-1196).
    - 병원 입원 기간 기준이라 'ICU stay longer than the prediction time'이 아닙니다(R2/R7). 100일 상한은 예측 시점 이후 정보입니다(G13). R124-T01, R89-T01과 같습니다.
14. **Tasks R160-T01 6B → 'Not stated'**: 맞음. 근거: "predict ... based on a patient's EHRs up to that patient's latest visit at T"(EHM159 L239-242), "the last visit is used as the prediction target"(L1671-1673). 방문 안에서 언제 예측하는지는 밝히지 않았습니다.
    - 방문 단위의 다른 과제(R13, R41, R79, R97, R159, R164, R180-T01)도 모두 'Not stated'입니다.
15. **Reporting R160-T01 B → 'Not stated'**: 맞음. 14번에서 따라오는 값입니다.
16. **Studies R161 Missing values filled by → 'Mean or median; Another method'**: 맞음. 근거: "imputed using the median"(UPD002 L550), "missing observations were replaced with the most frequent category"(L552). 최빈값 대치는 mean/median이 아니므로 'Another method'입니다(R72, R176 선례).
17. **Tasks R161-T01 E. Filled by → 'Mean or median; Another method'**: 맞음. 16번과 같습니다.
18. **Studies R163 Cohort rules → 'A lower age limit'**: 맞음. 근거: "only the first admission was retained ... excluded patients with a total length of stay of less than 12 h. Patients under the age of 18 were also excluded"(EHM161 L114-121).
    - 첫 입원만 남긴 것은 ICU 체류를 제한한 것이 아니므로 'One ICU stay per patient'가 아닙니다(R1/R14).
    - 'total length of stay'는 ICU 체류로 정의되지 않았으므로 'A minimum ICU stay'가 아닙니다(R2/R7).
    - 참고: 같은 연구의 'Cohort restrictions as reported'의 'Adult' 문구는 D20 대상 셀입니다.
19. **Tasks R163-T01 A. Cohort rules → 'A lower age limit'**: 맞음. 18번과 같습니다.
20. **Studies R180 Cohort rules → 'A lower age limit'**: 맞음. 근거: "1. Patients aged ≥18 years; 2. Patients with at least one documented ICU admission; 3. No inter-hospital transfer records ...; 4. No multiple ICU readmissions within a single calendar day."(EHM178 L247-251). 측정값이나 자료가 있어야 한다는 기준이 없습니다(G18).
21. **Tasks R180-T01 A. Cohort rules → 'A lower age limit'**: 맞음. 20번과 같습니다.
22. **Reporting R85-T01 F. When each value became available → 'Stated'**: 맞음. 근거: "we seek to predict for each one hour span whether a patient dies within the next 24 hours, based on data prior to the observation."(EHM071 L123-124). 일부가 아니라 모든 입력에 대한 진술이므로 R29 규칙에 해당하지 않습니다. R24 선례와 같습니다.
23. **Reporting R85-T01 Value availability (coded) → 'Stated: only values available at the prediction time'**: 맞음. 22번과 짝을 이루는 값입니다.

- 참고(R29 Cohort rules): 'A lower age limit'만 있고 재원기간 10일 기준은 반영되지 않았습니다. 'Another rule only'는 다른 규칙이 없을 때만 쓰는 값이고(워크북에 'Another rule'만 단독 값으로 있음), 이 재원기간은 ICU 체류로 정의되지 않았습니다(R2/R7). 따라서 현재 값을 유지합니다.

## 미결 항목 160개

**수정 제안 (2건, 위 오류 3번과 애매 1번)**
- OI-353: Tasks R31-T01 6A. Detail 'ICU stay longer than the prediction time' → 'another selection based on later events' (error).
  - 원문: "4, 590 adult patients with length-of-stay longer than 7 days"(EHM017 L576-577).
  - ICU 체류로 정의하지 않은 재원기간이므로 R7에 따릅니다. Cohort rules도 'Another rule only'입니다. 세부 값은 D13=A를 적용합니다.
- OI-352: Studies R31 Algorithm families 'Regression' → 'Deep learning; Regression' (ambiguous).
  - 원문: "two-layer LSTM network ... jointly learned with the CNTF model"(L457-461), "phenotypes ... totally unsupervised ... lasso regularized logistic regression"(L798-803).
  - G7과 G11에 따라 표현층은 모델의 일부이고, R81(CAE + 분류기)의 선례가 있습니다. 다만 LSTM이 표현을 직접 만드는 층이 아니라 정규화 항이라 애매합니다. AUROC_records 행은 유지합니다.

**keep (현재 값 유지)**
- OI-244–247, OI-331–334 (R1-T01 6D, 6D Detail, Place, Reporting D = Not stated): keep.
  - 라벨은 "death  The occurrence of death"(EHM209 L172)뿐입니다. "for ICU mortality prediction"(L98)과 "prediction of death in intensive care units"(L680-681)는 연구 목적을 말하는 문장이고 라벨 이름이 아니므로 R30을 적용하지 않습니다.
  - rev14에서 OI-207이 같은 결정으로 kept되었습니다.
- OI-248–253, OI-335–340 (R5-T01, T02, T04, T05, T07, T08의 6A. Detail): keep 'another selection based on later events'.
  - D13=A가 이미 반영되어 있습니다. 근거는 노트 단어 수 기준(EHM214 L174-175)입니다.
- OI-341–343 (R5-T03, T06, T09 Reporting F. When each value became available): keep 'Stated'.
  - 지금 값이 이미 'Stated'이고 Value availability(coded)는 'Stated: uses later or record-end information'입니다. 11라운드 R148과 같은 코딩이라 질문은 해소되었습니다.
- OI-254, OI-344 (R20 Single-time-point prognosis tasks): keep 3.
  - D04=A가 반영되어 R20-T01 1y(8760), R20-T02 30d(720), R20-T03 IHM48이 있습니다. 근거는 EHM010 L829-831입니다.
- OI-255–259, OI-345–349 (R21 Design, 과제 수, 6E, Reporting E): keep 'Single-time-point prognosis', End-anchored 0, Unclassified 0, 6E 'The one record of each ICU stay', Reporting E 'Set by the design'.
  - 원문은 "three latest SOFA scores recorded during an individual ICU stay"(EHM202 L35-36)이고, 끝 기준 예측 시점을 밝히지 않으므로 R15에 따라 끝 기준이 아닙니다(rev11 반영).
  - 같은 과제의 6A Detail('time counted back from the end' 여부)은 **D18**에 걸려 있어 제안하지 않습니다.
- OI-261 (R29 Missing values filled by 'Interpolation'): keep.
  - 미래 날짜 padding(EHM015 L465-467)은 예측 설계이지 결측 대치가 아닙니다. rev14에서 OI-149와 OI-215가 kept되었습니다.
- OI-351 (R29-T01 6A. Detail 'another selection based on later events'): keep.
  - 원문은 "length of stay ≥10 days"(EHM015 L161)로 ICU 체류가 아닌 기준입니다. D13=A를 적용합니다.
- OI-354 (R31-T02 6A. Detail 'EHR data to the end of the ICU stay required'): keep.
  - D06=B로 끝 기준이 된 퇴원 시점 평가입니다. 원문: "at discharge ... data accumulated over the whole hospital stay"(EHM017 L838-841). D06 셀 목록에도 6A 변경이 없습니다.
- OI-264, 265, 355, 356 (R37 Largest cohort 33678, 단위 patients): keep.
  - 원문은 "We use the cohort of 33,678 unique patients"(EHM024 L364-365)이고 G3을 적용합니다. rev14에서 OI-216이 kept되었습니다.
- OI-262, OI-263 (R34 Missing values 'A fixed value', Tasks E 'Filled in'): keep.
  - 원문: "Missing readings are considered as separate discrete events"(EHM021 L140-141), 토큰 "Systolic blood pressure_NaN"(L176).
  - 결측을 하나의 값(토큰)으로 부호화한 것이므로 R176("encoded as 'not recorded'" → A fixed value)과 같은 코딩입니다.
  - 단, **D22**가 A(마스크 = '0/1 flag only')로 정해지고 그 범위가 토큰까지 넓어지면 다시 봐야 합니다.
- OI-309 (일관성: R5-T03, T06, T09, R14, R36, R117의 전 체류 패턴): keep 'Single-time-point prognosis'.
  - 끝 기준 예측 시점을 밝히지 않았고(6B Not stated), 전 체류 입력으로만 암시됩니다. R15에 따라 단일 시점입니다. R81은 F4 묶음에서 다룹니다.

**저자 결정 대기 (제안하지 않음)**
- OI-243, OI-330 (R1-T01 Reporting F. Missing-value handling): **D22**.
  - 원문은 "four entries were removed due to the presence of missing values"(EHM209 L126-127)이고, G18에 따라 코호트 규칙으로 이미 코딩되어 있습니다.
- OI-260, OI-350 (R28 Specification: evaluation 'Partly specified'): **D23** (평가 '완전'의 요소).
- R21-T01 6A. Detail(위 R21 항목 참조): **D18**.

**범위 밖 참고**
- R29 Cohort rules는 'A lower age limit'뿐입니다. 그런데 rev14에서 바뀐 restriction 문구에 "length of stay>=10 days"가 있어, R2/R7에 따라 'Another rule'을 더해야 하는지 F1(변경 셀) 쪽에서 확인이 필요합니다.
- R31 'Cohort restrictions as reported'('Adult || Outcome-balancedsubset')에는 length-of-stay > 7 days 문구가 없습니다.


**제안 1건(애매, 위 애매 2번)**
- OI-285 R52-T01 Reporting B 'Not stated' → 'Stated'(ambiguous). "The prediction has to use data available only within 24 h of admission"(EHM038 L29-30), "using the data available within 24 h of patient admission"(L111-112). D16=B는 설계·6B·6E·Reporting E만 다루며 Reporting B는 셀 목록에 없음. 분류 불가 과제의 B='Stated' 선례 R59-T01–T03. 병원 입원 기준 자료 창을 예측 시점 명시로 볼지 통합자 판단 필요.

**keep(이미 규칙·저자 결정으로 반영됨)**
- OI-266–269, OI-357–360 (R39-T01–T04 Reporting F): keep 'Stated'. D03=A 반영, Studies·Tasks E = 'None (stated)'. "without imputation"류 명시(EHM027 L22-23; 원장 OI-154/218–221 kept rev14).
- OI-272, OI-365 (R41-T01 6A. Detail): keep 'another selection based on later events'(D13=A). "we remove the last encounter while making predictions, requiring us to have at least one other encounter"(EHM029 L186-188). 답 'Chosen by what happened after that time'은 G13.
- OI-273–275, OI-362–364 (R43 Largest AUROC, R43-T01 최대 AUROC·J): keep 빈칸 / 'None of these'. D17=A(근사값 미사용). "uses 2% labels to obtain 80% AuROC"(EHM031 L410-412)는 그림 곡선의 반올림 수준이며 다른 수치 AUROC 없음(L338-412).
- OI-280, OI-281, OI-370, OI-371 (R45, R45-T01): keep 빈칸. D17=A. "AUC-ROC≈0.82"(EHM032 L361)뿐.
- OI-276–279, OI-366–369 (R44): keep. D15=A 반영: T01 Repeated 0.85 ("increased to 0⋅85 (0⋅84–0⋅87) at 72 h", EHM199 L293-294), T02 End-anchored 0.88 ("At time of discharge from the ICU, the model achieved an AUROC of 0⋅88", L300-301), Studies End-anchored 1.
- OI-282–284, OI-286, OI-373–377 (R52 설계, 과제 수, 6E, Reporting E): keep Unclassified / 'Not classified' / 'Not stated'. D16=B. SMOTE를 "at pre-processing stage"에 적용(EHM038 L646-647) 후 70/30 분할(L809), 표 2 47,796 → 86,034(L701-712).
- OI-287, OI-288, OI-378, OI-379 (R54-T01 History, 6C Detail): keep 16 / 'another length'. D11=A로 관찰 창별 4과제(T01 mort16, T02 24, T03 48, T04 8) 반영. 16 h는 12/24/48 범주가 아니므로 'another length'.
- OI-290, OI-381 (R59 Alarm use simulated): keep 'no'. 한 환자 예시 그림뿐(EHM197 L325-329), 평가 집단에 대한 경보 모의 없음(원장 OI-201 kept rev14).
- OI-291–293, OI-384–387 (R60-T01 6C, 6C Detail, History, Reporting C): keep 'Several lengths combined' / 빈칸 / 48 / 'Stated'. 시계열 "48 hours before discharge"(EHM046 L349-351), 비만성 환자 노트 "within 48 hours before discharge", 만성 환자는 "clinical notes since the patient was admitted to hospital ... in addition"(L427-430). 원장 OI-202/203/205 kept rev14.
- OI-382 (R60-T01 6A 답): keep 'Chosen by what happened after that time'. 입력이 퇴원 전 48시간 자료(L281-282, L349-351, L428)이므로 퇴원 시각이 필요함(G13). 예측 시점은 "died in 48 hours after the admission"(L271-272)과 상충하여 6B·Reporting B는 'Not stated' 유지(원장 OI-190/204 kept).

**저자 결정 대기(제안하지 않음)**
- OI-383 (R60-T01 6A. Detail, 현재 'another selection based on later events'): **D18**. 포함 기준이 퇴원에서 거꾸로 센 입력 창(48 hours before discharge, L349-351)에 달려 있어, 끝 기준이 아닌 과제에 'time counted back from the end'를 허용할지(D18)에 따라 후보가 됨. D18 결정 전에는 현재 값 유지.
- OI-270, OI-361 (R39 Specification: evaluation 'Partly'): **D23**(평가 '완전'의 요소). "We randomly divide the datasets into 10 sets ... 7 sets are used for training every time, 1 set for validation and 2 sets for test"(EHM027 L686-690): 무작위는 밝혔으나 분할 단위(환자/체류)는 없음.
- OI-271 (R41 Specification: evaluation 'Partly'): **D23**. 환자 단위 분할 비율과 수는 밝힘(EHM029 L194-196: "69.99% (5275/7537) ... of the patients"), 무작위·층화 여부는 없음.
- OI-372 (R49 Specification: evaluation 'Partly'): **D23**(D23 셀 목록에 R49 명시).
- OI-289, OI-380 (R55 Specification: who is included 'Partly'): **D23**(인용 파이프라인으로 만든 코호트 기준; D23 설명에 R55가 선례로 적힘). EHM042 L188-193 'modified version' of [9].

**범위 밖 메모**: R43-T01–T05, R45-T01은 과제 AUROC가 빈칸인데 Reporting 'G. AUROC reported (study)' = 'Stated'입니다. 같은 패턴(AUROC 빈칸 + Stated)이 31행 있어 열 정의상 관례로 보이므로 제안하지 않았습니다.


#### 제안(JSON 1건)
- **OI-324 R83 Studies Largest AUROC 0.78 → 빈칸 (ambiguous).** R83-T02의 최대값은 G2 상충(본문 0.789, EHM069 L531-533 대 표 2 0.785, L664)이라 빈칸입니다. 두 값이 모두 0.78보다 크므로 어느 쪽이 맞든 연구 최대값은 0.78이 아닙니다. 게다가 0.78은 같은 과제의 상충 없는 값 0.783(Imputed-70 CNN, L576, L678)보다도 작습니다. G2를 그대로 적용하면 빈칸이고(R114 선례: 과제 최대가 빈칸이면 Studies도 빈칸), R12/R35 관행(남은 칸에서 다시 계산)을 따르면 최소 0.783이어야 합니다. 통합자 규칙 질문(OI-766)과 함께 정해야 합니다.

#### 유지(keep)
- **OI-233 R65 Validation 'Only on the same data' 유지(애매).** 'Data is split temporally'는 초록(EHM051 L19-21)에만 있습니다. 방법은 '80/20% 분할, 대조군 hold-out 5,064건'(L130-136)만 밝히고 기간 경계나 평가 자료의 시기를 말하지 않습니다. 코드북의 'Development and evaluation data sets named separately'를 충족하지 못하므로 R18(기간 분할 = 이후 시기)을 적용할 근거가 없습니다. 같은 질문이 OI-465와 OI-573에 아직 열려 있습니다.
- **OI-234 R66 'A fixed value; Another method' 유지.** "filled the data with the nearest neighbour value"(EHM196 L150-152)는 시간상 가장 가까운 값으로 채운 것입니다. R45의 'values from the closest time point'를 'Another method'로 정한 선례(round12 OI-195, G8/R3)와 같습니다. 측정이 없으면 정상값으로 채움(L153-156) → 'A fixed value'.
- **OI-235 R66 Databases 'MIMIC-III; MIMIC-IV' 유지, 과제 추가 없음.** MIMIC-IV 적용은 같은 라벨(ICU 입실 48시간 후 사망)을 같은 변수·매개변수로 다시 평가한 것입니다(L358-366). AUROC는 보충 표에만 있어 본문에 없습니다. 라벨이 다른 R20 보충 실험(D04)과 다르므로 새 과제가 아닙니다. Databases에는 이미 들어 있습니다.
- **OI-236, OI-240 R69 Form 'Summary values (no time order)', Grid width 빈칸 유지(애매).** 구간은 '0–4 h after ICU admission, 0–7 days prior, 7–30 days prior, 30–180 days prior, 180 days-any time prior'로 폭이 서로 다릅니다(ETM056 L113-115). 각 구간 값은 이진 희소 행렬로 바뀌어 feed-forward 신경망에 들어갑니다(L121-124, L136). G11의 격자 선례(R6, R14, R18, R9)는 모두 같은 폭의 구간이었고, 코드북은 격자 세부 필드를 '규칙적 시간 격자에만' 씁니다. 그래서 바꾸지 않습니다. 다만 G11 문구('연속 구간별 요약을 이어 붙이면 시간 격자')가 폭을 요구하지 않으므로, 불규칙 구간에 G11을 적용할지는 통합자가 확인해야 합니다.
- **OI-237 R69 Specification: input processing 'Partly specified' 유지.** OI-662에서 이미 해결되었습니다(결측 처리 명시 안 됨 → Partly).
- **OI-238, OI-388 R74 'Events in the order recorded' 유지.** "The EHR data consists of patients' time-ordered records … Tp is the number of records"(EHM060 L243-252)는 기록 순서의 서열을 밝힌 것이고, 재표본추출이나 격자는 언급하지 않습니다.
- **OI-239 R75-T01–T04 네 과제 유지.** D11=A(창마다 다른 과제)에 따라 rev14에서 R75는 8/16/24/48 h 네 개의 끝 기준 과제입니다.
- **OI-241 R70, OI-242·OI-389 R78 'Deep learning; Survival model' 유지.** R22에 따라 신경망 생존 모델은 구조로 정하고(DeepSurv형 'feed-forward neural networks … partial likelihood', ETM065 L145-148 → Deep learning), Cox와 RSF(L43, L158)는 Survival model로 둡니다. R70(CPH/Fine-Gray, RSF, DeepSurv, DeepHit, LSTM 기반 Deep-CSA, EHM057 L742-782)도 같습니다.
- **OI-294–297 R85-T01 Reporting A–D 유지(A Not stated, B/C/D Stated).** R13: Reporting A–D에는 'Does not apply'를 쓰지 않습니다(round12 OI-223–226과 같음).
- **OI-298, OI-390 R164-T01 Reporting F 'Stated' 유지.** D03=A가 반영되었습니다(Studies/Tasks E 'None (stated)'). 근거: "without additional data imputation"(EHM162 L384).
- **OI-299–306 R173 CDSL 과제 추가 안 함, Largest AUROC 0.922 유지.** D14=A(포함 기준 미충족)입니다. 원장 OI-168과 OI-228은 kept 상태입니다. R173-T03 행은 없으므로 셀 제안도 없습니다.
- **OI-311 R81 Algorithm families 유지.** 'Deep learning'(CAE 특징 추출기, G7/G11)은 이미 들어 있습니다(EHM067 L481-492). CAE+얕은 분류기 값을 AUROC_records에서 어느 하위 계열로 둘지는 채택된 규칙이 없습니다. R31(OI-352, CNTF+LSTM → lasso LR)과 함께 통합자 규칙 질문으로 남깁니다.
- **OI-312–316 R81-T01 단일 시점 유지(6B Not stated, 6E 'The one record of each ICU stay', 과제 수 단일 1 / 끝 기준 0).** 예측 시점은 밝히지 않았습니다. 끝 배치는 전 체류 요약과 재원기간 특징으로만 암시됩니다(EHM067 L288-289, L649-652). R15에 따라 G15를 적용하지 않습니다.
- **OI-317 R90 Largest cohort 30000 'patients' 유지.** OI-665와 OI-666에서 해결되었습니다(50개 병원 × 600명의 인쇄된 표본 합, ETM079 L151-155).
- **OI-318 R95 Grid width 'finer than 1 h' 유지.** D12=A가 반영되었습니다.
- **OI-325–327 R97-T01 6D 'Death within a set time of another starting point' / 'per hospital stay', Reporting D 'Stated' 유지.** "mortality prediction at the last hospital stay"(EHM088 L702-703)와 "predict the clinical outcome at the next visit"(L418-421)가 근거입니다. 코드북은 사망 창의 시작에 'per hospital stay'를 두고 'A death window without a set length still has a start'라고 정합니다. R147, R159, R160과 같은 코딩입니다.
- **OI-391 R173 Missing values 'Interpolation' 유지.** OI-681에서 해결되었습니다(주 모델 ViTiMM 입력, EHM174 L357-359. MeTra 평균 채움은 비교 모델의 처리).

#### 저자 결정 대기(제안하지 않음)
- **OI-319, OI-320, OI-321, OI-322, OI-323, OI-328, OI-329 (R99 표 5–7): D19.** R99 Algorithm families(OI-323)는 rev14에서 'Deep learning'으로 바뀌었는데, 이것도 D19 결과에 따라 달라집니다.

#### 구조·일괄 점검 항목
- **OI-307(round04 구조 세트):** rev14에 반영되었습니다. 근거: R76-T01–T05 끝 기준(D05), R31-T02와 R54 끝 기준(D06=B, D11=A로 R54-T01–T04), R28-T02와 R44-T02 끝 기준 새 과제(D15=A), R164-T01 단일 시점 유지(D06=B). 연도(R12 2017→2018, R89 2023→2022)는 아직 반영되지 않았습니다. D10=A와 함께 마지막에 반영할 예정입니다(round11/12 integration.md).
- **OI-308(Place of death 'Sources disagree'와 6D):** rev14에서 'Sources disagree' 34개 과제는 모두 6D 'Not stated', 세부 빈칸, Reporting D 'Not stated'입니다(G20). 반영 완료입니다. 범위 밖 참고: Place of death 'Not stated'인데 6D가 'Death before the end of the stay'인 과제가 2개 있습니다.
- **OI-310(Cohort rules 키워드 오탐):** 'Cohort restrictions as reported'와 Cohort rules를 다시 훑었으나 micu/nicu/'present' 오탐은 없었습니다. 범위 밖 참고: R176의 restriction 문구('[audit] first ICU admission only')에는 연령이 빠져 있지만, 'A lower age limit'은 원문 'age ≥18 years'(EHM176 L235)와 맞습니다.
- **OI-392(round05 구조 세트):** 반영되었습니다. 근거: R88-T01과 R94-T01은 D01=C로 유지(R88 Largest cohort 41894 유지가 맞음), R173-T01 삭제, R10 단일 1/끝 기준 1(D08), R12-T03 'Once, at a random time during the ICU stay'(D09), R81-T01 단일 시점 유지(R15), R157 끝 기준과 R114 분류 불가(D07). 연도만 D10과 함께 남아 있습니다.

## 저자 결정 대기 항목(제안하지 않음)
- D18: OI-383(R60-T01 6A. Detail), R21-T01 6A. Detail(OI-255 묶음 참고)
- D19: OI-319, OI-320, OI-321, OI-322, OI-323, OI-328, OI-329(R99 표 5–7), Studies R99 Algorithm families(rev14 변경 셀)
- D22: OI-243, OI-330(R1-T01 Reporting F, complete-case 삭제). R34 결측 토큰(OI-262, OI-263)은 지금 keep이지만, D22 범위가 토큰까지 넓어지면 다시 봐야 합니다.
- D23: OI-260, OI-350(R28), OI-270, OI-361(R39), OI-271(R41), OI-372(R49), OI-289, OI-380(R55)

## 범위 밖 참고(제안하지 않음)
- Place of death가 'Not stated'인데 6D가 'Death before the end of the stay'인 과제가 2개 있습니다.
- Studies R101의 restriction 문구에 "ICU only once"가 있는데, Cohort rules는 'A lower age limit'뿐입니다. 원문은 확인하지 않았습니다.
- R43-T01–T05와 R45-T01은 과제 AUROC가 빈칸인데 Reporting 'G. AUROC reported (study)'는 'Stated'입니다. 같은 패턴이 31행 있어 관례로 보입니다.
- 연도 수정(R12, R89)은 D10과 함께 마지막에 반영할 예정이며, 아직 반영되지 않았습니다.

VERDICT: ISSUES_FOUND
