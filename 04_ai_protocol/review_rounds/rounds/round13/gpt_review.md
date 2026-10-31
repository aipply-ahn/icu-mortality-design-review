# 라운드 검수 — gpt (Codex, 명령 실행 없이 자료를 프롬프트로 전달)

대상: R1, R5, R12, R14, R20, R21, R23, R28, R29, R31, R32, R34, R36, R37, R38, R39, R41, R43, R44, R45, R49, R52, R54, R55, R59, R60, R65, R66, R69, R70, R74, R75, R76, R78, R81, R83, R85, R88, R89, R90, R94, R95, R96, R97, R99, R117, R123, R151, R160, R161, R163, R164, R173, R180, R183; 미결 항목 392개
제안 62개

### 호출 1 (R1, R5, R12, R14)

제공된 R1·R5·R12·R14의 Studies, Tasks, Reporting 코딩값과 원문을 대조했습니다. 셸 명령이나 외부 검색은 사용하지 않았습니다.

확정 가능한 결과는 R12 출판연도 2018 수정이며, OI-770 지시대로 마지막 구조 단계에서 반영할 항목입니다. OI-309의 R5 세 과제와 R14 과제는 R15에 따라 현재 단일 시점 설계를 유지합니다.

저자 결정 대기 항목:
- OI-164, OI-206, OI-243, OI-330, OI-405, OI-504: D22.
- OI-230의 미결 부분: D18.

나머지 미결 항목은 이번 자료만으로 저자 결정 대상 여부까지 확정할 수 없습니다. D18–D25의 결정문이 제공되지 않았으므로 D 번호를 임의로 배정하거나 해당 항목의 값을 제안하지 않았습니다. 여기에는 R1 사망 정의, R5 6A 상세 범주, R5 정보 가용성 보고 상태와 관련된 항목들이 포함됩니다.

또한 rev14 변경 23셀 목록과 AUROC_records·End_anchored의 현재 행이 제공되지 않았습니다. 따라서 변경 23셀 검수 및 모든 시트의 전수 검수 완료로 처리할 수 없습니다. 위 목록에 없는 셀을 모두 ‘유지 확정’한 것은 아닙니다.

### 호출 2 (R20, R21, R23, R28)

제공된 R20·R21·R23·R28의 Studies, Tasks, Reporting 셀을 원문과 대조했다. 셸이나 외부 도구는 사용하지 않았다. 위 목록은 유지 제안 1건, AUROC 목록 정리 1건, 명백한 오류 수정 2건이다.

저자 결정 대기 항목은 다음과 같이 보류한다.

| OI | 결정 |
|---|---|
| OI-142, OI-255, OI-256, OI-257, OI-258, OI-259, OI-345, OI-346, OI-347, OI-348, OI-349, OI-417, OI-418, OI-688, OI-751 | D18 |
| OI-212, OI-260, OI-350, OI-421, OI-525 | D23 |

R21의 최대 코호트와 단위는 빈칸 유지가 타당하다. 원문은 “select 1,304 patients”(L226)와 “4,500 patients were included in our analysis”(L364)를 함께 보고하며, 두 수의 관계를 설명하지 않는다(G2).

R23의 모델 비교=no와 최대 AUROC=0.852는 유지한다. Table 1의 다른 수치 모델은 “results of LR and LSTM are taken from [10]”(L617–618)이며, 이 연구가 평가한 추가 모델의 그림에는 제공된 자료상 인쇄 수치가 없다. AUPRC=0.519는 명시되지만(L614–616), 42,276명 중 4,493명이라는 사망률(L555–556)이 실제 사망 과제 평가 집합의 사망률인지 확인되지 않아 AUPRC with the death rate=no도 유지한다.

검수 한계: rev14 변경 23셀의 목록, AUROC_records 현재 행, D18–D25 결정문 전체 및 보충자료는 제공되지 않았다. 따라서 변경 셀별 검증 완료나 보충자료까지 포함한 전수 검증 완료로 처리할 수 없다. 위에서 별도로 지적하지 않은 제공 셀에는 명백한 오류 수정 제안이 없다.

### 호출 3 (R29, R31, R32, R34)

제공된 R29·R31·R32·R34의 Studies, Tasks, Reporting 값을 원문과 대조했습니다. 위 []는 검수가 모두 통과했다는 뜻이 아니라, 저자 결정 대기 항목을 제외하고 확정적으로 제출할 셀 수정 제안이 없다는 뜻입니다.

검수 한계:
- rev14 변경 23셀의 목록이 제공되지 않아, 변경 셀을 특정한 검증은 할 수 없습니다.
- D18–D25의 결정 내용과 적용 대상 목록이 없습니다. D22 이외의 번호를 추정해 붙이거나, 해당할 가능성이 있는 미결 항목을 임의로 결정하지 않았습니다.
- AUROC_records와 End_anchored의 현재 행은 제공되지 않아 해당 시트의 셀 대조는 수행하지 못했습니다.

미결 항목 처리:

