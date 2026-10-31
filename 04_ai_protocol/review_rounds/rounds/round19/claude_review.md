# 19라운드 검수 (Claude) — rev20_v5.93 수렴 확인

## 확인 범위
- (가) rev20에서 바뀐 셀 3개를 원문과 다시 대조했습니다.
- (나) 무작위로 뽑은 10편(R19, R48, R72, R73, R100, R118, R149, R150, R171, R176)의 Studies, Tasks, Reporting, AUROC_records 셀을 모두 처음부터 원문과 대조했습니다. 이미지로만 된 표와 그림은 PDF를 렌더링해 읽었습니다.
- (다) OI-774(R24-T02의 최대 AUROC 0.777)를 PDF 그림으로 확인했습니다.
- 다시 제기하지 않은 항목: open_items.json에서 keep 또는 resolved로 끝난 항목, 각 라운드 integration.md에서 판정한 항목. 저자 결정을 기다리는 D18–D30 항목과 D10과 함께 반영할 연도도 제기하지 않았습니다.

## (가) rev20 변경 셀
- **Tasks R35-T03 'J. Results reported' = 'AUROC for the task'**: 맞습니다. 과제 최대값은 G2 상충(0.917 대 0.919)으로 비어 있지만, AUROC가 인쇄되어 있으므로 OI-728 규칙에 따라 J에 반영합니다.
- **AUROC_records R35 ICU24 Tree ensemble = '0.842; 0.904; 0.832; 0.882; 0.885'**: 맞습니다.
  - PDF 14쪽 표 10(특징 선택 후, 24시간)에서 확인한 값: RF 0.832, Bagging 0.882, Boosting 0.885.
  - 0.842(RF 24시간)는 표 9와 본문 L953-954에 있고, 0.904(Boosting 24시간)는 표 9와 본문 L971-972에 있습니다.
  - Bagging 0.916/0.911은 2라운드에 G2로 제외되었고, 이번에도 그대로입니다.
  - 'AUROC used (largest)' 0.904와 'First-listed AUROC' 0.842도 맞습니다.
- **Reporting R108-T01 'G. AUROC reported (study)' = 'Stated'**: 맞습니다. EHM103 그림 13의 표에 수치 AUC가 인쇄되어 있습니다(0.926583, 0.998644, 0.991809).

## (다) OI-774: R24-T02 (IHM24score, SAPS 첫 24시간)
- **0.777은 원문에 인쇄된 값입니다.** PDF 6쪽 그림 2의 'In-hospital Mortality' 표에 다음 값이 있습니다: SAPS 0.720, APS-III 0.750, OASIS 0.760, **SAPS-II 0.777 (0.776, 0.777)**. EHM012 L432-433에 따르면 이 점수들은 "computed on the first 24 hours of the stays"입니다. 따라서 R23 규칙(그림의 AUROC는 수치가 인쇄된 경우만 사용)과 R25 규칙(비교군으로 보고한 임상 점수도 과제 최대값 후보)에 따라 과제 최대값 0.777은 맞습니다. **과제 최대값을 비우지 않습니다.**
- **AUROC_records에 'Clinical score, as a comparator' 행도 추가하지 않기를 제안합니다.**
  - G17은 임상 점수를 AUROC_records에서 제외합니다.
  - rev20 AUROC_records의 'Algorithm family' 열에는 이 범주 값이 없습니다(기존 범주는 Attention or transformer부터 Tree ensemble까지 11개).
  - 같은 구조의 선례가 있습니다. R9-T01(0.83, 기록 최대 0.82)과 R125-T01(0.824, 기록 최대 0.806)도 과제 최대값이 임상 점수에서 나왔고 AUROC_records에 행이 없습니다.
  - 따라서 R24-T02는 '과제 최대 AUROC는 있으나 AUROC_records 행은 없는 과제'로 남는 것이 규칙과 맞습니다.
  - 자동 일관성 점검에서 예외로 처리하는 것이 좋겠습니다. 셀 변경이 없으므로 proposals에는 넣지 않았습니다.
- OI-774는 '변경 없음(keep)'으로 닫기를 제안합니다.

