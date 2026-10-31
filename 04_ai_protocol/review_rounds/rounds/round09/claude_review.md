# 9라운드 검수: claude 검수자 (R161–R180)

## 확인한 범위
- **워크북:** `revisions/rev10_v5.83/Additional_File_1_rev10.xlsx`(구조 단계 반영, 과제 329개)를 openpyxl로 읽음. 20개 연구의 Studies, Tasks, Reporting, End_anchored, AUROC_records 행 전부가 대상임.
- **원문:** `source_map.json`의 텍스트를 전부 읽음(`grep -a`, 숫자 쉼표·공백 변형 포함). 이미지로만 있는 표와 그림은 `references/pdf/`의 PDF로 확인함. R163, R180은 부록 docx도 확인함. R170은 references/pdf에 PDF가 없어 Sources 시트 SHA와 일치하는 `results/derived/prompt86b_review/screening/fulltext/RR0350.pdf`를 씀. R166 보충자료 S1–S5는 저장본에 없어 S1의 코호트 규칙은 확인하지 못함.
- **적용 규칙:** 표 S2 코드북, CODING_RULES.md의 G1–G23, R1–R35, 저자 결정 D01–D17(재론하지 않음).
- **제안 검증:** 138건의 current 값을 스크립트로 rev10 셀과 대조했고 모두 일치함. 범주형 제안 값은 같은 열에 이미 있는 범주(또는 그 조합)임. 예외는 R164 Studies의 'None (stated)' 1건으로, D03(A)이 정한 값이지만 rev10 Studies 열에는 아직 없음(애매로 분류).
- **집계:** 오류 88건, 애매 50건. AUROC_records 키는 "R# | 과제 키 | 계열" 형식이고, 새 셀은 current가 null임.

| 연구 | 오류 | 애매 | 연구 | 오류 | 애매 |
|---|---|---|---|---|---|
| R161 | 1 | 1 | R171 | 5 | 2 |
| R162 | 8 | 3 | R172 | 10 | 5 |
| R163 | 5 | 2 | R173 | 0 | 1 |
| R164 | 4 | 2 | R174 | 5 | 2 |
| R165 | 3 | 1 | R175 | 0 | 1 |
| R166 | 2 | 1 | R176 | 8 | 3 |
| R167 | 11 | 2 | R177 | 5 | 6 |
| R168 | 3 | 0 | R178 | 5 | 3 |
| R169 | 6 | 3 | R179 | 0 | 1 |
| R170 | 3 | 3 | R180 | 4 | 8 |

## 미결 항목 결정 (이번 연구와 관련된 open 항목)

### 저자 결정으로 이미 닫힌 항목: 반영 확인만 함
- **OI-131, 166, 167, 227, 298, 390, 496, 627, 628 (R164 'imputation 없음 명시'):** D03(A)로 결정됨. rev10에서 Tasks R164-T01 E는 'None (stated)', Reporting F Missing-value handling은 'Stated'로 반영됨. **Studies R164 'Missing values filled by'는 아직 'Not stated'**임. D03은 Studies에도 넣기로 했으므로 반영 누락으로 보임(R39, R115, R135도 같음). 애매 1건으로 제안함. 이 항목들은 Studies 반영 뒤 닫을 수 있음.
- **OI-229, 307 (R164-T01 설계):** D06(B)로 단일 시점 유지. rev10에서 6B Not stated, 6E 한 기록, End_anchored 행 없음을 확인함. 닫을 수 있음.
- **OI-168, 228, 299–306, 637 (R173 CDSL 과제):** D14(A)로 과제가 아님. rev10에 과제가 없고 Databases는 MIMIC-IV뿐임을 확인함. 닫을 수 있음.
- **OI-630–636 (R173 decompensation):** D01(C)로 삭제됨. rev10에서 남은 과제는 R173-T01(IHM48) 하나이고 Single-time-point 1임을 확인함. 닫을 수 있음.

### 원문을 읽어 결정을 제안한 항목
- **OI-391, 499, 629, 681 (R173 결측 채움에 재구현 비교 모델의 처리를 넣을지):** 제안 모델 ViTiMM은 관측 사이를 선으로 이어 보간하고(EHM174.txt L357-359), 관측이 없는 변수는 칸을 비움(L405-406). 전체 평균 채움(L588-590)은 재구현한 비교 모델 MeTra의 처리이고, MedFuse도 보간함(L174-175). S2 분석 단위 행이 입력 처리를 "the main model's input"으로 읽고, G11도 주 모델 기준이므로 **현재 'Interpolation' 유지**를 권고함. 비교 모델까지 넣으면 'Mean or median; Interpolation'임. 일반 규칙으로 확정해야 하므로 애매(제안 값 = 현재 값)로 남김. 같은 규칙이 R175에도 걸림(비교 대치법 자체가 실험군이고, 현재 값은 제안 모델 기준).
- **OI-169 (R164-T01 F 'When each value became available'):** Not stated 유지를 권고함. 원문은 대상 입원의 전체 진단 기록을 쓰므로 Value availability (coded)는 'Stated: uses later or record-end information'이 맞고, 이항 항목에서는 Not stated에 해당함.
- **OI-175 (R164-T01 G 'CI of the AUROC difference'):** 오류(Stated). 표 3(EHM162.txt L563-577, L803-809)에 짝지은 bootstrap의 AUROC 차이 95% CI가 있음. 8라운드에서 수락됐지만 rev10에 반영되지 않음. 비교 단계는 3 유지: 모델별로는 반복 분할 SD만 있어 4단계가 충족되지 않음(G4, R4).
- **OI-174 (R168 모델별 AUROC):** 추출함. rev10에는 R168 AUROC_records 행이 없음. 표 II의 행 순서(MIMIC-IV, MIMIC-III, eICU, % → 소수)로 새 셀 3개를 제안함: Recurrent 21개 값(최대 0.8714), Convolutional(TCN) 0.7644; 0.7358; 0.6733, Attention 12개 값(최대 0.864). HiRMD(Bi-GRU + cross-attention)는 attention-RNN 선례(R71, R159)에 따라 Recurrent에 둠(Hybrid로 볼 여지가 있음). StageNet, AICare, few-shot GPT는 구조 기술이 없어 제외함. APSII와 SAPSII는 임상 점수라 제외하고, 표 III(무작위 200명 부분표본)도 제외함. OI-174의 R28, R85, R150은 이번 범위가 아님.
- **8라운드 이월 (R174-T01 6D, G20/R8):** 오류. 라벨 정의가 세 가지("death within 30 days of admission", "survived their hospital stay", "30-day ICU mortality")이고 Place가 이미 'Sources disagree'임. 6D와 Reporting D는 Not stated로 하고 6D detail은 빈칸으로 둠. Place가 'Sources disagree'인 다른 과제는 모두 이렇게 코딩되어 있음. Death window 720은 애매로 둠(빈칸 권고).
- **D12 반영 확인 (R166 Grid width 'finer than 1 h'):** 애매. 원자료 5분 격자는 원문에 있음. 그러나 제안 표현 POBM은 신호마다 "1 feature vector per hour"를 만들고(EHM165.txt L130-135), 선택 실험도 POBM임. G11(주 모델 입력)에 따르면 1 h 격자임. 한 BiLSTM을 세 입력 표현으로 돌린 경우 무엇을 주 모델로 볼지 정해야 함.
- **OI-310 (키워드 오탐 재점검):** 이번 범위에서 키워드 추출이 놓친 규칙을 찾음. R174('Adult'만 적혀 18세 하한 누락), R161과 R170(제한 문구 칸이 비어 첫 ICU 체류, 24 h 체류, 필수 측정 누락), R167(흐름도의 17세 미만과 EHR 없음 제외). 각각 오류로 제안함.

## 연구별 확인 결과

### R161 (UPD002.txt, Karim et al. 2026)
- 맞음: MIMIC-IV v3.1이고 51,598명(환자)임. 24시간 landmark이고 ICU 입실 후 24시간에 한 번 예측함. 이력 24시간 요약값(평균·SD·최소·최대·처음·마지막)을 씀.
- 맞음: 원내 사망(hospital_expire_flag)이고 6A는 '24시간 이상 재원하고 생존'임.
- 맞음: 결측은 학습셋 중앙값(성별은 최빈값)으로 채움. 표준화와 one-hot이 있고, 모든 전처리 매개변수를 학습 자료에서 추정함(Every step training-only).
- 맞음: 계열은 LR과 트리 앙상블 4종임. 보정 곡선(15구간)이 있음.
- 맞음: AUPRC 0.341이 있고 시험셋 사망률 1068/10320(0.1035)이 있음.
- 맞음: 짝지은 bootstrap으로 AUROC 차이의 95% CI를 보고함(XGB−LR 0.0744 [0.0620–0.0871]). 그래서 비교 단계 5가 맞음.
- 맞음: 최대 AUROC는 0.803(XGBoost)임. AUROC_records 순서(0.803; 0.798; 0.801; 0.795)는 표 2와 일치함.
- 오류: Cohort rules가 'A lower age limit'뿐임. 원문에는 환자당 첫 ICU 입실(L354-356), ICU 재원 24시간 이상(L367-368), 첫 24시간 생리 자료 충분 요건(L363-364)도 있음. "Cohort restrictions as reported" 칸도 비어 있음.
- 애매: F 'When each value became available'. 모든 입력이 "recorded within the first 24 h"이고, 24시간 landmark로 "temporal information leakage"를 줄였다고 명시함. 이것을 '예측 시점에 사용 가능한 값만'으로 볼지 결정이 필요함.

### R162 (EHM160.txt, Kim et al. 2026)
- 맞음: MIMIC-IV이고 20,696 ICU stays임.
- 맞음: 코호트 규칙은 18세 이상, 첫 ICU 체류만, 72시간 이상, 72시간 이상 시간별 관측임.
- 맞음: 1시간 격자임. 결측은 carry-forward, 학습셋 평균, 사건 변수 0으로 채우고, 마스크를 씀.
- 맞음: 끝 기준 설계(사망 시각 직전 창, 생존자는 의사 기준점)임. W24/W48/W72 세 과제이고, D11(A)에 따라 그대로 둠. 원내 사망임.
- 맞음: 과제 최대 AUROC는 0.987/0.988/0.986(Mamba)임. W72에서 mTAN 0.984는 Mamba보다 낮음.
- 맞음: 기존 AUROC_records(GRU-D, mTAN·Transformer, Mamba) 값과 순서가 표 1과 일치함.
- 맞음: 보정 없음, AUPRC 사망률 없음(무작위 분할을 밝히지 않음), 비교 단계 1임. 모델 값은 5 seed의 평균±SD이고 CI가 아님.
- 맞음: Spec task는 'Sources disagree'임. 생존자 기준점이 L709에서는 "rather than the discharge time"인데, L216-217에서는 "death or discharge reference time"이라서 서로 다름.
- 오류: 계열이 'Deep learning'뿐임. 표 1에 LR, XGBoost, SOFA(점수 비교군)의 AUROC가 있음. 그래서 AUROC_records에 LR과 트리 앙상블 셀 6개(W24 0.935/0.982, W48 0.944/0.984, W72 0.945/0.981)가 빠짐.
- 오류: Scaling 'Normalised or standardised'의 근거가 없음. 본문과 PDF에 정규화나 표준화가 없음. "standardized hourly representation"은 형식을 말하는 것임. 그래서 'None of these stated'로 고침. Reporting F Value transformation도 따라감.
- 애매: Preprocessing fit. 척도화가 없으면 적합하는 단계는 학습셋 평균 채움 하나뿐임. 이 경우 'Every step training-only'로 볼지 결정이 필요함(T01–T03).