| 항목 | 검수 결과 |
|---|---|
| OI-151, OI-262, OI-263, OI-533, OI-534, OI-535 | D22 |
| OI-261, OI-527, OI-735 | 결정 보류. R29 L466–468: “the values for coming days are padded by the latest available data to acquire complete sequences.” 미래 구간 패딩이라는 사실은 명시돼 있지만, 이를 결측 채움으로 포함하는지는 규칙 결정이 필요합니다. D 번호는 제공 자료에서 확인할 수 없습니다. |
| OI-351, OI-422, OI-528 | 결정 보류. R29 L160–161: “age >15 years and length of stay ≥10 days.” ICU 체류라고 명시하지 않은 LOS를 ICU 체류 기준으로 바꿀 수 없습니다. 현재 6A Detail 범주를 허용하는지에 관한 저자 결정과 D 번호가 필요합니다. |
| OI-352, OI-423, OI-529, OI-765 | 결정 보류. R31 L457–461: “we use a two-layer LSTM network”, “the RNN model is jointly learned with the CNTF model.” L802–803: “Finally we use a lasso regularized logistic regression to perform the binary classification.” 학습 표현층과 최종 분류기의 구조는 명시돼 있습니다. 계열을 함께 코딩하는지에 관한 저자 결정과 D 번호가 필요합니다. |
| OI-353, OI-424, OI-530 | 결정 보류. R31 L577–579: “4,590 adult patients with length-of-stay longer than 7 days”. 현재 “ICU stay longer than the prediction time”의 ICU 기준은 이 문구로 확인되지 않습니다. 6A Detail 범주에 관한 저자 결정과 D 번호가 필요합니다. |
| OI-354, OI-425 | 결정 보류. R31 L837–841: “Finally at discharge”, “data accumulated over the whole hospital stay.” 현재 Detail의 “end of the ICU stay”는 원문의 hospital stay와 다릅니다. 다만 대체 범주가 미결이므로 수정값은 제안하지 않습니다. |
| OI-426, OI-427, OI-531, OI-532 | 결정 보류. R31 L804–807: “the AUROC value for the second day is obtained by considering the patient representations within the first two days”; L840–841: “data accumulated over the whole hospital stay.” 병원 체류 누적 입력을 “Everything since ICU admission”으로 유지할 근거는 충분하지 않습니다. 대체 범주에 관한 저자 결정과 D 번호가 필요합니다. |
| OI-736 | 결정 보류. R34 L112–113: “adult patient data”. 수치 연령 하한은 명시되지 않았습니다. adult만으로 하한 범주를 부여하는지에 관한 저자 결정과 D 번호가 필요합니다. |

주요 현재 값 확인:
- R29의 최대 AUROC 0.8505는 유지합니다. L765–766: “eLSTM (AUC = 0.8505)”. Table 2의 0.8451은 반복 실험의 평균이므로 두 값 자체를 수치 충돌로 처리하지 않습니다.
- R29의 AUPRC with the death rate = no는 유지합니다. 수치 AUPRC와 분석 코호트의 사망 수는 있지만, L552–554의 “90% of the dataset is chosen as training data”는 무작위·층화 분할을 명시하지 않습니다. 평가 자료의 사망률도 명시하지 않습니다.
- R31의 모델 비교 yes와 단계 1은 유지합니다. L837–838: “Finally at discharge, all models achieve AUROC of 0.85”. 동일 과제의 복수 모델 AUROC가 명시돼 있습니다.
- R32의 AUPRC with the death rate = yes는 유지합니다. L657: “19,107 negative instances and 634 positive instances”; L1398–1400: “Bidirectional LSTM”, “0.8854”, “0.3184”. 평가 기록의 정확한 양성·음성 수와 수치 AUPRC가 함께 있습니다.
- R34의 모델 비교 no는 유지합니다. 자체 모델 변형 비교는 그림에만 있고 제공 원문에는 비교 변형의 수치 AUROC가 없습니다. 임상 점수는 L665–667의 “calculated in Harutyunyan et al.”처럼 다른 연구에서 계산한 값이므로 비교 모델로 세지 않습니다.
- R34의 Calibration reported = no는 유지합니다. “calibrated uncertainty”와 “calibrated confidence estimates”는 예측 사망위험과 관측 사망빈도의 일치 평가를 명시하지 않습니다.

누락된 D18–D25 내용과 변경 셀 목록이 있어야, 위 보류 항목의 정확한 D 번호 연결과 rev14 변경 셀 검증을 완료할 수 있습니다.

### 호출 4 (R36, R37, R38, R39)

제공된 R36–R39의 Studies·Tasks·Reporting 값을 원문과 대조했다. 셸이나 외부 자료는 사용하지 않았다. 명백한 수정은 R39의 6B 세부 시간 4셀이다. OI-308에 해당하는 R36·R38의 6D는 이미 Not stated로 반영되어 있어 유지한다.

다만 rev14 변경 셀 목록과 D18–D25의 내용·항목별 연결표는 제공되지 않았다. 따라서 특정 셀의 rev14 변경 여부를 확인하거나, 다음 미결 항목에 정확한 D 번호를 붙이는 작업은 완료할 수 없다. D 번호를 추정하여 제안하지 않았다.

