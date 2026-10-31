# 7라운드 검수 — claude 검수자 (R121–R140)

## 확인한 범위
- 워크북: `revisions/rev08_v5.81/Additional_File_1_rev08.xlsx`(openpyxl). 대상 20개 연구의 Studies 20행, Tasks 36행, Reporting 36행, AUROC_records 15행, End_anchored 13행.
- 원문: `source_map.json`의 텍스트(grep -a, 숫자는 쉼표·공백 변형 포함). 표나 그림이 이미지인 값은 `references/pdf/`의 PDF로 확인함(R123 그림 6, R130 p.13 그림 8, R133 p.5 그림 2·3, R135 p.3 그림 1, R138 p.134 표 1·2, R140 p.8 표 2). R129는 PDF가 없어 저장된 전문만 읽음.
- 적용 규칙: 표 S2 코드북, CODING_RULES.md의 G1–G23과 R1–R21.
- 제안 154건의 current 값은 rev08 워크북 값과 스크립트로 대조해 모두 일치함. 범주형 제안 값은 모두 워크북에 이미 있는 범주임.
- 집계: **오류 118, 애매 36**. 구조 항목 1건(R131-T01 설계, 애매).
- 연구별(오류/애매) 건수:

  | 연구 | 오류 | 애매 | 연구 | 오류 | 애매 |
  |---|---|---|---|---|---|
  | R121 | 3 | 3 | R131 | 1 | 2 |
  | R122 | 2 | 1 | R132 | 1 | 6 |
  | R123 | 4 | 2 | R133 | 3 | 1 |
  | R124 | 4 | 2 | R134 | 3 | 1 |
  | R125 | 2 | 1 | R135 | 12 | 1 |
  | R126 | 10 | 1 | R136 | 6 | 0 |
  | R127 | 0 | 1 | R137 | 0 | 0 |
  | R128 | 3 | 0 | R138 | 47 | 2 |
  | R129 | 4 | 2 | R139 | 10 | 4 |
  | R130 | 1 | 4 | R140 | 2 | 2 |

## 미결 항목 결정
- **OI-232, OI-158, OI-163 (R140; 규칙 R1/R14): 유지.**
  - ICU 입실이 42,276건으로 환자 33,798명보다 많음. 따라서 환자 단위 제한이 아님.
  - 워크북에도 'One ICU stay per patient'가 이미 없음.
  - 'Cohort restrictions as reported'에 다중 ICU 입실 제외와 전동 제외를 덧붙이면 원문에 더 충실함. 범주에는 영향이 없음.
  - R123과 R124도 입원 단위로만 다중 ICU 체류를 제외함. 따라서 그 범주가 없는 현재 값이 맞음.
- **OI-310 (R138 키워드 오탐): 유지.**
  - nonICU → NICU 오탐은 이미 제거됨.
  - 첫 ICU 입실 제한은 환자 단위이므로 'One ICU stay per patient'가 맞음.
  - 결측률 20% 초과 제외는 Required measurements에 해당함.
- **OI-241, OI-468 (R121; 생존 모델 계열): 애매, 통합자 결정 필요.**
  - 대상 모델: DeepSurv 기반 모델.
  - G6 문언("network/deep으로 기술된 모델은 Deep learning")과 R55 선례를 따르면 'Deep learning'을 추가하게 됨.
  - R70, R78, R100, R156 선례는 'Survival model'만 둠.
  - R121만 바꾸면 선례가 더 갈라지므로 전체 규칙이 필요함.

## 연구별로 확인한 값과 주요 오류

### R121 (ETM118)
- **맞음:** MIMIC-IV, 9,928 patients, Required measurements(CXR), 요약값 입력, 결측과 척도화 미기술, 같은 자료에서 검증, 보정과 AUPRC no, AUROC 없음(J None, 최대 빈칸).
- **오류:** C-index만으로 비교함(R5). 다음 세 셀을 고침.
  - Two or more models compared: no
  - 비교 단계: 'No model comparison'
  - Reporting G CI: 'Does not apply'
- **애매:**
  - 계열(OI-241/468).
  - 6C: 'A set number of hours'(24 h)로 바꿀지.
  - 6D: 'Death before the end of the stay'(ICU)로 바꿀지.

