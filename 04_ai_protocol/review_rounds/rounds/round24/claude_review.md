# 24라운드 검수 (Claude) — 두 번째 전수 대조 3묶음

기준 워크북: `revisions/rev25_v5.98/Additional_File_1_rev25.xlsx`. 제안 7개(오류 6, 애매 1)는 `claude_proposals.json`에 있습니다. 모든 current 값은 rev25 셀과 스크립트로 대조해 일치함을 확인했습니다. 제안 값은 워크북에 이미 있는 범주만 씁니다.

## 확인한 범위
- **미결 항목(할 일 1):** open 137개는 모두 저자 결정(D18–D31)이나 통합자의 규칙 결정을 기다리는 항목이라 제기하지 않았습니다. 새로 생긴 OI-776(R145), OI-777(D31), OI-778(R36)도 마찬가지입니다.
- **(가) rev25 변경 17셀:** 모두 원문, 그리고 23라운드 통합 결정과 일치합니다.
  - R31 코호트 제한 'length-of-stay>7 days'(EHM017 L576-578)
  - R40 LR 기록 '0.741': 본문이 0.865를 학습 AUC라 함(EHM028 L275)
  - R42-T01 값 사용 시점 'uses later or record-end'(EHM030 L474-476)
  - R43 비교 'no'와 T01–T05 H 'no', G CI 'Does not apply'(R23)
  - 파생 열(AUROC used 0.741, First-listed 0.741)도 맞고, R40 연구 최대 0.899는 그대로입니다.
- **(나) 20편 전수 대조:** R59, R60, R62, R63, R64, R65, R66, R67, R68, R69, R70, R74, R75, R76, R77, R78, R80, R81, R82, R84.
  - 범위: Studies, Tasks, Reporting, AUROC_records의 모든 셀을 원문과 대조했습니다. 앞 라운드 accepted_changes·accepted_auroc_records·adjudicated 값이 rev25에 모두 들어 있는지도 확인했습니다.
  - PDF로 직접 렌더링해 확인한 쪽: R63 8–10쪽, R64 9–10쪽, R66 7쪽(그림 3A), R68 7쪽(그림 3A), R69 6쪽(그림 2), R74 5–7쪽, R77 4쪽(그림 2), R78 5–6쪽(그림 3), R80 8쪽(그림 4), R82 6쪽(그림 7), R84 10쪽.
  - R59 그림 2는 확인하지 못했습니다. references/pdf/sung2021local.pdf가 다른 논문이고, 본문 텍스트에는 다른 모델의 AUROC가 인쇄되어 있지 않습니다.

## 오류 (수정 제안)
1. **R66-T01 6A: 'Still in the ICU and alive' → 'Chosen by what happened after that time'. Detail도 'another selection based on later events'로 바꿉니다.**
   - 근거: "any hospital admission with multiple ICU stays or transfers between different ICUs or wards"를 제외했습니다(EHM196 L124-126).
   - 이 제외는 48시간 예측 시점 이후의 정보가 있어야 판단할 수 있습니다(G13).
   - OI-667(rev13 해결)은 이 규칙이 같은 제외를 쓰는 모든 과제에 적용된다고 했고, R89-T01, R123-T01, R124-T01이 이렇게 코딩되어 있습니다.
   - 앞 라운드의 OI-232와 OI-145는 Cohort rules만 다뤘고, R66-T01의 6A는 판정한 적이 없습니다.
2. **R84-T01 6A와 Detail: 1번과 같은 변경입니다.**
   - 근거: Harutyunyan 절차의 "Multiple stays ... had any transfers between ICU units or wards during the period of hospitalization"입니다(EHM070 L173-178).
   - OI-667은 적용 대상에 R84를 명시했습니다. OI-483은 R84를 '범위 밖'이라고만 하고 판정하지 않았습니다.
3. **R82-T01 6A Detail: 'ICU stay longer than the prediction time' → 'another selection based on later events'.**
   - '30 h cohort'는 병원 체류 기준입니다(EHM068 L537-541, L813-815; 그림 9 "in-hospital hours stayed", L864).
   - 워크북의 제한 문구도 이미 "stay>=30h (hospital stay, rule R2)"이고, 6B는 'another starting point'입니다.
   - 5라운드에서 수용된 판정의 companion note가 Detail을 'another selection'으로 하라고 했습니다. 그러나 rev07에서 판정 없이 지금 값이 채워졌습니다.
