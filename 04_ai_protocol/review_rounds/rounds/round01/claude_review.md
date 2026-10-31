# Additional File 1 검수 라운드 1 — 검수자 claude

대상: `revisions/rev02_v5.75/Additional_File_1_rev02.xlsx` (Studies, Tasks, Reporting, End_anchored, AUROC_records)
기준: 코드북(보충자료 표 S2, `paper/supplement.tex` L60–92), AF1 Columns 시트, 본문 정의(main.tex L96–100)
원문: `source_map.json`의 텍스트(줄 번호는 원 파일 기준). 한 줄짜리 HTML 원문인 R2, R3, R12는 `fold -s -w 300`로 접어 만든 사본의 줄 번호를 썼고, `"wrapped L"`로 표기했습니다.
제안 전체(인용, 줄 번호, 근거)는 `claude_proposals.json`에 있습니다. 항목 294개: error 141, ambiguous 153. 이 숫자는 셀 단위입니다. 연구 수준 값이 과제 행마다 복제되어 있어, 한 가지 발견이 여러 셀로 셉니다.

## 1. 확인한 범위

- **전수 대조 R1–R20:** Studies, Tasks, Reporting, End_anchored, AUROC_records의 모든 코딩 셀을 원문과 대조했습니다. 대상 항목은 데이터베이스, 코호트 규모와 단위, 코호트 규칙, 설계와 설계별 과제 수, 6A–6E와 코딩 필드(첫 예측, 반복 간격, 이력, 사망 창, 사망 장소), 입력 형태와 격자, 결측값, 척도화, 알고리즘 계열, 모델 비교, 검증, 보정, AUPRC와 사망률, 과제별 최대 AUROC와 AUROC_records, 3.6 항목, Reporting 상태입니다. 시트 사이의 내부 일관성도 함께 봤습니다.
  - 원문과 맞는 것으로 확인된 주요 값의 예:
    - 코호트: R1 13,164, R5 19,308, R7 3,287, R8 453, R18 21,911 ICU stays, R19 35,637, R20 37,787 admissions
    - R18 AUROC_records 36개 셀(Table 2)
    - R19 AUROC_records 전체와 최대 0.941
    - R10 End_anchored 인용과 쪽수
    - R5의 9개 과제 AUROC
- **미결 항목:** OI-026–OI-048 23건을 모두 원문에서 다시 읽었습니다(3절).

## 2. 오류(수정 제안) — 이번 라운드 연구

**A. 계통적 오류: 모델을 비교했는데 "Two or more models compared = no"로 코딩됨**
- 해당 연구와 근거:
  - R3: 5개 모델, wrapped L89–93
  - R7: SVM/ANN/RF/k-NN/AdaBoost, EHM216 L560–582
  - R12: LR/LASSO/L2/GB, wrapped L43
  - R14: LR/NN/CRF/M1–M4, EHM005 L453–456
  - R16: GRU vs LSTM, EHM007 L251–253
  - R17: 3개 중첩 모델, "All comparisons between models were based on 95% CIs", EHM205 L376
  - R19: SAPS-II/SOFA, Super Learner, FFN, RNN, MMDL, EHM009 L1353–1354
  - R20: MLP/RF/GBC/LSTM/CNN-LSTM/LR, EHM010 L315–318
- 각 연구에서 함께 바꿀 셀:
  - Studies: → yes
  - Model comparison: highest step met: → "1. Compared two or more models"
  - Tasks H: → yes
  - Reporting G(CI of the AUROC difference): "Does not apply" → "Not stated"
- 내부 모순 근거: R7, R19, R20은 이미 AUROC_pairs에 level-1 쌍이 있습니다.
- `tools/build_codex_af1_recheck.py` L175–176은 R7을 yes로 바꾸고 계열을 "Deep learning; Tree ensemble; Support vector machine; Other"로 정했는데, rev02에는 이 수정이 반영되어 있지 않습니다. 이전 결정이 빠진 것으로 보입니다.

**B. AUROC 값**
- **R1:** AUROC_records의 Feedforward 셀에 Table 4 **training set** AUC(84.02/86.42/88.15, EHM209 L468–474)가 들어 있습니다. 시험 자료의 ANN 최대는 87.12(Table 5, L524–529)입니다.
  - 과제: 0.8815 → 0.8712
  - Studies: 0.881 → 0.871
  - 셀의 최대값과 첫 값: 0.8712