### R163 (EHM161.txt, Lan et al. 2026)
- 맞음: MIMIC-IV이고 50,313 "patients/admissions"라서 단위는 'not stated'임.
- 맞음: 1시간 재표본이고 결측은 LOCF, 선형보간, 환자·학습셋 중앙값, MICE로 채움. 표준화(Z)가 있음.
- 맞음: 계열은 LSTM·GRU·BiLSTM·BiGRU와 SAPS II(AUROC 0.797) 비교군임. 무작위 7:2:1 분할임.
- 맞음: AUPRC 0.379가 있고 시험셋 사망 918/9984명이 있음. 보정은 하지 않았다고 명시함.
- 오류: 최대 AUROC 0.931은 시험셋 재원기간 하위군 [12, 94) h의 값임(G16 제외). 전체 시험셋 최대는 0.834(LSTM/BiGRU, 표 S8)임. 그래서 Studies, Tasks, AUROC_records를 고침. AUROC_records에서는 표 S2 하위군 값 8개를 제거함.
- 오류: 나이 하한(18세 미만 제외)이 Cohort rules에서 빠짐.
- 오류: "total length of stay" 12시간은 ICU 체류로 정의되지 않음(R7). 그래서 'A minimum ICU stay'가 아님.
- 오류: Scaling에 one-hot이 빠짐("non-binary categorical data were converted to dummy variables", G9).
- 애매: 첫 입원만 유지한 것을 'One ICU stay per patient'로 볼지(R1).
- 애매: 6B와 First prediction. "within 12 h of admission"이고, 입원의 기준이 ICU 입실이라고 밝히지 않음. 부록 자료원은 admissions·chartevents이고 icustays가 없음. G12를 따르면 'another starting point'이고 First prediction은 빈칸이며, 6A detail도 다시 읽어야 함.
- 메모: Value availability가 'Sources disagree'인 근거는 원문에서 찾지 못함. 바꿀 근거도 없어서 그대로 둠.

### R164 (EHM162.txt, Li and Law 2026)
- 맞음: MIMIC-III와 MIMIC-IV이고 31,076명(MIMIC-IV 환자)임. 코호트 규칙은 입원 2회 이상(Another rule only)이고, 나이 제한은 없다고 명시함.
- 맞음: 입력은 방문별 multi-hot 진단 순서임(Events in the order recorded, One-hot).
- 맞음: 레이블은 마지막 입원의 DEATHTIME(원내 사망)이고 퇴원 후 사망은 넣지 않음.
- 맞음: 6A는 'Chosen by what happened after that time'임. 목표 입원의 전체 진단 기록을 씀(G13).
- 맞음: D06(B)를 반영함. 설계는 단일 시점이고 6B와 Reporting B는 Not stated, 6E는 one record, Reporting E는 Set by the design이며, End_anchored 행은 없음.
- 맞음: D03 가운데 Tasks E 'None (stated)'와 Reporting F Missing-value handling 'Stated'는 반영됨.
- 맞음: 10회 반복 무작위 분할만 있음(Only on the same data). 보정 없음, 사망률 없음(AUPRC with death rate no)임. 최대 AUROC는 0.930임.
- 맞음: 비교 단계 3을 유지함. 모델별 값이 반복 분할의 SD뿐이라 4단계가 충족되지 않음.
- OI-169: F 'When each value became available'은 Not stated를 유지함. 원문 "the observation window included the complete diagnosis record associated with the target admission"(L437-438)은 기록 끝 정보를 쓴다는 뜻임. 그래서 Value availability (coded)는 'Stated: uses later or record-end information'이고, 워크북 규칙상 이진 항목은 Not stated임. 레이블과 DEATHTIME을 입력에서 제외한 것(L442-444)은 사용 가능 시점의 문제가 아님. 변경 제안 없음.
- OI-175: 오류임. 표 3과 L803-809는 짝지은 bootstrap으로 계산한 AUROC 차이의 95% CI임. 그래서 Reporting G CI of AUROC difference는 'Stated'임. 비교 단계는 G4/R4에 따라 3을 유지함.
- 오류: Studies 'Missing values filled by'가 아직 'Not stated'임. D03(A)는 'None (stated)'로 정했으나 반영되지 않음(structural).
- 오류: 6A detail 'ICU stay longer than the prediction time'은 근거가 없음. D13 값 'another selection based on later events'로 고침(8라운드 수락분이 미반영됨).
- 오류: AUROC_records에서 표 4의 IPPS-LSTM/GRU(새 순환망 셀 0.817; 0.921; 0.814; 0.92)와 IPPS-Transformer(0.818; 0.922)가 빠짐.
- 애매: 표 5 절제 변형과 표 6 k 민감도 변형(Mamba 백본)을 State-space 셀에 넣을지 결정이 필요함.

### R165 (EHM182.txt, Lu et al. 2026)
- 맞음: 사망 과제는 PhysioNet 2012(12,000 ICU stays, 48시간, 원내 사망)와 MIMIC-III(18,415명, 입원 첫 8일, 28일 사망)임. 패혈증과 저혈압 과제는 제외함.
- 맞음: 최대 코호트 18,415명(12,000+6,415)임. 코호트 규칙 없음임.
- 맞음: 첫 입력은 1시간 격자이고 LOCF 후 평균으로 채움. 표준화가 있음. 계열은 RNN/SRNN임.
- 맞음: 보정 없음, AUPRC 없음, 비교 단계 1임. 'Max AUC'는 시험셋 손실로 early stop한 값임.
- 맞음: T01 최대는 0.848이고 T02 최대는 0.789임.
- 맞음: T02는 '다른 시작점 후 설정 시각'이고 History 192, 창 672, 6D Not stated임.
- 오류: R165-T02 D. Grid width가 '1 h'로 되어 있음. MIMIC-III 28일 과제는 "1 day" time step이므로 'every 2 h or longer'임.
- 오류: AUROC_records에서 표 4의 RNN A/B(같은 시험셋)가 빠짐. IHM48은 0.8245와 0.8295, death28은 0.7461과 0.7612임.
- 애매: 표 1(잡음 검증, 같은 PhysioNet 2012 2/3:1/3 분할)의 AUC 0.849157을 과제 AUROC로 셀지 결정이 필요함. 세면 T01과 Studies 최대가 0.849157이 됨.
- 메모: PhysioNet 2012 "within the first 48 hours"는 ICU 입실 기준을 직접 쓰지 않음(G12). 다른 PhysioNet 2012 연구들과 같은 방식으로 코딩되어 있어 제안하지 않음.

### R166 (EHM165.txt, Mamandipoor et al. 2026a)
- 맞음: eICU와 HiRID. 최대 코호트는 eICU 132,837 patient stays(ICU stays, L225, 표 1 125,913+6,924). 코호트 규칙은 ICU 체류 24 h 미만 제외(L93-94). 결측 채움·척도화 미기술. BiLSTM(Recurrent). eICU 8개 기관을 시험셋으로 떼어 둠(another site, L209-214). 보정 no(Brier만). AUPRC와 사망률 yes(HiRID 무작위 분할, 7.9%). 최대 0.852(HiRID POBM). 기관별 0.80–0.87(그림 2)은 G16에 따라 제외. 6A–6E와 24/24 h, 병원 사망, Value availability 'only values available'(L90-92). AUROC_records Recurrent 6개 값과 순서(표 2 행 순).
- 오류: 'Two or more models compared'는 yes, 비교 단계는 1이어야 함. 같은 BiLSTM을 세 입력 표현으로 학습해 같은 과제·시험셋의 AUROC 6개를 인쇄함(R6, R31). 비교의 차이가 입력 처리라 2단계는 아님. 따라서 Tasks H와 Reporting G CI('Does not apply' -> 'Not stated')도 따라 바뀜.
- 애매(추가 지시 항목): Grid width 'finer than 1 h'(rev10, D12 범주). 원문은 5분 원자료 격자를 명시하므로 '처음 나열된 입력'으로 읽으면 근거가 있음. 그러나 제안 표현은 POBM(3 h 창을 1 h씩 밀어 '신호당 시간당 특징 벡터 1개', L130-135)이므로, 주 모델 입력을 POBM으로 보면(G11, 선택 실험 = 제안 모델) 1 h 격자. 주 모델이 있는지에 대한 판단이 필요함.

### R167 (EHM164.txt, Mamandipoor et al. 2026b)
- 맞음: MIMIC-III, MIMIC-IV, eICU, HiRID. 6A–6E(24 h, 이후 병원 내 사망), 0/1 결측 지시변수, z-정규화, 다른 사이트와 COVID 시기 검증, 보정 no(Brier만), AUPRC와 사망률 yes(층화 분할, 7.2%), 최대 0.923(COVID 시기, 보충 표 6), 비교 1단계(DeLong p값, 차이의 CI 없음), Preprocessing fit 'at least one step'(분할 후 학습셋 평균 대치). Recurrent(0.906; 0.912; 0.905; 0.905; 0.874)와 Feedforward(0.717; 0.736; 0.718) 셀.
- 오류: 최대 코호트 상충. 본문은 eICU 132,781 patients(사망 6,921, L358-359), 표 1과 보충 그림 1a는 132,837(사망 6,924). G2에 따라 코호트와 단위를 비움.
- 오류: 코호트 규칙. 보충 그림 1(이미지)에 17세 미만 제외(eICU, MIMIC-III)와 'EHR 자료 없음' 제외가 있음 -> A minimum ICU stay; A lower age limit; Required measurements. 'Cohort restrictions as reported' 갱신.
- 오류: 입력 형태. 시간가변 변수를 1시간 구간으로 묶은 24단계 시퀀스를 BiLSTM에 넣으므로(L1543-1546, 보충 텍스트 1), 결합 모델의 첫 입력은 'Values on a time grid', 1 h 격자(G11).
- 오류: 결측 채움에 'Another method' 추가(다른 변수와의 관계로 추정, L1572-1584). 척도화에 'One-hot coded' 추가(이진 성별, G9).
- 오류: 계열에 'Clinical score, as a comparator' 추가. SAPS II 0.75(본문), 그림 5에 OASIS 0.75, SAPS-II 0.76, SOFA 0.73, APACHE-II 0.75(MIMIC-IV 0.76–0.78)가 인쇄됨(G4).
- 오류: AUROC_records. CXR 단독 모델은 DenseNet121 임베딩을 LSTM으로 묶는 구조라 Hybrid(G6)임. CNN 셀(0.758)을 지우고 Hybrid 셀로 옮김. 영상 하위 코호트의 전 모달리티 결합 0.891도 빠져 있음.
- 애매: Value availability. 본문의 "All data incorporated into the model were only those known during that initial 24 hour time period"(L179-180)는 R166의 같은 문장(코딩 'Stated: only values available')과 같음. ICD 기반 동반질환이 있어 판단이 필요함.
- 애매(기존 미결 N-37과 같음, 제안하지 않음): (1) 24 h 이후 구간별 사망(첫날 사망 vs 전체 생존자) AUROC 0.96(L386-395)은 사례를 고른 하위 분석인지 별도 과제인지 결정해야 함. 별도 과제가 아니면 최대 0.923을 유지함. (2) Hybrid 셀의 노트 단독 값은 표 2(0.758)와 보충 표 8(0.773)이 상충함. (3) SAPS II와 예측이 엇갈린 사례 등 모델 출력으로 고른 하위집합의 AUROC(0.84, 0.91, 0.88)와 eICU 병원별 8개 값이 셀에 있음. G16 기준으로 하위군을 뺄지 정해야 함. 최대값과 첫 값에는 영향이 없음.

