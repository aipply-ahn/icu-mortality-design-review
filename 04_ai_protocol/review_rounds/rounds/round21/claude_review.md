# 21라운드 검수 (Claude) — rev22_v5.95 수렴 확인

## 확인 범위
- (가) rev22에서 바뀐 셀 6개(R7 G2 처리)를 원문과 다시 대조했습니다.
- (나) 무작위 10편(R4, R33, R34, R39, R83, R92, R103, R125, R143, R157)의 Studies, Tasks, Reporting, AUROC_records 셀을 모두 처음부터 원문과 대조했습니다.
  - 이미지로만 된 표와 그림은 PDF를 렌더링해 읽었습니다.
    - R34: deasy2020dynamic.pdf 7–9쪽(그림 5a/5b, 6, 7)
    - R83: bouvarel2023updating.pdf 6쪽(표 2)
    - R103: rasekh2024robust.pdf 10쪽(표 2–6)
    - R157: 6–7쪽(회전된 표 2)
- open 항목(open_items.json)은 모두 저자 결정(D18–D30)이나 통합자 규칙 결정을 기다리는 상태입니다. 이번 라운드에 새 근거가 없어 다시 제안하지 않았습니다.
- 다시 제기하지 않은 항목:
  - kept나 resolved로 끝난 항목
  - 각 라운드 integration.md와 adjudicated 파일에서 이미 판정한 항목
  - D18–D30 대기 항목과 D10과 함께 반영할 연도

## (가) rev22 변경 셀 (6셀): 모두 원문과 일치
- **Tasks R7-T01 'Largest AUROC of the task' 0.786 → 빈칸:** 맞습니다.
  - raw data 모델의 AUROC가 본문과 그림 설명에서 다르게 인쇄되어 있습니다.
    - 본문(EHM216 L580-582): SVM 0.770, ANN 0.689
    - 그림 5(b) 설명(L607-608): SVM 0.786, ANN 0.770
  - 따라서 G2에 따라 빈칸입니다.
  - L741-793의 0.816/0.784/0.764/0.763은 장기 재원(prolonged stay) 과제의 값이라 사망 과제와 무관합니다.
  - J 'AUROC for the task'는 OI-728에 따라 유지됩니다.
- **AUROC_records 'R7 | day5death | Support vector machine':** 맞습니다.
  - 'Model AUROC records'는 '0.769; 0.769'입니다. SOFA 입력 SVM 0.769는 본문과 그림 설명이 같습니다.
  - 'AUROC used (largest)' 0.769와 'First-listed AUROC' 0.769도 맞습니다.
- **AUROC_records 'R7 | day5death | Feedforward network':** 맞습니다.
  - 'Model AUROC records'는 '0.689; 0.689'이고, 최대값은 0.689입니다.
- **Studies R7 'Largest AUROC' → 빈칸:** 연구 최대값이 G2 충돌인 경우로, D29 대기 질문과 같습니다. 그래서 언급만 하고 제안하지 않았습니다.
- **연쇄 확인:** AUROC_pairs에서 R7을 쓰는 107행에는 0.689(Feedforward)와 0.769(SVM)만 남아 있습니다. 0.786, 0.77, 0.770은 없습니다.

## (나) 무작위 10편: 수정 제안 (3셀, 모두 type "ambiguous")

### 1–2. R34: 같은 모델의 AUROC가 두 값으로 인쇄됨 (Tasks 1셀, AUROC_records 1셀)
- 대상 셀:
  - Tasks R34-T01 'Largest AUROC of the task'
  - AUROC_records 'R34 | IHM | Recurrent network'의 'Model AUROC records'
- 원문의 두 값:
  - 본문 EHM021 L411-412: "the AUROC curve at 48 h after admission was 0.8463 (95% CI 0.8411–0.8513, bootstrapped from 10,000 samples of a 10-fold cross-validation)"
  - 그림 5a 범례(PDF 7쪽, 이미지에만 있음): "Our LSTM model: 0.8472"
- 두 값은 같은 모델을 가리킵니다.
  - 기본 10-bin LSTM입니다. L615의 "use this in all other results"에 따라 이 연구의 유일한 모델입니다.
  - 두 값 모두 10-fold CV 부트스트랩 CI와 함께 제시됩니다(L330-333, 그림 설명 L612-616).
  - 0.846과 0.847은 반올림으로 일치하지 않습니다.
- 재제기가 아닌 이유: 2라운드(adjudicated_gpt.json)는 0.8472를 G4 비교 판정의 note에 적기만 했습니다. AUROC 값 자체를 판정한 라운드는 없습니다.
- 애매한 이유: 그림 5a는 예측 시점을 밝히지 않습니다(과제는 48 h 예측, L688-689). 두 가지 읽기가 가능합니다.
  - **(A) 같은 양으로 보는 경우:** R7, R35와 같은 G2 충돌입니다. 두 값을 모두 빼서 기록은 '0.72; 0.77', 최대값은 0.77, 첫 값은 0.72가 됩니다. 과제 최대값은 빈칸입니다.
  - **(B) 다른 통계량으로 보는 경우(예: 합친 ROC):** 0.8472를 기록에 넣고, 최대값은 0.8472가 됩니다.
- 어느 쪽으로 읽어도 현재 최대값 0.8463은 맞지 않습니다.
- Studies R34 'Largest AUROC'(0.8463)는 이 결정을 따릅니다. (A)로 정하면 D29 대기 상황이 되므로 따로 제안하지 않았습니다.