- **R4:** 정규화 LR의 시간별 위험 AUC "mean 0.80(median 0.83)"(EHM212 L171–174)가 누락됐습니다. Tasks/Studies 최대 AUROC, J, Reporting G AUROC, AUROC_records 행이 모두 빠져 있습니다. 평균과 중앙값 중 무엇을 쓸지는 규칙 결정이 필요합니다.
- **R12:** 수치 AUROC가 있는데 모두 비어 있습니다.
  - T01: Table 3, GB 0.927, LR 0.896/LASSO 0.892/L2 0.897 (wrapped L70)
  - T03: Table 4, GB 0.920 (wrapped L75)
  - Reporting은 이미 "AUROC reported = Stated"라서 시트끼리도 어긋납니다. J, AUROC_records, level-1 쌍도 추가해야 합니다.
- **R17:** Table 2 외부검증 0.923(EHM205 L481, L431)이 pooled 0.922보다 큽니다. 0.922 → 0.923로 바꾸고, AUROC_records에 Table 2 값을 넣어야 합니다. 이 변경은 R17–R10 쌍에도 영향을 줍니다.
- **R20:** AUROC_records에 LSTM 0.907, MLP 0.816(L330–335)이 빠졌습니다. 최대값은 그대로입니다.

**C. 데이터, 코호트, 입력**
- **R3 Databases:** "MIMIC-II; A hospital's own data" → "MIMIC-II". 원문에는 MIMIC II만 나옵니다.
- **R2:** 0/1 missingness flag 누락. 원문은 "binary indicator variables that marked the presence or absence…"(wrapped L22)입니다. Studies와 T01/T02 모두 yes로 바꿉니다.
- **R7:**
  - 계열에 Tree ensemble(RF, AdaBoost)과 Other(k-NN)를 추가합니다.
  - Cohort rules: "A minimum ICU stay"를 추가합니다(day-5 이후 ICU 재원, L432–435). "Required measurements"와 "Some ICU types excluded"는 원문 근거가 없습니다.
- **R20:**
  - 계열에 Regression(LR 기준선, L455–456)을 추가합니다. SVM은 근거가 약합니다.
  - Cohort rules에 lower age limit(18세, L119–121)을 추가합니다.
- **R13:** 입력 형태 "Summary values" → "Events in the order recorded". 주 모델 GRNN-HA는 ICD 코드의 순서 정보를 씁니다(EHM004 L376–378).
- **R15:** Scaling "None of these stated" → "Binned into categories". SAPS-I 범위로 양자화합니다(EHM006 L149–151). Reporting F 변환도 Stated로 바꿉니다.
- **R19:**
  - 입력 형태 → "Values on a time grid". 주 모델 MMDL이 1시간 간격 시계열을 GRU에 넣습니다(L1280–1296, L795–796). Studies와 T01–T09 모두 해당합니다.
  - 격자폭은 애매합니다(L796의 1 h와 L799의 "each day"가 충돌).
- **R10:**
  - T02 6D "Death within a set time after the prediction time"과 T04 6D "Not stated"는 원문의 유일한 결과 정의 "die in the ICU"(EHM002 L199)와 맞지 않습니다. 둘 다 "Death before the end of the stay / ICU stay"로 바꾸고, T04 Reporting D는 Stated로 바꿉니다.
  - T01/T02 이력 1024 steps × 60 s = 17.07 h(L145, L206)가 명시되어 있습니다. 6C, History, Reporting C를 함께 바꿉니다.
- **R18-T05:** 6A Detail "minimum ICU stay to a set hour"는 틀렸습니다. day 1에는 제외가 없습니다(L264, L319, L436–438).

## 3. 미결 항목 결정 제안