- R37 코호트 수·단위: OI-264/265, 355/356, 428/429, 536/537. 원문은 “We use the cohort of 33,678 unique patients”(L364–365)라고 하지만, 과제별 표본 수는 보충자료로 돌린다(L370–372). 공통 코호트를 사망 과제의 실제 분석 코호트로 인정할지에 관한 저자 결정 연결이 필요하다.
- R39 결측 처리: OI-266–269, 357–360, 430–433, 538–541. “we don’t need to impute the missing values”(L22–23)는 명시되어 있다. 현재 Studies의 None (stated)와 Reporting의 Stated는 이 진술과 부합하지만, 관련 저자 결정 번호를 확인하지 못해 미결 해소 제안으로 제출하지 않았다.
- R39 평가 명세: OI-270/361/434. 무작위 10개 집합, 학습·검증·시험 7:1:2, 검증자료를 이용한 매개변수 선택, 시험 AUROC는 명시되어 있다(L686–694). Fully specified의 필수 요소를 정하는 저자 결정 연결이 필요하다.
- R39 척도화: OI-542. 최소·최대값을 사용하는 식은 value embedding 내부에 있다(L267–340). 이를 전처리 척도화로 셀지에 관한 저자 결정 연결이 필요하다.

추가 확인: R36의 코호트 수 빈칸은 유지할 근거가 있다. Figure 2는 5,147 documents(L311–314), 본문은 양성 2,562와 음성 2,587, 합계 5,149를 보고한다(L504–511). G2에 따라 임의로 한 값을 선택하지 않는다.

R38의 AUPRC with the death rate = no도 유지한다. 수치 AUPRC는 있지만, 보고된 사망률은 전체 자료의 값이며(L207–208), 평가자료 사망률이나 무작위·층화 분할은 명시되지 않았다.

### 호출 5 (R41, R43, R44, R45)

제공된 R41·R43·R44·R45의 Studies, Tasks, Reporting 셀을 원문과 대조했습니다. 셸 명령과 외부 검색은 사용하지 않았습니다. 명백한 수정은 R43의 성인 제한 누락 1셀입니다.

미결 항목 중 결정 가능한 항목은 JSON에 기록했습니다. 나머지는 아래와 같습니다.

- **R41 6A 상세:** OI-272·365·435·544. “we remove the last encounter while making predictions”(L186–188)는 이후 encounter를 요구하는 선택을 뒷받침합니다. 현재 `another selection based on later events`는 의미상 부합합니다. 다만 관련 저자 결정의 적용 여부를 확인할 수 없어 확정 제안은 보류합니다.
- **R43 본문 80% AUROC:** OI-273·274·275·362·363·364·436·437·438·545·546·547. 원문은 “obtain 80% AuROC for 1-year mortality prediction”(L412)라고 직접 명시합니다. ≈ 기호나 approximately는 없습니다. 따라서 이를 단순 그림 추정치라고 단정할 수 없습니다. 관련 저자 결정 확인 전에는 빈칸 유지 또는 0.80 입력을 확정하지 않습니다.
- **R44 과제 분리:** OI-229·276·277·278·279·366·367·368·369·439·440·441·442·548·549·550·551. 입실 후 평가와 퇴실 전 평가는 원문에 모두 명시됩니다: “we also evaluated the predictive performance relative to the time of discharge”(L299–300). 현재 분리를 전제로 하면 T01의 0.85(L294), T02의 0.88(L301–303), End-anchored 과제 수 1은 근거와 일치합니다. OPEN_ITEMS에도 구조 변경의 다른 부분은 이미 적용되었다고 적혀 있으므로 이를 되돌릴 근거는 없습니다.

**확인 한계:** `target_changed_cells.json`의 23셀 목록과 `author_decisions/decisions.json`의 D18–D25 본문·항목 대응표가 제공되지 않았습니다. 따라서 rev14 변경 셀을 특정하여 검증하거나, 보류 항목에 정확한 D 번호만 배정하는 작업은 완료할 수 없습니다. D 번호를 추정해서 기재하지 않았습니다. AUROC_records와 End_anchored의 실제 행도 제공되지 않아 해당 시트의 누락·일치 여부는 확인하지 못했습니다.

### 호출 6 (R49, R52, R54, R55)

제공된 R49·R52·R54·R55의 Studies, Tasks, Reporting 값을 원문과 대조했습니다. 셸과 외부 검색은 사용하지 않았습니다. 명백한 수정 제안은 R52-T01의 History (h) 1셀입니다.

다만 target_changed_cells.json의 변경 전후 목록, D18–D25의 결정 내용, End_anchored·AUROC_records·AUROC_pairs 행은 제공되지 않았습니다. 따라서 rev14 변경 셀 확인과 전체 시트 검수 완료를 선언할 수 없으며, 저자 결정 대상의 D 번호도 추정하지 않았습니다.

미결 항목 처리:

