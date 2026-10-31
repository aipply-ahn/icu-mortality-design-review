# 11라운드 검수: claude 검수자 (범위 축소 라운드)

## 확인한 범위
- **워크북:** `revisions/rev12_v5.85/Additional_File_1_rev12.xlsx`(Studies 183행, Tasks 329행, Reporting 329행, AUROC_records, End_anchored)를 openpyxl로 읽음.
- **(가) 변경 셀:** `target_changed_cells.json`의 rev11·rev12 변경 311셀을 연구별로 원문(`source_map.json`의 텍스트, 필요하면 `references/pdf/`의 PDF 그림)과 대조함. 집계는 G1 43, G2 30, G3 55, G4 67, G5 57, G6 61셀(R173 변경 셀 없음).
  - 변경값 자체가 원문과 어긋난 경우는 두 건으로, 모두 R161과 R163의 자유 서술 열 'Cohort restrictions as reported'임.
  - 변경 과정에서 불완전하게 남은 셀이 두 건 있음: R21 SVM 행에 표 6 값이 빠짐, R171 계열 수정이 반영되지 않음.
- **(나) 미결 항목:** `target_open_items.json` 94개를 모두 결정함. 원문을 근거로 한 수정 제안은 JSON에 적고 note에 OI id를 붙임. 현재 값을 유지하는 항목(39개)은 아래 각 묶음의 'keep' 줄에 근거와 함께 적음.
- **적용 규칙:** 표 S2 코드북, CODING_RULES.md의 G1–G23과 R1–R35, 저자 결정 D01–D17. 확정된 규칙과 결정은 다시 제안하지 않았고, 확정 결정이 워크북에 반영되지 않은 셀만 적음.
- **제안 검증:** 92건 모두 current를 스크립트로 rev12 셀과 대조했고, 불일치는 0건임. 범주형 제안 값은 모두 같은 열에 이미 있는 값임. 예외로 자유 서술 열('Cohort restrictions as reported')과 AUROC 수치 열은 범주 열이 아님.
  - 새 AUROC_records 셀은 current가 null임.
  - 행 삭제는 column '(row)', current 'row present', proposed '(delete row)'로 적음. 대상은 R23 LR 행과 R177 SVM 행임.
- **집계:** 제안 92건(error 57, ambiguous 35), keep 39건.

## 통합자 확인이 필요한 사항(요약)
- **이질 앙상블 범위(G6):** R21의 linear+logistic 앙상블, R177의 SVM-GLM과 DNN-XGB.
- **6A 세부 'time counted back from the end'의 빌드 보류:** 끝 기준 과제가 아닌 R21-T01(D13=A가 명시한 셀)과 R59-T01–T03(4라운드 수용값)에 적용하려면 이 보류를 풀어야 함.
- **'인용 파이프라인만 있으면 Specification: who is included = Partly':** R38, R55, R154. 같은 꼴: R147, R152, R165, R177.
- **OI-689:** '성인'만 밝힌 연구를 'A lower age limit'으로 코딩하는 규칙. R149, R171 및 G2에 나열한 연구들.
- **OI-670–675:** R99 표 5–7을 세 번째 Unclassified 과제로 두는 구조 변경.
- **G17 범위:** ablation과 민감도 변형(k값)을 AUROC_records에 넣을지. R164, R177, R179.
- **연도 수정:** R155 2025, R182 2025. D10의 재정렬과 함께 반영.
- **범위 밖 참고(제안하지 않음):**
  - R160-T01이 아직 Repeated prediction임. 8라운드 결정이 반영되었는지 확인해야 함.
  - R175 최대 코호트를 G3에 따라 합산해야 하는지.
  - R142 Databases의 MIMIC-III와 MIMIC-IV 충돌.
  - R7-T02와 R35-T03의 J(OI-728과 같은 처리).
  - OI-667 규칙을 R57, R84, R91, R106에 적용할지.
  - R35, R67에 OI-731과 같은 독해를 적용할지.

## 유지(keep) 항목 id 목록
OI-640, OI-641, OI-642, OI-643, OI-644, OI-645, OI-646, OI-647, OI-648, OI-649, OI-650, OI-651, OI-652, OI-654, OI-655, OI-657, OI-660, OI-661, OI-663, OI-665, OI-666, OI-669, OI-676, OI-680, OI-681, OI-682, OI-683, OI-684, OI-693, OI-695, OI-697, OI-698, OI-700, OI-715, OI-716, OI-717, OI-721, OI-724, OI-727. 각 항목의 근거와 줄 번호는 아래 묶음별 'keep' 줄에 있음.

## G1 (R1, R5, R11, R18, R21, R23, R29, R34, R37, R38, R48, R49, R51, R55, R59)

범위: rev11/rev12 변경 셀 43개(R5, R11, R18, R21, R29, R51) 원문 대조, 미결 항목 16개(OI-646–657, OI-686, OI-688, OI-724, OI-725). OI-689(R124/R126)와 OI-727(R123/R124)은 다른 묶음 담당. 제안 17건의 current는 rev12 셀과 스크립트로 대조해 모두 일치함.

### 변경 셀 대조 (모두 원문과 맞음)
- **R11-T02 끝 기준 → 단일 시점(Tasks 6A 세부·6B·6E, Reporting B·E, Studies 과제 수, End_anchored 행 삭제, AUROC_records 설정):** Cox 모델은 "trained ... on the complete history"이고 AUC 0.78은 전체 이력으로 한 번 계산됨(EHM003 L401-415). 4시간씩 거꾸로 지우는 분석은 참양성 67명의 경고시간 분석이며 AUROC가 없음(G15, R15). 맞음.
- **R21-T01 미분류 → 단일 시점(6B Not stated, 6E 한 기록, Reporting E, Studies 과제 수):** ICU 체류마다 "three latest SOFA scores"로 예측함(EHM202 L35-36). R15에 따라 끝 기준 아님. 맞음. 다만 AUROC_records는 아래 오류 1을 보십시오.
- **R18-T01–T04 시간 격자 '2시간 이상':** "Each 'day' is one of the consecutive 24 hour periods", 누적 모델은 "from that day and from all prior days"(EHM206 L257-261, L303-305). 1일 격자. 맞음.
- **R29 최소 ICU 체류 삭제:** "length of stay ≥10 days"는 ICU 체류로 정의되지 않음(EHM015 L160-161; R2/R7). 맞음.
- **R51 알고리즘 'Not stated' 삭제:** 비교 모델(LR, LSTM w/ attention, T-LSTM 등)은 모두 기술됨(EHM037 L553-575). 맞음.
- **R5-T01–T09 Reporting F 'When each value became available' → Stated:** "Specific notes were excluded if they occurred after the end of the day in which a patient died or was discharged"와 퇴원까지의 기록 사용(EHM214 L174-178, L245-250). G23에 해당함. 맞음.

### 오류 (수정 제안)
1. **R21 AUROC_records (rev11 추가 행이 불완전):** SVM 행이 표 4의 커널 3개만 담음. 표 6에는 같은 과제의 입력 변형 값이 있음(Poly SVM: SOFA+Zb 0.9076, SOFA+GI+Zb 0.9146; EHM202 L493-503). 그래서 과제·연구 최대 AUROC 0.9146과 행 최대값 0.9066이 어긋남. 다음을 제안함.
   - SVM 행: Model AUROC records에 0.9076과 0.9146을 더하고, AUROC used를 0.9146으로 바꿈.
   - Feedforward network 행 추가: ANN 0.8875; 0.9077; 0.9024.
   - Linear or logistic regression 행 추가: Linear 0.907; 0.9087; 0.9036, Logistic 0.907; 0.8855; 0.8645.
   - 회귀 두 모델의 앙상블(0.9113 등)은 G6의 이질 앙상블로 보아 넣지 않음. 동질 앙상블로 볼지는 통합자가 판단할 수 있음.
