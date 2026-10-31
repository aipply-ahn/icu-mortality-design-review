# 8라운드 검수: claude 검수자 (R141–R160)

## 확인한 범위
- **워크북:** `revisions/rev09_v5.82/Additional_File_1_rev09.xlsx`를 openpyxl로 읽음.
  - 대상: 20개 연구의 Studies, Tasks, Reporting, End_anchored, AUROC_records 행 전부.
- **원문:** `source_map.json`의 텍스트를 전부 읽음.
  - 검색은 `grep -a`로 했고, 숫자는 쉼표·공백 변형까지 찾음.
  - 이미지로만 있는 표와 그림은 `references/pdf/`의 PDF로 확인함(R151 표 2–11, R156, R157 등).
  - R145는 부록 docx도 확인함.
- **적용 규칙:** 표 S2 코드북, CODING_RULES.md의 G1–G23과 R1–R29, 저자 결정 D01.
- **제안 검증:**
  - 115건의 current 값을 스크립트로 rev09 셀과 대조했고, 모두 일치함.
  - 범주형 제안 값은 모두 같은 열에 이미 있는 범주임.
  - AUROC_records 키는 "R# | 과제 키 | 계열" 형식이고, 값 목록 전체를 원문 순서대로 씀.
- **집계:** 오류 80건, 애매 35건.
  - structural: true는 13건임. 대상은 R142 과제 추가, R143 설계(R15), R153 Unclassified → 단일 시점(8셀), R160 반복 → 단일 시점(3셀).

| 연구 | 오류 | 애매 | 연구 | 오류 | 애매 |
|---|---|---|---|---|---|
| R141 | 1 | 2 | R151 | 2 | 0 |
| R142 | 0 | 1 | R152 | 7 | 1 |
| R143 | 5 | 1 | R153 | 6 | 9 |
| R144 | 3 | 2 | R154 | 2 | 0 |
| R145 | 16 | 1 | R155 | 4 | 6 |
| R146 | 3 | 2 | R156 | 7 | 0 |
| R147 | 4 | 1 | R157 | 0 | 0 |
| R148 | 6 | 2 | R158 | 1 | 4 |
| R149 | 7 | 1 | R159 | 2 | 0 |
| R150 | 1 | 2 | R160 | 3 | 0 |

## 미결 항목 결정 (이번 연구와 관련된 open 항목)

### 구조 단계 보류 항목: 변경 없음
- **OI-127, OI-501 (R157 과제 구조):** 이미 G15로 결정됨(끝 기준 배치는 end-anchored 우선). 구조 단계를 위해 보류 중임.
  - rev09에는 아직 반영되지 않음. 세 과제 모두 Unclassified이고 Studies의 Unclassified가 3임.
  - 반영할 때 End_anchored 행 3개가 필요함.
  - AUROC_records 셀도 필요함. 단, 결합 모델의 하위 계열을 G17의 불명확 계열로 보면 필요 없음.
  - 과제 최대값은 원문 값과 일치함: 0.9029(표 D.7), 0.879(표 6), 0.8778(표 5).
- **OI-128, OI-129 (R157 입력 형태와 격자):** Not stated 유지.
  - 1시간 구간은 퇴원 전 평가 구간임. G11에 따라 평가 구간은 입력 격자가 아님.

### 추출 대기 항목
- **OI-174 (R150 모델별 AUROC):** 추출함.
  - 새 셀 `R150 | ... | Convolutional network`(TPC)에 18개 값을 넣음. 출처는 표 2와 표 3, 원문 순서대로임.
  - 최대 0.897로, 과제 최대와 일치함.
  - Transformer와 LSTM 비교는 Additional File 2에만 있는데, 이 파일은 저장된 원문에 없음. 그림 2에는 수치가 인쇄되어 있지 않음(R23). 그래서 넣지 않음.
  - OI-174의 R28, R85, R168은 이번 범위가 아님.

### 규칙 질문
- **OI-241, OI-468 (생존 모델 계열):** 7라운드 규칙 R22로 이미 결정됨.
  - R22: 신경망 생존 모델은 보고된 신경망 구조로 계열을 정하고, Cox와 생존 나무는 Survival model로 둠.
  - 이번 범위에서는 R156에 적용함. FCRN은 완전연결 심층망이고, RSF와 경쟁위험 회귀는 Survival model임. 그래서 'Deep learning; Survival model'로 제안함(오류).
  - R70, R78, R100, R121도 R22에 따라 다시 코딩하면 이 항목을 닫을 수 있음.