- OI-186, OI-289, OI-380, OI-455, OI-564: D23.
- OI-282–286, OI-373–377, OI-447–452, OI-556–561: R52 설계와 그에 종속된 셀. D18–D25의 적용 범위를 확인할 수 없어 결정값 제안을 보류합니다. 원문은 “For each patient, we considered a vector”라고 기술하고(R52 L536–538), SMOTE는 “at pre-processing stage”에 적용했다고 명시합니다(L645–652). 합성 표본이 평가 자료에 들어갔는지는 명시하지 않습니다.
- OI-287–288, OI-378–379, OI-453–454, OI-562–563: R54 관찰창 변형의 과제 통합 여부. 해당 D 번호 확인 전에는 제안하지 않습니다. 원문은 “different observation windows (TO = 8/16/24/48)”라고 명시합니다(R54 L988).
- OI-372, OI-445, OI-554, OI-654: R49 evaluation 완전 명세의 요건에 관한 항목. 해당 D 번호 확인 전에는 제안하지 않습니다. 분할은 “based on class distribution with 70%/10%/20% ratio”(R49 L341–343), 튜닝은 “on the validation set”(L713–717), 요약은 “report the average performance”(L719–721)로 기술되어 있습니다.
- OI-446: R49 최초 출판연도에 preprint를 포함하는 규칙과 해당 D 번호가 필요합니다. 제공 원문은 arXiv 판이며 “arXiv:2011.12349v2”가 인쇄되어 있습니다(R49 L43). 이것만으로 저널의 최초 온라인 출판연도를 변경하지 않았습니다.

추가로 원문과 직접 맞지 않는 두 지점은 확인했으나, 사용할 기존 범주 또는 저자 결정의 적용 여부를 확인할 수 없어 JSON 수정안에는 넣지 않았습니다.

- R54 Grid width: 현재 1 h만 기재되어 있으나 원문은 “each vital sign variable was aggregated into a one-hour interval, whereas each laboratory variable was aggregated into an eight-hour interval”이라고 명시합니다(R54 L643–645). 두 입력 격자를 표현하는 기존 워크북 값을 확인해야 합니다.
- R54-T01–T04의 6B. Detail = 0–6 h before: 원문은 사건 기준을 “the last time point at which vital signs or laboratory measurements were taken or the deathtime variable”로 기술하며(R54 L675–679), 음성군은 퇴원 전 관찰창으로 정의합니다(L682–683). 고정된 0–6시간 간격의 근거는 확인되지 않습니다. 관찰창 과제 구조 및 관련 D 결정과 함께 처리해야 합니다.

수치 대조에서는 R49의 과제 최대 AUROC 0.8835·0.8755, R52의 0.872, R54의 0.88·0.88·0.91·0.88, R55의 0.78·0.83이 인쇄값과 일치합니다. R54의 ICU 하위군 AUROC 0.92는 G16에 따라 과제 최대값에 포함하지 않습니다.

### 호출 7 (R59, R60, R65, R66)

제공된 R59·R60·R65·R66의 Studies, Tasks, Reporting을 원문과 대조했습니다. 위 []는 ‘오류 없음’이 아니라, 저자 결정 대기 항목을 제외하라는 조건을 현재 자료만으로 적용할 수 없어 확정 제안을 보류했다는 뜻입니다.

검수에 필요한 다음 자료가 제공되지 않았습니다.

- D18–D25의 내용 및 적용 항목: 어떤 OI에 어느 D 번호만 적어야 하는지 확인할 수 없습니다.
- target_changed_cells.json의 23셀 목록: rev14 변경 셀을 식별할 수 없습니다.
- 보충자료 본문과 AUROC_records 코딩값: 해당 수치의 전수 검증은 불가능합니다.

미결 항목의 원문 근거는 다음과 같이 확인했습니다. 아래는 결정값 제안이 아닌 근거 확인입니다.

| 항목 | 원문 확인 및 남은 판단 |
|---|---|
| R65: OI-233, OI-465–466, OI-573–574 | L19–21에 “Data is split temporally”와 “simulated prospective hold-out validation”이 명시됩니다. 방법 L131–136의 80/20 분할 기술은 시간 분할을 부정하지 않습니다. 적용되는 D 번호 확인이 필요합니다. |
| R66: OI-234 | L149–151: “When there was a continuous variable that was missing at a point in time, we filled the data with the nearest neighbour value.” 시간상의 최근접 보간 또는 학습 기반 k-NN 대치라고 추가로 명시하지 않았습니다. 현행 “A fixed value; Another method”를 뒤집을 명시적 방법 설명은 확인되지 않았습니다. |
| R66: OI-235 | L359–362: “TCN to predict the patients’ mortality risk 48 h after ICU admission in MIMIC IV (version 1.0) with the same clinical variables and model parameters as that used in MIMIC III.” MIMIC-IV 사용은 명시되지만, 이것만으로 별도 과제 추가나 외부 검증 경로를 확정할 수는 없습니다. 보충표와 적용 D 번호가 필요합니다. |
| R59: OI-290, OI-381, OI-458, OI-567 | L327: “the alarm is turned on with only the 12-hour model.” L329는 이를 “An illustrative example”이라고 명시합니다. 단일 사례를 Alarm use simulated로 인정하는 규칙의 D 번호가 필요합니다. |
| R60: OI-291–293, OI-382–387, OI-459–464, OI-568–572 | L271–272: “whether the patient died in 48 hours after the admission”; L350–351: “48 hours before discharge”; L428: “clinical notes within 48 hours before discharge”; L429–430: “clinical notes since the patient was admitted to hospital will be introduced in addition.” 예측·결과 시점 표현의 불일치와 만성 환자의 추가 입력을 모두 확인했습니다. 관련 셀의 결정은 적용 D 번호 확인 전 보류합니다. |
| R59: OI-725, OI-752–757 | L190–194에 양성 사례의 시점을 사건 발생에서 거슬러 선택하고, 선택한 예측시점까지의 입력을 수집한다고 명시합니다: “we randomly chose some of the time points within T” 및 “from the event onset for positive instances”. 비 end-anchored 과제의 6A에 관한 build hold를 해제할 D 번호가 필요합니다. |

