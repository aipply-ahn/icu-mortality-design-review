# 10라운드 검수: claude 검수자 (R181–R183)

## 확인한 범위
- **워크북:** `revisions/rev11_v5.84/Additional_File_1_rev11.xlsx`(과제 329개)를 openpyxl로 읽음. 세 연구의 Studies, Tasks, Reporting, AUROC_records 행 전부와 Columns 시트 정의를 대조함(End_anchored 행은 없음).
- **원문:** `source_map.json`의 텍스트를 끝까지 읽음. R181 = EHM179.txt(부록 I–III 포함), R182 = EHM180.txt, R183 = EHM181.txt. R182의 AUROC 그림(그림 3, 6)은 `references/pdf/zeng2026development.pdf` 8쪽과 10쪽을 렌더링해 수치가 인쇄되어 있지 않음을 확인함. R182 부록 A(보충자료)는 저장본에 없음.
- **적용 규칙:** 표 S2 코드북, CODING_RULES.md의 G1–G23과 R1–R35, 저자 결정 D01–D17(재론하지 않음).
- **제안 검증:** 12건의 current 값을 스크립트로 rev11 셀과 대조했고 모두 일치함. 범주형 제안 값은 모두 같은 열에 이미 있는 범주임. AUROC_records 계열(Recurrent network, Graph network, Hybrid network)도 기존 값임. AUROC_records 키는 "R# | 과제 키 | 계열" 형식이고, 새 셀은 current가 null임.
- **집계:** 오류 9건, 애매 3건.

| 연구 | 오류 | 애매 |
|---|---|---|
| R181 | 4 | 1 |
| R182 | 3 | 0 |
| R183 | 2 | 2 |

## 오류 (수정 제안)

### R181 (Yin 2026, DOCD)
- **Studies 'Form of the EHR data (first input)': Not stated → Summary values (no time order).** 주 모델은 방문 하나를 벡터 v={i,s,d,p}로 받음(L406-416). 활력징후는 ICU 입실 첫 24시간 값(L1924-1925)을 요약한 특징(그림 6의 Respiratory_rate_max, Heart_rate_variance, Ph_min 등, L1470-1485)이고, 진단·처치 코드는 시간 순서가 없는 0/1 존재 벡터임(L1935-1937, 위치 인코딩 없음 L531-533). 시간 격자나 사건 순서 입력이 없음. Tasks D와 Reporting F Form은 따라감.
- **AUROC_records 'Attention or transformer': 0.9528; 0.9817 → 0.8322; 0.8969; 0.9528; 0.9817; 0.9421; 0.9738; 0.9445; 0.9746; 0.9483; 0.9774; 0.9467; 0.9765.** 표 II의 Transformer 기준 모델(L1065-1073)과 표 III의 DOCD ablation 4개(L1368-1401)가 빠져 있음. 저자는 "All models were implemented under the same experimental conditions"라고 밝힘(L1018-1019). G17, R27/R32에 해당함. 최대값 0.9817은 그대로이고 첫 값은 0.8322가 됨.
- **AUROC_records 'Recurrent network'(새 셀): 0.8513; 0.8695; 0.9247; 0.8907; 0.9443; 0.9021; 0.9475.** LSTM, GRU, Dipole(Bi-GRU 골격 + attention), RETAIN(역방향 RNN + attention)이 해당함(L991-1006, L1074-1109). attention-RNN 선례(R71, R159, R168)를 따름. LSTM의 MIMIC-IV 값은 넣지 않음: 표 II와 그림 4는 0.9126, 본문은 "from 0.9226"이라 G2/R16의 상충임(L1079, L1167, L1349-1350).
- **AUROC_records 'Graph network'(새 셀): 0.9118; 0.9534; 0.9272; 0.9618; 0.9335; 0.9662.** 보고서가 GRAM, ConCare, GRASP를 "Graph-based Models"로 묶음(L1007-1017). R33을 따름. ConCare는 다른 곳에서 특징 단위 attention으로도 기술됨(L223-224). 통합자가 그 기술을 택하면 ConCare 두 값은 Attention 셀로 옮김.