4. **AUROC_records `R82 | mort24 | Recurrent network`에서 0.875를 뺍니다(G2).**
   - 본문 L512-519는 GRU-D를 두고 "Our fine-tuned version ... 0.877 to 0.876 ... F1 0.53 ... as reported in Table 3"라고 씁니다.
   - 반면 표 3(GRU-D 구현 비교)의 GRU-D (optimized)와 표 2의 GRU-D는 0.875(F1 0.510)입니다. 인쇄 정밀도에서 실제로 다른 값이므로(R16) 상충이고, 5라운드 RIMD_GRU 0.869와 같은 처리입니다.
   - 주의: 0.877과 0.53은 RIMD_LSTM_CB의 AUROC, RIMD_GRU_CB의 F1과 같습니다. 그래서 저자가 자기 모델을 잘못 적은 것으로 읽을 수도 있습니다. 그렇게 읽으면 0.875를 유지합니다.
   - 어느 쪽이든 최대 0.877과 첫 값 0.852는 변하지 않습니다.

## 애매한 값 (규칙 결정 필요)
1. **R80 Cohort rules: 'Required measurements' → 'No cohort rule stated'?**
   - 보고서는 포함·제외 기준을 밝히지 않습니다. Bardak and Tan(2021a)을 따라 MIMIC-Extract로 "time series data and clinical notes"를 추출했다고만 씁니다(EHM066 L596-598, L687-690).
   - 지금 값('Time-series and clinical notes available')은 모든 표본에 두 자료가 있다는 데서 추론한 것입니다.
   - 결정할 것: 인용 파이프라인으로 추출만 밝힌 경우, 자료 존재를 선택 규칙으로 볼지. R107과 R48은 두 자료가 모두 있어야 한다고 선택 단계를 명시합니다. 이 질문은 D23(명시 수준)과는 다른 열의 문제입니다.

## 참고 (제안하지 않음, 이번 묶음 밖)
- **같은 벤치마크 제외(입원 중 여러 ICU 체류·전동 제외)를 쓰는 다른 과제:** OI-232에 따르면 R101-T01, R120-T01, R140-T01도 이 제외를 씁니다. 그런데 6A는 아직 'Still in the ICU and alive'입니다. 해당 묶음을 대조할 때 G13/OI-667로 다시 확인해야 합니다.
- **R65:** 표 1의 ICU 사망과 병원 사망 열 제목이 서로 바뀐 것으로 보입니다. 영향을 받는 셀은 없습니다.
- **R78:** 방법(L117-123)은 결측을 채웠다고 쓰고, 결과(L174)는 결측 표본을 지웠다고 씁니다. 코딩된 범주와 모순되지는 않습니다.

## 문제 없는 연구
R59, R60, R62, R63, R64, R65, R67, R68, R69, R70, R74, R75, R76, R77, R78, R81은 문제가 없습니다. 특히 확인한 항목은 다음과 같습니다.
- AUROC 표·그림·본문 일치와 G2: R62 본문 수치, R63 차이값, R68 범례, R74 차이 1.86%/1.07%, R84 스태킹 0.853
- 결측 처리:
  - R59 앞값 채움 + 고정값
  - R66 최근접값 → Another method
  - R67 KNN → 학습형
  - R68 LOCF + 평균
  - R75 보간 + 평균
  - R80 fancyimpute → Another method
- 학습 자료 밖 적합: R84 전체 자료 평균 → 'A step fitted beyond the training data'
- 학습 자료로만 적합: R69, R76 'Every step training-only'
- 사망 장소와 사망 창: R59 ICU 사망 3/6/12 h, R69 168 h 원내, R76 8760/720/168/2160, R64·R63·R74 Sources disagree(G20/R8)
- 임상 점수와 'Other' 행 없음(G17): R66 DT·점수, R84 스태킹

VERDICT: ISSUES_FOUND