| ID | 제안 | 요지(근거) |
|---|---|---|
| OI-026 R19 | **수정** | "dies within 30-days or 1 year after being discharged from the hospital"(EHM009 L841–847)에 따라 T01/T02/T04/T05 6D → "Death within a set time of another starting point", Detail "from hospital or ICU discharge", Reporting D → Stated. 사망 창 T04/T05 720 유지. 1년 창(8760)은 워크북 전체에서 비워 두었으므로 규칙 결정 필요(R5-T01..T03도 같음). |
| OI-027 R56-T02 | 규칙 결정 | end-anchored 유지(우선 규칙, main.tex L82). 6B "Once"는 "intervals of 2 hours"(EHM043 L625–633)와 충돌. 권고 A: "Repeatedly, at a set repeat interval", Detail "every 2 h, lead −120 to 0 h". 6E 유지. |
| OI-028 R26 | **수정** | 첫 예측 24 h는 6 h 일정에만 명시(EHM200 L134). T01/T02 First prediction 비움. T02 History "24; 48"도 상속값으로 보임. |
| OI-029 | **수정/유지** | R7: G → Not stated(모델 비교 있음, Wilcoxon 검정은 G 점수에 대한 것). R9: Not stated 유지(DeLong은 짝 검정일 뿐 차이의 CI가 아님, L303–304). R28: 임상점수 기준선과의 비교를 "모델 비교"로 셀지 규칙 결정 필요(R9/R47/R157/R163은 yes, R15/R168/R28은 no로 불일치). yes로 정하면 G → Not stated. |
| OI-030 R164 | **수정** | RETAIN은 "An attention mechanism"으로만 기술(EHM162 L450) → Attention/transformer. StageNet = LSTM + conv(L507–509) → Hybrid. AUROC_records의 Recurrent 행 삭제, Hybrid 행 신설. |
| OI-031 R35 | 규칙 결정 | MLP/DT/LR/LDA/KNN을 LR 메타분류기로 stacking(EHM022 L1059–1061)한 것은 신경망이 아니므로 "Hybrid network"는 틀림. 권고: "Other". Not stated는 빠지고, 0.933 Hybrid 행은 AUROC_records에서 삭제. |
| OI-032 R173 | **수정** | MeTra, MMFusion = attention(EHM174 L586–592, L878), MedFuse = ResNet + LSTM(R141 관례에 따라 Recurrent; 대안 Hybrid). "Not stated" 삭제, AUROC_records 보완. 또 "Two or more models compared = no"가 기준선 비교(L562–585)와 모순. |
| OI-033 | 유지(+R141 두 셀 수정) | DAFT, IP-Net, IPNet은 구조 미기술이므로 Not stated 유지. R27 "linear classifier"도 유지 권고. R141 셀 수정: SeFT(구조 미기술, L1975–1976)를 Attention에서 빼고, Flat(BERT + LSTM, L1986–1990)은 Hybrid로. 최대값은 바뀌지 않음. |
| OI-034 R150 | 유지 19,573 | 다른 연구도 데이터베이스별 최대를 코딩(R145, R174, R175). 78,292는 인쇄된 값이 아님. 별건: Databases의 "A hospital's own data"는 원문 근거를 찾지 못함. |
| OI-035 R21 | 규칙 결정 | Methods 1,304(EHM202 L226)와 Results 4,500(L364)이 충돌. R22에 쓴 "methods figure wins"가 상시 규칙이면 1,304 patients, 아니면 비워 둠. |
| OI-036 R141 | 유지 20,259 | 21,139는 "before multimodal pairing" 단계의 수(EHM133 L662–682). 본문 표를 부록(5,950)보다 우선. |
| OI-037 R177 | 규칙 결정(4,293 권고) | 이전 재독 정정: 총 12,000은 원문에 인쇄되어 있음(EHM183 L774). 하위집단별 학습이라 4,293을 유지하는 쪽이 R67 등 관례와 일치. "제외 없는 전체 코호트" 규칙이면 12,000. |
| OI-038 R133, R179 | 유지 200,859 | 외부검증 전체 DB를 이미 다른 연구에서 셈(R174, R178). |
| OI-039 R67 | **수정 3,087 → 726** | "This reduced the number of MICU patients to 726"(EHM054 L163–165), Table 3 82 + 644. Cohort rules에 ≥64 h 자료 조건 추가 필요. |
| OI-040 R61 | 규칙 결정(비움 권고) | 0.9247은 세 결과를 평균한 하나의 AUROC(EHM047 L563–564). R126 무효화 규칙과 일관되게 T01–T03과 Studies 최대값(0.925)을 비움. |
| OI-041 R5 | 유지 0.77, 0.8 | 본문의 "best" 값(EHM214 L285–287). Table A.2는 일부 시간창만 싣고 있어 표 최대(0.760)가 본문 best보다 낮음. |
| OI-042 R35 | 유지(표 값) | 0.917/0.920/0.933과 LR 0.898. 본문의 LR "0.922"는 Table 7의 MLP precision을 잘못 옮긴 것(PDF p.12, p.18 확인). |
| OI-043 R10 | 규칙 결정 | T02/T04는 T01/T03을 survival 라벨로 다시 코딩한 것(같은 Table 1 값). 권고 A: 삭제(324 → 322 과제, end-anchored 37 → 36, 단일시점 209 → 208; 본문 수치 변경). 행을 유지하면 B: 6D를 ICU death로 수정(2절). |
| OI-044 R151 | 유지(비움) | AUROC가 정의된 9개 과제 중 어느 것과도 연결되지 않음(ETM149 L713–759). |
| OI-045 R157 | 유지 240 | 창 길이는 시작점과 별도로 코딩(S2 L73). 같은 방식으로 코딩된 과제가 20개 더 있음. |
| OI-046 R72 | **수정(단위)** | 366,504 유지. 같은 수를 "hospitalized samples"(EHM059 L548–552)와 "patients"(Table I)로 부르므로 단위 → "not stated". |
| OI-047 | 유지 | 실제로 "not stated" 단위는 7개 연구(R36, R50, R81, R110, R163, R167, R171)이고 모두 확인함. R72가 8번째가 됨. R36 "cases"는 "other" 후보. |
| OI-048 | **수정 1셀** | 실제 "Sources disagree" 계열 Tasks 셀은 54개(사망 장소 31, 6E 23)이고, 141은 6A "Not stated" 개수와 같아 원장 표기 오류로 보임. 18개 연구의 20셀을 표본 확인해 1셀 오류(5%): R79-T01 Place of death → "Hospital death"("The hospital death is marked as positive", EHM194 L636–638). |