### R182 (Zeng 2026, 연속 학습)
- **Studies 'Databases': MIMIC, version not stated; eICU → MIMIC-III; MIMIC-IV; eICU.** 원문은 MIMIC-III와 MIMIC-IV를 이름으로 밝히고 환자 수도 따로 셈(L76-79, L292-293, 표 3). 'MIMIC, version not stated'는 이 연구에만 있는 값임. Tasks B는 따라감.
- **Studies 'Two or more models compared': yes → no**, **'Model comparison: highest step met': 3 → No model comparison.** 과제별 AUROC는 그림 3, 6, 7의 점으로만 있음. PDF에도 수치가 인쇄되어 있지 않음. 표 4는 AUROC가 아니라 BWT(AUROC 변화량)임. G4와 R23을 적용했고, R57, R69, R130, R172와 같은 처리임. Largest AUROC가 빈칸인 것과도 맞음. Tasks H와 Reporting G CI는 따라감.

### R183 (Zhang 2026, UniRiskP)
- **AUROC_records 'Attention or transformer': 기존 7개 값에 0.863; 0.866; 0.85; 0.883; 0.888을 더함.** 표 7의 IHM ablation(without UTDE, without OT, without Time-aware)과 표 9의 DeAF 융합 변형(MMD-only, Attention-only)임(L1021-1033, L1088-1096). 같은 평가의 반복 인쇄(표 7의 0.891과 0.871)는 다시 넣지 않음. 최대값과 첫 값은 바뀌지 않음.
- **AUROC_records 'Graph network'(새 셀): 0.865.** 비교 모델 PGF-MMGCRL은 이 연구가 같은 다중모달 자료로 실행했고(L906-909), 보고서가 구조를 "graph-based personalized fusion"으로 기술함(L944-948). R32와 R33을 적용함. MultiPred와 Multimodal-Integration은 계열이 불명확해서 계속 제외함.

## 애매한 값 (규칙 결정 필요)
- **R181-T01 'History (h)': 24 → 빈칸(권고).** 6C가 Not stated인데 History가 채워진 과제는 전체 329개 중 이 과제 하나임. 24시간은 활력징후에만 해당함. 진단·처치 코드와 퇴원 장소(L1908-1911)는 입원 전체에서 오고, 예측 시점도 밝혀져 있지 않음. 대안은 6C를 'Several lengths combined'로 바꾸고 24를 유지하는 것임. 하나의 명시된 창과 입원 전체 코드가 섞인 입력에 대한 규칙이 필요함.
- **R183 'Cohort rules': Another rule only → No cohort rule stated.** 원문에는 연령, 체류 길이, 체류 수, ICU 종류 제한이 없음. icustay와 hadm_id/subject_id의 연결은 기록 설명이고, 48시간 창과 보고서 시간 제한은 입력 제한임(L752-798). "with corresponding radiology report text"를 G18의 Required measurements로 읽을 여지만 있어 애매로 둠.
- **R183 'Hybrid network'(새 셀): 0.62(XLNetCNN).** 지금은 Attention 셀에 들어 있음. 보고서는 XLNet(transformer) 위의 "convolution-based local feature extraction"으로 기술함(L900-904). G6에 따르면 Hybrid임. 이 제안을 받으면 Attention 셀에서 0.62를 뺌.