2. **R23 AUROC_records (OI-686):** 8라운드에서 수용한 결정(R27/R32)이 반영되지 않았음. Recurrent network 행은 "0.855; 0.852"에서 "0.852"로 바꾸고, AUROC used와 First-listed는 0.855에서 0.852로 바꿈. LR 행(0.848)은 삭제함. 이월 문구는 값이 뒤바뀌어 있음: [10]에서 옮겨 온 값은 LSTM 0.855와 LR 0.848이고, 0.852(TimeNet-48)는 이 연구가 평가한 값임(EHM025 L606-618).
3. **R21-T01 6A 세부 (OI-688):** "ICU stay longer than the prediction time"을 "time counted back from the end"로 바꿈. 확정된 저자 결정 D13=A의 결과 항목에 R21-T01이 명시되어 있음. 보고서도 예측 시점을 밝히지 않고 체류 끝의 마지막 SOFA 3개를 씀(L35-36, L432). 답 'Chosen by what happened after that time'은 그대로 둠.
4. **R59-T01–T03 6A (OI-725):** 'Another rule'를 'Chosen by what happened after that time'으로, 세부 'required measurements present'를 'time counted back from the end'로 바꿈. 4라운드에서 수용한 값임. 양성 예측 시점을 사건 시각에서 거꾸로 고르고("within T i from the event onset for positive instances", EHM197 L188-190), 사망은 "in-ICU death"(L161)임. S2의 6A 범주는 설계와 독립이므로, 설계가 미분류라는 이유로 빌드가 걸어 둔 보류 조건을 풀 것을 권고함.
5. **R38 'Specification: who is included' (OI-653):** Fully를 Partly specified로 바꿈. 포함 기준은 인쇄되지 않았고 "We followed [7]"만 있음(EHM026 L190-192). G21과 같은 취지임. R38은 Cohort rules가 'No cohort rule stated', 6A와 Reporting A가 'Not stated'라서 'Fully specified'와 내부적으로 맞지 않음. 'Selected experiment fully specified'는 이미 no.
6. **R55 'Specification: who is included' (OI-656):** Fully를 Partly specified로 바꿈. "a modified version of the preprocessing pipeline introduced in [9]"의 수정 내용과 포함 기준이 기술되지 않았음(EHM042 L187-193). 6A는 Not stated. 'Selected experiment fully specified'는 이미 no.

### 애매한 값
- 위 1의 회귀 앙상블 포함 여부(G6 범위), 4의 빌드 보류 해제, 5·6의 '인용 파이프라인만 있으면 Partly' 원칙을 워크북 전체에 적용할지(같은 꼴: Cohort rules 'No cohort rule stated'인데 'Fully specified'인 연구 R147, R152, R154, R165, R177은 이번 범위 밖이라 확인하지 않음).

### 유지 (keep, 닫기 권고)
- keep OI-646 (Reporting R1-T01, F. Missing-value handling, Not stated): "four entries were removed due to the presence of missing values"(EHM209 L126-127). 완전 사례 삭제는 코호트 규칙(Required measurements, G18)으로 이미 코딩됨. S2의 값 처리 범주(carry-forward, mean, …, explicitly none)에 해당하지 않음. Tasks E도 Not stated로 유지함.
- keep OI-647 (Tasks R1-T01, 6D. What counts as death, Not stated): 라벨 정의는 "death  The occurrence of death"(EHM209 L172)뿐임. S2 사건 범위 규칙은 "From the outcome definition only"이고, "ICU mortality prediction"(L98)과 "prediction of death in intensive care units"(L681)는 연구 목적이지 라벨 이름이 아님(R30은 라벨 이름에만 적용).
- keep OI-648 (Tasks R1-T01, 6D. Detail, 빈칸): OI-647과 같은 근거.
- keep OI-649 (Tasks R1-T01, Place of death counted, Not stated): OI-647과 같은 근거.
- keep OI-650 (Reporting R1-T01, D. What counts as death, Not stated): OI-647과 같은 근거.
- keep OI-651 (Studies R37, Largest cohort, 33678): "We use the cohort of 33,678 unique patients."(EHM024 L364-365). 이 연구가 사용했다고 밝힌, 인쇄된 가장 큰 분석 코호트임(G3). 과제별 수는 저장본에 없는 부록에만 있음(L370-372).
- keep OI-652 (Studies R37, Largest cohort unit, patients): OI-651과 같음("unique patients").
- keep OI-654 (Studies R49, Specification: evaluation, Partly specified): "we split the data based on class distribution with 70%/10%/20% ratio"(EHM198 L339-341). 분할 단위(환자인지 입원인지)를 밝히지 않음. 'Selected experiment fully specified'는 input processing이 Partly라 어느 쪽이든 no.
- keep OI-655 (Studies R48, Specification: who is included, Fully specified): "patients without any records of required temporal signals and clinical notes were removed"(EHM035 L620-622). 기록이 전혀 없는 환자를 뺀다는 기준이 명시되어 있고 시간 창 문제는 생기지 않음. 나이와 입원 1일 기준도 명시됨(L618-620). 결과 수 39,429(L622).
- keep OI-657 (Studies R59, Alarm use simulated, no): 그림 4는 "An illustrative example of the prediction of the models"임(EHM197 L327-328). 환자 한 명의 점수선을 예로 든 것이고 평가 자료에서 경보를 모의한 것이 아님. 경보 부담과 경고시간도 보고하지 않음.
- keep OI-724 (Tasks R34-T01, 6A. Detail, ICU stay longer than the prediction time): "Exclude ... LOS < 48"(EHM021 L210-211), 48시간까지 매시간 예측. 이 세부는 'Chosen by what happened after that time' 아래의 기존 값이고 원문과 맞음. 범주 공백은 없음(10라운드 claude 권고와 같음).

## G2 (R60–R152 중 34편, OI-689, OI-727)

### (가) rev11·rev12 변경 셀 대조: 30셀, 모두 원문과 일치
- R149 비교 5단계와 Reporting G CI Stated: 표 4에 사망 과제의 쌍 차이 ΔAUROC [95% CI]가 있음(paired bootstrap, 1000회). 0.007 [0.001–0.014] 등(EHM147 L1189-1230).
- R60-T01 6A 세부 'another selection based on later events'와 Reporting F 사용 시점 Stated: 입력이 퇴원 전 48시간 기준임("48 hours before discharge", EHM046 L281-283, L349-351, L427-428).
- R70-T01–T08 사망 장소 Cause-specific death: 질환별 사망을 경쟁 위험으로 둠("died of septicemia ...", EHM057 L711-726).
- R78-T01 사망 장소 Sources disagree: "survival probability during ICU hospitalization"(L53, L120)과 "during the entire hospitalization period"(L129)가 함께 있음(ETM065).
- Reporting F 사용 시점 Stated(G23, 이후 정보 사용을 밝힘):
  - R75-T01–T04, R143-T01: 끝 기준 배치("last 24-hour before patient's discharge", ETM140 L419).
  - R79-T01: DRG 코드(EHM194 L298-300).
  - R81-T01: 병원·ICU 재원기간 특징(EHM067 L649-652).
  - R108-T01: los 특징(EHM103 L689).
  - R117-T01: 재원 전체 활력 요약과 ICU·병원 재원기간(ETM106 L184-197, 카자흐어).
  - R132-T01/T02: 퇴원 요약 노트(EHM126 L17-20).
  - R152-T01: length of stay 특징(ETM150 L264).