- **OI-308 (사망 장소 'Sources disagree'인데 6D가 Death before the end of the stay; G20/R8 일관성 점검):** 전체 워크북을 점검함.
  - Place가 'Sources disagree'인 과제 30개 가운데 28개는 이미 6D가 Not stated임.
  - **R148-T01:** 남은 위반임. 과제명은 "In-hospital mortality"인데 정의는 "death during the ICU admission"(ETM146.txt L287)임. 그래서 6D와 Reporting D를 Not stated로, 6D detail을 빈칸으로 제안함(오류).
  - **R151-T01/T02:** 이미 Not stated이므로 유지.
  - **R174-T01 (범위 밖):** 6D가 'Death within a set time of another starting point'로 남아 있음. 같은 규칙으로 다시 읽어야 함.
- **OI-325, OI-487–489, OI-599–601 (R97-T01 방문 단위 사망 레이블):**
  - **선례 원문:**
    - R147: "the mortality outcome for the subsequent visit … y[xt] indicates the patient's survival status recorded in visit xt". 표 II는 이를 "hospital mortality"라고 부름.
    - R159와 R160도 방문 단위 레이블임. 창 길이도 시작점도 따로 밝히지 않음. 인용은 아래 R159와 R160 절에 있음.
    - R97: "mortality prediction at the last hospital stay"(EHM088.txt L702-703). 레이블은 방문마다 붙음(L405-415).
  - **권고:** 현재 코딩('Death within a set time of another starting point' + 'per hospital stay', 창 빈칸)을 유지함.
    - S2는 사망 창의 시작에 'per hospital stay'를 범주로 두고, "길이가 없는 사망 창에도 시작이 있다"고 정함.
    - 네 연구 모두 레이블이 입원(방문) 단위로 명시되어 있음.
    - 'Not stated'로 바꾸면 S2 범주가 쓰이지 않게 되고, R147, R159, R160까지 함께 바꿔야 함.
  - 규칙을 확정해야 하므로 통합자 결정 사항으로 남김. 이번 제안 파일에는 6D 변경을 넣지 않음.

## 연구별 확인 결과

### R141 (EHM133.txt, Wang et al. 2025d, CTPD)
- 맞음: MIMIC-III와 MIMIC-IV. 코호트는 빈칸으로 둠(표 1 16,093/1,810/3,236과 표 7 4,301/466/1,183이 상충, G2). 48시간 미만 ICU 체류 제외를 A minimum ICU stay로 코딩함. 다중 ICU 입원 제외는 표현형 과제에만 해당함. 결측은 LOCF와 표준정규값 채움. 척도화는 미기술. 48 h 단일 시점, 원내 사망, 같은 자료 검증, 보정 no, 최대 0.8815.
- 맞음: 비교 1단계. p값과 seed SD만 있고, 기준 모델은 benchmark 결측 대치를 따라 입력 처리가 다름.
- 맞음: AUROC_records 5개 셀이 표 2, 4, 5, 10, 11의 값과 모두 일치함. MedFuse는 보고서가 LSTM 기반으로 기술하므로 순환망으로 둠. DAFT와 MMTM은 CNN 모듈로 기술됨. IP-Net, SeFT, UTDE, DrFuse는 계열 불명확으로 제외함. 그림 3에는 수치가 없음.
- 오류: Form은 Values on a time grid. 주 모델 입력은 정규 격자(LOCF로 채운 시계열)와 mTAND를 게이트로 결합한 것이고, G11의 '결합 모델에 격자 성분이 있으면 격자'에 해당함.
- 애매: Grid width. T=48 기준점이 48시간에 걸쳐 있어 1 h로 읽히지만, 간격 자체는 명시되지 않음.
- 애매: AUPRC with the death rate. 본문의 1:6은 근사치임. 표 7의 184/1,183은 표 1과 상충하는 집합임.

### R142 (EHM138.txt, Xie et al. 2025)
- 맞음: 과제 0개, 'No experiment identified', 보정과 AUPRC no.
- 애매(구조): 표 II에 MIMIC-IV 사망 예측 AUROC가 있음(ED-KEMR 0.912, TabPF 0.867). 사망 정의, 예측 시점, 코호트는 전혀 없음.
  - Unclassified 과제 1개를 추가하면 최대 AUROC 0.912, 두 모델 비교 yes, 비교 1단계가 따라옴.
  - 데이터베이스가 원문 안에서 다름. 초록은 "Evaluated on MIMIC-III"라고 쓰고, 표 II는 MIMIC-IV라고 씀.

