# Additional File 1 검수 라운드 17 — Claude 검수 (rev18_v5.91)

## 확인한 범위
- 대상 워크북: `revisions/rev18_v5.91/Additional_File_1_rev18.xlsx`. 제안의 current는 모두 이 워크북에서 직접 읽었습니다.
- (가) rev18에서 바뀐 3셀(R96-T04: 6B, 6B 세부, 6C 세부)을 원문과 대조했습니다.
- (나) 무작위 10편(R5, R16, R20, R46, R50, R79, R135, R151, R167, R168)의 Studies, Tasks, Reporting, AUROC_records 셀을 모두 원문과 처음부터 대조했습니다.
  - 작업은 2편씩 5갈래로 나누어 병렬로 진행했습니다.
  - CODING_RULES.md와 D01–D17은 확정된 것으로 보고 그대로 적용했습니다.
  - open_items.json에서 kept/resolved인 항목과 rounds/*/integration.md의 판정은 다시 제기하지 않았습니다.

## (가) rev18 변경 3셀: 원문과 일치
- **6B 'Once, a set time after ICU admission':** 맞습니다.
  - 근거: EHM087 L520 "We conduct the prediction based on the first 48 h of an ICU stay", L1202-1206 "observation window length is 8/16/24/36/40 h".
  - 관찰 창은 ICU 체류 시작부터 셉니다. 같은 연구의 T02/T03/T05/T06과 기준이 같습니다.
- **6B 세부 'at 13–47 h (not 24 h)':** 맞습니다. 본문의 36 h와 그림 4의 32 h가 모두 이 구간에 들어갑니다.
- **6C 세부 'another length':** 맞습니다. 길이는 명시되어 있고 12/24/48 h가 아닙니다.
- **시간 칸:** First prediction과 History는 G2에 따라 빈칸이며, 이것도 맞습니다.
- **Reporting:** R96-T04의 B·C가 'Stated'로 되어 있어 위 셀들과 일관됩니다.

## (나) 무작위 10편 전수 대조
- R16, R20, R46, R50, R79, R135, R151, R167, R168: 오류가 없습니다.
  - 코호트 수, 코호트 규칙, 자료 형태, 결측 처리, 척도화, 계열, 검증, 보정, AUPRC와 사망률, 6A–6E, 과제 AUROC, AUROC_records 값을 모두 원문(표·본문·그림)과 대조했습니다.
- R5: Studies, Tasks(T01–T09), Reporting 셀은 원문과 일치합니다(EHM214 L150-320, Table A.2). 다만 AUROC_records에 R5 행이 하나도 없습니다(아래 오류).

## 오류(수정 제안) — 6건, 모두 R5 AUROC_records 누락 행
- **무엇이 누락되었나:** OI-173은 rev14에서 resolved로 처리되었습니다.
  - 결정 내용은 "R5 SVM 6행 추가"였습니다(round12 integration.md L8-9, `rounds/round12/accepted_auroc_records.json`).
  - 그러나 rev10부터 rev18까지 어느 워크북에도 Study # R5 행이 없습니다.
  - 이미 정한 결정을 다시 제기하는 것이 아닙니다. 정한 변경이 반영되지 않은 오류입니다.
- **근거 규칙:** G17에 따라 단일 시점·모니터링 과제의 수치 AUROC는 모두 AUROC_records에 들어가야 합니다.
- **제안 값:** Table A.2(EHM214 L475-523)와 본문의 best 값(L286-287, G16)으로 다시 확인했습니다. 각 행의 최댓값은 Tasks의 'Largest AUROC of the task'와 같습니다.

| 키 | 과제 | 설정 | AUROC 목록 | 최대 |
|---|---|---|---|---|
| R5 / 1y | R5-T01; R5-T03 | Single-time-point | 0.692; 0.776; 0.755; 0.784; 0.813 | 0.813 |
| R5 / 1y | R5-T02 | Monitoring-oriented | 0.681; 0.715; 0.662; 0.743; 0.76; 0.722; 0.77 | 0.77 |
| R5 / 30d | R5-T04; R5-T06 | Single-time-point | 0.683; 0.745; 0.783; 0.813; 0.818 | 0.818 |
| R5 / 30d | R5-T05 | Monitoring-oriented | 0.695; 0.759; 0.665; 0.761; 0.796; 0.75; 0.8 | 0.8 |
| R5 / IHM | R5-T07; R5-T09 | Single-time-point | 0.771; 0.901; 0.944; 0.944; 0.961 | 0.961 |
| R5 / IHM | R5-T08 | Monitoring-oriented | 0.728; 0.838; 0.791; 0.84; 0.854; 0.798 | 0.854 |

- **영향:** 행을 넣으면 AUROC_pairs와 그림 7B/S4를 다시 계산해야 합니다(SVM 계열 행 수 37 → 43).
- **같은 유형의 누락 점검:** round12에서 함께 반영된 것으로 기록된 R29 순환망 0.8505 행 추가와 R23 LR 행 삭제는 rev18에 실제로 반영되어 있습니다. 누락은 R5 6행뿐입니다.

## 애매한 값
- 없음.

## 저자 결정 대기 항목 (문제로 세지 않음, 언급만)
- **R5 6A 세부(OI-230):** 6A 세부 범주 공백 문제로, D18 그룹 대기입니다.
- **연도:** 10편 중 D10 연도 목록(OI-764, OI-770)에 든 연구는 없습니다.
- **나머지 9편:** D18–D30 대기 항목이 없습니다.

VERDICT: ISSUES_FOUND