- R100-T01 학습 자료 적합 Not stated / 'At least one step training-only': 분위 변환만 학습 자료에 적합했다고 밝힘(EHM167 L141-144). 결측 채움과 one-hot은 밝히지 않음.
- R148-T01 학습 자료 적합 Stated / 'Every step training-only': 유일한 처리가 학습 분할 중앙값 대치임("computed on the training partition only", ETM146 L280).
- R139-T01 Reporting B Stated: "first 24 hours of admission"(EHM136 L16, L48)이고 6B는 24시간임.

### 오류 (수정 제안)
- **R148-T01 Reporting 'F. When each value became available' Not stated → Stated, 'Value availability (coded)' → 'Stated: uses later or record-end information'.** 예측변수에 length of stay가 들어 있음(ETM146 L276-280). R152, R108, R81, R117과 같은 코딩임.
- **R124-T01 6A Not stated → 'Chosen by what happened after that time', 세부 'another selection based on later events', Reporting A → Stated.** 100일을 넘는 입원을 제외함(총 재원기간, G13에 명시된 사례). 다중 ICU 입원이나 전동도 제외함(EHM121 L831-833, L882-886).
- **OI-685 AUROC_records(D01로 유지한 decompensation 과제), 새 행 9개(Monitoring-oriented).**
  - R88 DEC24: Recurrent '0.8456; 0.8959; 0.941', Hybrid '0.9661; 0.8934', Convolutional '0.8502'. MultiModal-1DCNN 0.9070은 "results come from related papers"라서 R27/R32에 따라 제외함(EHM074 L290-348).
  - R94 DEC24: LR '0.87', SVM '0.873', Tree '0.879; 0.882', Recurrent '0.895; 0.9', Attention '0.895; 0.908', Hybrid '0.894; 0.913; 0.896; 0.891'(EHM085 표 II–IV).
  - 계열 대응은 같은 연구의 IHM48 행을 그대로 따름.
- **OI-728: R83-T02와 R114-T01의 J를 'Calibration'에서 'AUROC for the task; Calibration'으로.** 두 과제 모두 AUROC 수치는 인쇄되어 있음. G2는 상충하는 최대값만 비우는 규칙이고, AUROC를 보고했다는 사실까지 지우지는 않음. R7-T02와 R35-T03(J 'None of these')은 다른 묶음에서 같은 처리가 필요함.

### 애매 (규칙 결정 필요, 원문 기준 권고 포함)
- **OI-639 R148 Specification: evaluation, Sources disagree → Partly specified.** in-distribution 평가 자료가 무엇인지 밝히지 않았을 뿐, 서로 충돌하는 두 진술은 없음(ETM146 L296-300, L316-341).
- **OI-658/659 R60-T01 6C → 'Several lengths combined', 6C 세부 '48 h' → 빈칸.** 48시간 시계열에 길이가 정해지지 않은 노트 이력(만성 환자는 입원 이후와 의무기록 시작부터)이 결합됨(EHM046 L418-430). R33, R52, R78, R113과 같은 선례임.
- **OI-662 R69 input processing, Fully → Partly specified.** 측정값의 결측 처리를 밝히지 않음(ETM056 L122-126). R90은 0/1 약물 존재 지표만 쓰므로 바꾸지 않음. R27, R31, R164는 다른 묶음에서 점검해야 함.
- **OI-664 R74 결측 채움에 'Another method' 추가.** KNN 대치는 모형을 학습하지 않는 단일 대치임(EHM060 L563-565). R34 유추. OI-234(R66)에도 같은 답이 적용됨.
- **OI-667/668 R89-T01 6A → 'Chosen by what happened after that time' / 'another selection based on later events'.** 다중 ICU 체류·전동 제외와 ICU 재원기간을 모르는 체류 제외(EHM076 L235-243)는 예측 시점 이후 정보임(G13). 같은 규칙을 R124(위 오류 항목), R57, R84, R91, R106에 적용해야 함. R123은 원문(EHM120)에 이 제외가 없어 바꾸지 않음.
- **OI-670–675 R99 표 5–7을 세 번째 Unclassified 과제로 둠(구조).** 미분류 과제 2→3, 모델 비교 yes, 1단계, 최대 AUROC 0.877→0.902, 계열 'Deep learning; Regression', R99-T01/T02 Reporting G CI는 'Does not apply' → 'Not stated'. 근거: 두 표 입력(ChartEvents, LabEvents)과 클래스 비율이 다른 사망 평가이고 시간 창이 없어 h24/h48에 배정할 수 없음. 비교 모델은 저자가 다시 돌렸음(EHM094 L1978-2183). 새 Tasks/Reporting 행이 필요하고, AUROC_records는 G17에 따라 만들지 않음. 기각하면 OI-674/675는 유지.
- **OI-677/678 R114 최대 코호트 빈칸 → 200859, 'ICU stays'.** 표 1이 분석 코호트 규모를 "200,859 stays"로 밝힘. 40,000은 실행 시간 실험의 값임(EHM112 L461-470, L767-768). R133/R179 선례(OI-038).
- **OI-679 R120 Specification: task, Sources disagree → Fully specified.** 과제를 서술한 문장이 하나뿐이고 Reporting A–D가 Stated임. 실제 충돌(80/20 분할 대 5겹 CV)은 evaluation 쪽에 이미 반영되어 있음(EHM117 L204-209, L238-240).
- **OI-689 '성인'만 밝힌 연구도 'A lower age limit'으로 코딩하자는 규칙 권고.** 이 묶음에서는 R149만 해당함: 'Another rule only' → 'A lower age limit'("Adult ICU stays were retained", EHM147 L871, L882).
  - 현재 같은 경우에 LAL로 코딩된 연구: R20, R116, R124, R163, R169, R174, R179.
  - LAL이 빠진 연구: R6, R8, R9, R11, R14, R15, R31, R34, R36, R43, R45, R58, R76, R92, R104, R111, R171. 규칙이 채택되면 원문을 확인한 뒤 반영해야 함.
- **OI-726 R96-T04 6B → 'Once, a set time after ICU admission', 세부 'at 13–47 h (not 24 h)', 6C 세부 'length not stated' → 'another length'.** 36시간(본문 L1205)과 32시간(그림 4)이 같은 구간에 들어가므로 범주 값은 상충하지 않음. 시각 숫자 열(First prediction, History)은 G2에 따라 빈칸으로 둠.