### R168 (EHM166.txt, Meng et al. 2026; OI-174)
- 맞음: MIMIC-III, MIMIC-IV, eICU. 최대 코호트 5,268 patients(eICU, 표 I). 방문 수 규칙만 있음(Another rule only). 방문 수 기준 10–48 대 >10이 서로 달라 who is included는 'Sources disagree'. 사건 순서 입력. 결측은 앞·뒤 채움(뒤 채움은 G8에 따라 Another)과 지시변수, min-max. 계열 Deep learning과 Clinical score(APSII, SAPSII의 AUROC). 같은 자료에서 검증. 보정 no. AUPRC와 사망률 no(분할 방식 미기술, 사망 대 생존 비만 있음). 최대 0.8714(HiRMD-GPT-4o, MIMIC-IV, 5개 seed 평균). 비교 1단계(±SD만, 코드북상 SD는 표집 불확실성이 아님). End-anchored: 양성은 마지막 입원 제외(p.4).
- 오류(OI-174, 새 셀 3개, Monitoring-oriented, R168-T01): Recurrent(Bi-GRU, LSTM, HiRMD 순환 변형 7행 × 3개 데이터셋 = 21값, 최대 0.8714, 첫 값 0.773), Convolutional(TCN 0.7644; 0.7358; 0.6733), Attention or transformer(RETAIN, Transformer, iTransformer, HiRMD(Transformer) = 12값, 최대 0.864, 첫 값 0.8585). 표 II 행 순서와 MIMIC-IV, III, eICU 열 순서를 따름.
- 애매: HiRMD(Bi-GRU + multi-head cross-attention + MLP)의 하위 계열. attention RNN 선례(R71, R159)를 따라 Recurrent로 두었으나 Hybrid로 볼 수도 있음. 표 III(무작위 200명 부분표본, GRU 0.7196–0.7698, HiRMD 0.7624–0.8599)은 하위표본이라 넣지 않음. StageNet, AICare, Few-shot LLM은 구조가 기술되지 않아 제외함.

### R169 (EHM168.txt, Momenzadeh and Oshaghi 2026)
- 맞음: MIMIC-IV, 50,318 ICU stays. 1 h 격자(24 시간 단계). z-정규화(학습셋 통계). 대치에 코호트 중앙값을 써서 'A step fitted beyond'. 같은 자료에서 검증(환자 단위 무작위 분할). 보정 yes(ECE, 보정 그림). AUPRC와 사망률 yes(11.3%, 층화 무작위 분할). 비교 1단계(DeLong p값만). 6A 'Chosen by what happened after'(LOS>24 h, 48 h 안 활력 공백 제외). 6D Not stated와 Specification task 'Sources disagree'(병원 내 사망 대 48 h 안). LR 셀 0.751. 알람 부담 yes(보충 표 S4의 임계값별 alert volume).
- 오류: 코호트 규칙에 'A lower age limit' 추가(age ≥18, L196). 결측 채움 'Interpolation'은 근거가 없고, backward filling은 Another method임(G8) -> Carry forward; Mean or median; Another method.
- 오류: 과제 최대 AUROC 0.876 -> 0.881. 자유형 요약 변형의 사망 AUROC(L747-749)는 같은 과제의 모델 변형임(R6, R31). Studies 최대도 따라 바뀜. 하위군(0.887, 0.881)과 다른 지평(0.884)은 제외.
- 오류: AUROC_records. Hybrid 셀의 0.841은 late fusion(LR 메타학습기 stacking)이라 G6에 따라 Other이므로 빼야 함. 대신 early fusion 0.843과 변형 0.881, 0.872, 0.865를 넣음. LSTM-only 0.829(BiLSTM+attention)의 Recurrent 셀이 빠져 있음.
- 애매: 계열에 'Other' 추가(late fusion). 다만 이 조합 문자열은 워크북에 아직 없음. 척도화 'One-hot coded'는 LLM 출력의 상태 범주를 one-hot으로 코딩한 것(L296-297)이라 입력 코딩으로 볼지 정해야 함. Death window 48은 레이블 상충(G20)과 일관되게 비울지 정해야 함.

### R170 (UPD003.txt, Myroshnyk and Leshchenko 2026)
- 맞음: MIMIC-IV(개발)와 eICU(외부, 9,402 stays). 51,981 ICU stays. 24 h 요약 통계 입력(XGBoost). 3 h 이내 이월과 상수 대치, 표준화. 계열은 Tree ensemble, LSTM 절제(Deep learning), NEWS2(임상 점수 0.639). LR과 LightGBM은 AUROC를 생략해 계열에서 뺌. 다른 DB와 이후 시기(≤2016 학습, 2017+ 시험) 검증. 보정 yes(slope, CITL). AUPRC와 사망률 yes(층화, 9.9%). 최대 0.854. 6A–6E 24/24 h, 병원 사망. A(t) 모수만 학습셋에서 적합('at least one step'). Tree 셀 16값(표 2, 표 2와 중복되지 않는 표 5 행, eICU 0.776)과 Recurrent 0.696.
- 오류: 코호트 규칙 'A lower age limit'만 있음. 첫 ICU 체류만, LOS ≥24 h, 핵심 활력징후 ≥6 h 요구가 빠짐 -> One ICU stay per patient; A minimum ICU stay; A lower age limit; Required measurements. 'Cohort restrictions as reported'도 비어 있음.
- 오류: Reporting G 'CI of the AUROC difference'는 Stated임. L5 대 L6 ΔAUROC −0.020(95% CI −0.030 to −0.010), L5 대 L5b +0.0015(CI −0.005 to +0.008), CAS-4 대 NEWS2 +0.118(CI +0.097 to +0.139)가 있음. 본문의 '1개 연구'가 바뀜.
- 애매: 비교 단계 2 -> 4 후보. 정렬된 비교(CAS-4 특징의 XGBoost, CatBoost, RF)는 하이퍼파라미터를 고정하고 검증셋에서만 조기종료했고, 표 5에 모델별 CI가 있음. 짝 차이 CI는 특징이 다른 쌍에만 있어 5단계는 아님. 최대 코호트는 넓은 eICU 코호트(n=93,478, 재학습 포함)를 G3로 셀지 정해야 함. Tree 셀에 넓은 코호트 값(0.60, 0.734, 0.718)과 조율 XGBoost L7(0.696)을 넣을지도 정해야 함.

### 집계
- R166: 오류 2, 애매 1(Grid width, 추가 지시 항목)
- R167: 오류 11, 애매 2(+ 제안하지 않은 기존 미결 3건 기록)
- R168: 오류 3(OI-174 새 AUROC_records 셀), 애매 노트(HiRMD 계열, 표 III)
- R169: 오류 6, 애매 3
- R170: 오류 3, 애매 3
- 합계 제안 34건(오류 25, 애매 9)

### R171 (EHM169.txt, Norwood et al. 2026)
- 맞음: Databases 'MIMIC-IV; eICU'(L208-210, L258-259). 최대 코호트 30000, 단위 'not stated'(L29 "30,000 MIMIC-IV patients"와 L209 "30,000 unique ICU admissions"로 단위 두 가지). Cohort rules 'A minimum ICU stay; Required measurements'(ICU ≥36 h, 주요 활력징후 결측 >50% 제외, L260-263). 'adult'만 있고 연령 숫자가 없어 하한 미코딩은 다른 연구 관례와 같음.
- 맞음: 1 h 격자(L273 "recorded hourly"), forward-fill과 마스크(L274-275), 척도 명시 없음(Table II 'Scaled ϵ'만 있음). 6A 'ICU stay longer than the prediction time'(≥36 h 기준, 예측 24 h; G13). 6C 24 h, 6D 24 h 창, Place 'Hospital death'(L269-271 "In-hospital mortality ... within the 24-hour prediction horizon", R30). 보정과 AUPRC 없음. 과제 최대 0.903(XGBoost, Table III).
- 오류: Algorithm families에 Regression과 Tree ensemble이 빠짐. LR 0.762와 XGBoost 0.903이 같은 과제에서 보고됨(Table III, L443-464).
- 오류: AUROC_records의 MedAssist(0.867)는 다중모달 트랜스포머 인코더(L344-352)이므로 'Hybrid network'가 아니라 'Attention or transformer'(R33). 새 셀 Recurrent 0.869(LSTM), LR 0.762, Tree ensemble 0.903 누락(G17).
- 애매: PGD-20 섭동 평가 AUROC(Table IV: XGBoost 0.446, LSTM 0.708, MedAssist 0.825). 섭동된 시험 입력이라 넣지 않음. R31 유추를 적용할지는 판단 필요.
- 애매: Validation. eICU 외부평가(Table V)는 세 과제의 평균 AUROC임(MedAssist 내부 0.844 = (0.845+0.821+0.867)/3). 사망 과제만의 외부값은 없음. 현행 'Only on the same data'는 Databases에 eICU를 넣은 것과 엇갈림.
- 애매: 6B. "24-hour prediction horizon following a 24-hour observation period"(L263-264)에는 ICU 입실 기준이 없음. G12를 엄격히 적용하면 'another starting point'이고 First prediction은 빈칸.
- 맞음(규칙상): 모델 비교 단계 1. FDR p값은 섭동 AUROC에 대한 것이고 차이의 CI가 없음. 절제 결과는 백분율만 있어 AUROC가 아님.

### R172 (UPD001.txt, Ratigan et al. 2026)
- 맞음: Databases, 최대 코호트 77066 ICU stays(eICU 38532+19267+19267, L711, L1971). MIMIC 합계는 31137(L706-707). Required measurements(최근 16 h에 활력징후나 검사 3개 이상, L701-703). 요약값(3개 창의 요약함수, L716-719). 모집단 평균 채움과 0-1 rescale(L719-720). 계열 DL/Regression/Tree(MLP, LR, RF; L722-723). 동일 자료 검증만 있음. 보정과 AUPRC 없음. Alarm burden yes(capacity, 즉 양성 알림 수를 보고함, Tab. E.1/E.2).
- 맞음: T02(MIMIC). 6A 'required measurements present', 48 h, 6D hospital stay("die during the rest of their hospital stay", L698-699), Place Hospital death.
- 오류: Two or more models compared = yes, 단계 3. 모델별 AUROC가 어디에도 없음(비용, 정밀도, capacity만 보고). G4에 따라 'no'이고 'No model comparison'(R5, R10 선례).
- 오류: T01(eICU)의 6B, 6C가 Not stated로 되어 있음. 부록 E.3(L1966-1968)은 "first 48 hours ... die after the first 48 hours", L2017-2018은 0-48 h 창을 밝힘. 따라서 6B는 'Once, a set time after ICU admission'(at 48 h, First 48), 6C는 48 h(History 48), Reporting B와 C는 Stated.
- 애매: T01의 6D와 Place. 본문 L690-691은 두 자료 모두 "in-hospital mortality"라 하고(R30 → hospital stay, Hospital death), 부록은 "mortality during their stay"(어느 stay인지 불명). 권고는 R30 적용.
- 애매: T01과 연구 단위 Scaling. eICU 입력은 FIDDLE의 이산화, one-hot 특징임(L1973-1974, L2017-2018). 워크북에 과제별로 F가 다른 사례가 없음.

### R173 (EHM174.txt, Tolle et al. 2026)
- 확인(D01 C, D14 A): decompensation 과제는 삭제되었고 남은 과제는 R173-T01(IHM48) 하나. Single-time-point 1, 다른 설계 0. CDSL은 과제가 아니며 Databases는 'MIMIC-IV'만임. 일치함.
- 맞음: 6798 ICU stays(Table 1 'Unique Stay IDs', L421-440). IHM 1002(16%), test 209(17%). Cohort rules(ICU ≥48 h, EHR과 CXR 쌍; L337-339, L346-348). 표준화(L401-402), 'A step fitted beyond the training data'(약물 누적량을 전체 환자 최대값으로 정규화, L480-481). 6A–6E(처음 48 h, ICU <48 h 제외, in-hospital mortality). AUPRC with death rate yes(AUPRC 0.764와 시험셋 사망 209/1373, 17%). 계열 Deep learning.
- 맞음: AUROC_records. Attention 셀은 MeTra 3개, MMFusion 3개, ViTiMM 6개, Hybrid 셀은 MedFuse 3개로 Table 2의 MIMIC 열 순서와 일치. 최대 0.922. 하위군 0.942/0.930(아편계 사용 여부, L1243-1247)은 G16으로 제외. Supplementary Table 8 절제 결과는 원문에 없어 확인 불가.
- 애매(OI-391/499/629): 결측 처리. 제안 모델은 선 그래프로 관측 사이를 보간하고(L357-359) 관측이 없는 변수는 칸을 비움(L405-406). 전체 평균 채움(L588-590)은 재구현한 비교 모델 MeTra의 처리이고, MedFuse도 보간함(L174-175). S2 분석 단위 행("input processing via each task's main input, the main model's input")과 G11에 따라 주 모델 처리만 코딩함. 권고는 'Interpolation' 유지. 비교 모델까지 넣으면 'Mean or median; Interpolation'. 결정되면 R175에도 같은 규칙을 적용함.
- 맞음(규칙상): 모델 비교 단계 1. 보충 표에 pairwise t-test가 있으나 차이의 CI는 없음. 비교 모델의 입력 처리가 달라 step 2는 충족하지 않음.