### 3. R143: 최빈값 대치의 범주 (Studies 'Missing values filled by')
- 현재 값: 'Mean or median; A fixed value'
- 제안 값: 'Mean or median; A fixed value; Another method'
- 원문 ETM140 L371-373: "missing values were imputed using the corresponding mean, mode, or zero for structured features, and filled with the string 'missing' for texts"
- L421-422에 따르면 eICU 사망 과제에도 같은 전처리를 썼습니다.
- 애매한 이유: 최빈값(mode) 대치의 코딩이 워크북 안에서 서로 다릅니다.
  - R161(성별 최빈 범주, 12라운드)은 'Another method'입니다. R176과 R72도 'Another method'를 씁니다.
  - R145("median ... or mode ... from the training set", L234-236)에는 'Another method'가 없습니다.
- 8라운드는 R143을 "평균, 최빈값, 0" 그대로 맞다고 했지만, 최빈값 부분은 판정하지 않았습니다.
- 정해야 할 규칙: 최빈값 대치는 'Mean or median'인가, 'Another method'인가?
  - 'Another method'로 정하면 R143을 바꾸고, R145도 같은 기준으로 다시 봐야 합니다.
  - Tasks R143-T01 'E. Filled by'는 Studies 값을 따릅니다.

## 오류 없음으로 확인한 연구
- **R4:**
  - 코호트 337명. 규칙은 성인, SAPS-I, 첫 24 h 중 18 h 이상의 MAP입니다(L81-87).
  - 1시간 반복 예측과 6 h 창입니다.
  - 검증은 10-fold CV입니다.
  - 회귀 계열 '0.8; 0.83'은 평균 0.80과 중앙값 0.83입니다(L171-174).
  - SAPS-I 0.77/0.65는 임상 점수라 행이 없습니다(G17).
- **R33:**
  - 최대 코호트가 빈칸인 것이 맞습니다. 58,976과 38,597은 데이터베이스 전체 수치입니다.
  - 7-fold CV입니다.
  - 사망 레이블이 원문 안에서 충돌하므로 'Sources disagree'와 6D 'Not stated'입니다(G20).
  - AUROC_records의 15개 값과 계열이 표 III와 표 V에 맞습니다. 최대값은 0.6342입니다.
- **R39:**
  - 표 3(L718-818)의 20개 AUROC_records 행이 일치합니다.
  - 과제 최대값은 0.897/0.922/0.913/0.904이고, 연구 최대값은 0.922입니다.
  - 코호트 20,000명(5,000 사례 + 15,000 대조)입니다.
  - 10-fold CV입니다.
  - 보정과 AUPRC는 없습니다.
- **R83:**
  - 표 2(PDF 6쪽)의 15개 기록 행이 일치합니다.
  - 과제 최대값은 0.742, 빈칸(G2), 0.78입니다.
  - 코호트 16,532명입니다.
  - 결측은 LOCF와 다중 대치입니다.
  - 보정 그림이 있습니다.
  - 사망 창은 24 h입니다.
  - 연구 최대값은 D29 대기입니다.
- **R92:**
  - 사망은 PR-AUC로만 보고합니다. 그래서 AUROC가 없고, 기록 행이 없으며, J는 'None of these', 모델 비교는 no입니다.
  - 코호트 13,112명입니다.
  - 8시간 격자입니다.
  - 7:1:2 분할입니다.
  - 사망률을 보고하지 않아 AUPRC는 no입니다.
- **R103:**
  - 코호트 26,226 표본입니다(L787-789).
  - 2시간 격자, 표준화와 one-hot입니다.
  - 70/10/20 분할입니다.
  - 표 2에서 Hybrid '0.857; 0.852; 0.857; 0.858', 최대값 0.858입니다.
- **R125:**
  - 코호트 81,184 ICU 체류입니다.
  - 결측은 0으로 채우고 z-score로 표준화합니다(L1230).
  - 표 5에서 Attention '0.804; 0.806'입니다. 최대값 0.824는 APACHE IVa이며, 7라운드에서 판정했습니다.
- **R157:**
  - 코호트 190,027명입니다.
  - 최댓값으로 정규화합니다(L199-200).
  - 사망 창은 240/720/2160 h입니다.
  - 표 2(PDF 6–7쪽)의 기록 8셀이 일치합니다.

## 언급만 하는 항목 (제안하지 않음)
- **R157 과제 최대값과 AUROC_records의 차이:**
  - T01 0.9029는 30 epoch 재실행 값입니다(표 D.7). 기록에는 0.9028이 있습니다.
  - T03 0.8778은 표 5의 ablation 값입니다.
  - 과제 최대값은 1·5·7라운드에서 판정했고, 기록에 넣을지는 D21 대기입니다.
- **R103:**
  - 'Specification: task'는 OI-622입니다.
  - 'Specification: evaluation'은 D23 대기입니다.
- **R34:**
  - '_NaN' 토큰은 D22 대기입니다.
  - 성인 연령 기준은 OI-733/734/736입니다.
- **R92:** 성인 기준은 OI-733/734입니다.
- **R39:** 'Specification: evaluation'은 D23 대기입니다.
- **연구 최대값(D29):** R83과 R7의 Studies 'Largest AUROC'는 D29 대기입니다.
- **AUROC_records의 Task ID 5행(R31, R35×2, R96×2):** Tasks 시트의 단일 ID와 일치하지 않습니다. 하지만 여러 과제를 묶은 키('R35-T03; R35-T01; R35-T02' 형식)라 오류가 아닙니다.

VERDICT: ISSUES_FOUND