### keep (현재 값 유지, 항목 종결)
- keep OI-660 (R60-T01, History (h), 48): 시계열 창 "48 hours before discharge"(EHM046 L349-351)가 유일하게 인쇄된 길이임. 'Several lengths combined' 선례도 숫자 하나를 유지함(R33, R78, R113).
- keep OI-661 (R60-T01, Reporting C, Stated): 이력 구성이 명시되어 있음(L281-286, L427-430).
- keep OI-663 (R70, Calibration reported, no): "the achieved survival curves ... are closer to the real survival curves"(EHM057 L816-818). 'real' 곡선을 어떻게 만들었는지(관측 사망빈도인지) 밝히지 않았고, 개인 예측위험과 관측 빈도를 비교한 것도 아님(G10).
- keep OI-665 (R90, Largest cohort, 30000): "50 hospitals were randomly selected ..., then 600 patients were randomly selected from each hospital"(ETM079 L151-152). 인쇄된 병원별 수 50개를 정확히 합한 값이라 분할 합산(G3)과 같고 근사가 아님.
- keep OI-666 (R90, Largest cohort unit, patients): 같은 문장의 "600 patients".
- keep OI-669 (R97, Specification: evaluation, Partly specified): 층화 무작위 70/10/20 분할(EHM088 L328-331)과 환자 단위(L356-359)는 밝혔으나, 15회 반복에서 다시 분할했는지와 층화 변수가 없음("The entire process was repeated 15 times", L705-706). 선택 실험은 어느 쪽이든 no.
- keep OI-676 (R110, Specification: who is included, Partly specified): 같은 24,070을 "ICU admissions"와 "patients"로 부르고(EHM105 L524-526), 분할은 "ICU stays"로 셈(L529). 환자의 반복 체류를 포함했는지 알 수 없어 포함 단위가 불완전함.
- keep OI-680 (R140 | IHM48 | Attention or transformer, 행 없음 = null): Autoformer와 PatchTST는 이름과 참고문헌 제목만 있음(EHM134 L953-954, L976-977, L1538-1545). G6('이름만 있으면 Not stated')과 R33(보고서가 기술한 구조)에 따라 행을 두지 않음. PatchTST 0.738은 본문 텍스트에도 없음.
- keep OI-682 (R142, Unclassified tasks, 0): 사망 근거는 표 II의 한 줄("Mortality Prediction MIMIC-IV AUROC 0.867 (TabPF) 0.912", EHM138 L593-609)뿐임. 초록은 MIMIC-III로 적어 자료원도 충돌함(L41-43). 코호트, 예측시점, 라벨이 없어 'No experiment identified'가 원문을 정확히 기술함. 과제를 추가하는 것은 저자 판단 사항.
- keep OI-683 (R150, Model comparison: highest step met, 1): 검증 자료의 용도를 밝히지 않음("training (70%), validation (15%), and test (15%)", EHM148 L196-197). 따라서 3단계(튜닝 분리)를 충족하지 못함. 6개 정렬 조건도 모두 명시되지는 않아 2단계도 아님.
- keep OI-684 (R94-T01, 6B, 'Repeatedly, at a set repeat interval' / every 1 h): rev12에 이미 반영됨. "we make a prediction at every time step"(EHM085 L431-434)이고 시간 단위는 1시간임(L262, L288).
- keep OI-727 (R123-T01/R124-T01, 6B Detail, 빈칸): 'another starting point' 과제 14개 모두 세부가 빈칸임. 입원 후 48시간은 6B 세부 범주(ICU 입실 기준)가 아니므로 빈칸이 맞음(EHM121 L313-315, EHM120 L1328).

### 묶음 밖 참고
- R142 Databases: 'MIMIC-IV'(표 II)와 초록의 MIMIC-III가 충돌함.
- R7-T02, R35-T03의 J: OI-728과 같은 처리가 필요함.

## G3: R153, R154, R155, R156, R159, R160, R161, R162, R163

### 확인 범위
- rev11/rev12 변경 셀 55개(R153 13, R156 5, R161 5, R162 18(AUROC_records 6행 추가 포함), R163 14)를 원문과 대조함. R154, R155, R159, R160은 변경 셀 없음.
- 미결 항목 13개(OI-640–645, OI-687, OI-690–692, OI-713, OI-714, OI-729)를 원문으로 판단함.

### 변경 셀 대조 결과 (모두 원문과 맞음, 아래 2건 제외)
- **R153** (EHM151.txt): 단일 시점으로 바꾼 것, 6B 'at 24 h', 6C 24 h, 6E, First prediction 24, History 24, Reporting B/C/E 모두 맞음. 근거: "Time series data representing the first 24 h of patient x in ICU"(L121-122), "captures the first 24 h of each patient's vital signs. Each hour..."(L143-147). AUROC 없음(표 1은 accuracy만, L227-240).
- **R156** (EHM154.txt): Form 'Events in the order recorded'(Studies, T01/T02, Reporting F) 맞음. "Vital signs ... were recorded approximately hourly throughout the ICU stay as functional data input"(L581-582). 시점 τ_j의 표본을 학습되는 Basis Layer가 받음(L346-389, G11). 고정 격자나 재격자화는 언급 없음.
- **R161** (UPD002.txt): Cohort rules 4개 범주 맞음. "Patients younger than 18 years were excluded, and only the first ICU admission for each patient was retained"(L354-356), "documented ICU duration of at least 24 h"(L367-368), "required sufficient routinely recorded physiological information during the first 24 h"(L363-364). Value availability 'only values available at the prediction time'도 맞음: "a strict 24 h landmark design was applied to reduce temporal information leakage"(L365-367). 다만 'Cohort restrictions as reported'에 나이 제한이 빠져 있음(아래 수정 제안, 경미).
- **R162** (EHM160.txt): Scaling 'None of these stated' 맞음("standardized hourly representation"은 척도화가 아님, L734-740). 계열 추가(Regression, Tree ensemble, Clinical score 비교군) 맞음. 새 AUROC_records 행 LR 0.935/0.944/0.945, XGBoost 0.982/0.984/0.981이 표 1(L147-160)과 일치함. SOFA(0.832/0.818/0.796)는 G17에 따라 AUROC_records에서 빠진 것이 맞음. Reporting F. Value transformation 'Not stated' 맞음.
- **R163** (EHM161.txt): Cohort rules 'A lower age limit'만 남긴 것은 맞음(첫 입원과 총 재원 12시간 기준은 병원 단위, 규칙 R1/R2/R7). 6A 'Another rule'/'another selection', 6B 'another starting point'(세부와 First prediction 빈칸, G12), 최대 AUROC 0.834(0.931은 LOS 하위군, G16), AUROC_records 0.834; 0.833; 0.832; 0.834(보충 표 S8, `references/pdf/lan2026performance_supplement.docx`), Scaling에 One-hot 추가("Continuous variables were standardized using Z-transformation, and non-binary categorical data were converted to dummy variables", L166-168) 모두 맞음. 다만 'Cohort restrictions as reported'에서 보고된 제한 두 개가 빠짐(아래 제안).

