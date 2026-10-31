# Additional File 1 검수 라운드 3 — 검수자 claude

- 대상: `revisions/rev04_v5.77/Additional_File_1_rev04.xlsx`의 Studies, Tasks, Reporting, End_anchored, AUROC_records
- 기준: 코드북(보충자료 표 S2), AF1 Columns 시트, 통합자 규칙 G1–G23(`rounds/round02/rule_decisions_draft.md`)
- 원문: `source_map.json`의 텍스트(줄 번호는 원 파일 기준, `grep -a`로 확인)
- 제안 전체(인용, 줄 번호, 근거)는 `claude_proposals.json`에 있습니다.
  - 셀 단위 123개: error 66개, ambiguous 57개
  - ambiguous 가운데 일부는 원래 값을 유지하자는 제안입니다(proposed = current). 예: R42 Place of death, R43 6A Detail, R57 Cohort rules.
  - 제안 값은 모두 같은 열에 이미 있는 범주 이름입니다. 예외는 자유 텍스트 열(Cohort restrictions as reported, AUROC_records의 값 목록, End_anchored 새 행, R54 과제 추가 후보)입니다.
  - current 값은 모두 rev04 워크북에서 다시 읽어 일치를 확인했습니다.

## 1. 확인한 범위
- **전수 대조 R41–R60(20편):** Studies, Tasks, Reporting의 모든 코딩 셀을 원문 전문(방법, 코호트, 결과, 표, 부록 텍스트)과 대조했습니다. AUROC_records 행과 End_anchored 행도 함께 대조했습니다.
  - 대상 항목: 데이터베이스, 코호트 규모와 단위, 코호트 규칙과 제한 목록, 설계와 과제 수, 6A–6E와 Detail, 첫 예측, 반복 간격, 이력, 사망 창, 사망 장소, 입력 형태와 격자, 결측값과 플래그, 척도화, 알고리즘 계열, 모델 비교와 3.6 단계, 검증, 보정, AUPRC와 사망률, 과제별 최대 AUROC, 명세 상태, 경보 항목, Reporting 상태
- **원문의 한계:**
  - R58과 R59는 보충자료 텍스트가 없습니다.
  - R59 그림 2는 PDF가 없어 확인하지 못했습니다.
- **미결 항목:**
  - 20편에 해당하는 항목(OI-145/158/163, R57 관련)은 원문으로 다시 읽었습니다.
  - 그 밖의 open 규칙 질문(OI-142–168)에는 권고만 냅니다(4절).

연구별 error/ambiguous 개수:

| 연구 | error | ambiguous |
|---|---|---|
| R41 | 1 | 1 |
| R42 | 3 | 3 |
| R43 | 1 | 8 |
| R44 | 3 | 3 |
| R45 | 2 | 1 |
| R46 | 2 | 1 |
| R47 | 5 | 4 |
| R48 | 8 | 3 |
| R49 | 0 | 5 |
| R50 | 0 | 1 |
| R51 | 2 | 3 |
| R52 | 1 | 2 |
| R53 | 3 | 2 |
| R54 | 13 | 2 |
| R55 | 2 | 4 |
| R56 | 1 | 3 |
| R57 | 4 | 2 |
| R58 | 2 | 2 |
| R59 | 12 | 6 |
| R60 | 1 | 1 |

## 2. 오류(수정 제안) 요약

### R54 설계 (가장 큰 변경, 13셀)
- R54-T01은 끝 기준 설계입니다(EHM041 L675–683). 관찰 창은 다음과 같고, 학습과 평가에 같은 창을 씁니다.
  - 사망자: 마지막 측정 시점(eICU는 deathtime) 직전 TO시간
  - 생존자: 퇴실 직전 TO시간
- 따라서 설계를 Single-time-point prognosis에서 End-anchored prediction으로 바꿉니다.
- 함께 바뀌는 셀:
  - Studies 과제 수 1/0 → 0/1
  - 6A: Chosen by what happened after that time / time counted back from the end
  - 6B: Once, with a set gap before the end / 0–6 h before
  - 6E: Only the record placed before the end
  - First prediction: 빈칸
  - Reporting Design, Reporting E: Stated
  - AUROC_records 설정: Monitoring-oriented
  - End_anchored 시트에 새 행

