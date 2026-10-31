# 26라운드 검수 (Claude) — rev27 두 번째 전수 대조 5묶음

## 확인한 범위
- (가) rev27에서 바뀐 18셀(`target_changed_cells.json`)
  - 18셀 모두 rev27 값이 After와 같습니다.
  - 원문과도 맞고, 함께 바뀌어야 하는 셀도 일관됩니다.
    - R67: 코호트 규칙에서 '일부 ICU 유형 제외'가 빠졌습니다. 원문은 MICU·SICU 자료를 모았다는 서술뿐입니다(EHM054 L77-82, R11/G18). Tasks T01–T03도 같이 바뀌었습니다.
    - R87: 단위 'patients'(EHM073 L403-404).
    - R91-T01, R101-T01/T02, R106-T01: 6A '이후 사건 기반 선택'이고 Reporting A는 '밝힘'입니다. R101-T01 Reporting A는 원래 '밝힘'이었습니다.
    - R85-T01: F 값 변환 '밝힘'.
    - R93-T01: J 'AUROC 보고'.
- (나) 20편: R110, R111, R114, R115, R116, R117, R119, R120, R121, R122, R124, R127, R128, R129, R130, R131, R132, R133, R134, R136
  - Studies, Tasks, Reporting, AUROC_records의 모든 셀을 원문과 처음부터 대조했습니다(병렬 5묶음).
  - 그림·표 이미지만 있는 값은 PDF를 렌더링해 확인했습니다.
    - R115 보충자료 p22(표 S7)
    - R116 p5–8(그림 3·4)
    - R124 p11–12(그림 4–6)
    - R130 p13(그림 8)
    - R132 p8(그림 7)
    - R133 p5(그림 2·3)
  - 앞 라운드에서 수용한 값(rounds/*/accepted_*.json, adjudicated_*.json)이 rev27에 반영되었는지도 연구마다 확인했습니다.
- OI-779
  - R120-T01: 원문이 단일 체류 기록만 남겼다고 직접 씁니다. 그래서 수정을 제안합니다(아래).
  - R124: 이미 반영되어 있습니다.
  - R122, R130, R136: 벤치마크를 인용만 하고 여러 ICU 체류·전실 제외를 직접 밝히지 않습니다. R94 선례대로 6A를 유지합니다.
  - R132: 다른 병원에서 옮겨 온 환자를 제외합니다. 이는 입원 전 사정이라 이후 사건 기준이 아닙니다.

## 오류 (수정 제안, 6셀)
1. **R120-T01 6A, OI-779 / G13·OI-667**
   - 근거: EHM117 L73-75 "Patients under 18, ICU stays shorter than 24 hours, or unknown durations were excluded. We retained single-stay records to avoid duplication."
   - OI-232는 이 문장을 '입원당 ICU 체류 하나'로 판정했습니다. 그런데 24시간 예측 시점 뒤에 다른 ICU 체류가 이어지는지 알아야 적용할 수 있는 규칙입니다. 체류 기간을 모르는 체류의 제외도 ICU 퇴실 시각이 필요합니다.
   - 처리는 R89, R91, R101, R106, R123, R124와 같습니다.
   - 6A: 'Still in the ICU and alive at the prediction time' → 'Chosen by what happened after that time'
   - 6A 세부: 'minimum ICU stay as long as the history' → 'another selection based on later events'
   - Reporting A는 이미 '밝힘'입니다.
2. **R120 Studies 'Cohort restrictions as reported'**
   - 원문에 있는 단일 체류 규칙이 빠져 있어 'singlestayrecords'를 추가합니다. 표기는 R135의 'single stayonly'를 따릅니다.
   - Cohort rules는 그대로입니다('One ICU stay per patient' 아님, R1/R14·OI-232).
3. **R128-T01 Tasks 'J. Results reported': 'None of these' → 'AUROC for the task'**
   - 과제 최대 AUROC가 빈칸인 이유는 G2 상충 하나뿐입니다. 초록은 0.87이고 결과·표 3은 0.95입니다(EHM102 L65-67, L448-449, L507-535).
   - OI-728 규칙에 따라 G2로 비운 과제는 'AUROC for the task'를 유지합니다(R83-T02, R93-T01, R114-T01).
   - 보정은 Brier 점수뿐이라 J에 넣지 않습니다.
4. **AUROC_records 'R115 | mort4h | State-space model'**
   - 지금 값 28개 가운데 8–28번째 21개는 보충 표 S15의 하위군 AUROC입니다. 하위군은 나이, 성별, 인종별로 개발·외부·시간 코호트에서 구한 값입니다. G16에 따라 코호트 안 하위군 값이므로 빼야 합니다.
   - 표 S15의 'All' 행은 표 S7과 같은 값이고 이미 들어 있습니다.
   - 같은 과제의 상태공간 변형인 표 S17 위치 인코딩 제거 ablation(0.95, 0.94, 0.97, 0.91)이 빠져 있어 더합니다. ablation 선례는 R114, R181, R183입니다.
   - 제안 값: '0.93; 0.93; 0.99; 0.94; 0.95; 0.97; 0.99; 0.95; 0.94; 0.97; 0.91'
   - 최대값 0.99와 첫 값 0.93은 바뀌지 않습니다.
   - 참고: 전체 모델의 개발 코호트 사망 AUROC는 표 S17만 0.95입니다. 표 2, 표 3, S7, S15, S16은 0.94입니다. AUROC_records에도 G2를 적용한다면 개발 코호트 값 0.94를 빼야 하는지 결정이 필요합니다. 과제·연구 최대값에는 영향이 없습니다.

## 애매한 값
1. **AUROC_records 'R110 | mort48 | Hybrid network': 0.8953 추가?**
   - 표 II의 ablation입니다. 시계열과 노트를 함께 쓰고 GRU와 BERT 인코더로 구성되며 본문 L813-815에도 나옵니다(EHM105 L756-805).
   - 6라운드에서 ablation 전체를 '통합자 판정 대기'로 두었는데, 그 판정이 아직 없습니다.
   - 넣는다면 단일 인코더 변형도 각자의 계열 행이 필요합니다(S 0.6753, X 0.8443, N 0.8748, S+X 0.8577, S+N 0.8794).
   - R109 선례는 이런 변형을 넣지 않았습니다.
   - 결정할 것: 제안 모델의 ablation 변형을 AUROC_records에 넣을지(G17의 '숨은 제외 없음').
2. **R116-T01 6A '이후 사건 기반 선택' / 세부 'another selection based on later events'?**
   - 근거: EHM113 L144-146 "For patients with multiple ICU records, only their most recent records were included"(그림 3).
   - 가장 최근 체류를 남기려면 그 뒤에 다른 체류가 없다는 것을 알아야 하므로, 예측 시점 뒤의 정보를 씁니다.
   - 첫 체류를 남긴 R68, R161, R170은 'Still in the ICU'입니다. 가장 최근 입원을 남긴 R181은 6A가 'Not stated'입니다.
   - 결정할 것: '가장 최근 체류' 규칙이 G13에 해당하는지.
3. **R129 Studies 'Form of the EHR data (first input)'과 'Grid width'**
   - 제안: 'Summary values (no time order)' → 'Values on a time grid', Grid width 빈칸 → 'every 2 h or longer'
   - 자료는 ICU 5일 동안 매일 수집했습니다(EHM190 L287-288).
   - 주 모델 MixRFb는 환자-일 단위 행을 쓰고, 재원일을 공변량으로 넣습니다(L315).
   - 결정할 것: 시간을 순서가 아니라 공변량으로 쓰는 반복 일별 행이 G11의 시간 격자인지.
4. **R136 Studies 'Databases'**
   - 제안: "MIMIC-III; MIMIC-IV; A hospital's own data" → 'MIMIC-III; MIMIC-IV'
   - 'A hospital's own data'는 CDSL(HM Hospitales 코로나19 입원 코호트) 때문에 들어가 있습니다(EHM130 L578-580, L708-711). 7라운드에서 이 자료는 과제 밖으로 판정했습니다.
   - 빼야 한다는 쪽: 같은 자료를 쓴 R173은 D14=A에서 'MIMIC-IV'만 코딩했습니다.
   - 유지해야 한다는 쪽: 열 정의가 'databases named by the study'라 지금 값과도 맞습니다.
   - 결정할 것: R173과 맞출지.
5. **R136-T01 Reporting 'Preprocessing fit (coded)': 'Not stated' → 'A step fitted beyond the training data'?**
   - 근거: "with dataset-level averages when all records are missing"(EHM130 L587-591). R84('mean value extracted from the entire dataset', 4라운드 수용), R96과 같은 경우로 보입니다.
   - 그러나 바로 뒤 문장이 "We strictly maintain causality throughout preprocessing to ensure test data integrity"입니다.
   - 결정할 것: 'dataset-level'을 전체 자료 적합으로 읽을지.

## 참고 (제안하지 않음)
- R128: 0과 앞값 채움은 적합이 필요 없는 단계입니다. 그래서 '모든 단계 학습 자료만'으로 볼 여지가 있지만, 규칙이 없어 지금 값을 유지합니다.
- R117: ICU 유형별 인원이 두 곳(L235-237, L489-493)에서 다르게 나옵니다. 합계는 둘 다 10,051이라 영향받는 셀이 없습니다. 연도는 D10 대기입니다.
- R136: 사망률이 본문은 12%, 표 2는 약 31%입니다. 이 상충은 OI-020(resolved)에서 이미 다뤘습니다.
- R131: 'Form of the EHR data' 'Not stated'를 유지합니다. 원문에 격자 너비가 없습니다.
- 이번 묶음 밖이지만 OI-779와 같은 점검이 필요해 보이는 연구입니다. 나머지 OI-779 대상(R57, R140) 외에 R135('single stayonly', 6A 'Still in the ICU')와 R180이 있습니다.

## 문제 없는 연구와 중점 확인 사항
R111, R114, R117, R119, R121, R122, R124, R127, R130, R131, R132, R133, R134는 문제가 없습니다.
- **AUROC, G2**
  - 일치함: R116(표 2·본문·그림 4), R117, R120(표 II), R122(초록 '0.85'는 근사값), R124(본문·표 2–5), R127, R132(0.74 대 0.745는 반올림), R133(그림 2·3), R136(표 4).
  - 이미 판정한 상충: R114(0.96 대 0.95, OI-393), R128.
  - 쓰지 않는 AUC: R119 모의 확률 AUC(R19), R129 학습 AUC(R24).
  - AUROC가 없음: R121(C-index만), R130(그림 숫자 없음), R134.
- **결측 처리**
  - Another method: R124(LOCB·최빈값), R116(NOCB), R114(감쇠 평활), R131(방법 없는 대치, R3).
  - None (stated): R115(D03).
  - R129: MICE, 학습 자료에서만 적합.
- **학습 자료 밖 적합**
  - R111: 분할 전 정규화·대치.
  - R115: 개발 코호트 min-max, 'fitted on development and validation data'.
  - 학습 자료로만 적합: R114, R117, R124(일부만 밝힘).
- **사망 장소·정의**
  - ICU 사망: R121, R127, R128.
  - 원내 사망: R111, R116, R117, R119, R122, R130, R131, R136.
  - G20: R129(7라운드 판정).
  - Not stated: R110, R133, R134.
- **G17**
  - Unclassified 과제(R111, R114, R129, R132)에는 AUROC_records 행이 없습니다.
  - 임상 점수(R115 SOFA, R131 APACHE II·SOFA 범위값)에도 행이 없습니다.
  - 인용값(R122 S-LSTM·MTCW-LSTM, R27)은 제외되어 있습니다.
- **결정 대기·이미 판정한 항목은 다시 제기하지 않음**: R111 'adult'(D20), R114 연구 최대값(D29), R117 연도(D10)·6C(D27), R115 6A·설계·비교 단계, R110 AMFA, R136 GRASP.

VERDICT: ISSUES_FOUND