### R174 (EHM172.txt, V. and Subbarayalu 2026)
- 맞음: Databases, 최대 코호트 183,910 ICU stays(eICU, Table 1, L337-339). 첫 ICU 입원만 유지(L403), ICU ≥24 h, 첫날 측정 1개 이상(L396-398). 요약통계(L466-472), 0 채움과 결측 지시변수(L477-484), 학습 분할로만 정규화(L474-476). Unclassified(첫 24 h 입력 대 실시간 시간별 슬라이딩, L630-634). 6C 24 h. 검증은 later period + another site(L416-429). 보정 yes(slope, reliability diagram, Table 4). AUPRC with death rate yes(외부 AUPRC 0.391, eICU 전체 코호트 15,448/183,910 = 8.4%). 최대 0.864. Alarm 세 항목 yes(2.35 alerts/bed-day, lead time). Unclassified라 AUROC_records 행이 없는 것도 맞음.
- 오류: Cohort rules에 'A lower age limit'가 빠짐("age 18 years or older", L396).
- 오류: Algorithm families에 Regression이 빠짐(Logistic Reg. 0.798/0.742, Table 5).
- 오류(round 8 이월): 6D. 레이블이 "death within 30 days of admission"(L324-325), "survived their hospital stay"(L407-408), "30-day ICU mortality"(L872, L904, L991)로 상충하고 Place는 이미 'Sources disagree'. G20/R8에 따라 6D는 Not stated, detail은 빈칸, Reporting D는 Not stated. 다른 'Sources disagree' 과제 32개는 모두 이미 이렇게 코딩되어 있음.
- 애매: Death window 720. 30일 길이는 세 표현에 공통이지만 시작점이 상충함. 열 정의와 다른 과제와의 일관성으로는 빈칸, G1을 우선하면 720 유지.
- 애매: 모델 비교 단계. 같은 분할, 전처리, 특징, 검증셋 조정, 모델별 bootstrap CI, DeLong p값이 있고 차이의 CI는 없음(R4 → 최대 4). Unclassified 과제와 SCDM 추가 특징 때문에 step 2 정렬을 인정할지 판단 필요.

### R175 (EHM175.txt, Vavekanand et al. 2026)
- 맞음: Databases 3개, 최대 코호트 42,578 patients(Table 2, eICU). 코호트 규칙 명시 없음. 1 h 격자(L249-252). 학습된 대치(SAITS)와 관측 마스크. 클라이언트별 z-score를 학습 자료로 적합(L279-283, 'Every step training-only'). GRU 분류기만 사망을 예측하므로 계열은 Deep learning. 보정 없음. AUPRC는 있으나 사망률이 없어 no. 차이의 CI는 MAE에 대한 것뿐이어서 AUROC 차이의 CI는 Not stated.
- 맞음: 6D Not stated와 Death window 24. "24-hour mortality prediction"(L446)에 시작점이 없어, 이전 회차 결정(시작점 미기재 기간 사망, G1)대로 유지.
- 맞음: AUROC_records Recurrent 24개 값이 Table 4의 순서(eICU, MIMIC, HiRID, 행 순)와 일치. 최대 0.831(Centralized SAITS, MIMIC-IV).
- 애매: 6B. "extract 48-hour windows from ICU admission"(L251)으로 ICU 입실 기준은 명시됨. 현행 6C(예측 시점까지 48 h)와 합치면 'Once, a set time after ICU admission'(at 48 h, First 48). 다만 예측 시점을 밝힌 문장은 없음.
- 참고: 결측 처리는 비교 대치법(forward fill, mean/median, MICE, BRITS)이 실험군임. R173 결측 규칙(OI-629)을 정하면 여기에도 적용됨. 현행 'Learned or multiple imputation'은 제안 모델 기준이라 유지함.

### R176 (EHM176.txt, Wang et al. 2026)
- 맞음: DB는 MIMIC-IV와 eICU임. 18세 이상, 첫 입원과 첫 ICU 입실(그림 1A)이므로 One ICU stay per patient와 A lower age limit가 맞음.
- 맞음: ICU 입실 후 24시간 창으로 한 번 예측함. 결과는 hospital mortality임(L1443-1448). 24시간 이후 정보는 넣지 않음(L1449-1450). 그래서 Value availability가 맞음.
- 맞음: 외부 eICU 평가(L1743, 그림 5)가 있고, 보정이 없음. AUPRC 0.585는 있으나 시험셋 사망률이 없고, 75/12.5/12.5 분할을 무작위라고 밝히지 않음. 그래서 AUPRC with the death rate는 no임.
- 맞음: 과제 최대 AUROC 0.899(표 3, AutoGluon Ensemble)는 맞음. 그림 4·5·7에는 AUROC 수치가 인쇄되어 있지 않음(R23).
- 오류: 표 3에 모델 17개의 AUROC가 같은 시험셋에서 인쇄되어 있음. 그래서 'Two or more models compared = no'와 'No model comparison'은 틀림. 비교 단계는 1임(입력 처리가 서로 다르고, 차이는 p값만 있음).
- 오류: 계열은 'Deep learning; Regression; Tree ensemble; Other'여야 함. KNN과 AutoGluon 앙상블은 Other임(R34, G6).
- 오류: AUROC_records에 TabPFN, FT-Transformer(트랜스포머), 트리 앙상블 9개, LinearModel, NeuralNetFastAI가 빠짐.
- 오류: 첫 입력 형태가 틀림. 24시간 요약 통계를 문장 틀에 넣은 텍스트이므로 Summary values(no time order)임.
- 애매: eICU 코호트 수. 본문과 표 2 머리글은 157,883인데, 그림 1A의 최종 집단은 156,466(미상군 1,417 제외)이고 표 2의 생존+사망 합도 156,466임. G2(빈칸)와 G3(제외 후 156,466) 가운데 결정이 필요함. 그림 1A의 MIMIC 사망 13,838(10.8%)은 표 1의 7,086과 다른 오기로 보임.
- 애매: 결측. 'not recorded' 문자열 부호화(A fixed value) 외에, 외부 eICU에서 빠진 변수를 최빈값(mode)으로 채움. 이것을 Another method로 넣을지 결정이 필요함.

### R177 (EHM183.txt, Xie et al. 2026)
- 맞음: PhysioNet 2012이고, 제외 기준이 없음(L1073). 48시간 창이고, 딥러닝 모델은 1시간 표본화(L1049)를 씀.
- 맞음: 결측은 forward fill, backward fill(Another method), 전역 평균으로 채움. 척도화는 min-max임.
- 맞음: 검증은 같은 DB 안의 ICU 종류 사이 전이이므로 Only on the same data임. Brier만 있으므로 보정은 no임. 비교 단계는 1임(AdaICU만 표적 도메인 자료를 씀, L1512).
- 맞음: 과제 최대 0.91(표 4, Cardiac→Cardiac CNN-LSTM 0.910)은 맞음.
- 오류: AUROC_records 범위가 맞지 않음.
  - 현재 셀은 표 4의 Medical 원천 3행만 담고 있음. 그런데 과제 최대 0.91은 다른 행의 값임.
  - Var-CNN(합성곱), LSTM(순환), CNN-LSTM(혼합) 기준 모델과 L1266/표 5, L1455, 표 6, L1506 값이 빠짐.
  - 표 4 전체 범위로 5개 셀을 제안함. 범위를 Medical 원천으로 좁히면 과제 최대도 0.865로 바꿔야 함.
- 애매: DNN-XGB(DNN과 XGBoost 결합)와 SVM-GLM(연쇄)을 G6 이질 결합(Other)으로 볼지 결정이 필요함. 그렇게 보면 계열은 'Deep learning; Tree ensemble; Other'가 됨.
- 애매: 6D. 'ICU mortality prediction'을 라벨 이름으로 보아 R30을 적용할지 결정이 필요함. 적용하면 ICU stay와 ICU death가 됨.
- 애매: AUPRC와 사망률. 표 5의 AUPRC와 표 2의 도메인 사망률이 있음. 평가 자료가 5-fold의 시험 접기라서 도메인 사망률을 평가 자료 사망률로 볼 수 있는지가 문제임.

### R178 (EHM139.txt, Xu et al. 2026)
- 맞음: 자체 병원 665명과 외부 MIMIC-IV 11,207명(SOFA 1 4–11)이고, 외부 검증이 있음.
- 맞음: 28일 사망은 입실 후 추적임(L152-154). 그래서 672 h이고 장소는 any place임(전화 추적). 외부 과제는 'died during hospitalization'이라 장소가 Sources disagree인 것이 맞음.
- 맞음: 요약값 입력이고 Agecat이 있으므로 Binned가 맞음. AUPRC는 없음.
- 오류: 조정 전 XGBoost(시험 0.85, 외부 0.685)와 최적화 XGBoost(0.863, 0.671)의 AUROC가 같은 평가에 인쇄되어 있음. R6에 따라 모델 비교이고 단계는 1임.
- 오류: AUROC_records 28d의 0.833은 학습 자료 AUC라 R24에 따라 빼야 함. 셀은 0.85; 0.863이 됨.
- 오류: external 셀에 0.685를 더해야 함. 그래서 R178-T02 과제 최대는 0.671이 아니라 0.685임.
- 애매: 보정. 보정 곡선은 SOFA 4–7과 8–11 하위군의 노모그램(로지스틱)에만 있음. 코딩된 과제의 모델(XGBoost)에는 보정이 없음(G10).
- 애매: Required measurements의 근거가 없음. SOFA 4–11은 값의 범위 제한임(G18).
- 애매: 결측을 0점으로 둔 규칙은 SOFA 0에만 적혀 있고, 모델 입력에는 없음.
- 참고: SOFA 1 0.88과 APACHE II 0.81은 전체 665명에서 얻은 값이라 4–11 과제의 비교군이 아님. 6A/6B는 예측 시점(3일째 07시 SOFA 이후)을 명시하지 않아 Not stated를 유지함.

### R179 (EHM177.txt, Yadav and Deshmukh 2026)
- 맞음: MIMIC-IV 개발(52,167명)이고 eICU 외부 검증(200,859, OI-038 유지)임.
- 맞음: 18세 이상, 24시간 이상 재원, 12시간 이상 활력징후 기준임. 24시간 시점에 예측하고 그 뒤 자료는 쓰지 않음(L117-119).
- 맞음: 원내 사망임. 1시간 격자, forward fill, 결측 flag, z-score를 씀.
- 맞음: 계열은 BiLSTM 하나임.
- 맞음: 보정은 ECE(10구간)이므로 yes임. AP는 있으나 사망률이 없으므로 no임.
- 맞음: 단계 4가 맞음. 같은 구조, 같은 34변수, 같은 전처리, 같은 80:20 분할을 씀. 조정은 MIMIC-IV에서만 함. 모델별 95% CI가 있고, 차이는 DeLong p만 있음.
- 맞음: 과제 최대 0.916(Centralised UB, 내부)임.
- 애매: AUROC_records에 표 2(DP 설정 변형)와 표 3(Byzantine 공격 하의 변형)의 eICU AUROC 14개를 더할지 결정이 필요함. 최대와 첫 값은 변하지 않음.