### R143 (ETM140.txt, Yang et al. 2025, TabPF)
- 맞음: eICU, 9,102 patients(그림 6(d): 생존 7,125 + 사망 1,977). Required measurements(핵심 특징이나 레이블 결측 제외). 요약값 입력. 평균, 최빈값, 0으로 채움. 척도화 미기술. 무작위 0.8:0.2 분할로 같은 자료에서 검증. 보정 no(Brier만 있음). 최대 0.8975. 비교 1단계(t-test p값, 5회 SD).
- 오류: 계열에 Tree ensemble을 추가해야 함. 표 3에 RF, XGBoost, GBDT의 AUROC가 있음.
- 오류: AUPRC with the death rate는 yes. 수치 AUPRC가 있고, 그림 6(d)에 사망 수가 인쇄되어 있으며, 무작위 분할을 밝힘.
- 오류: 6B Detail '0–6 h before'는 근거가 없음. 원문은 퇴원 전 24시간 평균만 씀.
- 오류: AUROC_records의 Attention 셀에 다음 값을 추가해야 함.
  - Tab-Transformer 0.8200
  - FT-Transformer 0.8644
  - 절제 변형 w/o TSG 0.7987
- 오류: Tree ensemble 셀을 새로 만들어야 함(0.8830, 0.8413, 0.8914).
- 제외: DeepFM과 w/o HDF는 하위 계열이 불명확해서 넣지 않음. 그림 9–11에는 상대 변화율(%)만 있음.
- 애매(구조): 설계. 원문은 입력(입원 첫 24 h와 퇴원 전 24 h의 평균)만 밝히고, 예측 시점은 밝히지 않음. R15를 적용하면 단일 시점 과제가 되고 End_anchored 행이 빠짐.

### R144 (EHM141.txt, Zhang et al. 2025, EvolveFNN)
- 맞음: MIMIC-III 벤치마크, 21,139 patients(17,903 + 3,236). 코호트 규칙 없음. one-hot(모델 안에서 범주형 변수를 코딩함). 원내 사망. hold-out 시험셋으로 같은 자료에서 검증. 보정과 AUPRC 사망률 없음. AUROC_records는 순환망 0.818과 0.766으로, 둘 다 수치로 인쇄된 값임.
- 오류: 두 모델 비교는 yes, 비교 단계는 1이어야 함. LSTM 0.818과 GRU+FNN 0.766이 같은 과제의 수치 AUROC임(G4, R6). 따라서 Reporting G CI는 'Does not apply'가 아니라 'Not stated'임.
- 애매: 계열. LR, DT, KNN, NB는 그림 6에서만 평가되고 수치가 없음. Regression과 Other를 추가할지 정해야 함.
- 애매: Form 'Values on a time grid'. 원문은 벤치마크 파이프라인을 인용할 뿐 격자를 명시하지 않음.

### R145 (EHM142.txt와 부록 zheng2025development_supplement.docx, Zheng et al. 2025, TBAL)
- 맞음: MIMIC-IV와 eICU. 118,021 ICU stays(eICU, DB별로 따로 학습). 12 h–30 d 체류와 18–80세. 1 h 격자, 마스크, z-score, one-hot. 교차 DB 검증. AUPRC와 유병률 yes. 보정 no.
- 맞음: 비교 1단계. 부트스트랩 CI는 있으나, LSTM 기준 모델은 마스크 입력이 없어 정렬 조건을 충족하지 못함.
- 맞음: 과제 최대 AUROC가 T01 0.99, T02 0.959, T03 0.929, T04 0.919, T05 0.901, T06 0.888로 모두 일치함. AUROC_records 6개 셀은 표 2, 부록 표 S2–S4와 순서까지 일치함. 표 3 하위군 값은 G16에 따라 제외됨.
- 오류: 결측 채움에 Mean or median이 빠짐. 관측이 전혀 없는 변수는 훈련셋 중앙값이나 최빈값으로 채움.
- 오류: T02–T06의 6A는 'Chosen by what happened after that time'이어야 함. 30일 초과 체류 제외가 총 재원기간을 쓰기 때문임(G13).
- 오류: T02–T06의 6B Detail 'at 0–12 h'는 'at 12 h'이어야 함.
- 애매: T01 Repeat interval 1. 방법 본문은 "each hourly interval"이라고 쓰지만, 표 2, 그림 2–5, 부록은 "triggered every 4 hours"라고 씀. 4로 바꿀지, G2에 따라 빈칸으로 둘지 정해야 함.

### R146 (EHM143.txt)
- 맞음: MIMIC-III와 PhysioNet 2012, 35,128 ICU stays(표 4), 코호트 규칙(16세 이상과 48 h, 18세 이상과 1일), 사건 순서 입력(STraTS 삼중항), 0 채움과 마스크, z-정규화, 같은 자료 검증, 보정 없음, AUPRC와 시험셋 양성률(13.9%, 9.50%) yes, 최대 AUROC 0.871/0.86, 비교 1단계(SD만), Attention 셀(SeFT는 표 1에서 Attention).
- 오류: GRU-D(표 1에서 RNN)의 Recurrent 셀 2개 누락(T01 0.870, T02 0.846). T02 Attention 셀에 표 6, 10, 11 변형값(0.855, 0.855, 0.858, 0.849) 누락.
- 애매: T01(MIMIC-III)의 6B, 6C. L1308 "observation window being 24 or 48 hours"로 보면 24 h 단일 시점이고 이력 24 h. 표 8(희소화로 시험셋도 조작됨)과 표 9(입력 구간 변형)의 AUROC를 넣을지는 규칙 결정이 필요함.

