# 23라운드 검수 (Claude) — 두 번째 전수 대조 2묶음

기준 워크북: `revisions/rev24_v5.97/Additional_File_1_rev24.xlsx`. 제안 20개(오류 17, 애매 3)는 `claude_proposals.json`에 있고, 모든 current 값은 rev24 셀과 스크립트로 대조해 일치함을 확인했습니다. 제안 값은 워크북에 이미 있는 범주만 씁니다.

## 확인한 범위
- **미결 항목(할 일 1):** open 135개는 모두 저자 결정(D18–D30)이나 규칙 결정을 기다리는 항목이라 제기하지 않았습니다.
- **(가) rev24 변경 28셀:** 모두 원문, 그리고 22라운드 accepted_changes.json·accepted_auroc_records.json과 일치합니다.
  - R2-T01/T02: 6A 'Another rule'과 사망 창 720
  - R9: 'finer than 1 h', 값 변환 'Stated'
  - R25-T01: 6B, Detail, First prediction 빈칸
  - R27: 비교 'no', CI 'Does not apply'
  - R8-T01·R27-T01: 적합 'Not stated'
  - AUROC 기록: R2 SAPSII a(EHM210 L51, L62, L64), R12 LR 0.897와 트리 행 삭제, R17 표 2 9개 값(EHM205 L434-483), R22 그림 3A
  - 파생 열(AUROC used, First-listed, 과제 최대 AUROC)도 맞습니다.
- **(나) 20편 전수 대조:** R28, R29, R30, R31, R36, R37, R38, R40, R42, R43, R44, R45, R47, R49, R52, R53, R55, R56, R57, R58.
  - 범위: Studies, Tasks, Reporting, AUROC_records의 모든 셀을 원문 텍스트와 대조했습니다.
  - PDF로 직접 확인한 그림: R31 그림 3, R43 그림 2, R44 그림 3A/3B, R45 그림 3, R53 표.

## 오류 (수정 제안)
1. **R45: 그림 3 범례에 정확한 AUROC가 인쇄되어 있음 (viton2020heatmaps.pdf p.4, 직접 렌더링해 확인).**
   - 범례: "CNN_channel, AUC=0.8207", "LSTM, AUC=0.8400". 본문의 "AUC-ROC≈0.82"(EHM032 L360-362)는 0.8207을 반올림한 값이라 G2 상충이 아닙니다(R16).
   - D17은 "정확한 숫자는 어디에도 없다"는 전제로 근사값만 뺐으므로, 범례 값은 D17의 판정 대상이 아닙니다. 수치가 인쇄된 그림 AUROC이므로 R23에 따라 씁니다.
   - 제안:
     - 과제와 연구의 최대 AUROC: 빈칸 → 0.84
     - J: 'None of these' → 'AUROC for the task'
     - 모델 비교: 'yes', 단계 '1. Compared two or more models'
     - Reporting G CI: 'Does not apply' → 'Not stated'
     - AUROC_records 새 행 2개: Convolutional network 0.8207, Recurrent network 0.84
   - 주의: LSTM은 본문에서 "reportedly achieved a high accuracy ... [36]"이라고 소개됩니다. 그러나 이 연구의 같은 시험 자료에서 ROC 곡선이 함께 그려졌으므로 R32에 따라 셉니다. 통합자가 R27(옮겨 온 값)로 읽으면 LSTM 행을 빼고 비교 'no', 최대 0.8207이 됩니다.
2. **R43: 모델 비교 'yes'는 R23과 맞지 않음.**
   - 그림 2(tang2020semi.pdf p.7)는 수치 없는 선 그래프뿐이고, 본문의 '80%'는 D17로 제외되었습니다.
   - R23(7라운드): 수치가 인쇄되지 않은 그림은 모델 비교의 근거가 아닙니다. R130과 R182도 같은 이유로 'no'입니다.
   - 3라운드에 엄격한 G4 해석을 언급만 했고(R23 이전), 그 뒤 다시 판정하지 않았습니다.
   - 제안: Studies 비교 'no', 단계 'No model comparison', Reporting R43-T01–T05 G CI 'Does not apply'.