그 밖의 주요 확인 사항:

- R59의 최대 코호트 빈칸은 유지할 근거가 있습니다. L95의 21,738과 L223·229의 21,732가 충돌합니다(G2).
- R59의 AUPRC 수치는 L308에 있지만, 평가 코호트 사망률은 L223·240–242와 L348이 서로 다릅니다. 사망률을 임의 선택하여 현행 no를 변경하지 않았습니다.
- R60의 최대 AUROC 0.861은 L763–765와 일치합니다. 수치 사망률은 제공 원문에 없어 AUPRC with the death rate의 no와 모순되지 않습니다.
- R65의 23,944는 L128 및 L293–294, 두 과제 최대 AUROC 0.894·0.877은 L330–331·366–367과 일치합니다. 평가 분할 사망률과 AUPRC도 함께 보고됩니다.
- R66의 21,139 ICU stays는 L20 및 L133–134의 분할 합계와 일치합니다. 최대 AUROC 0.865는 L280과 일치합니다.
- R65·R66의 본문 보정 평가는 Brier 점수에 근거합니다. 이를 이유로 Calibration reported를 yes로 바꾸지 않았습니다.
- R66의 임상 점수 값은 L292에서 다른 연구에서 가져왔다고 명시하므로, 해당 값을 근거로 임상 점수 계열을 추가하지 않았습니다(R27·R32).

이 검수는 미결 항목 해결 및 rev14 변경 셀 검증이 완료된 것으로 처리하면 안 됩니다. D18–D25와 변경 셀 목록이 있어야 요청한 최종 판정 형식으로 확정할 수 있습니다.

### 호출 8 (R69, R70, R74, R75)

제공된 R69·R70·R74·R75의 Studies, Tasks, Reporting 값을 원문과 대조했다. 셸 명령과 외부 검색은 사용하지 않았다.

검수 한계:
- rev14 변경 23셀의 목록이 없어 변경 셀을 특정한 검증은 할 수 없다.
- D18–D25의 결정문과 OI 대응표가 없다. 따라서 해당 항목에 D 번호만 적으라는 요구는 정확히 수행할 수 없다. 위 유지 의견 중 저자 결정 대기 대상과 겹치는 것은 통합 전에 제외해야 한다.
- AUROC_records와 End_anchored의 실제 행은 제공되지 않아 직접 대조하지 못했다.

확인한 사항:
- R69: 코호트 38,867명, 예측시점 ICU 입실 4시간 후, 예측시점 이후 168시간의 병원 사망은 원문과 맞는다. 현재 History와 6D 상세값은 수정이 필요하다.
- R70: 알고리즘 계열은 확정 규칙 R22로 유지할 수 있다. C-index 비교만 있으므로 AUROC 모델 비교=no도 유지한다.
- R74: 시간순 기록 입력과 세 과제의 최대 AUROC 0.7712/0.7675/0.7673은 원문과 맞는다. 병원 사망과 ICU 사망의 표현 충돌을 Not stated/Sources disagree로 처리한 것도 유지한다.
- R75: 끝 기준 설계, ICU 사망, AUPRC와 사망률 보고는 유지한다. 수치 AUPRC는 Table III, 사망률 9.75%는 L458–459, 층화 분할은 L470–471에 명시되어 있다.

결정 보류 항목:
- OI-236/OI-240: 불균등하고 마지막 구간의 상한도 없는 구간별 요약 입력을 시간 격자로 볼지에 대한 규칙이 필요하다. R69 L114–120: “For each time interval” 및 “patient-level mean, minimum and maximum.”
- OI-239/OI-474/OI-475/OI-578/OI-579: R75의 W=8/16/24/48시간을 과제 네 개로 둘지 하나로 합칠지는 기존 규칙만으로 확정하지 않았다. L202–206: “a fixed time window W (8h, 16h, 24h, and 48h)” 및 “before the last recorded vital sign or lab value.”
- OI-469/OI-576: R70 L816–818은 “closer to the real survival curves”라고 명시한다. 다만 제공 자료에는 Figure 3의 실제 곡선이 없어 관측 곡선의 산출 방식과 비교 단위를 확인할 수 없다. calibration=no의 확정 유지 또는 yes 변경은 보류한다.
- OI-638: R70은 원인별 사망과 병원 내 추적을 모두 명시한다. L713–719: “died of septicemia” 및 “discharged from the hospital and lost to follow-up”; L965–967: “in-hospital survival statuses”. 두 정보를 보존할 채널 결정이 필요하며 D 번호는 확인할 수 없다.