### R147 (EHM144.txt)
- 맞음: MIMIC-IV, 232,263 hospital visits, 사건 순서 입력, min-max 정규화, 결측 미기술, 같은 자료 검증, AUPRC는 있으나 사망률 없음(no).
- 오류: 표 II 절제 변형 4개의 사망 AUROC(76.5, 78.4, 68.1, 64.8)가 있으므로 다음 셀을 고침.
  - Two or more models compared: yes
  - 비교 단계: 1
  - Reporting G CI: Not stated
  - Graph 셀에 절제 변형 값 추가
- 애매: 표 I 기준 모델(Transformer 65.1, GRAPHCARE 73.1 등)이 이 연구의 재학습 결과인지 밝히지 않음(R27).
- OI-599 참고(6D): 원문은 "We predict the mortality outcome for the subsequent visit ... y[xt] ∈{0,1} indicates the patient's survival status recorded in visit xt"(L511-518)이고, 표 II 설명에서는 "hospital mortality prediction"이라고 씀. 사망 창의 길이나 시작은 없고 방문(입원) 단위의 생존 상태임. 따라서 'per hospital stay' 레이블이며, 'Death before the end of the stay'(hospital stay)로도 읽힘. 규칙 결정 사항이라 제안하지 않음.

### R148 (ETM146.txt)
- 맞음: MIMIC-IV, 74,829 ICU stays, 18세 이상과 ICU 24 h 이상, 첫 24 h 요약값, 훈련셋 중앙값 대치, 척도화 미기술, FFN 3변형(MC dropout, BNN, conformal; 0.844, 0.841, 0.836), 이후 시기 검증(R18), ECE 보정 yes, AUPRC는 있으나 사망률 없음(no), Place 'Sources disagree'.
- 오류: OI-308(G20/R8)에 해당함. 이름은 "In-hospital mortality"인데 정의는 "death during the ICU admission"(L287)이라 장소가 충돌함. 따라서 다음 셀을 고침.
  - 6D: Not stated
  - 6D detail: 빈칸
  - Reporting D: Not stated
- 오류: ICU 24 h 이상 체류이고 입력도 첫 24 h이므로 다음 셀을 고침(R141, R146과 같은 코딩).
  - 6A: 'Still in the ICU and alive …'
  - 6A detail: 'minimum ICU stay as long as the history'
  - Reporting A: Stated
- 애매:
  - 예측변수의 "length of stay"가 기록 끝 정보인지. 그렇다면 Value availability가 바뀜.
  - 보고된 단계가 중앙값 대치 하나뿐(훈련 분할에서만 적합)인데, 이를 'Every step training-only'로 볼지.
  - 비교 단계. 같은 구조, 같은 자료이고 검증셋에서 조율했으므로 3단계 후보임. 시험셋 정의는 불명확함. 제안하지 않음.

### R149 (EHM147.txt)
- 맞음: MIMIC-IV, 25,368 ICU stays, 'adult'만 밝힌 규칙(다른 연구처럼 Another rule only), 병원 퇴원 전 사망, 같은 자료 검증, ECE와 신뢰도 그림으로 보정 yes, Tree 셀(0.887, 0.908, 0.923), TFT 0.916, 최대 0.923.
- 오류:
  - 주 모델 CAD-GBDT의 입력은 관찰창 요약값임(G11). Form은 Summary values, Grid는 빈칸.
  - 'population-level imputation'은 방법 미기술임(R3). Mean or median이 아니라 Another method.
  - 계열에 Regression(L1-LR 0.861)과 Clinical score(SOFA 0.802)가 빠짐. LR 셀도 새로 만듦.
  - AUPRC 사망률이 코호트 값(11.9%)뿐이고 무작위 분할을 밝히지 않음. 따라서 no.
  - 표 4에 사망 과제의 짝 ΔAUROC 95% CI가 있음. 따라서 Reporting G CI는 Stated.
- 애매: 비교 단계 5. 조율 분리, bootstrap CI, 짝 차이 CI가 모두 있으나 예측 시점이 명시되지 않음.

### R150 (EHM148.txt)
- 맞음:
  - 데이터베이스 4개, 외부 데이터베이스 검증, 시간 격자 입력(1 h), forward-fill과 마스크, 정규화.
  - ICU 사망, 5 h부터 1시간마다 반복 예측.
  - AUPRC와 데이터셋별 사망률 baseline: yes. 보정 없음. 최대 0.897.
  - 코호트 55,000 patients(그림 2의 최대 훈련 크기, 인쇄값). 데이터베이스별 19,573명보다 큼.