### R122 (EHM189)
- **맞음:** MIMIC-III, 21,139 patients, 1시간 격자, one-hot, 48시간 단일 시점, 병원 사망, AUROC_records(0.858, 0.855), 비교 1단계.
- **오류:** 최대 AUROC(연구, 과제) 0.87 → 0.858. 0.87은 벤치마크 문헌 [29]의 인용값임(R85, R101 선례).
- **애매:** 코호트 규칙. 원문은 "age, completeness of records, minimum length of stay"로 골랐다고만 쓰고 기준값이 없음.

### R123 (EHM120)
- **맞음:** 124,326 hospital admissions, 1시간 격자, 마스크, z-score와 one-hot, AUPRC 사망률 yes, 최대 0.94.
- **오류:**
  - 코호트 규칙에서 'A minimum ICU stay'를 삭제함. 기준이 입원 1일이므로 R2/R7에 해당함.
  - 결측 처리:
    - Interpolation을 삭제함. 대안으로 제시만 되어 있음.
    - LOCB가 있으므로 'Another method'를 추가함(G8).
  - 보정: yes로 바꿈. 그림 6에 시험셋 보정곡선이 있음.
  - AUROC_records: 재표본 간격 민감도 분석의 값 24개를 추가함.
- **애매:** 6B를 '입원 후 48시간'으로 보아 'another starting point'로 바꿀지(G12).

### R124 (EHM121)
- **오류:**
  - 코호트 규칙: 'A lower age limit'로 바꿈. 1일 기준은 입원 단위임.
  - 결측: '0/1 flag only' → LOCF, Another method(LOCB), Mean or median.
  - AUROC_records:
    - Attention 셀에 기준 모델과 ablation 값을 추가함.
    - Recurrent network 셀을 새로 둠.
- **애매:** 6B(R123과 같은 이유).

### R125 (EHM187)
- **오류:**
  - 계열에 'Clinical score, as a comparator'를 추가함. APACHE IVa AUROC가 비교군으로 보고됨.
  - AUPRC 사망률: yes → no. 10.1%는 분석 코호트 전체 값이고, 무작위 분할이 명시되지 않음.
- **애매:** 최대 AUROC 0.824는 APACHE IVa의 값임. 임상 점수 값을 과제 최대에 넣는지 규칙이 필요함.

### R126 (EHM122)
- **맞음:** 63,310 ICU stays(SMOTE 전 수), 단일 시점 6과제, 계열 4개, 외부 검증, 최대 0.912.
- **오류:**
  - 코호트 규칙에 'A lower age limit'를 추가함.
  - 과제 키 T01, T03–T06이 모두 'MOP18'로 되어 있음. 각각 MOP12/24/30/36/42로 고침.
  - AUROC_records의 Task ID를 R126-T02로 한정함.
- **애매:** Value availability. 동적 변수만 예측시점 이전 자료로 명시됨.

### R127 (EHM123)
- **맞음:** 모든 셀이 맞음.
- **애매:** 정규화의 시험셋 처리가 불명확해 Preprocessing fit을 정하기 어려움.

### R128 (EHM102)
- **오류(G2/R16):** 시험셋 AUROC가 서로 다름. 초록은 0.87, 본문과 표 3은 0.95임. 다음 세 셀을 비움.
  - Studies 최대 AUROC
  - Tasks 최대 AUROC
  - AUROC_records

### R129 (EHM190)
- **오류:**
  - 6D 레이블이 상충함(G20/R8). 제목은 병원 사망, 결과는 ICU 사망. 6D와 Reporting D를 'Not stated'로 함.
  - 계열에 Deep learning(RNN), Regression(GLMM), Clinical score(SAPS)를 추가함.
- **애매:** 최대 0.882는 훈련 AUC이고, 부트스트랩 검증값은 0.87임.

### R130 (EHM188)
- **오류:** 수치 변수를 표준화함. 'Normalised or standardised'를 추가함.
- **애매:**
  - 비신경망 모델에 쓴 평균 대치를 결측 처리에 추가할지.
  - 그림으로만 보고된 AUROC를 G4 비교로 인정할지.

### R131 (EHM124)
- **오류:** 방법 없이 대치했다고만 씀. 'Another method'로 함(R3).
- **애매:**
  - 검증 경로를 'Only on the same data'로 볼지.
  - 설계를 Repeated prediction으로 볼지. 매시간 갱신은 명시되어 있으나 AUROC 계산 기록은 기술되지 않음. 구조 항목임.

### R132 (EHM126)
- **오류:** 계열에 Tree ensemble을 추가함. RF AUROC가 표 3에 있음.
- **애매:**
  - 값 사용 시점: 퇴원요약을 입력으로 쓰므로 'uses later or record-end information'으로 볼지.
  - 6C: 'Several lengths combined'의 근거가 원문에 없음.