### 오류 (수정 제안)
- OI-687 **R159-T01 6A. Detail**: 'ICU stay longer than the prediction time' → 'another selection based on later events'. 미래 방문 수 조건 "only patients satisfying: Ti ≥ts + fts are retained ... corresponding future outcomes"(EHM158.txt L249-256)는 ICU 체류 길이가 아님. 6A는 이미 'Chosen by what happened after that time'.
- OI-690/691/692 **R162-T01–T03 Preprocessing fit (coded)**: 'At least one step training-only, not all stated' → 'Every step training-only'. 함께 **F. Every filling and scaling step fitted on training data only**: 'Not stated' → 'Stated'. 적합 매개변수가 있는 단계는 훈련 자료 평균 대치 하나뿐이고 그것이 훈련 자료로 계산됨을 밝힘("replaced with variable-wise means computed from the training data", L734-738). carry-forward와 0 대치에는 적합 매개변수가 없고, 척도화는 밝히지 않음. 선례: R148-T01(평균만), R159-T01(고정값과 훈련 자료 z-score)이 'Every step training-only'.
- OI-713 **R154 Specification: who is included**: 'Fully specified' → 'Partly specified'. "we construct care unit-based subsets ... we only selected data from the first 48 hours after admission"(EHM152.txt L740-744) 외에 포함·제외 기준이 없고 Reporting A도 Not stated. 같은 유형 31개 연구 중 25개가 이미 Partly이므로 나머지 6개에도 같은 규칙을 적용하기를 권고함.
- OI-714 **R163-T01 Value availability (coded)**: 'Sources disagree' → 'Not stated'. "the median of non-missing observations for the entire time range of the patient"(EHM161.txt L161-166)의 '전체 시간 범위'는 정의되지 않았고, 이와 상충하는 다른 진술도 없음. 예측 시점 이후 정보를 썼다고 명시하지 않았으므로 Not stated(Reporting F 'When each value became available' = Not stated와도 맞음).
- OI-729 **R155 Year**: 2026 → 2025. "Received 16 July 2025; accepted 12 October 2025 Available online 3 November 2025"(EHM153.txt L109-121). Columns 정의는 '첫 온라인 공개 연도'. D10의 연구 번호 재정렬과 함께 반영(Study 표기 'Gallardo Gomez et al. 2026'도 따라 바뀜).
- **R163 Cohort restrictions as reported**(rev11 변경 셀): 'Adult || known admission/discharge' → 'Adult || first admission || total LOS>=12h || known admission/discharge'. 근거는 L114-127. 자유 서술 열이며 코딩된 Cohort rules는 그대로임.
- **R161 Cohort restrictions as reported**(rev11 변경 셀): 앞에 '[audit] age >= 18 ||'를 추가함. 근거는 L354-356. 경미한 수정임.

### 애매한 값
- 없음.

### 유지 (keep)
- keep OI-640 (R159-T01, 6D. What counts as death, 'Death within a set time of another starting point'): "Each visit contains a set of clinical features and a binary mortality indicator."(EHM158.txt L238-239), "used to predict mortality outcomes over a future horizon of fts visits"(L272-273). 레이블은 방문(입원)마다 붙음. S2 코드북은 사망 창 시작점 범주로 'per hospital stay'를 두고 "A death window without a set length still has a start"라고 정의하므로, 창 길이가 없어도 현재 코딩(R97/R147/R160 선례)이 코드북과 맞음.
- keep OI-641 (R159-T01, 6D. Detail, 'per hospital stay'): 위와 같음.
- keep OI-642 (R159-T01, Reporting D. What counts as death, 'Stated'): 위와 같음. 방문 단위 사망 지시자가 명시됨.
- keep OI-643 (R160-T01, 6D. What counts as death, 'Death within a set time of another starting point'): "Predict the mortality outcome for a patient's subsequent hospital visit. Labels: 0 = survival, 1 = mortality"(EHM159.txt L2561-2563), "mortality labels are mistakenly attached to earlier visits rather than the final one preceding death"(L1465-1472). 사망 레이블은 입원 방문마다 붙으므로 'per hospital stay'임. 근거는 OI-640과 같음.
- keep OI-644 (R160-T01, 6D. Detail, 'per hospital stay'): 위와 같음.
- keep OI-645 (R160-T01, Reporting D. What counts as death, 'Stated'): 위와 같음.

### 범위 밖 메모
- R160-T01은 rev12에서 아직 'Repeated prediction'이고 6E는 'At selected prediction times only'임. round08 adjudicated_gpt에는 "the last visit is used as the prediction target"(EHM159.txt L1670-1677)에 따라 단일 시점으로 바꾸는 결정이 'covered'로 남아 있음. 반영됐는지, 아니면 기각됐는지 통합자가 확인하기 바람(이번 라운드 대상 셀이 아니므로 제안하지 않음).

## G4: R164–R170 (변경 셀 67개, 미결 항목 7개)

### R164 (IPPS-Mamba, EHM162.txt)
- 변경 셀 8개를 확인했고 모두 원문과 맞음. Algorithm families 'Deep learning': R-MoE와 Sparse-MoE가 "expert networks"로 기술됨(L459-466). 6A Detail 'another selection based on later events': 대상 입원의 진단 기록 전체를 씀(L435-438, G13/D13). F 'When each value became available' Stated / 'uses later or record-end information'도 같은 근거. G CI Stated: Table 3의 paired bootstrap 차이 CI(L563-577, L803-809). AUROC_records Recurrent 행(IPPS-LSTM 0.817/0.921, IPPS-GRU 0.814/0.920)과 Attention 행의 IPPS-Transformer(0.818/0.922)는 Table 4(L822-852)와 일치.
- 오류: **AUROC_records 'State-space model'** (OI-694). 제안 내용은 JSON에 있음. Table 5 ablation 2개(0.817/0.926, 0.806/0.917)와 Table 6의 k 민감도 변형 4개(k=1, 2, 4, 5)를 추가해야 함. G17("숨은 제외 규칙 없음")과 rev11에서 R169 대치 민감도 변형(0.872, 0.865)을 넣은 선례를 따름. 'Remove SeqModel'은 Mamba 인코더를 빼고 대체 구조를 밝히지 않아 계열을 정하지 않음. 최대값 0.93은 그대로임. 통합자가 하이퍼파라미터 변형은 모델이 아니라고 정하면 ablation만 넣은 값을 note에 적어 둠.
- keep OI-693 (Studies R164, Missing values filled by, 'Not stated'): 원문은 "constructed directly from the diagnosis codes ..., without additional data imputation"(EHM162.txt L383-384). D03의 'None (stated)'는 rev12에서 Tasks 'E. Missing values'(답 열)에 반영됨(R164-T01 = None (stated)). Studies 열은 채움 방법만 적는 세부 열(Columns: "Figure 5E detail")이고 이 값이 없음. R39, R115, R135도 같은 상태임. 기존 범주만 써야 하므로 새 값을 제안하지 않음. D03을 Studies 열까지 넓힐지는 통합자가 구현 범위로 정할 일이며, 코딩값 오류는 아님.
- keep OI-715 (Studies R164, Missing values filled by, 'Not stated'): OI-693과 같은 항목(GPT 쪽). 근거도 같음.

### R165 (SRNN, EHM182.txt)
- 변경 셀 6개를 확인했고 맞음. Table 1의 0.849157(L805-819)이 task/study 최대 AUROC가 됨. 워크북은 모든 AUROC를 소수 넷째 자리로 저장하므로 0.8492가 됨(워크북 전체에 넷째 자리를 넘는 AUROC가 없음. 표시 규칙이며 수정 제안은 아님). RNN A/B 값 0.8245, 0.8295, 0.7461, 0.7612는 Table 4(L1068-1133)에 있음. R165-T02 Grid 'every 2 h or longer': "1 day in the third dataset ... 8 ... time steps"(L732-734).
- keep OI-716 (R165-T02, Place of death counted, 'Death in any place'): 원문 라벨은 "aims to predict the 28-day mortality"이고 장소는 없음(EHM182.txt L732). 표 S2의 Label 'Event scope' 범주 "any location within a period"는 "From the outcome definition only"로 코딩함. 기간만 있고 장소를 한정하지 않은 N일 사망은 이 범주에 해당함. 현재 17개 과제의 관행과도 같음. 'Not stated'로 바꾸면 장소 제한이 없다는 정의를 미기재로 읽게 됨.