- 오류: OI-174에 따라 TPC(합성곱망) AUROC_records 셀을 새로 만듦. 표 2와 표 3의 18개 값.
- 애매: 비교 단계 4. 같은 TPC를 훈련 구성만 바꿈. 검증셋으로 조율했고 모델별 DeLong CI가 있음. 다만 6A와 6C가 미기술이라 6개 조건 명시 여부가 불명확함.

### R151 (ETM149; PDF bibi2026explainable.pdf 표 2–11 확인)
- 맞음:
  - 데이터베이스와 코호트 규칙: MIMIC-IV, 15세 초과, 환자당 첫 ICU 입실만 사용.
  - 9개 과제 구성: IHM 24/48 h, 퇴원 후 1개월·1년(720/8760), 입실 후 2·3일(48/72)이며 DOD 기반이므로 any place.
  - Form, 결측값, 척도화는 모두 Not stated. 계열은 Deep learning과 Other(DT). 검증 Not stated, 보정과 AUPRC는 no.
  - AUROC 값(0.827–0.893)이 어느 과제의 값인지 밝혀져 있지 않음. 따라서 J None과 최대 AUROC 빈칸이 맞음.
  - **OI-308**: IHM의 사망 장소가 충돌함. 본문은 'death in the ICU, ICU mortality rate 4.60%'(L193), 정의는 같은 입원 중 사망(DEATHTIME, L287-290, L312-313). 따라서 'Sources disagree'와 6D·Reporting D 'Not stated'가 G20/R8과 일치함. **유지.**
- 오류:
  - 최대 코호트 18,281 patients를 **빈칸으로 바꿈(단위도 빈칸)**. 코호트 수가 서로 다름: 본문 18,281 patients, 표 3 65,432 admissions, 표 6 39,625 admissions. 사망률도 4.60%, 9.02%, 0.102로 서로 다름(G2).
- 애매(제안 없음):
  - IHM 24/48 h 분리는 'these predictions'(L309-310)의 적용 범위에 기댐. 현재 구조를 유지함.

### R152 (ETM150)
- 맞음:
  - MIMIC-IV와 MIMIC-III. 72,001 patients(70/10/20 분할 합 50,400+7,200+14,401). 코호트 규칙 없음.
  - 요약값 입력. 중앙값 대치(훈련셋만 사용, Every step training-only). 이진 성별 코딩은 One-hot(G9).
  - 입력에 LOS가 있음. 따라서 Value availability는 'uses later information'.
  - 같은 자료에서 검증(MIMIC-III는 재학습한 복제). 보정 yes, AUPRC no. 비교 4단계(부트스트랩 모델별 CI가 있고, 짝지은 AUROC 차이의 불확실성은 없음).
- 오류:
  - 표 3(L363-381)과 표 13(L675-684)에 모델별 AUC가 인쇄되어 있는데 누락됨. 다음을 고침.
    - J: 'AUROC for the task; Calibration'
    - 연구·과제 최대 AUROC: 0.8252
    - Reporting G AUROC: Stated
  - AUROC_records 셀 3개를 새로 만듦.
    - LR: 0.7909; 0.7681
    - Tree ensemble: 0.8183; 0.7913; 0.8252; 0.8196; 0.7865; 0.8204
    - Recurrent: 0.8143; 0.8198
- 애매:
  - 6C 'Several lengths combined'. 원문은 SOFA Day 1과 LOS만 밝히고, 활력징후·검사값의 시간 창은 밝히지 않음. Not stated 후보.

### R153 (EHM151)
- 맞음:
  - MIMIC-III. 코호트 규칙과 규모는 없음(40,000명은 DB 설명).
  - 원내 사망은 병원 사망. 결측과 척도화는 Not stated. 보정과 AUPRC는 no.
- 오류:
  - 지표가 accuracy뿐이고 AUROC가 없음(G4). 다음을 고침.
    - 'Two or more models compared': no
    - 비교 단계: 'No model comparison'
    - Reporting G CI: 'Does not apply'
  - 계열에 LR과 RF가 빠짐 → 'Deep learning; Regression; Tree ensemble'.
  - 입력은 ICU 첫 24 h의 시간별 시계열임(L121-122, L143-150). 따라서 Form은 'Values on a time grid', 격자는 1 h.
- 애매:
  - 검증 Not stated를 'Only on the same data'로 바꿀지. 원문은 시험셋만 언급하고 분할 방법을 밝히지 않음.
  - (structural) 'first 24 h' 단일 입력이므로 Unclassified → Single-time-point(24 h, history 24, one record)로 바꿀지. 연구 과제 수가 0/1에서 1/0으로 바뀜.