3. **R42-T01 Value availability (coded): 'only values available at the prediction time' → 'uses later or record-end information'.**
   - 입력은 사망한 입원을 포함한 각 방문의 진단 코드(퇴원 진단)입니다(EHM030 L474-476, L488).
   - 3라운드는 바로 이 코딩('uses later or record-end')을 근거로 Reporting F를 'Stated'로 수용했습니다. 그런데 rev05에서 판정 없이 값이 뒤집혔습니다(rev05 changes_vs_previous.csv).
4. **R31 Cohort restrictions as reported: 'length-of-stay>7 days' 누락.**
   - 근거: "4, 590 adult patients with length-of-stay longer than 7 days" (EHM017 L576-578).
   - R29의 같은 누락은 7라운드에 수용되어 12라운드에 반영되었습니다.
   - Cohort rules는 'Another rule only'를 유지합니다. 체류가 ICU 체류로 정의되지 않았기 때문입니다(R2/R7).

## 애매한 값 (규칙 결정 필요)
1. **R36 표 3 구조화 자료 GRU AUROC (EHM023 L548-565, L583-590, L652-709).**
   - 값: All 0.92, CBC 0.5, PT 0.5, UCE 0.57, ABG 0.62, BP 0.5, IND 0.88, PF 0.62, PV 0.5.
   - 같은 사망 레이블을 시험 자료에서 평가한 값이라 G16/G17로는 들어가야 할 것처럼 보입니다.
   - 그러나 저자가 이렇게 밝혔습니다: "structured inputs contain measurements after the onset of patient outcomes ... not to compare model performance".
   - 결정할 것: 예측 시점 이후 자료를 쓴, 표현 학습용 평가를 과제 AUROC로 셀지. 세면 Recurrent 행이 새로 생기고 최대 AUROC가 0.78 → 0.92가 됩니다.
2. **R40 LR AUROC 0.865의 성격 (G2).**
   - 표 1은 LR test 0.865, external 0.741입니다(학습 0.872).
   - 본문(EHM028 L276-279)은 "training AUC = 0.865, testing AUC = 0.741"입니다.
   - 같은 값을 시험 AUC와 학습 AUC로 다르게 적었으므로, R24(학습 AUC 제외)와 G2에 따라 '0.741'만 남길지 결정해야 합니다. 최대 AUROC(0.899)는 변하지 않습니다.

## 참고 (제안하지 않음)
- **R53:** 한 과제가 MIMIC-III(2시간 간격, L896)와 PhysioNet 2012(1시간, L910)를 함께 씁니다. 격자 'every 2 h or longer'는 첫 자료원을 따른 것이고, 이런 경우를 다루는 규칙이 없습니다.
- **R53 Preprocessing fit:** 현재 값 'At least one step training-only'는 정규화만 학습 자료로 명시된 것과 맞으므로 유지합니다.
- **R49 'A minimum ICU stay':** "LOS ... between 12 hours and 10 days"(L323-326)는 3라운드부터 유지된 코딩이라 다시 제기하지 않았습니다.
- **End_anchored 시트(검수 범위 밖):** R28-T02와 R44-T02의 Note에 'At selected prediction times only'라는 옛 문구가 남아 있습니다. 코딩 값('Only the record placed before the end')은 맞습니다.

## 문제 없는 연구
R28, R29, R30, R37, R38, R44, R47, R49, R52, R53, R55, R56, R57, R58은 문제가 없습니다. 특히 확인한 항목은 다음과 같습니다.
- AUROC 표·그림 값의 일치와 G2 상충
- 결측 처리: R47 역방향 채움 = Another method, R55 앞값 채움과 고정값
- 학습 자료 한정 적합
- 사망 장소와 사망 창: R44 2160 h, R58 48 h 어느 장소든
- 앞 라운드 수용값 반영 여부

VERDICT: ISSUES_FOUND