### R166 (POBM, EHM165.txt)
- 변경 셀 6개를 확인했고 맞음. 주 모델 입력은 POBM "1 feature vector per hour per signal"(L133-136)이라 1 h 격자임(G11). 같은 BiLSTM으로 세 표현의 AUROC를 같은 과제에서 보고함(L227-252, R6). 그래서 모델 비교가 yes, 단계 1임. 차이의 CI는 없음(모델별 bootstrap CI만 있음, L217-219). 따라서 G CI는 'Not stated'.
- 미결 항목 없음.

### R167 (multimodal, EHM164.txt)
- 변경 셀 20개를 확인했고 맞음. 코호트 132,781(L358)과 Table 1 합계 125,913+6,924=132,837이 상충함. G2에 따라 Largest cohort와 단위를 비움. 1 h 격자(L1543). 대치 4단계(관계 기반 = Another method, sample-and-hold = LOCF, 평균/최빈값/0, L1572-1587)와 결측 지시변수가 있음. 성별 이진 코딩은 G9에 따라 One-hot임(L1516). SAPS II AUROC 0.75는 비교군 임상 점수임(L479-486). "All data incorporated ... only those known during that initial 24 hour time period"(L179-180)이 근거임. CNN 행 삭제와 Hybrid 행의 0.758, 0.891 추가는 round09 근거(L282-290, Table 2/Suppl. Table 8)와 맞음.
- 미결 항목 없음.

### R168 (HiRMD, EHM166.txt)
- 추가된 AUROC_records 3행을 Table II(L843-1088)와 대조했고 숫자 21+12+3개가 모두 일치함. StageNet과 AICare는 이름과 목적만 있고 구조 기술이 없어(L1114-1120) 빠진 것이 맞음(G6, R33). APS-II와 SAPS II는 임상 점수, Few-shot은 LLM이라 제외함.
- 미결 항목 없음.

### R169 (LLM+LSTM, EHM168.txt)
- 변경 셀 14개를 확인했고 맞음. 연령 하한 ≥18(L196). 전방 채움 → 후방 채움 → 층화 중앙값(L220-223, G8). 범주형 one-hot(L295-297). 늦은 융합 stacking은 Other임(L410-412, G6). 0.881은 free-form 요약 변형이며, 같은 시험 집합의 모델 변형임(L747-749). 노트가 있는 하위군의 0.881(L890)은 다른 값이고 넣지 않음. 0.872와 0.865는 대치 민감도 재학습 값임(L896-898).
- 오류: **Reporting R169-T01 'Value availability (coded)' Sources disagree → Not stated** (OI-718). JSON 참조. 원문 전체에서 서로 상충하는 진술을 찾지 못함. 사용 가능 시점은 노트에만 밝힘(L229-230). R29 적용. 같은 행의 F 'When each value became available'도 Not stated임.
- keep OI-695 (R169-T01, Death window (h), 48): "outcomes assessed in the subsequent 48-hour period"(EHM168.txt L206-207), "within 48 hours following the 24-hour prediction window"(L60-65), "outcome assessment period (subsequent 48 hours)"(L1034-1035, L1039). 48 h 길이는 세 곳에서 같게 밝힘. 6D의 충돌은 '원내 사망'(퇴원까지)인지 '48시간 안 사망'인지 하는 라벨 유형의 문제임. 표 S2는 창 길이를 "Coded separately from the start of the death window"로 둠. 따라서 G20은 6D와 Reporting D에만 적용하고, 명시된 길이는 그대로 둠.
- keep OI-717 (Studies R169, Missing values filled by, 'Carry the last value forward; Mean or median; Another method'): 민감도 분석은 "Substituting forward-fill-only or zero-fill for our primary forward-fill-plus-median approach"임(L896-898). zero-fill은 주 파이프라인을 대체한 대안이고 주 모델의 처리가 아님. 표 S2 Analysis units 규칙은 "input processing via each task's main input, the main model's input"임. 'A fixed value'를 더하지 않음. AUROC_records에 변형 AUROC를 넣는 것(G17)과 입력 처리 코딩은 다른 열임.

### R170 (CAS-4, UPD003.txt)
- 변경 셀 10개를 확인했고 맞음. 포함 기준: 18세 이상, 환자당 첫 ICU 체류, LOS 24 h 이상, 활력징후 4종 각 6 h 이상(L206-211, R1, G18). 넓은 eICU 코호트 n=93,478은 같은 과제에서 평가하고 재학습함(L885-895, G3). 그 AUROC 0.6, 0.734, 0.718과 LSTM ablation 0.696(L896-898)이 있음. LSTM에는 결측 마스크가 들어감(L263-266) → 0/1 flag yes. 차이의 CI: +0.118 (95% CI +0.097 to +0.139), −0.020 (95% CI −0.030 to −0.010)(L432-437, L526-528) → Stated. 정렬된 쌍(CAS-4 XGBoost 대 CatBoost)에는 모델별 CI만 있어 단계 4임.
- 미결 항목 없음.

### 집계
- 변경 셀: R164 8, R165 6, R166 6, R167 20, R168 3, R169 14, R170 10(합 67). 모두 원문과 맞음.
- 오류 2건(OI-694, OI-718). 애매 0건. keep 5건(OI-693, OI-715, OI-716, OI-695, OI-717).

## G5: R171–R176

### 바뀐 셀 대조 (rev11, 57셀) — 모두 원문과 일치
- **R171 (EHM169.txt):** 계열 Deep learning; Regression; Tree ensemble와 AUROC_records 3행 추가(LSTM 0.869, LR 0.762, XGBoost 0.903; 표 III L443-459)가 맞음. 6B 'another starting point', Detail과 First prediction 빈칸: "Targets are defined within a 24-hour prediction horizon following a 24-hour observation period"(L263-264)에서 관찰 시작점이 ICU 입실로 명시되지 않음(G12).
- **R172 (UPD001.txt):** Scaling에 One-hot과 Binned 추가: "discretized and/or one-hot encoded"(L1974, L2018). 0–1 rescale은 L719. 모델 비교 no와 단계 'No model comparison': 수치 AUROC가 없고 비용만 있음(표 1–2, L755-847). R172-T01 6B at 48 h, 6C 48 h: "time-dependent health data for the first 48 hours ... die ... after the first 48 hours"(L1966-1968). 6D hospital stay와 Hospital death: "We focus on in-hospital mortality prediction with the MIMIC-IV ... and eICU"(L690-691, R30). Reporting B/C/D Stated와 CI 'Does not apply'(비교 없음)도 맞음.
- **R174 (EHM172.txt):** A lower age limit: "age 18 years or older"(L396). Regression: Logistic Reg.(표 5 L945 부근). 6D Not stated(G20): "death within 30 days of admission"(L324), "30-day ICU mortality"(L872, L904), "survived their hospital stay"(L407-408). Reporting D Not stated도 맞음.
- **R175 (EHM175.txt):** "we extract 48-hour windows from ICU admission"(L251-252)라서 6B at 48 h after ICU admission과 First prediction 48이 맞음. 포함 기준이 없으므로 who is included Partly도 맞음.
- **R176 (EHM176.txt):** Summary values: CW-24 첫 24시간 표 자료를 텍스트로 부호화함(L1444, L1505-1512). Filled by: "Missing values are encoded as 'not recorded'"(L1508-1509)는 A fixed value이고, "mode imputation"(L255-256)은 Another method. 계열과 AUROC_records가 표 3(L882-972)과 일치함. LinearModel 0.871, 나무 앙상블 9개(0.882–0.896), TabPFN, FTTransformer, ALFIA(0.853; 0.896; 0.894), NeuralNetFastAI 0.882. KNN과 AutoGluon Ensemble은 Other(R34, G6)이고, 과제 최대 0.899는 AutoGluon 값(R25). 모델 비교 yes, step 1. 두 모델 차이의 CI는 없음(Not stated).