## 확인했으나 바꾸지 않은 값 (주요)
- R181: 코호트 89,184명 patients(표 I, L1039-1043). 'One ICU stay per patient'는 "most recent record" 규칙으로, R67 선례와 같음. 'Required measurements'는 코드 결측 제외(G18)임. AUPRC와 사망률은 yes(8:1:1 무작위 분할, 7,205명(8.08%), AUPRC 수치 있음). 보정은 no(L1638의 "monthly calibration"은 보정 평가가 아님). Who is included의 'Sources disagree'는 "first-admission"(L1042)과 "most recent record"(L965-966)의 충돌임. Value availability 'uses later or record-end information'은 퇴원 장소와 입원 전체 코드 때문임. One-hot은 유지함(코드 0/1 벡터, L414-416. 범주 변수는 "encoded"로만 적혀 있음).
- R182: 코호트 규칙(16–89세, 첫 ICU 체류, 48시간 이상, L84-92), 1시간 격자와 결측 0/1 표시만 사용("no imputation method was employed", L266-267, D03의 'None (stated)'가 아니라 기존 '0/1 flag only'), 학습 자료로 정한 평균과 분산(L262-265), eICU 외부 검증, 보정 곡선(L294-299), 48시간 시점 원내 사망(L145-147). Reporting 'G. AUROC reported (study)' Stated는 그림만 있는 연구의 선례가 엇갈려(R43 Stated, R130 Not stated) 바꾸지 않음.
- R183: 6D Not stated와 Place 'Sources disagree'는 "death during ICU stay"(L48-49)와 "died during the hospital stay"(L631-632)의 충돌로 G20에 따른 것임. 결측 채움(앞값 채움, 학습 자료 전역 평균, mTAND 학습 보간, L209-247)과 mask 특징(L1134-1135). Preprocessing fit 'At least one step'(전역 평균만 학습 자료로 명시). Validation 'Only on the same data'는 유지함. "arranged all the patients' data by their ICU admission timestamps before partitioning"(L806-808)만으로는 시험셋이 이후 시기라고 밝힌 것이 아니어서 R18을 적용하지 않음.