## 4. 애매한 값(규칙 결정 필요)

1. **입력이 일별 요약을 이어 붙인 형태인 경우:** "Summary values"인가 "Values on a time grid(24 h)"인가. R6(2 h 간격 요약), R7(day 1–5 값), R18 누적 모델 T01–T04, R20(첫 입력 x19는 1 h 격자).
2. **학습 자료에만 맞춘 특징 추출이나 정렬 단계를 전처리 적합(preprocessing fit)으로 칠지:** R5 LDA(L179–182), R8 SVAR과 odds-ratio 정렬(L121–125, L164–166). 반대 방향의 사례: R11은 특징 선택을 "on the whole dataset"(L207)에서 했으므로 fitted beyond를 검토해야 함. R18은 MICE를 fold로 나누기 전에 전체 자료에 적용했음(L388).
3. **임상점수만을 비교 대상으로 둔 경우와 같은 모델에 특징 세트만 다르게 한 경우를 모델 비교로 칠지:** R4(SAPS-I), R15(SAPS-I), R28, R5(같은 SVM에 특징 세트만 다름). 과제 최대 AUROC에 임상점수 값을 넣을지: R9-T01은 0.83이 APACHE IV 값이고, 점수가 아닌 모델의 최대는 0.82. R1의 LR SAPS II(고정 계수)는 점수로 볼 수 있음.
4. **6A, 예측 시점 정의:** R18 day-d 모델은 24(d−1) h 재원만 요구하는데 예측 시점은 24d h로 코딩되어 있어 "alive at prediction time"이 성립하지 않을 수 있음(L319). R9 6A Not stated는 같은 연구진의 R8 "Another rule"과 불일치. R7 첫 예측 120 h는 실제로는 5번째 오전 5시 SOFA 기준(시계 시각)임. R11 T01 "at 24 h"는 집계가 23시에 시작함.
5. **6E:** R5 반복 과제와 R4는 12시간 창마다, 시간마다 따로 AUROC를 계산함. "Every record over the ICU stay"인지 결정 필요. R11-T02의 0.78은 전체 이력으로 계산한 값임.
6. **사망 창 1년(8760 h)을 코딩할지:** R5-T01..T03, R19-T01/T02. R5 기준선 과제의 History 0은 6C Detail "length not stated"와 모순됨.
7. **보정:** R7 Fig. 11(belief 대 precision의 신뢰도형 그림), R9 HL p 값(예측 모델이 아니라 연관 모델에 대한 값).
8. **선택 실험의 명세:** R9 "fully specified = yes"(전체 2개 연구 중 하나라 본문 수치에 영향). fold 구성과 전처리 세부가 원문에 없음. R19는 ± 값을 SE(L1308)와 SD(L1400)로 다르게 불러 "Sources disagree" 후보.
9. **코호트:**
   - R11 13,923: 실제로 학습과 평가에 쓰인 것은 최대 2,500명 무작위 표본.
   - R12 단위: 같은 50,488을 ICU stays, patients, admissions로 부름 → "not stated" 후보.
   - R14 단위: "records".
   - R12 cohort rules: flowsheet 자료 존재를 요구 → Required measurements 후보.
   - R17 Databases: MIMIC은 인용 11(MIMIC-III 논문)로만 식별됨.
   - R18 day별 제외: minimum ICU stay로 볼지.