### 입력 형태(G11): 주 모델 입력 대신 기준 모델의 요약값으로 코딩한 계통 오류
- R41: encounter 서열 → Events in the order recorded (EHM029 L246–249)
- R42: 방문 서열 LSTM → Events in the order recorded (EHM030 L149–150, L180–188)
- R48: 시간별 평균 시계열 → Values on a time grid, 1 h (EHM035 L188–191)
- R51: CATAN 노트 열 → Events in the order recorded (EHM037 L25–27, L364–366)

### 격자 폭이 명시되어 있는데 'not stated'로 둔 경우
- R47: "resampled into hourly rate"(EHM034 L400) → 1 h
- R57: "hourly data input during the first 48 hours"(EHM044 L489–491) → 1 h

### 모델 비교(G4)
- **R47:**
  - AUROC를 전혀 보고하지 않고 AUPRC만 씁니다(EHM034 L640–642).
  - 따라서 모델 비교 no, 단계 'No model comparison'입니다.
  - SAPS-II도 AUPRC로만 보고되었으므로 계열에서 'Clinical score, as a comparator'를 뺍니다.
- **R57:**
  - 본문의 AUROC 0.855/0.848은 인용 문헌 [27]의 값입니다(L360–366).
  - 자체 결과에는 수치 AUROC가 없으므로 모델 비교 no, 단계 'No model comparison'입니다.
- **R58:**
  - Table 2에 ST, SB, SeqSNR의 사망 AUROC가 있으므로(EHM045 L738–760) 모델 비교 yes입니다.
  - Reporting G CI는 Not stated가 됩니다.

### 코호트
- **R42 Cohort rules:** Required measurements → Another rule only. 명시된 제한은 "방문 기록 2회 이상"뿐입니다. 제한 목록 문자열에도 원문 근거가 없습니다.
- **R46 Cohort rules:** 'A minimum ICU stay'(ICU 재원 12시간 이상, EHM033 L217–220)를 추가합니다. 제한 목록에도 하한을 보완합니다.
- **R55 Cohort rules:** Required measurements → Another rule only. 명시된 제외는 측정이 지나치게 많은 2개 stay뿐입니다.
- **R60 Cohort rules:** Required measurements를 삭제합니다. 명시된 규칙은 나이 >16, ICU ≥48 h뿐입니다.
- **R59 Largest cohort:** 21,738(초록)과 21,732(결과, 표)가 충돌합니다. G2에 따라 빈칸, 단위도 빈칸입니다.
- **Largest cohort unit:**
  - R43: patients → not stated. 같은 수를 본문은 patients, Table 1은 admissions라고 부릅니다.
  - R44: hospital admissions → ICU stays. 원문은 "14 190 ICU admissions"입니다.
  - R58: hospital admissions → ICU stays. 원문은 "admissions to critical care units"입니다.

### 결측값과 척도화
- **R47:** 0/1 flag only → Carry the last value forward; Mean or median; Another method. forward fill, backward fill, 데이터셋 평균을 씁니다. backward fill은 G8에 따라 Another method입니다.
- **R45:** Carry forward; Interpolation → Another method. 원문은 "values from the closest time point"입니다.
- **R48 Scaling:** One-hot coded(정적 범주 변수)와 Binned into categories(나이 5구간)를 추가합니다.
- **R57 Scaling:** One-hot coded를 추가합니다(L933–935).
- **R48 Preprocessing fit:** Not stated로 바꿉니다. 훈련 자료에서 적합했다고 명시된 것은 Doc2Vec뿐이고, 이는 G7상 모델 단계입니다.

### AUPRC with the death rate
- R45 yes → no: 사망률 "about 9%", AUPRC "≈0.46"으로 모두 근사치입니다.
- R48 yes → no: 코호트 사망률만 있고, 분할이 무작위나 층화라는 기술이 없습니다.

### 예측 시점(G12)
- 창의 기준이 병원 입원(hospital admission 또는 hospital stay)이면 'Once, a set time after another starting point'로 바꾸고 6B Detail과 First prediction을 비웁니다.
- 해당: R48-T01(EHM035 L188–189), R53-T01(EHM039 L894–897)