### 오류 (수정 제안)
- **AUROC_records R171 | death24after24 | Hybrid network → 계열 Attention or transformer.** "MedAssist utilizes a multi-modal transformer encoder with 3 blocks, 8 attention heads ..."(L344-352). round09에서 수락되었으나(accepted_auroc_records.json) rev11·rev12에 반영되지 않음. 값 0.867은 그대로.
- **Studies R176 Largest cohort 157883 → 156466 (OI-699, OI-720).** 그림 1A(PDF 3쪽 이미지)의 eICU는 "First ICU admission 157,883 → Final study population 156,466, Excluded unknown group: 1,417"이고, 생존 142,628 + 사망 13,838 = 156,466. 157,883은 결과를 모르는 체류를 빼기 전의 수이고, 표 2 'Overall'(L633)도 이 군을 포함함. 따라서 G2 상충이 아니라 서로 다른 집합(G3, 제외 후 분석 수)임. "n = 150,000"(L253-254)은 별도 추론 평가이고 더 작음. Tasks C는 따라감.

### 애매 (값 제안, 규칙 결정 필요)
- **Studies R171 Validation (strongest route): Only on the same data → Beyond the development data, Validation details 'another site or database' (OI-696).** 사망 head를 포함한 다중 과제 모델을 eICU 5,124건에서 시험함(L258-271; 초록 L36-37 "Testing on 5,124 eICU patients ... AUROC 0.811"; 표 V L556-566). 외부 AUROC는 세 과제 평균이지만, 이 열은 '연구가 쓴 가장 강한 경로'이므로 경로로는 인정하고, 과제별 외부 AUROC 값만 쓰지 않을 것을 권고함. 규칙 결정이 필요함: 다중 과제 요약 AUROC만 있는 외부 평가도 경로로 셀지.
- **Studies R171 Cohort rules에 A lower age limit 추가 (OI-719).** "Inclusion requires an ICU duration of at least 36 hours and adult age."(L260-261). OI-689와 같은 규칙 질문임. 'adult'를 연령 하한으로 보고 R4, R6, R8, R15, R45, R124, R126에 똑같이 적용할 것을 권고함. 통합자가 반대로 결정하면 현재 값을 유지함.

### 유지 (keep)
- keep OI-681 (R173, Missing values filled by, "Interpolation"): S2 분석 단위 규칙은 "input processing via each task's main input, the main model's input"임. 주 모델 ViTiMM은 선 그래프로 측정 사이를 잇는 보간을 씀: "connected with straight lines in chronological order, which accounts for interpolating values in between"(EHM174.txt L357-359), "missing intervals interpolated in-between"(L1155). MeTra의 평균 채움(L589-590)은 비교 모델의 처리라서 넣지 않음.
- keep OI-697 (R174-T01, Death window (h), 720): G1 "사망 창(h)은 길이가 명시되면 시작점(6D)과 관계없이 시간 단위로" 씀. 상충은 장소와 시작점에 있고 길이는 모든 진술에서 30일임: "death within 30 days of admission"(EHM172.txt L324), "30-day ICU mortality"(L872, L904), 표 1 "30-day mortality"(L377).
- keep OI-698 (R174, Model comparison: highest step met, "1. Compared two or more models"): G4에 따라 step 2는 6개 조건이 모두 명시되어야 함. 이 과제는 예측 시점과 기록 수가 명시되지 않아 Unclassified이므로 '같은 예측 시점' 조건을 충족한다고 볼 수 없음. 또 주 모델은 "150 engineered features plus 3 SCDM features"를 받고 XGBoost는 150개만 받아 공급 변수가 다름(L854-857, L986). 엔지니어링 특징만 쓰는 비교 모델끼리는 "identical data splits, preprocessing pipelines"(L854-855)이 있지만, 예측 시점 조건은 여전히 명시되지 않음.
- keep OI-700 (R176, Largest cohort unit, "ICU stays"): 156,466으로 바꿔도 단위는 본문 표현을 따름: "eICU Collaborative Research Database (157,883 ICU admissions, 8.77% mortality)"(EHM176.txt L1444). 그림 1A의 Final study population 상자에는 단위가 없음.
- keep OI-721 (R176, Largest cohort unit, "ICU stays"): OI-700과 같은 근거.

### 참고 (범위 밖, 제안 안 함)
- R175 Largest cohort 42,578(patients)은 eICU 클라이언트 수임. 연합학습은 MIMIC-IV 38,915명과 HiRID 33,259명도 함께 써서(EHM175.txt L475-497), G3 합산 여부를 확인할 여지가 있음. 명백한 오류로 단정하지 않아 제안하지 않음.
- R176 그림 1A의 MIMIC 사망 13,838(10.8%)은 표 1의 7,086과 다름. 이는 그림 오기로 보이고, MIMIC 수 65,366은 영향을 받지 않음.

## G6: R177–R183

### 바뀐 셀 확인 (가)
대상 셀은 61개입니다(rev11 41개, rev12 20개). 모두 원문과 맞습니다.
- **R177**(EHM183.txt): 6D, 6D Detail, Place of death, Reporting D를 바꾼 것은 R30에 따른 것입니다. 라벨 이름이 "ICU mortality"입니다(L65, L67, L132).
- **R178**(EHM139.txt):
  - Cohort rules에서 Required measurements를 뺀 것이 맞습니다. 결측 자료 제외는 없고, 제외 기준은 장기 기증과 3일 미만 ICU 체류뿐입니다(L132-133, L207-208).
  - Missing values를 Not stated로 바꾼 것도 맞습니다. 0점 대체는 첫 SOFA(SOFA 0)에만 쓰였고, 이 값은 모델 입력이 아닙니다(L148-150, L266-268).
  - Calibration을 no로 바꾼 것이 맞습니다. 보정 곡선은 노모그램에만 있습니다(L262-263, G10).
  - 모델 비교 yes와 step 1이 맞습니다. 원래 XGBoost와 최적화한 XGBoost가 같은 평가 자료에서 각각 AUROC를 보고합니다. 내부 시험은 0.85와 0.863, 외부는 0.685와 0.671입니다(L272-287, R6).
  - AUROC_records의 28d 값 "0.85; 0.863", external 값 "0.685; 0.671", 과제 최대 0.685가 맞습니다. 0.833과 0.99는 학습 자료의 AUC입니다(R24).