10. **기타:**
    - R12-T03 "random time"의 단일 창은 Unclassified로 둘지 single-time-point로 볼지. R12 History "24; 24"와 "4; 24"는 lab 확장을 더하면 24; 48과 4; 28. R12-T02와 T03 코딩 불일치.
    - R2-T02 일별 예측의 설계.
    - R3 고중증 하위집단 0.91을 셀지.
    - R7 Fig. 5b 캡션 값(SVM 0.786)과 본문 값(0.770)의 충돌.
    - R19 Super Learner가 "Hybrid network" 셀에 섞여 있어 First-listed AUROC가 달라짐. "Interpolation"은 원문에 없고 backward fill만 있음.
    - R10 T03/T04 설계: 기록 끝까지의 전체 파형을 요약함.
    - R11 6D: 라벨 정의가 없음.
    - R20의 30일, 1년 과제(Fig. 5C에만 있음).

## 5. 라운드 범위 밖에서 발견한 계통적 문제

- **"Two or more models compared = no"인데 한 과제에 두 개 이상 계열이 있고 level-1 쌍이 있는 연구가 12개:** R7, R19, R20, R25, R48, R53, R54, R73, R81, R84, R116, R183. 위 2-A의 R3, R12, R14, R16, R17은 AUROC_records가 비어 있어 이 검사에 잡히지 않은 경우입니다. "no"인 65개 연구 전체를 다시 확인해야 합니다. 본문의 "118 studies that compared models"(main.tex L151)와 그림 8의 적용 범위에 영향을 줍니다.
- **과제 AUROC는 있는데 AUROC_records 행이 없는 연구가 21개:** R3, R5, R6, R21, R28, R29, R31, R52, R85, R87, R99, R104, R111, R118, R129, R131, R132, R137, R157, R168, R174. AUROC override 이후 시트를 다시 만들지 않았거나, 문서화되지 않은 제외 규칙이 있는 것으로 보입니다. 이 때문에 R5, R6 항목은 ambiguous로 낮췄습니다.
- **R28-T01:** Reporting "AUROC reported = Not stated"인데 Tasks의 AUROC는 0.94.
- **R1 Studies 최대 AUROC 0.881:** 0.8815를 반올림한 값(0.882)과도 다름. 연구 최대값의 반올림 규칙을 점검해야 합니다.

## 6. 요약

- 이번 라운드 20개 연구: 오류 119셀, 애매 137셀. 미결 항목과 범위 밖 발견: 오류 22셀, 애매 16셀. 합계 오류 141, 애매 153.
- 미결 23건: 수정 9(OI-026, 028, 029, 030, 032, 039, 046, 048, 033 중 R141 두 셀), 유지 8, 규칙 결정 6(OI-027, 031, 035, 037, 040, 043).
- 가장 영향이 큰 것:
  - 모델 비교 계통 오류(본문 118 수치, 그림 8)
  - AUROC_records 누락(그림 7B 쌍)
  - R1의 training AUC
  - R12의 누락된 AUROC
  - OI-043 R10 과제 중복(과제 수 324)
  - R9 fully specified(본문의 "two studies")

VERDICT: ISSUES_FOUND