추가로 통합자가 확인할 명백한 불일치:
- R70에는 MIMIC-III septicemia 사망 분석이 명시되지만(L709–719, L733–735), 제공된 다섯 MIMIC-III 과제에는 septicemia가 없다. 행 추가에 필요한 구조를 별도로 점검해야 한다.
- R75의 격자 폭은 활력징후 1시간, 검사값 8시간이다(L212–217). 현재 1시간만 기록한 값은 전체 입력을 충분히 표현하지 못한다. 허용 범주가 제공되지 않아 새 범주를 제안하지 않았다.
- R75의 끝까지 간격은 고정 0–6시간이라고 명시되지 않는다. 기준은 “last recorded vital sign or lab value”(L205–206)이므로 네 과제의 6B 및 상세값을 재검토해야 한다.

### 호출 9 (R76, R78, R81, R83)

제공된 R76·R78·R81·R83의 Studies, Tasks, Reporting 값을 제공 원문과 대조했다. 셸 명령과 외부 자료는 사용하지 않았다. AUROC_records·End_anchored의 실제 행, rev14 변경 23셀 목록, D18–D25의 내용은 제공되지 않아 그 부분까지 검수가 완료되었다고 판단할 수 없다.

- R78의 OI-242·389·476은 R22로 해결된다. 현재 연구 단위 계열을 유지한다. C-index를 AUROC로 쓰지 않은 것과 보정 보고 yes도 원문에 부합한다.
- R81의 OI-312–316은 R15로 해결되며 모두 현재 값을 유지한다.
- R76에는 성인 코호트 제한 누락과 장기 사망 과제 4개의 사망 장소 과잉 코딩이 있다. 1년 창 8760시간과 과제별 최대 AUROC는 유지한다.

추가로 원문과 직접 다른 내용은 다음과 같다.

- R76-T01–T05의 6B. Detail ‘0–6 h before’는 근거가 없다. 원문은 “[CLS] token equal to the total ICU length of stay”(457–459줄)라고 명시한다. 끝 기준 설계는 유지하되, detail에는 ICU 체류 끝 시점이라는 내용을 반영해야 한다. 허용된 detail 값 목록이 없어 새 자유 서술 값을 JSON에 제안하지 않았다.
- R83-T02·T03의 ‘within 24 h’는 정확한 창을 표현하지 못한다. 원문은 입력 종료 후 12시간 간격을 둔 다음 12시간 동안의 사망을 예측한다(148–160줄). G12에 따르면 gap 뒤에서 시작하는 창 길이는 12시간이다. 다만 관련 D18–D25 내용이 없어 6D와 Death window 변경 제안은 보류했다.

다음 미결 항목도 D18–D25와의 대응을 확인하기 전에는 값 제안을 보류한다.

- OI-311·477·580: R81은 CAE의 학습 특징을 얕은 분류기에 전달한다고 명시한다(481–494줄). 현재 Deep learning 포함은 G7/G11과 부합하지만, 결합 모델의 AUROC_records 계열 배정은 별도 확인이 필요하다.
- OI-324·478·581·766: R83의 최대값은 본문 0.789(531–533줄)와 Table 2의 0.785(661–666줄)가 충돌한다. 충돌하지 않는 0.783도 있다(576줄, 678줄). 현재 연구 최대 0.78은 ‘나머지 유효 수치 중 최대’도 아니다. 충돌 시 연구 최대를 비울지에 대한 저자 결정을 적용해야 한다.

D18–D25의 내용과 항목 대응표가 없어 해당 D 번호를 정확히 적을 수 없으며, 번호를 추정하지 않았다.

### 호출 10 (R85, R88, R89, R90)

제공된 R85·R88·R89·R90의 Studies, Tasks, Reporting 셀을 원문과 대조했다. 위 JSON은 미결 항목 중 현재 규칙으로 유지 결정을 내릴 수 있는 10개 셀이다. 추가로 확정할 명백한 오류는 아래 연도 항목 외에는 식별하지 못했다.

- OI-294–297: R13에 따라 R85 Reporting A–D의 현재 값을 유지한다.
- OI-584–589: D01(C)로 보류 사유가 해소되었다. R88-T01과 관련 사망 정의·24시간 창·AUROC를 유지한다.
- OI-764: R89 최초 온라인 출판연도는 2022가 맞다. 원문 2줄: “Available online 21 December 2022”. 기존 수락 사항대로 D10의 최종 일괄 반영 대상으로 유지한다.

다음 항목은 결정값을 제안하지 않았다. 제공 자료에 D18–D25의 내용과 항목별 연결이 없어, 요구된 D 번호를 정확히 지정할 수 없다.

- OI-317·479·582·583: R90의 30,000은 “50 hospitals”와 “600 patients … from each hospital”(151–152줄)의 곱이다. 원문에 총계 30,000 자체는 인쇄되어 있지 않다. 정확한 곱셈 총계를 허용하는 저자 결정의 확인이 필요하다.
- OI-483·590·591: R89는 “any admission with multiple ICU stays or ICU unit transfer is excluded”(235–237줄)라고 명시한다. 이 제외를 예측 이후 사건에 따른 선택으로 취급하는 저자 결정의 확인이 필요하다.

검수 한계: target_changed_cells.json의 23셀 목록과 AUROC_records·AUROC_pairs의 현재 행은 제공되지 않았다. 따라서 rev14 변경 셀의 개별 승인 및 해당 두 시트의 누락·중복 대조는 수행했다고 볼 수 없다.