### 6A(G13)
- R56-T01: 30일 초과 ICU 재원을 제외하므로(EHM043 L585–587) Chosen by what happened after that time입니다.
- R59-T01–T03: 사건이 ICU 재원 이후인 환자를 제외하고, 양성 시점을 사건에서 거꾸로 셉니다(EHM197 L158, L190–192). 따라서 Chosen by what happened after that time입니다.

### 6E(G14)
- R44-T01: 시점별로 따로 계산한 AUROC이므로 At selected prediction times only입니다.

### AUROC
- **R59:** 사망 AUROC가 본문에 있습니다(EHM197 L308). 그런데 Studies와 Tasks의 AUROC가 빈칸입니다.
  - 과제별 값: T01(h12) 0.982, T02(h3) 0.990, T03(h6) 0.984. 연구 최대값은 0.99입니다.
  - J에 AUROC for the task를 추가합니다.
- **R44 AUROC_records:** 현재 초록의 8개 값만 있습니다. Figure 3 표의 시점별 AUROC 28개를 모두 넣어야 합니다. 최대값 0.88과 첫 값 0.73은 그대로입니다.

### 계열(G6)
- R51: Not stated를 삭제합니다. HAN w/ seg.는 계층적 attention network로 기술되어 있습니다.
- R52: SMOTEBoost는 나무 앙상블과 KNN을 결합한 이질 앙상블입니다. 따라서 Tree ensemble → Other입니다.
- R55: Dynamic DeepHit는 RNN이므로 Deep learning을 추가합니다.

## 3. 애매한 값과 필요한 규칙 결정
1. **그림으로만 있는 AUROC와 근사 AUROC:**
   - R43은 AUROC가 그림에만 있습니다. 본문 수치는 "80% AuROC"뿐입니다.
   - R45는 "≈0.82"입니다.
   - 근사 사망률은 인정하지 않는 규칙이 있지만, 근사 AUROC나 그림만 있는 비교를 G4의 모델 비교로 인정할지에 대한 규칙은 없습니다.
   - Reporting G AUROC가 그림만 있는 과제에서 Stated로 코딩된 사례(R61, R126 등)와 R43 'Not stated'가 일관되지 않습니다.
   - 권고: R43은 수치 없음(비교는 현재 yes 유지 여부를 결정), R45 0.82는 유지
2. **과제 구조:**
   - R44: 입실 후 시점별 평가와 퇴실 전 스냅샷 평가를 G15에 따라 T02(end-anchored)로 분리할지 정해야 합니다.
   - R54: TO=8/16/24 h 창별 AUROC를 과제로 추가할지 정해야 합니다(R75, R162 선례).
   - R52: Unclassified를 Single-time-point로 바꿀지 정해야 합니다. 입원당 기록 하나이지만 SMOTE가 평가 자료에 들어갔을 가능성이 있습니다.
   - R60: 입력 창이 '입원 후 48 h'와 '퇴원 전 48 h'로 서로 다르게 기술됩니다. 6B에 Sources disagree 값이 없으므로 G20을 유추해 Not stated로 할지 정해야 합니다.
3. **병원 재원 기준의 6A와 코호트 규칙(R48, R53):**
   - 최소 병원 재원 조건을 'A minimum ICU stay'로, 6A를 'Still in the ICU and alive / minimum ICU stay …'로 볼지 정해야 합니다.
   - 대안은 Another rule / another selection입니다.
4. **6A Detail:**
   - 상한 재원 규칙(R56-T01)의 후보: 'ICU stay longer than the prediction time'(R28, R145 선례) 또는 'another selection'(G13 문언)
   - 사망자만 끝 기준으로 고른 경우(R59)의 후보: 'time counted back from the end' 또는 'another selection'
   - R41의 '마지막 encounter 제거 후 2회 이상 입원'은 G13을 적용할지, R30/R97처럼 Another rule로 둘지 정해야 합니다.