### R154 (EHM152)
- 맞음:
  - MIMIC-IV와 eICU. 16,173 admissions(eICU MICU, 표 I).
  - 48 h 단일 시점, ICU 사망. 지표는 ACC·AUPRC뿐이므로 AUROC 없음, 비교 no, CI는 Does not apply.
  - 보정 yes(ECE, Brier). AUPRC with death rate는 no. 분할 방식이 밝혀지지 않아 시험셋 사망률을 확정할 수 없음.
  - 서술 생성을 위한 범주화는 Binned. Form은 Events를 유지함.
- 오류:
  - 계열에 SVM과 KNN 기준 모델이 빠짐 → 'Deep learning; Support vector machine; Other'. KNN은 Other로 넣었으나 선례가 없음.
  - Cohort rules 'Some ICU types excluded'는 포함 ICU 부분집합(MICU 등)을 나열한 것에 불과함. R11에 따라 'No cohort rule stated'.

### R155 (EHM153)
- 맞음:
  - eICU. 106,449 patients. 16세 초과와 72 h 자료 가용은 Required measurements.
  - 창 A/B/C에서 각각 0/24/48 h에 예측. ICU 입실 후 72 h 내 ICU 사망(72), ICU death.
  - 요약값 입력. 결측과 척도화는 미기술. 계열은 Regression, Tree ensemble, Other(LDA·PLS).
  - 검증은 10-fold CV와 같은 자료. 보정과 AUPRC는 no.
- 오류:
  - AUROC가 없음. 저자가 F1을 쓰고 AUC-ROC를 쓰지 않는다고 명시함(L5301-5350). 다음을 고침.
    - 'Two or more models compared': no
    - 비교 단계: 'No model comparison'
    - Reporting G CI: Does not apply(T01–T03)
  - T01 6B Detail 'at 0–12 h'를 'at ICU admission (0 h)'로 바꿈.
- 애매:
  - 6A(T01–T03): 'ICU 입실 후 72 h 내 자료 가용' 규칙이 예측 시점 이후 자료를 요구하는 것으로 읽힘(G13 → Chosen by what happened after that time).
  - 6C(T01–T03): 'Several lengths combined'를 고정 창(24/48/72 h)으로 볼지.

### R156 (EHM154.txt; PDF gao2026deep.pdf)
- **맞음:**
  - DB: MIMIC-IV와 A hospital's own data(Cleveland Clinic).
  - 최대 코호트 빈칸: "about 15,000", "about 20,000"처럼 근사치만 있음(G3).
  - 결측: 학습형 대치(IRO). 척도화는 기술 없음.
  - 보정 no: IBS(Brier)뿐임.
  - AUPRC no, AUROC 없음(J None, 최대 빈칸).
  - 사망 창: 반년 4380, 1년 8760(G1). 6D는 퇴원 후 사망.
- **오류:**
  - 검증: 'Beyond the development data'(another site or database). 근거: "we use the CC data as an external validation … tested on the model trained on the MIMIC data"(L842-845).
  - 계열: 'Deep learning; Survival model'. R22 적용(FCRN은 FC+ReLU 심층망, RSF와 CR은 생존모형).
  - 모델 비교 no, 비교 단계 'No model comparison', Reporting G CI 'Does not apply'(2과제). IBS만으로 비교했고 AUROC가 없음(G4, R5/R10과 같은 경우).
- **애매(제안 없음):**
  - 첫 입력: 함수형 생체신호 곡선임("recorded approximately hourly" L582, CC 자료에 한함). 격자 폭은 명시되지 않아 Not stated를 유지함.
  - CC 코호트의 "died or discharged on the day of ICU admission" 제외(L578): 'Another rule'에 해당함. 다른 규칙이 이미 있어 Studies 범주에는 영향 없음.

### R157 (ETM156.txt; PDF hong2026geometry.pdf)
- **맞음:**
  - DB: MIMIC-IV와 eICU.
  - 최대 코호트 190,027 patients: 표 1의 133,018+19,003+38,006 합과 일치함.
  - 정규화: 획득 크기와 시간을 최댓값으로 정규화함.
  - 결측 대치 없음: 결측 모달리티는 가중치 0.
  - 검증: 같은 자료. 보정 no.
  - AUPRC no: 양성률은 전체 코호트 값이고, 분할이 무작위나 층화라고 밝히지 않음.
  - 비교 3단계: 별도 검증셋에서 체크포인트를 골랐고, SD는 seed 간 값.
  - 과제 최대값 일치:
    - eICU: 0.9029(표 D.7, refinement 30 epochs 90.29).
    - 30일: 0.879(87.90).
    - 90일: 0.8778(표 5 절제 87.78).
  - 사망 창: 240, 720, 2160. T01의 시작점은 명시되지 않아 6D Not stated.