### R180 (EHM178.txt, Yan et al. 2026)
- 맞음: MIMIC-IV 9,433명(개발)이고 MIMIC-III·eICU 전체를 외부 시험셋으로 씀. 18세 이상 기준임.
- 맞음: 입력은 ICU 입실별 ICD 집합의 시간 순 열이므로 Events가 맞고, 6C는 이전 입원 수가 맞음. 보정 곡선이 있음(그림 3).
- 오류: AUROC 수치가 본문(0.95, 0.802, 0.858)과 그림 2(인쇄된 수치)에 있음. 그래서 Reporting G 'AUROC reported (study)'의 Not stated는 틀림.
- 오류: 스태킹(MLP 메타학습기)의 AUROC가 있음. G6에 따라 계열은 'Deep learning; Other'임.
- 오류: 성별 one-hot이 있음(부록 §1). 척도화는 'Normalised; One-hot'임.
- 오류: 부록 §6에 MIMIC-III와 eICU의 AUPRC가 있고, 평가 자료 전체의 사망률(19.6%, 9.5%)도 있음. 그래서 AUPRC with the death rate는 yes임.
- 애매: 과제 최대와 연구 최대.
  - 그림 2A(Informer 0.945, RNN 0.909)와 부록 'all years' 표(0.949, RNN 0.771)의 내부 값이 서로 다름.
  - 같은 평가로 보면 G2에 따라 빈칸 유지이고, 다른 실험으로 보면 0.949임.
  - 그림 2A의 패널 표기('Data Source: eicu')는 캡션과도 다름.
  - AUROC_records 새 셀 2개(순환망, 트랜스포머)도 같은 쟁점이 있음.
- 애매: 6D. 라벨은 원내 사망(L273, L322)인데, 메타분석 절에 'primary endpoint was 30-day mortality'(L498)가 있음. G20에 따라 Not stated와 Sources disagree로 볼지 결정이 필요함.
- 애매: 결측 ICD 코드에 쓴 mask 층(L255)을 0/1 flag로 볼지 결정이 필요함. L580은 이것을 가변 길이 처리용이라고 설명함.
- 참고: 비교 단계 1을 유지함. 기저 모델은 같은 입력과 같은 분할을 쓰지만, 6개 조건을 모두 명시한 문장은 없고 모델별 CI도 일부에만 있음.

## 애매한 값 목록 (통합자 규칙 결정 필요)

