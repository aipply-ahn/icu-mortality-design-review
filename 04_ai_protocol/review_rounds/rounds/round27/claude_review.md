# 27라운드 검수 (Claude) — rev28 두 번째 전수 대조 6묶음

## 확인한 범위
- (가) rev28에서 바뀐 8셀(`target_changed_cells.json`)
  - 8셀 모두 rev28 값이 After와 같고, 원문과도 맞습니다.
    - R120: 단일 체류 기록 유지(EHM117 L73-75).
    - R110: 0.8953(EHM105 L804, L828).
    - R128-T01: J 'AUROC 보고'. 초록 0.87과 결과 0.95의 G2 상충은 EHM102 L67, L448에서 확인했습니다.
    - R136: CDSL은 사망 분석에만 쓰였습니다(EHM130 L578-579).
    - R115: 상태공간 셀(표 S7·S17).
- (나) 20편: R137, R138, R139, R140, R142, R144, R145, R146, R147, R148, R152, R153, R154, R155, R156, R159, R160, R161, R162, R163
  - Studies, Tasks, Reporting, AUROC_records의 모든 셀을 원문과 처음부터 대조했습니다(병렬 5묶음).
  - 연구마다 앞 라운드에서 수용한 값(rounds/*/adjudicated_*.json, accepted_*.json)이 rev28에 반영되었는지 확인했습니다. 빠진 값은 없습니다.
  - 그림·표 이미지는 PDF를 렌더링해 확인했습니다.
    - R137 p8(그림 2 신뢰도 도표)
    - R140 p9(표 2)
    - R144 p11(그림 6, 숫자 없음)
    - R145 p8–9(그림 2·3)와 보충 docx 표 S2–S4·S7·S8
    - R148 p7(그림 1, 숫자 없음)
    - R153 p8(그림 5, 손실 곡선뿐)
    - R155 p4(그림 1·2)
    - R160 p13(표 10)
- OI-779(R140-T01)
  - 보고서가 다중 ICU 입원·ICU 내 전실 제외를 직접 씁니다. 그래서 수정을 제안합니다(아래).
  - 이번 묶음의 R144와 R146은 벤치마크(Harutyunyan 등)를 인용만 하고 이 제외를 직접 밝히지 않습니다. R94 선례대로 6A를 유지합니다.
- 미결 항목(1번 할 일)
  - 이번 묶음 연구의 open 항목은 R142(D25), R145 사망 장소(OI-776, 규칙 결정 대기), R155 연도(OI-764, D10), R140(OI-779)입니다.
  - OI-779는 아래와 같이 제안했습니다. 나머지는 저자·규칙 결정 대기라 제안하지 않습니다.
  - 그 밖의 open 항목도 모두 D18–D31 대기이거나, 통합자의 규칙 결정 대기로 보류된 상태입니다. 새 원문 근거는 없습니다.

## 오류 (수정 제안, 8셀)
1. **R140-T01 6A, OI-779 / G13·OI-667**
   - 근거: EHM134 L350-353 "Cases with multiple ICU admissions or transfers within the ICU are excluded ..."
   - 48시간 예측 시점 뒤에 다른 ICU 체류나 전실이 이어지는지 알아야 적용할 수 있는 규칙입니다.
   - 처리는 R91, R101, R106, R120, R124와 같습니다.
   - 6A: 'Still in the ICU and alive at the prediction time' → 'Chosen by what happened after that time'
   - 6A 세부: 'minimum ICU stay as long as the history' → 'another selection based on later events'
   - Reporting A는 이미 '밝힘'입니다.
2. **R140 Studies 'Cohort restrictions as reported'**
   - 원문에 있는 제외 규칙이 빠져 있어 'no multiple ICU admissions/transfers'를 추가합니다. R120 'singlestayrecords' 추가와 같은 처리입니다.
   - Cohort rules는 그대로입니다(R1/R14, OI-232).
3. **R145: D15=A(확정) 미적용 — 퇴실 기준 평가를 별도 끝 기준 과제로**
   - R145는 동적 24시간 사망 과제를 두 가지로 따로 보고합니다.
     - 보충 표 S2·S3: 'Time from Start (hours)' 0–16과 'Time, End (hours)' −16..0
     - 그림 2: 오른쪽 패널 'Time to ICU discharge'
     - 본문: "By the time of ICU discharge, the AUROC ... reached 98.9"(EHM142 L716-722)
   - R44-T02, R28-T02와 같은 구조입니다.
   - 8라운드에서는 0.99 값만 확인했고(D15 이전), 그 뒤로 이 분할을 제기한 라운드는 없습니다.
   - 제안(구조 변경):
     - (a) Tasks/Reporting/End_anchored에 R145-T07 'dynamic24_discharge' 행을 새로 만듭니다(R44-T02 형식).
       - 설계 끝 기준
       - 6A '이후 사건 선택' / 'time counted back from the end'
       - 6B 'Once, with a set gap before the end' / 'at several times before the end'
       - 6E 'Only the record placed before the end'
       - 최대 0.99
     - (b) Studies 'End-anchored prediction tasks' 0 → 1. 연구 최대 AUROC는 0.99 그대로입니다.
     - (c) R145-T01 과제 최대 AUROC 0.99 → 0.944(MIMIC-IV 16시간, TBAL·LSTM).
     - (d) AUROC_records 'R145 | dynamic24 | Recurrent network'에서 퇴실 기준 값 20개를 빼서 28개만 남깁니다.
     - (e) 'R145 | dynamic24_discharge | Recurrent network'를 새 행(Monitoring-oriented)으로 만들고 그 20개를 넣습니다.

## 애매한 값
- 없음.

## 참고 (제안하지 않음)
- **R155**: 본문 사이에 수치 불일치가 있지만 바뀌는 셀은 없습니다.
  - F1 순서: 초록 0.93/0.92/0.83, 표 5 0.92/0.95/0.96
  - 사망자 수: 본문 5,126, 표 1 5,127
- **R160**: 마지막 방문을 목표로 쓰는 것은 OI-781('가장 최근 체류' 유지가 G13인지)과 비슷한 질문입니다. 이 규칙 결정을 기다립니다.
- **R161**: ICU 기간을 모르는 12명 제외(L370)만으로는 G13을 적용하지 않았습니다.
- **R162**: 보충 표 S7(gap 분석)은 텍스트가 없어 대조하지 못했습니다.

## 문제 없는 연구와 중점 확인 사항
R137, R138, R139, R142, R144, R146, R147, R148, R152, R153, R154, R155, R156, R159, R160, R161, R162, R163은 문제가 없습니다.
- **AUROC, G2**
  - 일치함: R137(최대 0.878), R138(표 1·2, 11과제), R139, R140, R144, R145(표 2·본문·S2–S4), R146, R147(표 I·II·본문), R148, R152(표 3·13·본문), R159(표 3–5), R161, R162(표 1), R163(S8).
  - R145 교차 DB 값은 변수 집합이 달라 G2 상충이 아닙니다.
  - AUROC가 없음: R153, R154, R155, R156, R160(그 결과 모델 비교 no, AUROC_records 행 없음).
- **결측 처리**
  - Another method: R138(최근접 채움), R139(역방향 채움, G8), R144(방법 없는 대치, R3), R145(최빈값), R161(최빈값).
  - Learned or multiple imputation: R156(모델 내부 학습), R163(MICE).
  - 0/1 flag: R140, R145, R146, R162.
- **학습 자료 밖 적합**
  - R138: 분할 전 IQR·중앙값 대치.
  - 학습 자료로만 적합: R148, R152, R159, R161, R162.
  - 일부만 학습 자료: R145, R163.
  - Not stated: R146, R147.
- **사망 장소·정의**
  - ICU 사망: R138, R154, R155.
  - 원내 사망: R137, R140, R144, R146, R147, R152, R153, R161, R162, R163.
  - G20: R148(라벨 상충).
  - 퇴원 후 사망: R156.
  - 장소 Not stated: R139, R159. R160은 OI-643–645에서 이미 판정했습니다.
- **G17**
  - Unclassified 과제(R137)와 임상 점수(R162 SOFA, R163 SAPS II)에는 행이 없습니다.
  - 이름만 있는 모델(R140 Autoformer 등)과 계열이 불명확한 모델(R147 MEDS)도 제외되어 있습니다.
- **결정 대기·이미 판정한 항목은 다시 제기하지 않음**: R142(D25), R145 사망 장소(OI-776), R155 연도(D10), R147·R152 명시 수준(D23), R162 창 분할(D11), R163 'adult'(D20).

VERDICT: ISSUES_FOUND