- **오류:** 없음.
- **미결:** OI-127, 128, 129, 501(아래) 참고.

### R158 (EHM157.txt)
- **맞음:**
  - DB: MIMIC-IV.
  - 코호트 6,677(사망 과제, ICU stays).
  - 코호트 규칙: Required measurements(세 모달리티 모두 있음).
  - 1시간 격자("aggregated in hourly bins").
  - 결측: 기술 없음. 마스크는 padding용임.
  - 학습셋 통계로 정규화함('At least one step training-only').
  - 48시간 단일 시점. 같은 자료에서 검증. 최대 0.80. 비교 1단계.
- **오류:**
  - 척도화에 'One-hot coded'가 빠짐. 근거: "After one-hot encoding categorical variables"(App. A L1521-1527).
- **애매:**
  - 6D: Not stated와 Place 'ICU death'가 어긋남.
    - 근거: 원문은 "binary ICU mortality"라고만 씀.
    - 제안: 6D 'Death before the end of the stay'와 'ICU stay', Reporting D 'Stated'.
    - 판단할 것: 레이블 이름만으로 6D를 인정할지(R80-T01, R100-T01도 같은 조합).
  - AUROC_records Hybrid:
    - 제안: 표 4의 모달리티 마스킹 추론 값(0.76, 0.71, 0.65, 0.74, 0.70)을 추가.
    - 판단할 것: 공급 변수만 다른 평가가 같은 과제의 값인지.
    - 기존 목록에는 표 2의 Full 0.80 재인쇄도 들어 있음.

### R159 (EHM158.txt)
- **맞음:**
  - DB: MIMIC-III. 최대 코호트 빈칸(수치 없음).
  - 코호트 규칙: 'Another rule only'(최소 방문 수).
  - 결측 0 채움(A fixed value). z-score와 one-hot을 학습셋 통계로 적용(Every step training-only).
  - 반복 예측(sliding window). 6E Not stated.
  - 보정 no: "indicating stable calibration"은 위험 분포 그림에 대한 말일 뿐임(G10).
  - 비교 1단계: seed 간 paired t-test는 표집 불확실성이 아님. 최대 0.82.
- **오류:** AUROC_records가 제안 모델 0.82만 있음.
  - Recurrent network: 0.71; 0.73; 0.82; 0.75; 0.79; 0.8; 0.8
    - 구성: 표 3의 GRU-D, TA-RNN, 제안 모델과 표 4의 절제 변형 4개.
    - 재인쇄는 제외. 첫 값은 0.82 → 0.71.
  - Attention or transformer(새 셀): 0.78; 0.8(BEHRT, Med-BERT).
  - 최대 0.82는 변동 없음.
- **애매(제안 없음):** 제안 모델이 BiGRU+MHA라서 Recurrent와 Hybrid 가운데 어느 쪽인지. 기존 코딩(Recurrent)을 유지함.

### R160 (EHM159.txt)
- **맞음:**
  - DB: MIMIC-III와 MIMIC-IV.
  - 코호트 규칙 'Another rule only': 방문 2회 이상, 10회 초과 제외.
  - AUROC 없음: Macro F1, 민감도, 특이도, 정확도만 보고. 따라서 J None, 비교 no, 단계 없음, CI 'Does not apply'.
  - 결측과 척도화: 기술 없음.
  - 최대 코호트 빈칸:
    - 표 10의 MIMIC-IV 사망 집합은 7,962+1,002+1,036 = 10,000.
    - 본문 App. C.3은 "2,152 positive … 10,000 negative" = 12,152.
    - 두 값이 상충하므로 G2에 따라 빈칸이 맞음. MIMIC-III 집합은 9,582.
- **오류(구조):** 설계 'Repeated prediction' → 'Single-time-point prognosis'.
  - 근거: "For each retained patient, the last visit is used as the prediction target, and all preceding visits are used as historical context"(L1670-1677, 각주 4 L376-378). 환자마다 기록이 하나임.
  - 함께 바뀌는 셀: 6E 'The one record of each ICU stay', Reporting E 'Set by the design'.
  - 과제 수: Studies Repeated 1→0, Single 0→1.