- **R161-T01 / Reporting / F. When each value became available:** 현재 `Not stated` → 제안 `Stated`. 입력은 첫 24시간 측정값 요약과 나이·성별뿐이고, 예측 시점은 24시간 landmark임. "예측 시점에 사용 가능한 값만 사용"을 명시했다고 볼 수 있음(Value availability (coded)는 "Stated: only values available at the prediction time"). R29(일부 변수만 밝히면 Not stated)와 달리 모든 입력 변수가 24시간 창 안의 값임. 다만 문장이 "사용 가능 시점(availability)"이 아니라 "기록 시각(recorded within)"으로 쓰여 있어, 기록 시각을 사용 가능 시각으로 볼지는 규칙 결정이 필요함. 바꾸면 Value availability (coded)도 함께 바뀜.
- **R162-T01 / Reporting / Preprocessing fit (coded):** 현재 `At least one step training-only, not all stated` → 제안 `Every step training-only`. 척도화가 없다고 보면(위 Scaling 제안), 학습되는 전처리 매개변수는 평균 채움 하나이고 이것은 학습 자료에서 계산함. carry-forward와 0 채움은 적합할 매개변수가 없음. 이런 경우를 "Every step training-only"(F 항목 Stated)로 볼지, 적합 대상이 아닌 단계까지 포함해 "not all stated"로 둘지 규칙 결정이 필요함(G7). R161처럼 모든 적합 단계를 학습 자료로 한정한다고 명시한 연구와는 문장이 다름.
- **R162-T02 / Reporting / Preprocessing fit (coded):** 현재 `At least one step training-only, not all stated` → 제안 `Every step training-only`. 척도화가 없다고 보면(위 Scaling 제안), 학습되는 전처리 매개변수는 평균 채움 하나이고 이것은 학습 자료에서 계산함. carry-forward와 0 채움은 적합할 매개변수가 없음. 이런 경우를 "Every step training-only"(F 항목 Stated)로 볼지, 적합 대상이 아닌 단계까지 포함해 "not all stated"로 둘지 규칙 결정이 필요함(G7). R161처럼 모든 적합 단계를 학습 자료로 한정한다고 명시한 연구와는 문장이 다름.
- **R162-T03 / Reporting / Preprocessing fit (coded):** 현재 `At least one step training-only, not all stated` → 제안 `Every step training-only`. 척도화가 없다고 보면(위 Scaling 제안), 학습되는 전처리 매개변수는 평균 채움 하나이고 이것은 학습 자료에서 계산함. carry-forward와 0 채움은 적합할 매개변수가 없음. 이런 경우를 "Every step training-only"(F 항목 Stated)로 볼지, 적합 대상이 아닌 단계까지 포함해 "not all stated"로 둘지 규칙 결정이 필요함(G7). R161처럼 모든 적합 단계를 학습 자료로 한정한다고 명시한 연구와는 문장이 다름.
- **R163-T01 / Tasks / 6B. When is the prediction made:** 현재 `Once, a set time after ICU admission` → 제안 `Once, a set time after another starting point`. G12: 기준이 ICU 입실이라고 명시된 경우만 "ICU 입실 후 설정 시각"으로 코딩함. 이 보고서는 "admission"만 쓰고 ICU 입실이라고 밝히지 않으며, MIMIC-IV를 "ICU 또는 응급실 입원" 자료로 소개함. 부록 자료원도 admissions 표이고, "inpatients"를 대상으로 함. 따라서 병원 입원 기준일 가능성이 높아 "another starting point"(6B detail 빈칸)가 맞아 보임. 바꾸면 First prediction(12)은 빈칸이 되고, 6A detail "minimum ICU stay as long as the history"도 다시 읽어야 함(병원 재원 12시간 이상). 6B detail "at 0–12 h"도 빈칸이 됨.
- **R163-T01 / Tasks / First prediction (h after ICU admission):** 현재 `12` → 제안 `None`. 위 6B 제안과 같은 근거(G12). 시작점이 ICU 입실로 명시되지 않으면 빈칸.
- **R164 / Studies / Missing values filled by:** 현재 `Not stated` → 제안 `None (stated)`. 저자 결정 D03(A)가 Studies R164에 "None (stated)"를 넣기로 했으나 rev10 Studies에는 아직 "Not stated"임(Tasks E와 Reporting F는 이미 반영됨). Studies 열에는 아직 이 값이 없어 새 값 추가가 필요하므로 structural로 표시함. R39, R115, R135의 Studies 셀도 같은 상태임(범위 밖). [통합 검수자] D03(A)는 Studies와 Tasks 모두에 None (stated)를 넣기로 했으나 rev10 Studies 열에는 이 범주가 아직 하나도 없음(R39, R115, R135도 같은 상태). 결정 재론이 아니라 D03 반영 누락 여부 확인 항목으로 둠.
- **R164 | targetadmission | State-space model / AUROC_records / Model AUROC records:** 현재 `0.803; 0.921; 0.814; 0.922; 0.822; 0.93` → 제안 `0.803; 0.921; 0.814; 0.922; 0.822; 0.93; 0.817; 0.926; 0.806; 0.917; 0.816; 0.928; 0.818; 0.928; 0.817; 0.927; 0.823; 0.928`. Mamba 백본을 유지한 IPPS-Mamba 절제 변형(표 5)과 k 민감도 변형(표 6, k=3은 중복이라 뺌)의 AUROC임. R6/G17(같은 과제의 수치 AUROC를 모두 포함)과 8라운드 R143 선례(절제 변형 포함)를 따르면 넣어야 함. 그런데 하이퍼파라미터 k만 바꾼 민감도 행을 "모델"로 셀지는 규칙에 명시가 없어 애매로 둠. "Remove SeqModel"은 백본이 없어 계열이 불명확하므로 제외함(G17). 셀 최대 0.93, 첫 값 0.803은 바뀌지 않음.
- **R165-T01 / Tasks / Largest AUROC of the task:** 현재 `0.848` → 제안 `0.849157`. 표 1은 같은 PhysioNet 2012 과제(2/3 학습, 1/3 시험; 표 2의 8000/4000과 같은 분할 방식)에서 암호문 잡음이 있는 경우와 없는 경우의 SRNN-secure AUC를 한 번 보고함. 이 값을 과제 AUROC로 세면 최대는 0.849157(Studies Largest AUROC와 AUROC_records도 따라감)임. 반면 이것을 잡음 영향 점검용 단일 실행이고 본 평가(표 3, 50회 평균)가 아니라고 보면 0.848을 유지함. 규칙(G16, R6)에 이런 점검 실험의 명시가 없어 애매로 둠.
- **R166 / Studies / Grid width:** 현재 `finer than 1 h` → 제안 `one value per hour (1 h grid)`. rev10에서 'finer than 1 h'로 바뀜(D12 범주). 원문은 5분 격자(처음 나열된 입력)를 명시하므로 '첫 입력'으로 읽으면 근거 있음. 그러나 G11/코드북은 '주 모델의 입력(식별 가능할 때)'을 우선함: 제안·권고 표현은 POBM(시간당 특징 벡터 1개, 1 h 격자)이고 선택 실험(제안 모델의 주 평가)도 POBM. 주 모델을 POBM 입력의 BiLSTM으로 보면 1 h 격자, 세 표현의 동등 비교로 보아 주 모델이 없다고 보면 'finer than 1 h' 유지. 규칙 결정 필요. Tasks D. Grid width가 따라옴.
- **R167-T01 / Reporting / Value availability (coded):** 현재 `Not stated` → 제안 `Stated: only values available at the prediction time`. 같은 저자의 R166은 거의 같은 문장('all data incorporated into the model were only those available within the initial 24-h observation window')으로 'Stated: only values available'로 코딩됨. 일관성상 같은 값 후보. 다만 동반질환은 ICD-9/10 진단코드에서 추출(L1520-1523)하는데 그 코드의 기록 시점은 원문에 없음(추론 불가) -> 규칙 판단 필요.
- **R167-T01 / Reporting / F. When each value became available:** 현재 `Not stated` → 제안 `Stated`. 위 Value availability 판정에 따름(R166과 일관성).
- **R169 / Studies / Scaling or coding:** 현재 `Normalised or standardised` → 제안 `Normalised or standardised; One-hot coded`. LLM 요약에서 나온 범주(상태 stable/moderate/critical)를 one-hot으로 코딩했다고 명시(G9 범주 변수의 0/1 코딩). 다만 LLM 출력 파생 특징이고 개입 유무는 파생 지시변수(G9 제외)라, 텍스트 임베딩 후처리를 입력 코딩으로 볼지 판단 필요.
- **R169 / Studies / Algorithm families:** 현재 `Deep learning; Regression; Clinical score, as a comparator; Not stated` → 제안 `Deep learning; Regression; Clinical score, as a comparator; Other; Not stated`. late fusion은 stacking(이질 모델 메타학습) -> G6 'Other'. 이 조합 문자열은 워크북에 아직 없음(구성 범주는 모두 기존 값). XGBoost/LightGBM은 AUROC 미보고라 넣지 않음. Tasks G가 따라옴.
- **R169-T01 / Tasks / Death window (h):** 현재 `48` → 제안 `None`. 6D는 레이블 상충(병원 내 사망 vs 48시간 내)으로 이미 'Not stated'(G20), Specification task 'Sources disagree'. 같은 상충이면 창 길이 48도 G2에 따라 비우는 것이 일관적. 반대로 48시간 평가 기간은 명시되어 있어 유지할 수도 있음. 규칙 결정 필요.
- **R170 / Studies / Model comparison: highest step met:** 현재 `2. A comparison met the six alignment conditions` → 제안 `4. ... and a confidence interval or standard error for each model`. 2단계 근거 비교(CAS-4 특징의 XGBoost vs CatBoost vs RF: 같은 환자·시점·레이블·변수·처리·시험셋)는 하이퍼파라미터를 미리 고정하고 조기종료를 검증셋에서만 함(3단계 후보), 표 5에 모델별 95% CI(4단계). 짝지은 차이의 CI는 특징 구성이 다른 쌍(L5 vs L5b, L5 vs L6, CAS-4 vs NEWS2)에만 있어 5단계는 아님. 3단계 판정(고정 하이퍼파라미터를 '조율 분리'로 보는지) 규칙 결정 필요.
- **R170 / Studies / Largest cohort:** 현재 `51981` → 제안 `93478`. 같은 사망 과제를 93,478 stays 코호트에서 평가하고 그 안에서 재학습함. G3(한 사망 과제에서 실제 분석된 가장 큰 인쇄 값)을 문자 그대로 적용하면 93,478. 리뷰어 요청 강건성 분석이라 주 코호트(51,981)를 유지할지 결정 필요. 단위는 stays(ICU stays).
- **R170 | mort24 | Tree ensemble / AUROC_records / Model AUROC records:** 현재 `0.854; 0.854; 0.841; 0.774; 0.756; 0.758; 0.736; 0.684; 0.635; 0.854; 0.839; 0.762; 0.756; 0.751; 0.749; 0.776` → 제안 `0.854; 0.854; 0.841; 0.774; 0.756; 0.758; 0.736; 0.684; 0.635; 0.854; 0.839; 0.762; 0.756; 0.751; 0.749; 0.776; 0.6; 0.734; 0.718; 0.696`. 현행 셀은 표 2, 표 5(표 2와 같은 모델 중복 제외), eICU 0.776까지 포함. 같은 사망 과제의 넓은 eICU 코호트 평가(0.60)·재학습(0.734, 0.718)과 조율 XGBoost L7(0.696)이 빠짐. 넓은 코호트 값을 같은 과제 평가로 볼지(위 Largest cohort와 같은 결정) 필요. 최대 0.854, 첫 값 0.854 변동 없음. 하위군(나이·성별) 값은 제외.
- **R171 / Studies / Validation (strongest route):** 현재 `Only on the same data` → 제안 `Beyond the development data`. 다중과제 단일 모델(사망 head 포함)을 eICU에서 외부 평가함. 다만 Table V의 내부값 0.844/0.889/0.861은 세 과제(패혈증, AKI, 사망) AUROC의 평균(예: (0.845+0.821+0.867)/3=0.844)이라 사망 과제만의 외부 AUROC는 없음. Databases에는 이미 eICU가 들어 있어 현재 코딩과 엇갈림. 과제 평균만 있는 외부검증을 그 과제의 검증 경로로 셀지 규칙 결정 필요. 인정하면 Validation details 'another site or database'(Tasks I 연동).
- **R171-T01 / Tasks / 6B. When is the prediction made:** 현재 `Once, a set time after ICU admission` → 제안 `Once, a set time after another starting point`. 관찰 24시간의 시작점이 ICU 입실이라고 명시되지 않음(입실 기준 문장 없음). G12 엄격 적용 시 'another starting point'이고 6B detail과 First prediction(24)은 빈칸. ICU 체류 36시간 이상 포함 기준(L260-261)만으로 입실 기준을 추론할 수는 없음.
- **R172-T01 / Tasks / 6D. What counts as death:** 현재 `Not stated` → 제안 `Death before the end of the stay`. 본문은 두 자료 모두 'in-hospital mortality'라 함(R30 → 병원 사망, detail 'hospital stay'). 부록은 'during their stay'(어느 stay인지 불명, ICU-stay 문맥). 상충으로 볼지(G20 → Not stated 유지) R30으로 병원 체류로 볼지 결정 필요. 권고: R30 적용(hospital stay, Place Hospital death, Reporting D Stated).
- **R172-T01 / Tasks / Place of death counted:** 현재 `Not stated` → 제안 `Hospital death`. 6D와 같은 판단(R30).
- **R172-T01 / Reporting / D. What counts as death:** 현재 `Not stated` → 제안 `Stated`. 6D 판단에 따름.
- **R172-T01 / Tasks / F. Scaling or coding:** 현재 `Normalised or standardised` → 제안 `Normalised or standardised; One-hot coded; Binned into categories`. eICU 과제의 입력은 FIDDLE의 이산화, one-hot 특징(S2: 과제의 주 입력 기준). 정규화는 'similar processing'으로만 언급. 과제별로 F가 달라지는 첫 사례라 연구 단위 값과 함께 결정 필요.
- **R172 / Studies / Scaling or coding:** 현재 `Normalised or standardised` → 제안 `Normalised or standardised; One-hot coded; Binned into categories`. 연구 단위 값이 두 과제의 합집합이면 이 값. 첫 입력(MIMIC-IV, 0-1 rescale) 기준이면 유지. 워크북에 과제별로 다른 F 사례가 없어 규칙 결정 필요.
- **R173 / Studies / Missing values filled by:** 현재 `Interpolation` → 제안 `Interpolation`. OI-391/499/629. 제안 모델(ViTiMM)은 선 그래프로 관측 사이를 보간하고 관측이 없는 변수는 빈칸으로 둠(=Interpolation). 전체 평균 채움은 재구현한 비교 모델 MeTra의 처리. S2 분석 단위 규칙('input processing via each task's main input, the main model's input')과 G11에 따라 주 모델 처리만 코딩하는 것이 맞다고 봄 → 현행 Interpolation 유지 권고(비교 모델까지 넣으면 'Mean or median; Interpolation'). 규칙 확정 시 R175(비교 대치법이 실험군)에도 같은 규칙 적용.
- **R174-T01 / Tasks / Death window (h):** 현재 `720` → 제안 `None`. 30일은 세 표현에 공통이지만 시작점(입원, ICU)이 상충하고 열 정의가 6D의 시작점 기준 시간이라 빈칸이 일관됨(다른 Sources disagree 과제 모두 빈칸). G1(길이가 명시되면 시작점과 무관하게 시간 단위)을 우선하면 720 유지. 권고: 빈칸.
- **R174 / Studies / Model comparison: highest step met:** 현재 `1. Compared two or more models` → 제안 `4. ... and a confidence interval or standard error for each model`. 같은 분할, 전처리, 특징(XGBoost는 SCDM 3개 제외, Transformer + Eng.는 같은 150개), 검증셋 조정, 모델별 bootstrap CI(외부), 쌍대 DeLong p값이 있고 차이의 CI는 없음(R4 → 최대 4). 단 과제가 Unclassified(예측 시점, 기록 수 불명)이고 SENTINEL은 SCDM 특징 3개가 더 있어 step 2의 '예측 시점'과 '공급 변수' 정렬을 인정할지 판단 필요. 인정하지 않으면 1 유지.
- **R175-T01 / Tasks / 6B. When is the prediction made:** 현재 `Once, a set time after another starting point` → 제안 `Once, a set time after ICU admission`. 입력 창의 시작점은 ICU 입실로 명시(G12 조건 충족). 현행 6C('예측 시점까지 48 h')와 합치면 예측 시점은 입실 후 48시간. 다만 예측 시점 자체를 밝힌 문장은 없어 창 끝을 예측 시점으로 읽을지 판단 필요. 인정하면 6B detail 'at 48 h', First prediction 48.
- **R176 / Studies / Largest cohort:** 현재 `157883` → 제안 `None`. G2/G3: eICU 분석 코호트가 본문·표 2 머리글은 157,883, 그림 1A 최종 집단은 156,466(미상군 1,417 제외)임. 표 2의 생존+사망 = 142,628+13,838 = 156,466으로 그림과 일치. 제외 후 값(G3)으로 보면 156,466, 같은 양의 상충(G2)으로 보면 빈칸(단위도 빈칸). 추론 평가 'eICU dataset (n = 150,000)'(L253-254)도 따로 있음. 통합자 판단 필요. 제안은 G2에 따른 빈칸(Tasks C도 따라감).
- **R176 / Studies / Largest cohort unit:** 현재 `ICU stays` → 제안 `None`. G2: 위 Largest cohort를 상충으로 비우면 단위도 빈칸. 156,466(제외 후, G3)을 택하면 'ICU stays' 유지.
- **R176 / Studies / Missing values filled by:** 현재 `A fixed value` → 제안 `A fixed value; Another method`. 'not recorded' 문자열 부호화는 A fixed value로 맞음. 외부 eICU 평가에서 eICU에 없는 변수를 최빈값으로 채운 것(mode imputation)이 추가로 있음. 최빈값은 'Mean or median'이 아니므로 'Another method'로 볼지 결정 필요(R3 준용). Tasks E. Filled by도 따라감.
- **R177 / Studies / Algorithm families:** 현재 `Deep learning; Tree ensemble; Support vector machine` → 제안 `Deep learning; Tree ensemble; Other`. G6: DNN-XGB(DNN과 XGBoost 결합, 'Model fusion strategy')와 SVM-GLM(SVM→GLM 연쇄)은 이질 결합 모델로 'Other'에 해당할 수 있음. 현행은 DNN-XGB를 Tree ensemble, SVM-GLM을 SVM으로 둠. 이 보고서는 두 모델의 구조를 이름과 참고문헌 제목 외에 기술하지 않음. 'Other'로 하면 AUROC_records의 DNN-XGB 값과 SVM 셀이 빠짐. 통합자 판단 필요.
- **R177-T01 / Tasks / 6D. What counts as death:** 현재 `Not stated` → 제안 `Death before the end of the stay`. R30: 라벨 이름이 'ICU mortality'이면 ICU 사망으로 코딩. 이 보고서는 'ICU mortality (prediction)'를 과제 이름으로 반복해 쓰지만 라벨 정의(사망 장소·시점)는 없음(L281 'survival status', L309 'mortality label'만). 'ICU mortality'를 ICU 환자의 사망이라는 일반 표현으로 보면 Not stated 유지. R30 적용 여부 판단 필요. 적용하면 6D Detail 'ICU stay', Place 'ICU death', Reporting D 'Stated'도 함께 바뀜.
- **R177-T01 / Tasks / 6D. Detail:** 현재 `None` → 제안 `ICU stay`. 위 6D 항목(R30)을 따름.
- **R177-T01 / Tasks / Place of death counted:** 현재 `Not stated` → 제안 `ICU death`. 위 6D 항목(R30)을 따름.
- **R177-T01 / Reporting / D. What counts as death:** 현재 `Not stated` → 제안 `Stated`. 위 6D 항목(R30)을 따름.
- **R177 / Studies / AUPRC with the death rate:** 현재 `no` → 제안 `yes`. 수치 AUPRC(표 5, 예: Medical→Cardiac 0.4968)와 평가 도메인(Cardiac 등)의 사망률(표 2)이 있음. 평가 자료가 표적 도메인 전체인지 5-fold의 시험 접기인지, 분할이 무작위·층화인지는 밝히지 않음. 5-fold 교차검증의 시험 접기를 합치면 도메인 전체가 평가되므로 도메인 사망률을 평가 자료 사망률로 볼지 결정 필요. 엄격히 읽으면 'no' 유지.
- **R178 / Studies / Calibration reported:** 현재 `yes` → 제안 `no`. G10: 보정 곡선은 SOFA 1 4–7, 8–11 하위군의 노모그램(다변량 로지스틱 회귀)에만 있음. 코딩된 두 과제(28d, external)는 XGBoost(SOFA 1 4–11)이고 계열도 Tree ensemble뿐이라 노모그램은 코딩된 과제의 모델이 아님. XGBoost의 보정은 없음 → 'no'. 반대로 노모그램을 과제(또는 같은 과제의 모델)로 넣으면 'yes' 유지와 함께 계열에 Regression, 과제 구조 변경이 필요함. 통합자 판단 필요. Tasks J, Reporting G Calibration은 따라감.
- **R178 / Studies / Cohort rules:** 현재 `A minimum ICU stay; Required measurements` → 제안 `A minimum ICU stay`. G18: Required measurements는 '자료 없음' 제외임. 원문 제외 기준은 장기 기증과 3일 미만 ICU 체류뿐이고, SOFA 1 4–11 제한은 값의 범위 제한(다른 규칙)이지 측정 자료 존재 요건이 아님. 측정 필요 제외를 밝힌 문장은 없음. 'Another rule'은 다른 범주와 함께 쓰는 값이 없어 'A minimum ICU stay'만 남김. Tasks A(T01, T02)는 따라감.
- **R178 / Studies / Missing values filled by:** 현재 `A fixed value` → 제안 `Not stated`. 결측을 0점으로 둔 규칙은 입실 시 SOFA(SOFA 0) 계산에만 적혀 있음. XGBoost 입력(SOFA 1, ΔSOFA 3–1, Agecat)의 결측 처리는 밝히지 않음. 같은 시스템 규칙이 SOFA 1·3에도 적용된다고 읽으면 'A fixed value' 유지. 엄격히 읽으면 Not stated(Tasks E. Missing values도 Not stated, E. Filled by 빈칸, Reporting F Missing-value handling Not stated).
- **R179 | mort24 | Recurrent network / AUROC_records / Model AUROC records:** 현재 `0.783; 0.823; 0.817; 0.858; 0.808; 0.847; 0.826; 0.861; 0.841; 0.891; 0.868; 0.916` → 제안 `0.783; 0.823; 0.817; 0.858; 0.808; 0.847; 0.826; 0.861; 0.841; 0.891; 0.868; 0.916; 0.819; 0.805; 0.829; 0.852; 0.861; 0.804; 0.796; 0.839; 0.793; 0.785; 0.837; 0.791; 0.779; 0.836`. 같은 BiLSTM 구조의 변형(DP 예산·회계 방식, Byzantine 참여자 수)을 같은 eICU 외부셋에서 평가한 AUROC가 표 2·3에 있음. R101 절제 변형 선례(G17)대로 넣으면 표 1 뒤에 원문 순서로 추가(재인쇄 0.841, f=0 행 0.817/0.808/0.841은 넣지 않음). 공격 시뮬레이션은 학습을 일부러 오염시킨 강건성 실험이라 과제의 모델 변형으로 볼지 판단 필요. 최대 0.916, 첫 값 0.783 변동 없음.
- **R180-T01 / Tasks / Largest AUROC of the task:** 현재 `None` → 제안 `0.949`. 과제 AUROC가 본문(0.95, 0.802, 0.858)과 그림 2(수치 인쇄, R23 충족)에 있어 '보고 없음' 빈칸은 원문과 다름. 다만 내부 평가 값이 그림 2A(Informer 0.945, RNN 0.909)와 부록 표 'all years'(Informer 0.949, RNN 0.771)에서 다름. 두 값이 같은 평가라면 G2 상충(0.945 대 0.949는 반올림 차이가 아님, R16)이라 빈칸 유지, 부록 표를 다른 학습 기간 실험으로 보면 최대 0.949. 그림 2A 패널 안 표기는 'Data Source: eicu'로 캡션(MIMIC-IV 내부)과도 다름. 통합자 판단 필요. 값을 채우면 Tasks J는 'AUROC for the task; Calibration…'으로 따라감.
- **R180 / Studies / Largest AUROC:** 현재 `None` → 제안 `0.949`. 위 Tasks R180-T01 과제 최대 AUROC 결정을 따름(연구 최대 = 과제 최대).
- **R180 | visitmort | Recurrent network / AUROC_records / Model AUROC records:** 현재 `None` → 제안 `0.911; 0.909; 0.921; 0.802; 0.757; 0.723; 0.832; 0.679; 0.691; 0.894; 0.919; 0.882; 0.92; 0.886; 0.828; 0.797; 0.771; 0.908; 0.912; 0.908; 0.911`. 새 셀(Single-time-point, R180-T01). LSTM·RNN·GRU(부록 §1에서 순환망). 그림 2 A→B→C(범례 순) 다음 부록 표(모델 행 순). 본문 0.802(L436)는 그림 재인쇄. 과제 최대 결정과 같은 쟁점: 그림 2A와 부록 'all years'를 G2 상충으로 보면 두 출처의 내부 값을 빼야 함(G2, R35 선례). 최대 0.921, 첫 값 0.911.
- **R180 | visitmort | Attention or transformer / AUROC_records / Model AUROC records:** 현재 `None` → 제안 `0.92; 0.945; 0.784; 0.701; 0.821; 0.858; 0.904; 0.918; 0.945; 0.949; 0.896; 0.892; 0.909; 0.928`. 새 셀(Single-time-point, R180-T01). Transformer, Informer. 본문 0.95(초록, 0.945 반올림)·0.858은 재인쇄라 넣지 않음. 스태킹(0.760, 0.812)은 Other로 제외(G17). 위 Recurrent 셀과 같은 G2 쟁점. 최대 0.949, 첫 값 0.92.
- **R180-T01 / Tasks / 6D. What counts as death:** 현재 `Death before the end of the stay` → 제안 `Not stated`. G20: 라벨이 본문 방법에서는 원내 사망인데, 결과의 메타분석 절은 '주 평가지표는 30일 사망, 30일 넘게 생존하면 생존자'라고 씀. 이 문장을 같은 과제 라벨의 상충으로 보면 6D Not stated, 6D Detail 빈칸, Place 'Sources disagree', Reporting D Not stated. 메타분석(HR)만의 별도 지표로 보면 현행 유지. 현행 Spec task 'Sources disagree'와도 관련. 판단 필요.
- **R180-T01 / Tasks / Place of death counted:** 현재 `Hospital death` → 제안 `Sources disagree`. 위 6D 항목(G20)을 따름.
- **R180-T01 / Reporting / D. What counts as death:** 현재 `Stated` → 제안 `Not stated`. 위 6D 항목(G20)을 따름.
- **R180 / Studies / Missing values filled by:** 현재 `Not stated` → 제안 `0/1 flag only`. 결측 ICD 코드를 mask 층으로 가린다고 밝힘(S2의 'mask'). 다만 L580-581은 가변 길이 기록 처리용 mask라고 설명해 결측 표시 0/1 flag인지 길이 패딩 mask인지 불명확. 'mask'를 결측 표시로 보면 '0/1 flag only'(Tasks E 'Marked with a 0/1 flag only', Reporting F Missing 'Stated'), 아니면 Not stated 유지.

