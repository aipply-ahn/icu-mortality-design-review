# Additional File 1 검수 라운드 18 — Claude 검수 (rev19_v5.92)

## 확인한 범위
- 대상 워크북: `revisions/rev19_v5.92/Additional_File_1_rev19.xlsx`. 제안의 current는 모두 이 워크북에서 직접 읽었습니다.
- (가) rev19에서 바뀐 15셀(R5 과제 키 6셀, R5 SVM AUROC_records 9행)을 원문과 대조했습니다.
- (나) 무작위 10편(R32, R35, R51, R89, R108, R112, R113, R126, R169, R173)의 Studies, Tasks, Reporting, AUROC_records 셀을 모두 원문과 처음부터 대조했습니다.
  - 작업은 5갈래로 나누어 병렬로 진행했습니다(R5+R32 / R35+R51 / R89+R108+R112 / R113+R126 / R169+R173).
  - CODING_RULES.md와 D01–D17은 확정된 것으로 보고 그대로 적용했습니다.
  - open_items.json에서 kept/resolved인 항목과 rounds/*/integration.md의 판정은 다시 제기하지 않았습니다.

## (가) rev19 변경 15셀: 원문과 일치
- **과제 키 6셀:** EHM214가 밝힌 세 예측 방식과 맞습니다.
  - R5-T02/T05/T08은 '… sequence'이고, 12시간 단위의 시변 예측입니다(L253-256).
  - R5-T03/T06/T09는 '… whole stay'이고, 체류 전체 노트를 쓰는 후향 예측입니다.
- **SVM 9행:** Table A.2(EHM214 L475-523)와 본문의 best 값(G16)에 맞습니다.
  - 과제 ID, 설정(Single-time-point/Monitoring-oriented), 계열, 'Model AUROC records', 'AUROC used (largest)', 'First-listed AUROC'를 모두 확인했습니다.
  - 평균값은 R28에 따라 제외된 것이 맞습니다.
  - 각 행의 최댓값이 Tasks의 'Largest AUROC of the task'와 같습니다(T01–T09: 0.692, 0.77, 0.813, 0.683, 0.8, 0.818, 0.771, 0.854, 0.961).

## (나) 무작위 10편 전수 대조
- R32, R51, R89, R112, R113, R126, R169, R173: 오류가 없습니다.
  - 대조한 항목: 코호트 수와 규칙, 자료 형태, 결측 처리, 척도화, 계열, 검증, 보정, AUPRC와 사망률, 6A–6E, 과제 AUROC, AUROC_records, Reporting 상태.
- R35, R108: 각 1건씩 오류가 있습니다(아래).

## 오류(수정 제안) — 2건
1. **AUROC_records `R35 / ICU24 / Tree ensemble`, 'Model AUROC records'**
   - 제안: `0.842; 0.904; 0.882; 0.885` → `0.842; 0.904; 0.832; 0.882; 0.885`
   - 근거: Table 10(특징 선택 후 앙상블, PDF p.14 이미지)의 24 Hours RF AUC는 0.832입니다.
   - 2라운드에서 이 값을 넣기로 수용했습니다(`rounds/round02/accepted_auroc_records.json`).
     - 이때 빠지기로 한 것은 Table 16의 단일 결정나무 0.832뿐이었습니다(G6).
     - 그런데 rev04에서 반영할 때 같은 값인 RF-FS 0.832도 함께 빠졌습니다.
   - 따라서 다시 제기하는 것이 아니라, 정한 변경이 반영되지 않은 오류입니다.
   - 최대(0.904)와 첫 값(0.842)은 바뀌지 않습니다.
2. **Reporting R108-T01, 'G. AUROC reported (study)'**
   - 제안: `Not stated` → `Stated`
   - 근거: 그림 13의 표에 수치 AUC가 인쇄되어 있습니다(LR 0.926583, RF 0.998644, LSTM 0.991809; EHM103 L1065-1068).
   - Tasks에는 이미 다음 값이 들어 있습니다(6라운드 수용).
     - J 'AUROC for the task'
     - Largest AUROC 0.9986
   - 5라운드 규칙에 따르면 과제 AUROC가 있으면 'AUROC reported'는 자동으로 '명시'입니다.
   - rev19에서 과제 AUROC가 있는 247행 가운데 'Stated'가 아닌 행은 이 행뿐입니다.

## 애매한 값
- 없음.

## 저자 결정 대기 항목 (문제로 세지 않음, 언급만)
- **R5:** 6A 세부(OI-230)는 D18 대기입니다. D13, D05, D27도 R5를 언급하지만, 이번에 확인한 셀과는 관계가 없습니다.
- **R35:** Studies 'Largest AUROC'가 D29 그룹에 들어 있습니다. 다만 R35-T02 0.933은 상충이 아니어서 실제로는 영향이 없습니다.
- **R51:**
  - T01 6C('Everything since ICU admission')는 D27과 관련됩니다.
  - 'Specification: evaluation'은 D23/D30 기준과 관련됩니다.
- **R126, R169:** 'Cohort restrictions as reported'가 D20 대상입니다. 두 연구 모두 '≥18'을 숫자로 밝혀서, 현재의 'A lower age limit'은 어느 쪽으로 정해지든 유지됩니다.
- **R169:** 창과 기간 민감도 실행 결과를 과제나 AUROC 기록에 넣을지는 D21 대기입니다(OI-748/749).
- **R32:** D19와 D25에 선례로만 언급되며, R32 자체의 대기 항목은 없습니다.
- **R173:** CDSL은 D14에서, decompensation 삭제는 D01에서 이미 정해졌습니다.
- **연도:** R89 Year(2023→2022)는 D10과 함께 마지막에 반영합니다(OI-764/770).

VERDICT: ISSUES_FOUND