#### R156–R160 관련 미결 항목 메모 (상세 인용)
- **OI-127, 128, 129, 501 (R157):**
  - rev09에는 아직 반영되지 않음. 세 과제 모두 Unclassified이고 6B·6E는 Not classified임.
  - 원문:
    - "We report final-timepoint results and pre-discharge hourly snapshot evaluation. The latter uses non-accumulated 1-hour bins before discharge"(PDF 5.4).
    - "Training uses the last available timepoint per patient, following the MUSE benchmark protocol"(5.3).
    - 표 A.1 "Evaluation timepoints: Final timepoint and pre-discharge hourly bins".
  - 결정된 대로 구조 단계에서 End-anchored로 바꿀 때 함께 처리할 것:
    - 6E는 표 2 값을 기준으로 'Only the record placed before the end'.
    - End_anchored 행을 추가.
    - AUROC_records(Monitoring-oriented) 셀을 추가해야 함. 다만 Transformer/GRU+TinyBERT+MLP 융합이라 하위 계열이 불명확하면 G17에 따라 제외.
  - 입력 형태와 격자(OI-128, 129):
    - 원문은 "lab/vital trajectories"와 "Architectures follow MUSE: Transformer/GRU for time-series modalities"뿐임.
    - 1시간 bin은 평가 구간이고 입력 격자가 아님(G11 '평가 구간은 입력 격자가 아님').
    - 따라서 Form Not stated, Grid 빈칸 유지가 맞음.
- **OI-241, 468 (R156):** R22(7라운드 규칙)로 결정 가능.
  - FCRN: "we leverage the fully connected (FC) layer combined with ReLU() activation" / "a deep learning framework for competing risk modeling"(L319, L933). → Deep learning.
  - 기준 모델: "Random Survival Forest (RSF) and traditional Competing-risks Regression (CR)"(L461-462). → Survival model.
  - 제안: 'Deep learning; Survival model'(오류로 제안함).
- **OI-599, 600, 601 맥락 (R159, R160 per-visit 레이블):** 두 연구 모두 창 길이가 없는 방문 단위 사망 레이블임. 현재 코딩은 'Death within a set time of another starting point'와 'per hospital stay'. 대안은 'Not stated'. 규칙 결정을 그대로 따르면 됨.
  - R159 원문:
    - "Each visit contains a set of clinical features and a binary mortality indicator"(L237-238).
    - "a fixed-length history window of ts visits is used to predict mortality outcomes over a future horizon of fts visits"(L272-273).
    - "Yj … is the future mortality label sequence"(L309).
  - R160 원문:
    - "Mortality prediction aims to predict a patient's survival status y∈{0,1}, where 0 indicates the patient will be alive, and 1 indicates the patient will be deceased"(L245-247).
    - App. A: "some mortality labels are mistakenly attached to earlier visits rather than the final one preceding death … strictly sorting visits by DISCHTIME"(L1466-1481).
- **OI-174:** R150은 이 범위 밖이라 해당 없음.
- **OI-308:** R151은 범위 밖. R156–R160에는 Place 'Sources disagree'가 없음.

### 추가 (통합 단계에서 넣은 항목)
- **R145-T02~T06 6A Detail:** 6A 제안(G13)에 맞추어 'ICU stay longer than 30 days excluded'로 5건을 따로 적음(오류).
- **R150 Largest cohort 55,000 (애매):**
  - 연구가 포함한 환자는 19,573명임(EHM148.txt L233-235).
  - 학습 규모 실험은 1,000–55,000명이고(L666-668), 포함 코호트보다 큼.
  - G3를 문언대로 적용하면 유지, 상충으로 보면 빈칸(G2), 포함 코호트로 보면 19,573임. 통합자 결정이 필요함.

## 통합자 결정이 필요한 규칙 질문 요약
1. **방문 단위 사망 레이블의 6D:** R97, R147, R159, R160에 해당함. 권고는 현행 유지.
2. **레이블 이름만 있는 경우의 6D:** "binary ICU mortality"처럼 이름만 있을 때 'Death before the end of the stay'로 볼지 정해야 함. R158에 해당하고 R80, R100과 같은 유형임.
3. **R143 설계에 R15를 적용할지:** 퇴원 전 24시간 평균 입력만 있고, 예측 시점은 명시되지 않음.
4. **수치가 없는 과제 신설 여부:** R142는 사망 정의와 시점 없이 AUROC 표만 있음. R153은 시점은 명시되었지만 과제가 Unclassified로 되어 있음.
5. **AUROC_records 범위와 계열:**
   - 마스킹 입력 평가(R158 표 4)를 같은 과제로 볼지.
   - 문헌 기준 모델을 재학습했는지 밝히지 않은 경우(R147 Transformer, R27).
   - R141 MedFuse를 Recurrent로 볼지 Hybrid로 볼지(R173 선례와 다름).
   - KNN을 Other로 볼지(R154).
6. **R145-T01 반복 간격:** 방법 본문은 매시간, 표 2·그림·부록은 4시간이라 상충함. 4로 둘지 G2에 따라 빈칸으로 둘지 정해야 함.

VERDICT: ISSUES_FOUND