### R133 (EHM127)
- **오류(AUROC_records):**
  - Recurrent network 셀에 GRU와 LSTM 값을 추가함.
  - Linear or logistic regression 셀과 Tree ensemble 셀을 새로 둠.
- **애매:** 같은 분할로 다시 학습한 기존 모델(LGTRL-DE, MMGCRL)을 Hybrid network 셀로 셀지.

### R134 (EHM128)
- **오류:** 비교 모델에 AUROC가 없음(G4). 다음 세 셀을 고침.
  - Two or more models compared: no
  - 비교 단계: 'No model comparison'
  - Reporting G CI: 'Does not apply'
- **애매:** 6D가 Not stated인데 사망 장소만 'ICU death'로 되어 있음.

### R135 (ETM129)
- **오류:**
  - 최대 AUROC가 비어 있음. 0.855로 채움.
  - J: AUROC와 AUPRC를 추가함.
  - AUPRC 사망률: yes. 시험셋 사망률 10.2%가 있음.
  - 계열에 APACHE IV 비교군을 추가함.
  - 모델 비교: yes, 1단계.
  - 6A: 'Still in the ICU'로 함(24시간 미만 제외).
  - AUROC_records: Tree ensemble 행을 새로 둠.
- **애매:** Reporting F 결측 처리. 원문이 '대치가 필요 없음'과 '결측 기록 제거'를 함께 씀. 'None (stated)' 값을 만들지에 대한 OI-131 저자 결정을 기다림.

### R136 (EHM130)
- **오류:**
  - 최대 AUROC 0.8591 → 0.8661. 표 4의 MIMIC-IV RETAIN 값임.
  - AUROC_records:
    - Recurrent network 셀에 RNN, AdaCare, GRUα 값을 추가함.
    - Attention or transformer(RETAIN), Graph network(SAFARI), State-space model(Mamba) 셀을 새로 둠.
    - GRASP는 구조 기술이 없어 제외함.

### R137 (EHM131)
- **맞음:** 모든 셀이 맞음. 보정 yes(ECE), DAFT는 'Not stated'.

### R138 (EHM132; 끝 기준 11과제)
- **오류:** 표 1과 표 2에 창 조합별 AUROC가 인쇄되어 있는데 비어 있음. PDF p.134에서 행 라벨을 확인함.
  - 과제별 최대 AUROC 11개와 J를 채움.
  - Studies 최대 AUROC: 0.97.
  - 모델 비교: yes, 1단계.
  - AUROC_records: LR과 SVM 셀을 과제마다 하나씩, 모두 22개 새로 둠.
- **애매:** nearest fill을 'Another method'로 볼지(G8).

### R139 (EHM136)
- **오류:**
  - 본문에 AUC가 있는데 비어 있음. XGBoost 1.0000, RF 0.99, LSTM 0.8034. 최대 AUROC, J, Reporting G AUROC, AUROC_records를 채움.
  - 결측: backward fill은 'Another method'로 함. Interpolation은 원문에 없음.
  - 입력: 시간당 24×10 행렬이므로 1시간 격자임.
- **애매:** 6B를 '첫 24시간'으로 보아 'at 24 h'로 할지.

### R140 (EHM134)
- **오류(AUROC_records):**
  - Convolutional network 셀에 TimesNet 0.781을 추가함.
  - Feedforward network 셀(FNN 0.748)을 새로 둠.
- **애매:** PatchTST 0.738을 넣을지. 이름만 있는 모델의 처리 문제임(G6).

## 통합자가 정해야 할 규칙 질문
1. 딥러닝과 트리 기반 생존 모델의 계열(OI-241/468).
2. 그림으로만 보고된 AUROC를 G4 모델 비교로 인정하는지(R130).
3. 훈련(적합) AUC를 과제 최대 AUROC로 쓰는지(R129).
4. 임상 점수 비교군의 AUROC를 과제 최대에 넣는지(R125, R29).
5. 반복 기록은 명시되었으나 AUROC 계산 기록은 명시되지 않은 과제를 Repeated prediction으로 옮길지(R131, 구조).
6. 같은 분할로 다시 학습한 문헌 모델을 이 연구의 평가로 세는지(R133).
7. 여러 모델의 평균 AUROC를 AUROC_records에 넣는지(R135, 제안은 제외).
8. 동적 변수의 가용 시점만 명시된 경우 Value availability를 'Stated'로 볼지(R126).

VERDICT: ISSUES_FOUND