## (나) 무작위 10편: 오류(수정 제안, 3셀)
1. **Studies R19 'Missing values filled by'**
   - 현재: 'Carry the last value forward; Mean or median'
   - 제안: 'Carry the last value forward; Mean or median; Another method'
   - 근거: EHM009 L807-810, "we performed forward and backward imputation ... mean imputation"
   - G8(OI-118)에 따르면 backward filling은 'Another method'입니다. 1라운드에서 잘못된 'Interpolation'을 지울 때 'Another method'를 넣지 않은 것으로 보입니다.
   - 이 연구 값을 따르는 Tasks R19-T01–T09의 'E. Filled by'는 따로 쓰지 않았습니다.
   - GPT 검수자도 같은 제안을 했습니다.
2. **Tasks R118-T01 '6D. Detail'**
   - 현재: 'which stay not clear'
   - 제안: 'hospital stay'
   - 근거: ji2025ehr.pdf 1쪽 초록, "In-Hospital Mortality (IHM)". PDF는 이미지뿐이고 EHM115.txt에는 텍스트가 없습니다.
   - R30 규칙(라벨 이름이 사망 장소를 밝힘)에 해당합니다.
   - 6라운드 수용 변경(rounds/round06/accepted_changes.json, R118-T01 6D)의 why에 "6D Detail 'hospital stay', Place of death 'Hospital death' ... follow"라고 적혀 있지만, rev08에서는 6D 주 값만 반영되었습니다. 수용했으나 반영하지 않은 변경이므로 재제기가 아닙니다.
3. **Tasks R118-T01 'Place of death counted'**
   - 현재: 'Not stated'
   - 제안: 'Hospital death'
   - 2번과 근거가 같습니다.

## 오류 없음으로 확인한 연구
- **R48, R72, R73, R100, R149, R150, R171, R176**: 모든 셀이 원문 또는 이전 판정과 맞습니다.
  - R72: AdaCare 제외는 4라운드 판정이고 R33과 맞습니다.
  - R100: 6D 'Not stated'에 사망 창 240시간이 따로 코딩된 것은 코드북 S2와 맞습니다.
  - R149: AUPRC는 분할이 무작위나 층화로 명시되지 않아 'no'입니다.
  - R150: 'admission'으로 쓰였지만 같은 문장에 'throughout each ICU stay'가 있어 First prediction 5를 유지합니다.
- **R19의 나머지 셀**은 모두 맞습니다.
  - AUROC_records T01–T09는 표 9–17과 값 단위로 일치합니다. Super Learner는 G6에 따라 제외되어 있습니다.
  - 과제 최대값과 연구 최대값 0.941도 맞습니다.
- **R118의 나머지 셀**은 PDF 14쪽 전체를 렌더링해 확인했고 모두 맞습니다.

## 애매한 값 (proposals에 넣지 않음)
- **R19 New SAPS-II와 SOFA-LR**: G5에 따르면 자료로 재보정한 같은 식은 회귀 모델입니다.
  - EHM009 L1043-1053에서 New SAPS-II는 "defined by Pirracchio ... obtained by fitting a main-term logistic regression"이고, SOFA는 "regressing the mortality on the SOFA score"입니다.
  - 두 경우 모두 이 연구의 자료로 다시 적합했다고 명시하지 않았습니다. 그래서 '원문에 명시된 것만' 규칙에 따라 현재 코딩(임상 점수, AUROC_records 제외)을 유지했습니다.
  - 회귀로 볼 경우 LR 셀에 값이 추가되지만, 과제 최대값과 연구 최대값은 바뀌지 않습니다.
  - 통합자가 G5 적용 범위를 정할 때 참고하십시오.

## 문제로 세지 않은 항목 (언급만)
- 저자 결정 또는 규칙 결정을 기다리는 항목:
  - OI-555 R48 'Specification: who is included'(D23)
  - OI-733 R149와 OI-719/OI-734 R171의 'adult' 하한 연령 규칙
- R100 연도(2024 대 2026 Vol. 33): D10과 함께 반영할 사항입니다.

VERDICT: ISSUES_FOUND