5. **AUROC_records 하위 계열:**
   - R49 baseline multimodal: GRU + 임베딩 결합이라 CNN이 없습니다. Hybrid로 둘지 Recurrent로 옮길지 정해야 합니다.
   - R55 Dynamic DeepHit: Survival model 또는 Recurrent network
   - R56 AttDMM/DMM: 주 모델이 행에서 빠져 있습니다. State-space model 또는 Hybrid network 가운데 정해야 합니다.
   - R51 HAN w/ seg.: 불명확 계열인지 Recurrent인지 정해야 합니다.
   - R53: ablation 표의 AUROC를 넣을지 정해야 합니다(G4/G17).
6. **결측값:**
   - R57의 마스크가 "imputation을 표시"하므로 값은 채워졌으나 방법이 기술되지 않았습니다. 워크북에는 'Filled in' + 방법 빈칸 사례가 없습니다.
   - 0/1 flag only를 Not stated로 바꾸는 것을 권고합니다.
7. **Preprocessing fit:**
   - R44: "Population means in the datasets"
   - R47: "mean value from the dataset"
   - 둘 다 훈련 자료 밖에서 적합한 것으로 볼지 정해야 합니다.
8. **사망률:**
   - R55는 무작위 분할이고 "91% of stays do not end in death"라고 씁니다. 이를 근사치로 볼지 정해야 합니다(인정하면 yes).
   - R59는 사망률이 3.6%/8.4%와 3.12%/10.04%로 충돌하므로 no를 권고합니다.
9. **기타:**
   - R43 기간 사망: 사망 장소를 'Death in any place'로 볼지 정해야 합니다. 워크북 관례가 섞여 있습니다.
   - R46: 검증이 'training set'이라는 언급뿐이라 Not stated 후보입니다.
   - R49와 R50: 같은 저자, 같은 파이프라인인데 단위와 격자가 서로 다르게 코딩되어 있습니다. 둘을 맞춰야 합니다.
   - R55 6C와 R58 6C: 'Everything since ICU admission'은 추론으로 보입니다.
   - R55 who is included: 수정 내용이 기술되지 않은 파이프라인이므로 G21을 유추하면 Partly specified입니다.
   - R58 단계 4/5: bootstrap 표본에서 한 쌍대 Wilcoxon 검정이 5단계에 해당하는지 정해야 합니다.
   - R59 Scaling: 정규화 언급이 노이즈 실험에만 있습니다.
   - R52 Value availability: 현재 입원의 코드를 사용하는지 서술이 충돌합니다.
   - R46, R49, R50의 '30 h 이상 자료' 규칙: 코호트 규칙 Required measurements로 둘지, 6A 규칙으로만 둘지 정해야 합니다(G18).

## 4. 미결 항목에 대한 결정 제안
- **OI-145 / OI-158 / OI-163 ("One ICU stay per patient"의 범위, 이 라운드의 R57 포함):**
  - R57 원문(EHM044 L325–330): "The admissions with transfers between different ICU units, or multiple ICU stays, are removed. … These steps reduce the dataset to 42,276 ICU stays of 33,789 unique patients."
  - 환자당 재원 하나를 고르는 진술이 없고, 재원 수가 환자 수보다 많습니다. 문언상 'One ICU stay per patient'가 아닙니다.
  - 권고: 이 범주는 환자당 하나(또는 환자의 첫 ICU 재원)를 명시한 경우로만 한정합니다. 입원 단위 규칙은 'Another rule'로 둡니다. R24, R40, R57, R66, R84, R89, R101, R102, R140에 일괄 적용합니다.
  - 다만 코드북 S2 범주명이 'First ICU stay'이므로, 통합자가 '입원당 첫 ICU 재원'도 포함하기로 정하면 현재 값을 유지합니다. 어느 쪽이든 전체에 하나의 규칙을 적용해야 합니다.
  - 이 라운드의 제안 파일에는 R57을 ambiguous(현재 값 유지, 결정 대기)로 넣었습니다.
- **OI-142 (R21-T01):** 권고는 End-anchored(간격 미기술)입니다. "three latest SOFA scores"는 재원 끝에서 거꾸로 센 배치이므로 G15의 '최종 시점 배치는 end-anchored 우선'을 적용합니다.
- **OI-143/144 (R23):**
  - 사망률 분모로 인쇄된 42,276이 그 과제의 코호트로 제시되어 있으면 G3의 '인쇄된 분석 수'로 인정합니다. 단위는 원문대로 patients입니다.
  - 인정하지 않으면 빈칸입니다. 같은 규칙을 OI-146과 OI-152에도 적용합니다.