- **R180**(EHM178.txt와 보충자료 docx):
  - One-hot이 맞습니다. 보충자료 §1에 "gender one-hot encodings"가 있습니다.
  - 계열 Other가 맞습니다. stacking 앙상블이고 메타학습기는 MLP입니다(L374-380, G6).
  - AUPRC with the death rate = yes가 맞습니다. 보충자료 §6에 수치 AUPRC가 있고, 외부 평가 자료 전체의 사망률이 L324-325와 L359-360에 있습니다.
  - Reporting G AUROC = Stated가 맞습니다(L436-446).
- **R181**(EHM179.txt):
  - Form을 Summary values로 바꾸고 History (h)를 비운 것이 맞습니다(L406-416, L1924-1925, L1935-1937).
  - Reporting F Form과 Value availability가 Stated인 것도 맞습니다.
  - AUROC_records의 Attention, Recurrent, Graph 값을 원문에서 하나씩 찾아 확인했습니다(표 II, 표 III). LSTM의 MIMIC-IV 값은 두 가지로 보고됩니다. 표는 0.9126, 본문은 0.9226이므로 G2에 따라 뺀 것이 맞습니다.
- **R182**(EHM180.txt):
  - Databases는 MIMIC-III, MIMIC-IV, eICU가 맞습니다(L76-79).
  - Two or more models compared = no, 'No model comparison', CI = Does not apply가 맞습니다. AUROC는 그림 3, 6, 7에만 있고 수치는 인쇄되어 있지 않습니다(R23).
- **R183**(EHM181.txt):
  - 'No cohort rule stated'가 맞습니다(L779-798).
  - Attention 셀에 추가한 0.863, 0.866, 0.85(표 7, L1027-1033)와 0.883, 0.888(표 9, L1092-1094)이 맞습니다.
  - Graph 셀 0.865(PGF-MMGCRL, L886)가 맞습니다.

### 미결 항목 결정 (나): 제안 19건 (JSON)
- **R177, OI-701–706.** 6개 항목 모두 애매함으로 분류합니다(규칙 확인 필요). 제안하는 결정은 다음과 같습니다.
  - 표 4의 16행(대각 포함)은 모두 R177-T01의 평가입니다. 과제 최대 0.91은 1라운드에서 이미 대각 행(Cardiac→Cardiac CNN-LSTM)에서 확정되었습니다.
  - 표 5와 본문 L1266은 같은 이동 과제를 다시 싣습니다. 인쇄 정밀도를 넘어 다른 값은 G2/R16에 따라 두 표에서 모두 뺍니다. Var-CNN의 Medical→Cardiac(0.843 대 0.8400)과 Coronary→Cardiac(0.801 대 0.7999)이 해당합니다.
  - 반올림 범위에서 같은 재게재 값(0.856/0.8556, 0.900/0.8996, 0.834/0.8349 등)은 다시 쓰지 않습니다.
  - SVM-GLM과 DNN-XGB는 보고서가 앙상블과 융합 모델로 기술합니다("SVM + GLM, Early ensemble learning approach", L165-166; "DNN + XGBoost, Model fusion strategy", L186-187). 그래서 'Other'로 코딩하고(G6) AUROC_records에서 뺍니다.
  - 그 결과는 다음과 같습니다.
    - Tree ensemble(RF): 16개 값, 최대 0.867.
    - SVM 행: 삭제.
    - Hybrid(CNN-LSTM과 AdaICU): 28개 값, 최대 0.91.
    - 새 Convolutional 행(Var-CNN 14개와 표 6 w/o LSTM 0.8866): 최대 0.892.
    - 새 Recurrent 행(LSTM 16개와 표 6 w/o CNN 0.8865): 최대 0.89.
    - Studies 계열: "Deep learning; Tree ensemble; Other".
  - 그림 6과 그림 7의 값(target 비율 실험, 증분 학습)은 OI-694 규칙이 정해질 때까지 넣지 않습니다.
  - ablation 두 값은 구조에 따라 나누었습니다(R33). R114와 R181의 선례처럼 원 모델 계열에 두려면 Hybrid로 옮기면 됩니다.
- **R179, OI-707.** 애매함으로 분류합니다. 표 2(DP 설정)와 표 3(Byzantine 공격 f=2, 4, 6)도 같은 eICU 외부 평가 자료의 실제 AUROC입니다. G17은 과제의 수치 AUROC를 모두 포함하고 숨은 제외 규칙이 없으므로, 포함을 제안합니다. f=0 행은 표 1과 같아서 다시 쓰지 않습니다. 최대값과 첫 값은 바뀌지 않습니다. OI-694(민감도 분석 규칙)와 함께 결정해야 합니다.
- **R180, OI-708–711, OI-722.** 오류로 분류합니다.
  - 그림 2의 값을 PDF 10쪽을 렌더링해 확인했습니다.
  - 과제 최대와 연구 최대는 0.945입니다.
  - Recurrent 행은 "0.911; 0.909; 0.921; 0.802; 0.757; 0.723; 0.832; 0.679; 0.691"입니다.
  - Attention 행은 "0.92; 0.945; 0.784; 0.701; 0.821; 0.858"입니다.
  - J에 'AUROC for the task'를 추가합니다.
  - 보충자료 §4의 기간별 실험(all years Informer 0.949, RNN 0.771)은 평가 자료가 밝혀져 있지 않은 별도 실험입니다. 2, 3, 5년 열은 기간으로 제한한 하위집합입니다(G16). 그림 2A와 같은 평가라고 볼 근거가 없으므로 G2 상충으로 보지 않고 제외합니다(선택지 c).
- **R180, OI-712와 OI-723.** 애매함으로 분류합니다. "For missing ICD codes, we apply masking layer technology to mask the missing data"(L255-256)는 결측값 처리를 밝힌 것이고, 표 S2의 'mask'에 해당합니다. 그래서 '0/1 flag only'와 Reporting F = Stated를 제안합니다. 다만 기존 선례(R23, R58, R65, R182)는 명시적인 0/1 지시변수 입력이고, 이 경우는 신경망 masking layer입니다. 이 차이에 대한 규칙 결정이 필요합니다.
- **R181, OI-731.** 오류로 분류합니다. 원문은 "one admission per patient, selecting the most recent record"입니다(L965-967). 이는 입원을 하나로 제한한 것이고, ICU 체류를 하나로 제한한 것은 아닙니다. R1/R14에 따라 'One ICU stay per patient'가 아니므로 Cohort rules를 'Required measurements'로 바꿉니다. audit 문구의 'ICU admission'도 원문 표현인 'admission'으로 고칩니다. 같은 이유로 R35와 R67의 선례를 다시 확인해야 합니다(이 그룹 밖).
- **R182, OI-732.** 10라운드에서 이미 수락된 값(Year 2025, "Available online 27 November 2025", L59)을 원문으로 다시 확인했습니다. D10 번호 재정렬 때 함께 반영합니다.
- **R183, OI-730.** 애매함으로 분류합니다. XLNetCNN 0.62를 Attention 셀에서 빼고 새 Hybrid 행으로 옮기기를 제안합니다. 본문은 convolution 성분을 기술하고(L900-904, L1002), 보고서의 참고문헌은 이 모델을 "XLNet ... with local context capture through convolution"이라고 밝힙니다(L1279-1281). 이름만 있는 경우가 아니므로 G6에 따라 Hybrid입니다. 다만 transformer 성분은 인용 제목에만 나옵니다.

### keep
없습니다. 이 그룹의 미결 항목 17개(OI-701–712, OI-722, OI-723, OI-730–732)는 모두 JSON 제안으로 처리했습니다.

VERDICT: ISSUES_FOUND