### 호출 11 (R94, R95, R96, R97)

제공된 R94–R97의 Studies, Tasks, Reporting 셀을 원문과 대조했습니다. 셸 명령이나 외부 자료는 사용하지 않았습니다.

- R94: OI-592–597은 저자 확정 결정 D01에 따라 모두 현재 값 유지입니다.
- R95: OI-318/486/598의 현재 범주 `finer than 1 h`는 “each hour has exact four time points”(L405–406)와 일치합니다.
- R96: 보정 보고는 유지합니다. 그림 설명이 “mean mortality predicted values”와 “actual fraction of positives in each bin”의 비교를 명시합니다(L1329–1330). 외부 검증도 전체 상대 데이터셋 평가를 명시하므로 유지합니다(L1457–1464).
- R96-T04: OI-726/762/763의 기존 수락안은 원문의 ICU 입실 기준 관찰창 설명(L520–521, L1202–1206)과 부합합니다. 다만 제공된 그림 전사에는 32시간 표기가 없어 36시간과의 충돌 자체는 독립 확인할 수 없습니다.
- R97: OI-325–327/487–489/599–601은 “mortality prediction at the last hospital stay”(L702–703)와 방문별 사망 이진값(L403–415)만으로 사망 창이나 퇴원 전 사망을 확정할 수 있는지에 관한 규칙 문제입니다. OI-602는 분할 비율·층화 무작위 분할(L328–331), 검증자료 튜닝·15회 반복(L703–706)은 명시되지만 반복 시 재분할 여부는 명시되지 않은 경우입니다.

검수 한계: D18–D25의 내용과 항목별 대응표, rev14 변경 23셀 목록이 제공되지 않았습니다. 따라서 위 규칙 문제에 해당하는 R95·R96-T04·R97 항목은 변경 제안을 유보했으며, 요구된 D 번호를 추정해 적지 않았습니다. rev14 변경 셀의 별도 확인과 모든 미결 항목의 최종 판정은 완료로 표시할 수 없습니다. AUROC_records와 AUROC_pairs의 현재 행도 제공되지 않아 해당 시트의 누락·오입력 대조는 하지 못했습니다.

### 호출 12 (R99, R117, R123, R151)

제공된 R99·R117·R123·R151의 Studies, Tasks, Reporting 셀을 원문과 대조했습니다. 셸 명령과 외부 자료는 사용하지 않았습니다. AUROC_records·AUROC_pairs의 현재 행, rev14 변경 23셀 목록, D18–D25 결정문은 제공되지 않아 해당 부분의 대조 완료를 확인할 수 없습니다.

명백한 오류는 R123의 최초 온라인 출판연도와 보정 보고 여부입니다. R123의 모델 비교는 단계 4까지 충족하는 근거가 있으나, 단계 4의 정확한 워크북 범주명이 제공되지 않아 해당 제안은 바로 반영할 수 없습니다.

R117의 OI-404는 원문상 2026을 지지합니다. 2025년 선출판을 입증하는 날짜는 없습니다. 다만 D18–D25 해당 여부를 확인해야 합니다.

R99의 미결 29개는 모두 Tables 5–7을 별도 과제로 추가할지에 종속됩니다:
OI-319–323, OI-328–329, OI-490–495, OI-603–608, OI-670–675, OI-758–761.

원문은 비교 모델을 사망 예측 목적에 맞게 수정하고 무작위 표집했다고 명시합니다(L2002–2016). Table 7의 최대 AUROC는 0.902입니다(L2030–2036). 그러나 h24/h48과의 관계는 명시하지 않습니다. D18–D25의 내용과 항목별 연결이 누락되어, 요청하신 ‘해당 D 번호만 기재’는 수행할 수 없습니다. 따라서 이 29개에는 변경값이나 유지 결정을 제안하지 않았습니다.

R151은 추가로 확정할 명백한 셀 오류를 찾지 못했습니다. 1개월 720시간과 1년 8760시간은 L306–310 및 G1에 부합합니다. 보고된 AUROC를 9개 과제 중 특정 과제에 배정할 근거가 없어 과제별 AUROC 빈칸은 유지하는 것이 타당합니다.

### 호출 13 (R160, R161, R163, R164)

제공된 R160·R161·R163·R164의 Studies, Tasks, Reporting 값을 원문과 대조했습니다. 셸 명령이나 외부 자료는 사용하지 않았습니다.

- R160: 사망 정의 관련 2셀의 수정을 제안합니다. 최대 코호트 빈칸은 유지합니다. Table 10의 MIMIC-IV 사망 분할은 7,962 + 1,002 + 1,036 = 10,000명(1573–1582줄)이지만, 표본 설명은 “2,152 positive samples”와 “10,000 negative patients”(1692–1694줄)로 서로 다릅니다. G2에 따라 수치를 선택하지 않습니다. AUROC가 없으므로 모델 비교 no도 유지합니다.
- R161: 명백한 오류를 찾지 못했습니다. 보정 곡선(895–899줄), 수치 AUPRC와 평가 자료 사망률(891–893줄), 모델별 AUROC 신뢰구간과 짝지은 차이의 신뢰구간(1132–1149줄)이 현재 코딩을 지지합니다.
- R163: 최대 AUROC 0.834 유지가 타당합니다. 0.931은 코호트 내부 하위군 결과이므로 제외합니다(264–285줄, G16). 보정 no도 원문의 명시적 미실시 진술(773–777줄)과 맞습니다.
- R164: 비교 단계 3은 유지합니다. Table 2는 모델별 표준편차를 제시하며, 단계 4가 요구하는 신뢰구간 또는 표준오차와 다릅니다(470–471줄). 짝지은 차이의 신뢰구간이 있다는 이유만으로 단계 5로 올리지 않습니다.