- **OI-146 (R24), OI-152/153 (R37):**
  - 보고서가 그 과제에 쓴다고 명시한 공통 코호트는 분석 코호트로 인정합니다.
  - R24: "To prepare the root cohort for decompensation"이므로 42,276 ICU stays입니다.
  - R37: "We use the cohort of 33,678 unique patients"이므로 33,678 patients입니다.
- **OI-147 (R29):** 권고는 0.8451입니다. 50회 반복 분할 가운데 한 곡선의 값(0.8505)은 G16이 제외하는 fold 값과 같은 성격입니다.
- **OI-148/149 (R29):**
  - 전체 10일 서열 평가(단일 시점, 수치 AUROC)와 일별 갱신 평가(반복, AUROC는 그림에만 있어 빈칸)는 기록 구조가 다른 별개의 평가이므로 두 과제로 코딩하기를 권고합니다.
  - 아직 관측되지 않은 날을 최신 값으로 채우는 것은 예측 설계의 일부이므로 Carry forward로 코딩하지 않습니다.
- **OI-150 (R30 등):** 다중 존재 코딩(multi-hot)은 G9의 '파생 지시변수'에 해당하므로 One-hot이 아닙니다(None of these stated). round02의 OI-140 권고와 같습니다.
- **OI-151 (R34):** 결측을 별도 토큰으로 표시하는 것은 값을 채우지 않는 표시입니다. 따라서 Studies는 '0/1 flag only', Tasks E는 'Marked with a 0/1 flag only'입니다.
- **OI-154–157, 159–162 (R39), OI-166/167 (R164), OI-131:**
  - Reporting F. Missing-value handling은 Stated로 둡니다. S2 증거 상태의 'stated as absent'에 해당합니다.
  - Studies/Tasks E는 저자가 'None (stated)' 값을 추가할 때까지 Not stated입니다. 값 추가를 권고합니다.
- **OI-164 (R1):** 완전 사례 제외도 명시된 결측 처리이므로 Reporting F는 Stated입니다. E는 해당 범주가 없어 Not stated이고 note에 기록합니다. OI-131의 새 값과 함께 결정합니다.
- **OI-165 / OI-110 (R20):** 권고는 과제 추가입니다('all tasks of an eligible report were coded'). AUROC는 그림에만 있어 빈칸입니다.
- **OI-168 (R173 CDSL):** 권고는 추가하지 않는 것입니다. CDSL은 "4479 patients hospitalized with confirmed or suspected COVID-19"이고 나이가 0세부터입니다(R173 원문 L299–312). ICU 코호트가 아니고 특정 질환 코호트이므로 적격 기준(main.tex L75)을 충족하지 않습니다. 따라서 DB 값 문제도 생기지 않습니다.
- **OI-043–OI-138 (decided, structural)과 OI-169–175 (accepted, pending channel):** 결정이 이미 있고 채널 구축만 남았으므로 추가 의견은 없습니다.

## 5. 계통적 문제(20편 밖 점검 권고)
- 방문, encounter, 노트 서열을 주 모델이 받는데 'Summary values'로 코딩한 연구가 있습니다. R61처럼 'a number of earlier hospital stays'로 코딩된 연구들을 점검해야 합니다.
- 끝 기준 창(사망 또는 퇴실 직전)을 'at 48 h' 단일 시점으로 코딩한 사례가 있습니다(R54).
- G12가 고르게 적용되지 않았습니다. 병원 입원 기준 창을 ICU 입실 기준으로 코딩한 사례가 있습니다.
- G13의 우선 규칙이 누락된 사례가 있습니다(R56-T01, R59, 그리고 20편 밖의 R145-T02–T06).
- 주 모델 AUROC가 AUROC_records나 Tasks에서 누락된 사례가 있습니다(R56, R59). 시점별 그림 표의 값도 누락되었습니다(R44).

VERDICT: ISSUES_FOUND