## 미결 항목 결정 제안
OI-308과 rev11에서 등록된 OI-690–729를 다룸. 그보다 앞의 open 항목 가운데 R181–R183과 관련된 것은 없음.
- **OI-308 (6D와 Place 'Sources disagree'의 G20 일관성):** rev11에서 Place가 'Sources disagree'이면서 6D가 Not stated가 아닌 과제는 0개임(R183-T01 포함). 닫을 수 있음.
- **OI-690–692 (R162 Preprocessing fit):** 'Every step training-only'를 권고함. 학습되는 매개변수는 학습 자료 평균 하나뿐이고, 앞값 채움과 상수 0 채움에는 적합할 매개변수가 없음(G7). R182의 같은 구조('Every step training-only')와도 맞음.
- **OI-693, 715 (D03의 Studies 'None (stated)'):** D03(A)의 cells에 Studies R39, R115, R135, R164가 명시되어 있음. 결정 범위의 문제가 아니라 반영 누락이므로, 통합자가 Studies 열에 값을 추가해 반영하면 닫을 수 있음.
- **OI-694, 707 (하이퍼파라미터·민감도 변형의 AUROC):** G17("수치 AUROC를 모두 포함, 숨은 제외 규칙 없음")을 그대로 적용해 포함하기를 권고함. 제외는 G16(fold, 하위군), R19(모의 확률), R24(학습 AUC), R28(평균)뿐임. 이 결정을 하면 이번 라운드에서 보류한 R181 자료량 실험(0.9276, 0.7573, 0.7889)과 R183 표 10–11 값도 함께 정리됨.
- **OI-695, 697 (G20 충돌 과제의 Death window):** 빈칸을 권고함. 충돌하는 라벨 가운데 창이 없는 것(입원 중 사망)이 있으면 창 길이 자체가 상충이므로 G2를 적용함. 모든 라벨이 같은 길이를 가질 때만 G1에 따라 유지함.
- **OI-696 (R171 다과제 평균 외부 AUROC):** Validation route는 평가 장소의 문제라서, 사망 과제가 eICU에서 평가되었다고 밝혔다면 'Beyond the development data'를 유지함. 평균값은 R28에 따라 AUROC로 쓰지 않음.
- **OI-698 (R174 2단계):** 2단계는 충족되지 않음. 제안 모델이 SCDM 특징 3개를 더해 공급 변수가 다르고, 라벨 충돌(G20) 때문에 같은 라벨도 확인할 수 없음(G4).
- **OI-699, 700, 720, 721 (R176 코호트):** 156,466 ICU stays를 권고함. 157,883은 결과 미상 1,417건을 포함한 다른 집합이라 G2의 상충이 아님. "n = 150,000"은 근사 총계라 G3에 따라 쓰지 않음.
- **OI-701–705 (R177 AUROC 범위):** 표 4의 16행(같은 도메인 대각 4행 포함)은 모두 R177-T01의 평가로 포함함(G17). 표 5와 L1266에서 다른 값으로 다시 인쇄된 모델·전이 조합은 G2에 따라 두 값 모두 뺌.
- **OI-706 (R177 계열):** 'Deep learning; Tree ensemble; Other'를 권고함. DNN-XGB는 "model fusion" 이질 앙상블이고, SVM-GLM은 cascade 결합으로 보여 Other임(G6, R33).
- **OI-708–711, 722 (R180 부록 시기별 실험):** 부록 표의 평가 자료가 그림 2A와 같다고 밝혀져 있지 않으므로 G2의 상충으로 볼 근거가 없음. 같은 과제의 별도 실험으로 보아 G17에 따라 포함하고, 과제 최대와 J는 그에 따름. 단, 평가 자료를 다시 읽고 확정해야 함.
- **OI-712, 723 (R180 masking layer):** 보고서가 결측을 "mask"로 처리한다고 밝혔으므로 Not stated는 맞지 않음. S2의 'mask' 범주인 '0/1 flag only'(Reporting F Stated)를 권고함. 다만 패딩 처리일 가능성이 있어 통합자 확인이 필요함.
- **OI-713 (제한이 명시되지 않은 연구의 Who is included):** 'Partly specified'로 통일하기를 권고함. 제한이 없다는 말이 없으면 Not stated는 부재로 읽지 않음(S2 Evidence state).
- **OI-714 (R163 "entire time range"):** 범위가 정의되어 있지 않으므로 Not stated(추론하지 않음).
- **OI-716 (장소가 없는 N일 사망의 Place):** 'Death in any place' 유지(현 관행 17개 과제). S2의 사건 범위 'any location within a period'가 기간 라벨의 정의 자체임.
- **OI-717 (민감도 분석에서만 쓴 대치법):** 넣지 않음. 주 분석의 입력만 코딩함(G11, 9라운드 OI-391 권고와 같음).
- **OI-718 (R169 Sources disagree):** 상충을 찾지 못하면 R29에 따라 Not stated.
- **OI-719 ("adult"만 있는 경우):** A lower age limit이 아님(수치 하한이 없음). 다수 선례(R4, R6, R8, R15, R45, R171)를 따르고 R124, R126을 다시 점검함.
- **OI-724 (R34-T01 6A 세부):** 현재 'ICU stay longer than the prediction time'은 'Chosen by what happened after' 아래의 기존 값이고, 시간당 예측에서 최소 체류를 요구하는 규칙에 맞음. 그대로 두고 닫기를 권고함.
- **OI-725 (R59 6A 'time counted back from the end'):** 코드북 S2의 6A 범주는 설계와 독립적임. 원문이 그 규칙을 밝혔다면 'Chosen by what happened after that time'과 'time counted back from the end'로 반영할 수 있음(빌드의 보류 조건 해제 필요).
- **OI-726 (R96-T04 시각 상충):** 시작점이 ICU 입실이면 6B 'Once, a set time after ICU admission'과 세부 'at 13–47 h (not 24 h)'라는 기존 통로가 있음(36 h와 32 h 모두 이 구간). First prediction은 G2에 따라 빈칸.
- **OI-727 (R123/R124):** 'Once, a set time after another starting point'의 14개 과제는 모두 세부가 None임. 현재 코딩이 일관되므로 닫을 수 있음.
- **OI-728 (G2로 빈 최대값과 J):** 현 관행(J는 채워진 과제 최대를 따름, R35-T03)을 유지해 그림 5J와 7A의 분모를 맞춤.
- **OI-729 (R155 연도):** D10과 함께 마지막에 반영함(결정 완료).

VERDICT: ISSUES_FOUND