## 오류 목록 요약

- R161 / Studies / Cohort rules: `A lower age limit` → `One ICU stay per patient; A minimum ICU stay; A lower age limit; Required measurements` (UPD002.txt L353-368)
- R162 / Studies / Algorithm families: `Deep learning` → `Deep learning; Regression; Tree ensemble; Clinical score, as a comparator` (EHM160.txt L130-160 (Table 1), L750-758)
- R162 / Studies / Scaling or coding: `Normalised or standardised` → `None of these stated` (EHM160.txt L727-743)
- R162 | W24 | Linear or logistic regression / AUROC_records / Model AUROC records: `None` → `0.935` (EHM160.txt L147-153 (Table 1))
- R162 | W24 | Tree ensemble / AUROC_records / Model AUROC records: `None` → `0.982` (EHM160.txt L154-160 (Table 1))
- R162 | W48 | Linear or logistic regression / AUROC_records / Model AUROC records: `None` → `0.944` (EHM160.txt L147-153 (Table 1))
- R162 | W48 | Tree ensemble / AUROC_records / Model AUROC records: `None` → `0.984` (EHM160.txt L154-160 (Table 1))
- R162 | W72 | Linear or logistic regression / AUROC_records / Model AUROC records: `None` → `0.945` (EHM160.txt L147-153 (Table 1))
- R162 | W72 | Tree ensemble / AUROC_records / Model AUROC records: `None` → `0.981` (EHM160.txt L154-160 (Table 1))
- R163 / Studies / Cohort rules: `One ICU stay per patient; A minimum ICU stay` → `One ICU stay per patient; A lower age limit` (EHM161.txt L114-127)
- R163 / Studies / Scaling or coding: `Normalised or standardised` → `Normalised or standardised; One-hot coded` (EHM161.txt L166-168)
- R163 / Studies / Largest AUROC: `0.931` → `0.834` (EHM161.txt L265-286; lan2026performance_supplement.docx Table S2, S8)
- R163-T01 / Tasks / Largest AUROC of the task: `0.931` → `0.834` (EHM161.txt L265-271; supplement Table S8)
- R163 | IHM12 | Recurrent network / AUROC_records / Model AUROC records: `0.834; 0.833; 0.832; 0.834; 0.931; 0.815; 0.769; 0.672; 0.811; 0.747; 0.724; 0.73` → `0.834; 0.833; 0.832; 0.834` (supplement Table S8, Table S2; EHM161.txt L277-287)
- R164-T01 / Tasks / 6A. Detail: `ICU stay longer than the prediction time` → `another selection based on later events` (EHM162.txt L384-385, L436-438)
- R164-T01 / Reporting / G. Confidence interval of the AUROC difference between two models: `Not stated` → `Stated` (EHM162.txt L563-577 (Table 3), L803-809)
- R164 | targetadmission | Recurrent network / AUROC_records / Model AUROC records: `None` → `0.817; 0.921; 0.814; 0.92` (EHM162.txt L822-848 (Table 4), L557-560)
- R164 | targetadmission | Attention or transformer / AUROC_records / Model AUROC records: `0.803; 0.918; 0.805; 0.919` → `0.803; 0.918; 0.805; 0.919; 0.818; 0.922` (EHM162.txt L849-857 (Table 4))
- R165-T02 / Tasks / D. Grid width: `one value per hour (1 h grid)` → `every 2 h or longer` (EHM182.txt L732-734)
- R165 | IHM48 | Recurrent network / AUROC_records / Model AUROC records: `0.848; 0.8065; 0.8468; 0.8404; 0.8393` → `0.848; 0.8065; 0.8468; 0.8404; 0.8393; 0.8245; 0.8295` (EHM182.txt L1069-1099 (Table 4))
- R165 | death28 | Recurrent network / AUROC_records / Model AUROC records: `0.7865; 0.7516; 0.789; 0.7821; 0.7833` → `0.7865; 0.7516; 0.789; 0.7821; 0.7833; 0.7461; 0.7612` (EHM182.txt L1069, L1120-1133 (Table 4))
- R166 / Studies / Two or more models compared: `no` → `yes` (EHM165.txt L322-374 (Table 2); L228-252)
- R166 / Studies / Model comparison: highest step met: `No model comparison` → `1. Compared two or more models` (EHM165.txt L101-109, L215-219)
- R167 / Studies / Largest cohort: `132781` → `None` (EHM164.txt L358-359; L945-947 (Table 1); mamandipoor2026development.pdf p.43 (Supplement Figure 1a))
- R167 / Studies / Largest cohort unit: `not stated` → `None` (EHM164.txt L358; mamandipoor2026development.pdf p.43)
- R167 / Studies / Cohort rules: `A minimum ICU stay` → `A minimum ICU stay; A lower age limit; Required measurements` (mamandipoor2026development.pdf p.43-44 (Supplement Figure 1a-d); EHM164.txt L169-171, L180-181)
- R167 / Studies / Cohort restrictions as reported: `[audit] ICU stay >= 24 h` → `eICU: complete demographic/admission info and EHR data during ICU stay || age>=17 || ICU stay>=24 h; HiRID: complete demographic/admission info || mortality status known || ICU stay>=24 h; MIMIC-III: complete demographic/admission info || EHR data during ICU stay || age>=17 || ICU stay>=24 h; MIMIC-IV: complete demographic/admission info || EHR data during ICU stay || ICU stay>=24 h` (mamandipoor2026development.pdf p.43-44)
- R167 / Studies / Form of the EHR data (first input): `Summary values (no time order)` → `Values on a time grid` (EHM164.txt L1543-1546, L210-212, L1590-1592)
- R167 / Studies / Grid width: `None` → `one value per hour (1 h grid)` (EHM164.txt L1543, L1745)
- R167 / Studies / Missing values filled by: `Carry the last value forward; Mean or median; A fixed value` → `Carry the last value forward; Mean or median; A fixed value; Another method` (EHM164.txt L1572-1584)
- R167 / Studies / Scaling or coding: `Normalised or standardised` → `Normalised or standardised; One-hot coded` (EHM164.txt L1519-1520)
- R167 / Studies / Algorithm families: `Deep learning` → `Deep learning; Clinical score, as a comparator` (EHM164.txt L479-486; mamandipoor2026development.pdf p.38 (Figure 5))
- R167 | IHM24 | Convolutional network / AUROC_records / Model AUROC records: `0.758` → `None` (EHM164.txt L282-290)
- R167 | IHM24 | Hybrid network / AUROC_records / Model AUROC records: `0.916; 0.921; 0.859; 0.819; 0.913; 0.913; 0.773; 0.923; 0.89; 0.865; 0.841; 0.85; 0.871; 0.879; 0.886; 0.894; 0.896; 0.921; 0.84; 0.91; 0.88` → `0.916; 0.921; 0.859; 0.819; 0.913; 0.913; 0.758; 0.773; 0.891; 0.923; 0.89; 0.865; 0.841; 0.85; 0.871; 0.879; 0.886; 0.894; 0.896; 0.921; 0.84; 0.91; 0.88` (EHM164.txt L1309-1364 (Table 2), L2689-2754 (Supplement Table 8))
- R168 | visitmort | Recurrent network / AUROC_records / Model AUROC records: `None` → `0.773; 0.7373; 0.6692; 0.7691; 0.7372; 0.6814; 0.8714; 0.7798; 0.7314; 0.866; 0.7747; 0.7214; 0.8538; 0.7741; 0.7177; 0.8653; 0.7629; 0.7106; 0.8668; 0.7531; 0.6837` (EHM166.txt L843-1088 (Table II), L713-755 (model), L1094-1101 (baselines))
- R168 | visitmort | Convolutional network / AUROC_records / Model AUROC records: `None` → `0.7644; 0.7358; 0.6733` (EHM166.txt L889-901 (Table II), L1102-1105)
- R168 | visitmort | Attention or transformer / AUROC_records / Model AUROC records: `None` → `0.8585; 0.7533; 0.7178; 0.7622; 0.723; 0.7; 0.8065; 0.7492; 0.7145; 0.864; 0.766; 0.6938` (EHM166.txt L902-966, L1047-1059 (Table II), L1106-1124)
- R169 / Studies / Cohort rules: `A minimum ICU stay; Required measurements` → `A minimum ICU stay; A lower age limit; Required measurements` (EHM168.txt L196-201)
- R169 / Studies / Missing values filled by: `Carry the last value forward; Mean or median; Interpolation` → `Carry the last value forward; Mean or median; Another method` (EHM168.txt L220-223)
- R169-T01 / Tasks / Largest AUROC of the task: `0.876` → `0.881` (EHM168.txt L747-749)
- R169 / Studies / Largest AUROC: `0.876` → `0.881` (EHM168.txt L747-749)
- R169 | mort48 | Hybrid network / AUROC_records / Model AUROC records: `0.841; 0.876` → `0.843; 0.876; 0.881; 0.872; 0.865` (EHM168.txt L638-708 (Table 2), L410-412, L747-749, L896-898)
- R169 | mort48 | Recurrent network / AUROC_records / Model AUROC records: `None` → `0.829` (EHM168.txt L404-405, L612-614, L315-323)
- R170 / Studies / Cohort rules: `A lower age limit` → `One ICU stay per patient; A minimum ICU stay; A lower age limit; Required measurements` (UPD003.txt L206-211)
- R170 / Studies / Cohort restrictions as reported: `None` → `MIMIC-IV and eICU: age>=18 || first ICU stay per patient || LOS>=24 h || HR, SpO2, RR, temperature each >=6 h non-null` (UPD003.txt L206-211, L219)
- R170-T01 / Reporting / G. Confidence interval of the AUROC difference between two models: `Not stated` → `Stated` (UPD003.txt L434-437, L485-486, L526-528, L466-467)
- R171 / Studies / Algorithm families: `Deep learning` → `Deep learning; Regression; Tree ensemble` (EHM169.txt L116-118, L443-464 (Table III))
- R171 | death24after24 | Hybrid network / AUROC_records / Algorithm family: `Hybrid network` → `Attention or transformer` (EHM169.txt L344-352)
- R171 | death24after24 | Recurrent network / AUROC_records / Model AUROC records: `None` → `0.869` (EHM169.txt L443-464 (Table III))
- R171 | death24after24 | Linear or logistic regression / AUROC_records / Model AUROC records: `None` → `0.762` (EHM169.txt L443-464 (Table III))
- R171 | death24after24 | Tree ensemble / AUROC_records / Model AUROC records: `None` → `0.903` (EHM169.txt L443-464 (Table III))
- R172 / Studies / Two or more models compared: `yes` → `no` (UPD001.txt L722-725, L755-880, L2303-2491 (Tab. 1, 2, E.1, E.2))
- R172 / Studies / Model comparison: highest step met: `3. ... and tuning kept apart from the evaluation data` → `No model comparison` (UPD001.txt L755-880)
- R172-T01 / Tasks / 6B. When is the prediction made: `Not stated` → `Once, a set time after ICU admission` (UPD001.txt L704, L1966-1968)
- R172-T01 / Tasks / 6B. Detail: `None` → `at 48 h` (UPD001.txt L1966-1968)
- R172-T01 / Tasks / First prediction (h after ICU admission): `None` → `48` (UPD001.txt L1966-1967)
- R172-T01 / Tasks / 6C. Hours of history per record: `Not stated` → `A set number of hours up to the prediction time` (UPD001.txt L2017-2018)
- R172-T01 / Tasks / 6C. Detail: `None` → `48 h` (UPD001.txt L2018)
- R172-T01 / Tasks / History (h): `None` → `48` (UPD001.txt L1967)
- R172-T01 / Reporting / B. When the prediction is made: `Not stated` → `Stated` (UPD001.txt L1966-1968)
- R172-T01 / Reporting / C. Hours of history each record uses: `Not stated` → `Stated` (UPD001.txt L1966-1968)
- R174 / Studies / Cohort rules: `One ICU stay per patient; A minimum ICU stay; Required measurements` → `One ICU stay per patient; A minimum ICU stay; A lower age limit; Required measurements` (EHM172.txt L396-398)
- R174 / Studies / Algorithm families: `Deep learning; Tree ensemble; Clinical score, as a comparator; Other` → `Deep learning; Regression; Tree ensemble; Clinical score, as a comparator; Other` (EHM172.txt L916-990 (Table 5))
- R174-T01 / Tasks / 6D. What counts as death: `Death within a set time of another starting point` → `Not stated` (EHM172.txt L324-325, L407-408, L872, L904, L991)
- R174-T01 / Tasks / 6D. Detail: `from hospital or ICU admission (e.g. 28 days)` → `None` (EHM172.txt L324-325, L407-408)
- R174-T01 / Reporting / D. What counts as death: `Stated` → `Not stated` (EHM172.txt L324-325, L407-408)
- R176 / Studies / Two or more models compared: `no` → `yes` (EHM176.txt L216-218, L884-974)
- R176 / Studies / Model comparison: highest step met: `No model comparison` → `1. Compared two or more models` (EHM176.txt L1762-1764, L1810-1811)
- R176 / Studies / Algorithm families: `Deep learning` → `Deep learning; Regression; Tree ensemble; Other` (EHM176.txt L1759-1762, L905-907)
- R176 | IHM24 | Attention or transformer / AUROC_records / Model AUROC records: `0.894` → `0.853; 0.896; 0.894` (EHM176.txt L900-904, L955-959, L970-974)
- R176 | IHM24 | Tree ensemble / AUROC_records / Model AUROC records: `None` → `0.882; 0.883; 0.884; 0.887; 0.889; 0.893; 0.893; 0.895; 0.896` (EHM176.txt L910-929, L935-954, L960-964)
- R176 | IHM24 | Linear or logistic regression / AUROC_records / Model AUROC records: `None` → `0.871` (EHM176.txt L905-909)
- R176 | IHM24 | Feedforward network / AUROC_records / Model AUROC records: `None` → `0.882` (EHM176.txt L930-934, L1760-1761)
- R176 / Studies / Form of the EHR data (first input): `Events in the order recorded` → `Summary values (no time order)` (EHM176.txt L1446-1451, L1501-1506)
- R177 | IHM48 | Tree ensemble / AUROC_records / Model AUROC records: `0.8; 0.739; 0.781; 0.76; 0.798; 0.75` → `0.804; 0.776; 0.8; 0.739; 0.781; 0.76; 0.798; 0.75; 0.732; 0.697; 0.852; 0.851; 0.769; 0.72; 0.743; 0.742; 0.758; 0.737; 0.799; 0.74; 0.769; 0.753; 0.765; 0.764; 0.754; 0.717; 0.821; 0.763; 0.79; 0.755; 0.867; 0.841; 0.6984; 0.7339; 0.7122; 0.7995; 0.8212; 0.7992` (EHM183.txt L1079-1258 (Table 4), L1266, L1279-1300 (Table 5))
- R177 | IHM48 | Support vector machine / AUROC_records / Model AUROC records: `0.719; 0.741; 0.765` → `0.751; 0.719; 0.741; 0.765; 0.735; 0.876; 0.762; 0.76; 0.727; 0.732; 0.772; 0.763; 0.73; 0.773; 0.773; 0.827; 0.7221; 0.7719; 0.7306` (EHM183.txt L1079-1258, L1266)
- R177 | IHM48 | Hybrid network / AUROC_records / Model AUROC records: `0.856; 0.796; 0.865` → `0.846; 0.798; 0.856; 0.785; 0.796; 0.803; 0.865; 0.744; 0.766; 0.91; 0.763; 0.74; 0.804; 0.851; 0.761; 0.783; 0.802; 0.834; 0.856; 0.802; 0.825; 0.748; 0.802; 0.817; 0.9; 0.778; 0.762; 0.872; 0.8556; 0.8996; 0.8349; 0.866; 0.829; 0.8776; 0.9093` (EHM183.txt L1079-1258, L1266, L1455, L1506)
- R177 | IHM48 | Convolutional network / AUROC_records / Model AUROC records: `None` → `0.827; 0.843; 0.787; 0.827; 0.752; 0.892; 0.762; 0.802; 0.774; 0.801; 0.806; 0.799; 0.775; 0.853; 0.796; 0.883; 0.84; 0.8529; 0.7999; 0.8866` (EHM183.txt L1064-1072, L1079-1258, L1266, L1472-1494)
- R177 | IHM48 | Recurrent network / AUROC_records / Model AUROC records: `None` → `0.818; 0.799; 0.788; 0.798; 0.741; 0.89; 0.761; 0.802; 0.761; 0.796; 0.781; 0.801; 0.745; 0.821; 0.785; 0.874; 0.8865` (EHM183.txt L1072, L1079-1258, L1472-1494)
- R178 / Studies / Two or more models compared: `no` → `yes` (EHM139.txt L272-287 (also L443-460))
- R178 / Studies / Model comparison: highest step met: `No model comparison` → `1. Compared two or more models` (EHM139.txt L280-287)
- R178 | 28d | Tree ensemble / AUROC_records / Model AUROC records: `0.833; 0.863` → `0.85; 0.863` (EHM139.txt L273-274, L284-285)
- R178 | external | Tree ensemble / AUROC_records / Model AUROC records: `0.671` → `0.685; 0.671` (EHM139.txt L275-279, L286-287 (also L457-460))
- R178-T02 / Tasks / Largest AUROC of the task: `0.671` → `0.685` (EHM139.txt L275-279, L286-287)
- R180-T01 / Reporting / G. AUROC reported (study): `Not stated` → `Stated` (EHM178.txt L53-54, L436-437, L445-446)
- R180 / Studies / Algorithm families: `Deep learning` → `Deep learning; Other` (EHM178.txt L43-45, L373-383; PDF p.10 Figure 2B-C (Stacked model 0.760, 0.812))
- R180 / Studies / Scaling or coding: `Normalised or standardised` → `Normalised or standardised; One-hot coded` (EHM178.txt L316-317; yan2026deep_supplement.docx §1 (Base Learner Layer))
- R180 / Studies / AUPRC with the death rate: `no` → `yes` (yan2026deep_supplement.docx §6 table; EHM178.txt L358-361, L324-325 (Table 1 L157-163))

VERDICT: ISSUES_FOUND