미결 OI-298·OI-390·OI-496·OI-627·OI-628은 모두 동일한 ‘imputation 없음’ 규칙 질문입니다. 근거는 R164 383–385줄의 “without additional data imputation.”입니다. 다만 제공 자료에 D18–D25의 내용과 항목별 대응이 없어 해당 D 번호를 확인할 수 없습니다. 저자 결정 대기 항목에 대한 제안 금지 규칙을 따라 이 5건의 결정값은 제안하지 않았습니다. 현재 JSON에 None (stated)가 있다는 사실만으로 저자 승인을 추정하지 않았습니다.

target_changed_cells.json의 실제 23셀 목록은 제공되지 않아, 위 대조 결과를 rev14 변경 셀별 승인 결과로 표시할 수는 없습니다. AUROC_records·AUROC_pairs도 현재 행이 제공되지 않아 대조 범위에 포함하지 않았습니다.

### 호출 14 (R173, R180, R183)

R173・R180・R183의 제공된 Studies, Tasks, Reporting 셀을 원문과 대조했습니다. 수정 제안은 R180의 근거 없는 `One-hot coded` 삭제 1건입니다. 제안 note의 의미는 “Z-score 표준화는 명시되지만 one-hot coding은 명시되지 않으므로 추론하지 않는다”입니다.

미결 항목 검토 결과:

- OI-630–OI-636: D01에 따라 해결된 과거 항목입니다. 원문은 “clinical decompensation within the subsequent 24-h period”(R173, 270–272줄)라고 기술합니다. 현재 R173-T01은 삭제 대상이었던 decompensation이 아니라 IHM48이므로 현재 행을 삭제하거나 수정하지 않습니다. 현재 사망 과제 수 1, 병원 내 사망 정의, 최대 AUROC 0.922를 유지합니다. 근거: “in-hospital mortality based on the first 48 h of ICU stay”(264–266줄), “ViTiMM reaches an AUROC of 0.922”(1029줄).
- OI-712, OI-723, OI-767, OI-768: D22.
- OI-299–OI-306, OI-637: CDSL 과제 포함 여부에 대한 결정 보류입니다. “patients hospitalized with confirmed or suspected COVID-19”(R173, 300–302줄), “first five days of hospitalization data”(311줄)는 명시되어 있습니다. 그러나 제공 자료에 D18–D25의 내용과 항목 대응표가 없어 해당 D 번호를 확인할 수 없습니다. 포함 여부 및 관련 셀 변경은 제안하지 않습니다.
- OI-391, OI-499, OI-629: 비교 모델 대치까지 연구 단위에 포함할지 결정이 필요합니다. MeTra의 “if a parameter is missing it is filled with the overall mean”(R173, 589–590줄)은 명시되어 있습니다. 해당 D 번호를 확인할 자료가 없어 변경 제안은 보류합니다.
- OI-730: 원문이 XLNetCNN에 명시한 구조는 “convolution-based local feature extraction”(R183, 902–903줄)입니다. 이름만으로 transformer 구조를 추가할 수 없습니다. 다만 해당 질문이 D18–D25에 포함되는지 확인할 수 없어 이번에는 계열 변경을 제안하지 않습니다.

그 밖의 주요 유지값:

- R173의 최대 코호트 6798 ICU stays는 Table 1의 “Unique Stay IDs / 6798”(434–435줄)과 일치합니다. 수치 AUPRC 0.764(1031줄)와 평가 자료의 사망 건수·비율(Table 1, 462–467줄)이 함께 있습니다.
- R180의 보정 보고는 “agreement between predicted probabilities and observed event rates”(450–451줄)로 확인됩니다. 최대 AUROC 0.945와 수치 AUPRC는 제공되지 않은 그림·Appendix S1에 의존하므로 이 자료만으로 확인 완료로 처리할 수 없습니다. 본문의 0.95(54줄)만으로 0.945를 오류라고 판단하지 않았습니다.
- R183의 코호트 수 빈칸, AUPRC with the death rate = no, 사망 장소 충돌을 유지합니다. “death during ICU stay”(49줄)와 “died during the hospital stay”(631–632줄)가 상충합니다. 48시간 입력과 1시간 격자는 752–756줄, 같은 창 안의 보고서 제한은 764–771줄에서 확인됩니다.

rev14 변경 23셀 목록, D18–D25 결정문, AUROC_records 실제 행은 제공되지 않았습니다. 따라서 해당 변경 셀의 식별 검증과 모든 미결 항목의 D 번호 확정까지 완료했다고 판단하지 않습니다.

VERDICT: ISSUES_FOUND
