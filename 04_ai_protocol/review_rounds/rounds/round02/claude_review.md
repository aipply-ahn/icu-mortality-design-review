# Additional File 1 검수 라운드 2 — 검수자 claude

- 대상: `revisions/rev03_v5.76/Additional_File_1_rev03.xlsx`의 Studies, Tasks, Reporting, End_anchored, AUROC_records
- 기준: 코드북(보충자료 표 S2)과 AF1 Columns 시트
- 원문: `source_map.json`의 텍스트(줄 번호는 원 파일 기준). R24 Fig. 2와 R35 표는 `references/pdf`의 PDF로 확인했습니다.
- 제안 전체(인용, 줄 번호, 근거)는 `claude_proposals.json`에 있습니다. 항목은 102개(셀 단위)이며, error가 48개, ambiguous가 54개입니다.
  - ambiguous 중 일부는 원래 값을 유지하자는 결정 제안입니다(proposed = current). 예: OI-033, OI-113.

## 1. 확인한 범위
- **전수 대조 R21–R40(20편):** brief에 열거된 모든 항목을 원문 전문과 대조했습니다.
  - 대상 항목: 데이터베이스, 코호트 규모와 단위, 코호트 규칙과 제한 목록, 설계와 설계별 과제 수, 6A–6E와 Detail, 코딩 필드(첫 예측, 반복 간격, 이력, 사망 창, 사망 장소), 입력 형태와 격자, 결측값과 플래그, 척도화, 알고리즘 계열, 모델 비교와 3.6 단계, 검증, 보정, AUPRC와 사망률, 과제별 최대 AUROC와 AUROC_records, 명세 상태, 경보 항목, Reporting 상태
- **미결 항목:** 이 20편에 해당하거나 이 20편에 적용되는 규칙 질문을 모두 원문으로 다시 읽었습니다(4절).
  - 대상: OI-031, OI-033, OI-035, OI-042, OI-047, OI-048, OI-111–OI-119, OI-140, OI-141, 그리고 OI-002 재확인

## 2. 오류(수정 제안) 요약
- **R22 AUPRC with the death rate:** yes → no. 사망률이 "around 1.6%"로 근사치뿐입니다(EHM011 L555).
- **R22, R23, R37, R39, R40 입력 형태:** 계통적 오류입니다. 첫 입력을 기준선 모델의 요약 통계로 코딩했지만, 주 모델의 입력으로 고쳐야 합니다.
  - R22: 2 h 격자 (L645–656)
  - R23: 1 h 격자 (EHM025 L522–530)
  - R37: 격자, 폭 미기술 (EHM024 L365–368)
  - R39: Events in the order recorded (EHM027 L19–22, L241–245)
  - R40: 1 h 격자 (EHM028 L118–121, L132–133)
  - 20편 밖의 연구에도 같은 오류가 있을 수 있습니다.
- **R24 Cohort rules:** "One ICU stay per patient"를 삭제해야 합니다. 원문이 제외한 것은 ICU 재원이 여럿인 입원 단위입니다(EHM012 L576–580).
- **R25 결측값:** "Learned or multiple imputation"을 추가해야 합니다. VAE 재구성값으로 채웁니다(EHM013 L239–242, L320–326).
- **R27 검증:** Not stated → Only on the same data, Reporting G → Stated (EHM014 L782, L905).
- **R30:**
  - 모델 비교: no → yes, 단계 1, Reporting G CI → Not stated (EHM016 L592–595)
  - 검증: Not stated. 시험 자료, 분할, 교차검증의 기술이 없습니다.
- **R31 입력 형태:** 일 단위 텐서이므로 Values on a time grid / every 2 h or longer (EHM017 L571–576)
- **R32:**
  - T01 6A: Still in the ICU and alive / minimum ICU stay as long as the history (EHM201 L632)
  - 척도화: Normalised or standardised 추가 (L280)
- **R33 AUROC_records:** Table V 기준선 AUROC가 누락되었습니다.
- **R34:**
  - Cohort rules에 A minimum ICU stay(LOS < 48 제외, EHM021 L210–212)를 추가하고, 6A를 Chosen by what happened after that time / minimum ICU stay to a set hour로 고쳐야 합니다.
  - 첫 예측 1 h (L674–675)
  - 모델 비교 yes, 단계 1 (L329–336)
  - AUROC_records에 6 h 0.72(L593)가 누락되었습니다.
- **R35:**
  - 입력 형태: Summary values (no time order), 격자 비움 (EHM022 L835–841). OI-116/117을 이 방향으로 결정합니다.
  - AUROC_records: Table 8/10 24 h 값이 누락되었습니다. 최대값은 그대로입니다.
- **R36 AUROC_records 계열:** CNN + transformer이므로 Hybrid network (EHM023 L25–28, L259–283)
- **R37 비교 단계:** 2 → 4. 별도 검증 분할로 튜닝했고, 시험 자료가 고정되어 있으며, 모델마다 bootstrap 95% CI가 있습니다(L459–466).
- **R38 AUPRC with the death rate:** yes → no. 11.60%는 전체 코호트의 사망률이고, 분할이 무작위나 층화라는 기술이 없습니다(EHM026 L202–208).

## 3. 애매한 값과 필요한 규칙 결정
1. **같은 보고서 안의 수치 충돌(OI-111/OI-115):** S3 step 4를 문자 그대로 적용할지, rev02의 "methods/table 우선" 타이브레이크를 쓸지 정해야 합니다. 대상은 R21 코호트(1,304 vs 4,500), R35 코호트(10,644 / 10,664 / 9,644), R35-T03 AUROC(0.917 vs 0.919), R36 코호트(5,149 vs 5,147)입니다. 권고는 step 4를 적용하는 것이고, 그러면 R21은 현재처럼 비움, R35는 Sources disagree가 됩니다. 두 방식을 같은 규칙으로 통일해야 합니다.
2. **시간마다 또는 일마다 따로 계산한 AUROC의 6E(OI-113):** 대상은 R28, R34, R31-T01입니다. R4-T01의 "At selected prediction times only"와 맞춰야 합니다.
3. **0/1 존재 지표를 One-hot으로 칠지(OI-140):** R26, R30, R31, R152를 같은 규칙으로 맞춰야 합니다. 권고는 None of these stated입니다.
4. **계열 규칙:**
   - 이질 앙상블(R35, OI-031/114): 권고 Other, Hybrid 행 삭제
   - RETAIN: R39는 OI-030 관례(Attention)를 따르면 셀 최대값이 바뀝니다.
   - TAPER(R33): Hybrid 후보
   - R32: LSTM/self-attention 모델이 Regression으로 묶여 있습니다.
   - R28: AUROC_records 행이 없으며, Recurrent 0.94 행 추가를 권고합니다.
5. **설계:**
   - R21-T01: Unclassified → Single-time-point 후보. 바꾸면 OI-141의 AUROC_records 3행을 추가합니다.
   - R29: Unclassified → Repeated 후보
6. **코호트:**
   - R23: 비움 → 42,276 patients
   - R24: 21,139 vs 42,276
   - R37: 33,678 patients(공유 코호트)
   - R36 단위 "cases" → other (samples or records) (OI-047)
7. **비교 단계 상향 후보:** R24(≥2), R32(3), R40(3)
8. **기타:**
   - R26-T01/T02 J: 보정과 AUPRC가 보충 표에만 있습니다.
   - R29: 최대 AUROC(50회 평균 0.8451 vs 단일 0.8505), AUPRC → no, 결측 carry-forward
   - R31: 첫 예측 48 h의 기준점(병원 재원)
   - R32: SVD를 전체 시간 블록에 적합
   - R33: 입력 형태
   - R34: NaN 토큰의 결측 범주
   - R39: 결측값을 채우지 않는다고 명시한 경우의 Reporting F, 명세 상태
   - R40: 6A

## 4. 미결 항목 결정 제안
| ID | 제안 | 근거 |
|---|---|---|
| OI-002 R31 | 유지 0.70 | day 3 (EHM017 L828–829). 다른 날은 그림에만 있습니다. |
| OI-031 / OI-114 R35 | 규칙 결정, 권고 Other | stacking과 soft voting(MLP, DT, LR, LDA, KNN; LR 메타분류기)은 신경망이 아닙니다. Hybrid 0.933 행은 삭제하고 Not stated는 뺍니다. |
| OI-033 R27 | 유지 Not stated | 원문은 "linear classifier"라고만 씁니다. |
| OI-035 / OI-111 R21 | 규칙 결정, 권고 비움 | Methods 1,304 (EHM202 L226)와 Results 4,500 (L364)이 충돌합니다. |
| OI-042 R35 | 유지 (표 값) | LR 0.898. 본문의 0.922는 Table 7의 열을 잘못 옮긴 것입니다. |
| OI-047 | R36 수정 | "cases" → other (samples or records). R21–R40에 단위 not stated는 없습니다. |
| OI-048 | 유지 | R21 명세, R33–R36, R38 사망 장소의 Sources disagree는 모두 실제 충돌입니다(R38 L188 vs L205–207). |
| OI-112 R28-T01 | 수정 제안 | 6A Detail → minimum ICU stay to a set hour (e.g. 48 h). 4 h–30 d 입실 기준입니다(EHM204 L386–388). |
| OI-113 R28-T01 | 유지 (규칙 확인) | Every record over the ICU stay. R4-T01 코딩과 맞춰야 합니다. |
| OI-115 R35 | 규칙 결정 | step 4를 적용하면 코호트는 Sources disagree, T03 AUROC는 규칙에 따라 정합니다. |
| OI-116 / OI-117 R35 | 수정 | 입력은 요약 특징(max/min/mean)입니다(L835–841). Summary values로 하고 격자는 비웁니다. |
| OI-118 R35 | 수정 | backward filling → Another method. Interpolation은 원문에 없습니다. |
| OI-119 R35 | 유지 12/24/6 | Fig. 3은 1 h 간격을 입력 창 뒤, 결과 창 앞에 둡니다. |
| OI-140 R26 | 규칙 결정, 권고 None of these stated | 0/1 지표 하나뿐입니다(EHM200 L174). R152, R30, R31도 같이 맞춥니다. |
| OI-141 R21 | 조건부 유지 | 미분류 과제는 AUROC_records에서 빠집니다. 설계를 바꾸면 FFN 0.9077, SVM 0.9146, 회귀 0.9113 행을 추가합니다. |

## 부록: 연구별 대조 메모

### 파트 A (R21–R24) 검수 메모

제안 18개(error 10, ambiguous 8). 전체 인용과 줄 번호는 part_A.json에 있다.

#### R21 Aperstein 2019 (EHM202)
- **원문과 맞는 값**
  - 데이터베이스: 병원 자체 자료(MetaVision, L221–225)
  - 규칙: SOFA 3회 연속 기록 필요 → Required measurements(L226)
  - 사망: ICU 사망(L227–229). 6D는 "Death before the end of the stay / ICU stay", 사망 장소는 ICU death
  - 척도화: 등급화(Table 3, L285–287)
  - 알고리즘: ANN, LR, 선형회귀, SVM. 검증은 8-fold CV(L369)
  - 보정 no, AUPRC no
  - 최대 AUROC: 0.9146(Table 6, L499)
  - 비교 단계 1
  - Specification: who is included = Sources disagree(1,304 대 4,500)
- **애매한 값**
  - Design: Unclassified로 되어 있다. 원문은 환자마다 "three latest SOFA scores" 입력 하나와 결과 하나이므로 기록 수가 1이다. 코드북상 Single-time-point prognosis가 맞아 보인다. 다만 끝에서 거꾸로 센 배치이고 간격이 명시되지 않아 end-anchored 후보이기도 하다.
  - 6A도 함께 정해야 한다. 마지막 SOFA를 쓰므로 "Chosen by what happened after that time / time counted back from the end"가 후보다.

#### R22 Feng 2019 DCMN (EHM011)
- **원문과 맞는 값**
  - 데이터베이스: MIMIC-III
  - 코호트: 6,177 ICU stays(L554)
  - 규칙: 15세 이상, 첫 ICU 입원, 두 모달리티(L546–554)
  - 과제: 24 h 자료로 다음 24 h 사망 예측(L517–523)
  - 결측: forward fill + mask(L650–652), min-max 척도화(L656)
  - 5-fold CV(L855)
  - AUROC(Table II, L870–892): LR 0.8562, XGB 0.8655, MMDL 0.876, MemNN 0.8906, DCMN 0.9038, Gated-DCMN 0.9195. AUROC_records와 일치
- **오류**
  - AUPRC with the death rate yes → no. 사망률은 "around 1.6%"뿐이라 근사치다(L555).
  - 입력 형태 Summary → Values on a time grid(every 2 h or longer). 주 모델은 2시간 격자 (12, 76) 입력이다(L645–656). 요약 통계는 기준 모델의 입력이다.

#### R23 Gupta 2020 (EHM025)
- **원문과 맞는 값**
  - 데이터베이스: MIMIC-III
  - 결측: mask만 있음(L526) → 0/1 flag only. 원-핫(L525)
  - 48 h 이력과 48 h 예측(L528–529). 원내 사망(L537–538, L544–546)
  - 같은 분할의 train/val/test → Only on the same data
  - AUROC: LSTM 0.855, LR 0.848, TimeNet-48 0.852(Table 1, L604–616). AUROC_records와 일치
  - 보정 no
- **오류**
  - 입력 형태 Summary → Values on a time grid(1 h). 제안 모델과 LSTM은 1시간 격자 시계열을 입력으로 받는다(L522–530). 714개 요약 특징은 LR 기준 모델의 입력이다(L629–637).
- **애매한 값**
  - 코호트가 빈칸이다. 원문이 사망 과제에 대해 인쇄한 수는 "4493 (10.63%) out of 42,276 patients"(L555–556)뿐이다.
  - 21,139는 이 보고서에 없다. 42,276을 벤치마크 root cohort라 판단해 빼는 것은 원문 밖의 지식이다.
  - 규칙 결정이 필요하다. 원문만 인정하면 42,276 patients이고, 아니면 빈칸을 유지한다.
  - AUPRC는 분할이 무작위라고 밝히지 않았으므로 no를 유지한다.

#### R24 Harutyunyan 2019 (EHM012)
- **원문과 맞는 값**(Fig. 2는 PDF p.6 이미지로 확인)
  - 코호트: 21,139 ICU stays(L636–638)
  - IHM 48 h, LOS 48 h 이상(L634–636). SAPS 계열 점수는 첫 24 h로 계산(L432–433)
  - decompensation: 4 h부터 매시간, 다음 24 h 사망, micro-average(L661–669). 전체 이력 사용(L571)
  - AUROC: IHM S/S+DS/C/C+DS/MS/MC = 0.855/0.856/0.862/0.854/0.861/0.870, LR 0.848, SAPS-II 0.777. DEC는 0.892–0.911, LR 0.870. 모두 일치
  - 보정: 신뢰도 그림(Fig. 3) → yes
  - AUPRC no: 13.23%는 전체 코호트 비율이고, 시험셋 분할이 무작위라고 밝히지 않았다(L600).
  - 결측(LR 첫 입력)은 학습셋 평균(L753–754), 표준화. Preprocessing fit "At least one step"
- **오류**
  - Cohort rules의 "One ICU stay per patient"가 틀렸다. 원문은 ICU stay가 여럿인 **입원**을 제외한 것이고(L576–577), 실제로 33,798명에 42,276 stays다(L579–580).
- **애매한 값**
  - 최대 코호트: decompensation은 root cohort 42,276 stays에서 만든다(L661). 과제별 stay 수가 인쇄되지 않았으므로 21,139를 유지할지 결정이 필요하다.
  - 비교 단계: LSTM 변형끼리는 6개 정렬 조건을 충족하므로 최소 2단계다. 모델별 bootstrap CI와 쌍별 bootstrap 우열 비율이 있다. 그러나 "test set, which we used sparingly during model development"(L1654–1655) 때문에 3단계 이상은 애매하다.

#### 미결 항목 결정

| ID | 결정 | 근거 |
|---|---|---|
| OI-035 / OI-111 (R21 코호트) | 규칙 결정. 권고: **유지(빈칸)** | Methods "select 1,304 patients with three consecutive documented sofa scores"(L226)와 Results "The case records of 4,500 patients were included in our analysis"(L364)가 충돌한다. S3 step 4("Statements that disagree within a report are coded as conflicting, not resolved")를 따르면 빈칸이고 Specification은 Sources disagree다. R35(OI-006)의 "methods figure wins" 판정과 규칙을 통일해야 한다. tie-break를 택하면 1,304 patients |
| OI-141 (R21 AUROC_records) | 조건부 유지 | 미분류 과제는 AUROC_records에 넣지 않는 것이 현재 관례이므로 Unclassified로 두면 누락이 아니다. Design을 단일시점으로 바꾸면 Table 6/5/4 값으로 FFN(최대 0.9077), SVM(0.9146), 회귀(0.9113) 행을 추가한다(L378–382, L444–462, L493–513) |
| OI-047 | 해당 없음 | R21–R24에는 단위 "not stated"가 없다 |
| OI-048 | 유지 | R21–R24에서 "Sources disagree"는 R21의 Specification: who is included 하나다. 1,304 대 4,500이 근거이므로 정당하다 |

### R25–R28 대조 결과 (fork B)

#### R25 Jun 2019 (EHM013)
- 원문과 맞음:
  - 코호트: 13,998 patients, hospital stay ≥48 h (L584–585). "A minimum ICU stay" 코딩은 R53, R63, R64, R93의 관례와 같음.
  - 격자: 2 h 간격, 첫 48 h (L585–586)
  - 척도화: 정규화 (L658)
  - 검증: 5-fold CV, 같은 자료 (L680)
  - 최대 AUROC: 0.7986 (Table I, L620–622). AUROC_records 16개 값 모두 일치
  - AUPRC: 사망률이 "about 1:12"(L651)로 근사치뿐이므로 "no"가 맞음
  - 보정: 없음
  - 비교: 1단계(SD는 fold 간 변동)
- **오류:**
  - 결측값을 VAE 재구성값으로 채움(L239–242, L320–326). "A fixed value"에 "Learned or multiple imputation"을 추가해야 함(Studies, T01).
  - 마스크 벡터는 GRU 입력이 아니므로 0/1 flag 없음이 맞음.

#### R26 Ma 2019 (EHM200)
- 원문과 맞음:
  - 코호트: 4,945 ICU stays, ≥24 h (L129)
  - 결측값: −1000 고정값 (L178)
  - 알고리즘: RF M1–M4
  - 설계: 반복 6/12/24 h, 첫 예측 24 h는 6 h 일정에만 명시 (L134, L216)
  - 사망 장소: ICU death (L184)
  - T03 최대 AUROC: 0.905, 기록 0.883/0.887/0.896/0.905 (L257–280)
  - 보정: HL (L207, L296)
  - T03 AUPRC: 0.381과 1.2%, 무작위 70/30 환자 분할 (L195, L224)
  - 검증: Monte Carlo CV
  - 차이의 CI: 없음(p값만 있음)
- **애매함:**
  - T01/T02 J "Calibration; AUPRC with the death rate": 12/24 h의 AUPRC 수치는 보충 표 6에만 있고, HL은 최종 M4(6 h) 모델에 대해서만 기술됨. 과제 AUROC를 비운 것과 기준이 맞지 않음.
  - 척도화: OI-140 참고

#### R27 Sen 2019 (EHM014)
- 원문과 맞음:
  - 코호트: 10,000 patients (Table II L825–828)
  - 사망: hospital expire flag (L736–743)
  - 노트 순서 입력 (Events)
  - 노트 범주 one-hot (L559)
  - 사망 하루 전까지 자료 사용, 음성은 절반 지점 (L744–749): end-anchored "7–24 h before"
  - 20 notes (L788): "A number of earlier hospital stays or events"
  - 정확도만 보고: J "None of these", AUROC 없음
  - 임베딩은 학습 자료로만 학습 (L781–783): "At least one step training-only"
  - discharge summary 제외 (L767–769): availability Stated
- **오류:** 검증 "Not stated" → "Only on the same data"
  - 근거: 학습 자료와 시험 자료가 명시됨(L782, L905, L1038).
  - Reporting G → Stated

#### R28 Shickel 2019 (EHM204)
- 원문과 맞음:
  - 코호트: 48,948 ICU stays (L389), 18세 이상, 4 h–30 d, MAP과 PaO2 또는 SpO2 필요 (L386–388)
  - 입력: 1 h 격자, 전방 채움, 0, 정상값 (L428–433)
  - 척도화: 기술 없음
  - 첫 예측 1 h, 매시간 예측 (L392–393, L528)
  - 이력: 입실 이후 전체 (L396–398)
  - 사망 정의: 병원 내 사망과 호스피스 퇴원 후 7일 내 사망을 합침 (L434–435) → 6D "Several starting points combined", 장소 "Several settings combined"
  - 외부검증: 교차 기관 (L516–519)
  - LR/RF 민감도 분석 (L504–509) → 계열과 모델 비교 yes
  - 최대 AUROC 0.94 (OI-005 결정과 같음)
  - 보정과 AUPRC: 없음
- **애매함:**
  - AUROC_records에 R28 행이 없음(과제 AUROC가 있는데도). 수준 2/3 쌍에서 빠짐.
  - Cohort restrictions에서 두 번째 코호트에 연령 조건이 빠짐.

#### 미결 항목 결정

| ID | 제안 | 근거 |
|---|---|---|
| OI-140 R26 | 규칙 결정. 권고: "None of these stated" | one-hot으로 코딩한 범주 변수는 없음. 항생제 사용 여부 0/1 지표 하나뿐임(EHM200 L174). R152(이진 성별)에도 같은 규칙을 적용해야 함. |
| OI-033 R27 | 유지 (Not stated) | "fed into a linear classifier"(EHM014 L897–899)는 LR인지 SVM인지 밝히지 않음. |
| OI-112 R28-T01 | 규칙 결정. 권고: "minimum ICU stay to a set hour (e.g. 48 h)" | 입실 기준은 예측 시점과 무관하게 정한 총 재실 4 h–30 d(L386–388)임. R24-T01, R5 반복 과제와 같은 bin. 6A 답은 유지. |
| OI-113 R28-T01 | 유지 ("Every record over the ICU stay") | 대표 결과는 재실 전체 시간에 걸친 평균 AUC임(L117–122). 시간별 AUC에서는 종료된 재원의 마지막 예측값을 이월해 씀(L531–532). 다만 R4-T01은 같은 방식인데 "At selected prediction times only"로 코딩되어 있어, 둘 중 하나를 맞춰야 함. |
| R28 임상점수 비교 (OI-029 잔여) | 유지 yes | SOFA 기준선 외에 LR과 RF를 학습해 비교함(L504–509). 임상점수만 비교한 사례가 아니므로 규칙과 무관함. |
| OI-047/048 | 해당 없음 | R25–R28에는 단위 "not stated"나 "Sources disagree" 셀이 없음. |

### 파트 C (R29–R32) 원문 대조 메모

제안은 22개입니다(error 10, ambiguous 12). 근거 인용은 part_C.json에 있습니다.

OI-047/OI-048: R29–R32에는 코호트 단위 "not stated"나 "Sources disagree" 셀이 없습니다.

#### R29 Xia 2019 (EHM015)

원문과 맞는 값:
- 코호트: MIMIC-III, 18,415 patients(L159). 사망 2,162명, 생존 16,253명.
- 코호트 규칙: age >15, LOS ≥10 days(L160–161).
- 입력: 24 h 격자(L169). 선형 보간(L556). 학습 자료 기준 표준화(L558–560).
- 사망: ICU 입실 후 28일 사망(672 h, L162–165).
- 모델과 검증: 90/10 반복 holdout으로 같은 자료에서만 평가. 계열은 DL, RF, 임상점수.
- 6A "ICU stay longer than the prediction time": 10일 재원 조건과 일별 예측에 따른 값입니다.
- 첫 예측 24 h, History 24–240 h.

애매한 값:
- 최대 AUROC: 0.8451(Table 2의 50회 평균, 초록)과 0.8505(Figure 5와 본문 "largest AUROC of 0.8505", L581–582)가 함께 있습니다.
- AUPRC와 사망률: 평가 자료의 사망률이 없습니다. 분할도 무작위라고 명시되지 않았습니다(L552–554). 따라서 "no"를 제안합니다.
- 설계: 일별 D1–D10 동적 예측이 명시되어 있습니다(L465–472, Fig. 7). 그래서 미분류가 아니라 반복 예측(24 h)일 수 있습니다. 미분류이면 AUROC 원장에서도 빠집니다.
- 결측: 미래 일자를 마지막 값으로 채운 것(L466–468)을 carry-forward로 셀지 결정이 필요합니다.

#### R30 Yang 2019 (EHM016)

원문과 맞는 값:
- 코호트: 7,537 patients(Table 1). 재방문 환자만 포함(Another rule).
- 입력: 방문 순서의 진단 코드(Events in order).
- 6D와 사망 장소: 미기술.
- AUROC 없음(J "None of these").

오류:
- 모델 비교: RF, LSTM, KNN, SVM을 같은 과제에서 비교했습니다(L592–595, Table 3/4). → 모델 비교 yes, 비교 단계 1, Reporting G CI → Not stated.
- 검증: 시험 자료, 분할, 교차검증을 원문 어디에서도 기술하지 않았습니다. → Validation "Not stated".

애매한 값:
- 척도화: 진단 코드의 이진(multi-hot) 벡터입니다. R30은 "None", R31·R26은 "One-hot"이라 서로 맞지 않습니다(OI-140과 같은 규칙).

#### R31 Yin 2019 (EHM017)

원문과 맞는 값:
- 코호트: 4,590 adult patients, LOS > 7 days, 50% 사망(L577–578).
  - 숫자 없는 "adult"는 다른 연구에서도 연령 규칙으로 세지 않았으므로 일관됩니다.
- 사망: 병원 내 사망.
- 검증: 8:2 분할(같은 자료).
- 모델: lasso LR.
- OI-002 재확인: T01 0.70(3일째, L828–829), T02 0.85(퇴원 시점, L837–838). 다른 날짜의 값은 그림에만 있습니다(PDF p.7 Fig. 3).

오류:
- 입력 형태: 하루 단위의 time-labtest-medication 이진 텐서입니다(L571–576). → "Values on a time grid", 격자 "every 2 h or longer".

애매한 값:
- 모델 비교: CNTF(정규화 유무), Rubik, CP-APR를 같은 LR로 비교했습니다(L812–829, Fig. 3). 같은 분류기에 표현만 다른 경우를 모델 비교로 칠지는 round01의 R5 규칙 질문과 같습니다.
- AUROC_records: 행이 없습니다(OI-141과 같은 유형).
- T01 6E: 날짜별로 따로 계산한 AUROC입니다(OI-113과 같은 질문).
- T01 첫 예측 48 h: 시작점이 ICU가 아니라 병원 재원으로 보입니다.

#### R32 Yu 2020 (EHM201)

원문과 맞는 값:
- 코호트: 22,049 hospital admissions(MetaVision만, L162).
- 입력: 6 h 블록 BoW 격자.
- History 48 h, 사망 창 12 h, 병원 사망(DEATHTIME, L165).
- 6E: 시험 자료 전체 instance(L633).
- AUROC 최대 0.8854(Table 1).
- AUPRC 0.3184와 평가 자료의 양성/음성 수(634/19,107, L657) → "yes"가 맞습니다.
- 무작위 분할(L641).

오류:
- 6A: "history window보다 짧은 기록은 instance를 만들지 않음"(L632). → "Still in the ICU and alive at the prediction time" / "minimum ICU stay as long as the history". Reporting A → Stated.
- 척도화: LSA 임베딩 표준화(L280)를 추가합니다. → "Normalised or standardised; Binned into categories".

애매한 값:
- AUROC_records: 다섯 모델이 모두 LR 계열로 들어 있습니다. LSTM/BiLSTM은 Recurrent, self-attention은 Attention으로 나눌지 결정이 필요합니다(LR 출력층만 공통).
- 비교 단계: 정렬 조건이 충족되고 검증 자료로 튜닝했습니다(L662–663). → 3단계 후보.
- 전처리 적합: SVD를 "all available time blocks"(L280)에 적합했습니다. 학습 자료만인지 불명확합니다.

### Part D (R33–R36) 검수 노트

제안: 29건(error 17, ambiguous 12). 상세는 part_D.json에 있습니다. 원문은 EHM020/021/022/023.txt이고, 표가 이미지로만 실린 R35(elrashidy2020unit.pdf p.6, 9, 12–14, 18, 20)는 PDF에서 확인했습니다.

#### R33 Darabi 2020 (TAPER, EHM020)
- **원문과 일치:**
  - 데이터베이스 MIMIC-III
  - 코호트 미기재: 58,976은 MIMIC 전체
  - 규칙: 18세 미만 제외(L450). 장기기증 입원 제외는 Another rule에 해당하지만, 다른 규칙이 있으므로 Cohort rules에는 넣지 않음
  - 단일시점 1과제, 6E one record, 텍스트 첫 24 h(L423)
  - 6C Several lengths(이전 방문 코드 + 24 h 텍스트), History 24
  - 사망 장소 Sources disagree: "after being discharged or within the ICU"(L418–419)와 "pass away in the current visit to the ICU"(L774–775)
  - One-hot(L391)
  - 검증 7-fold, 같은 자료(L507–511)
  - AUPRC는 있으나 사망률 없음 → no
  - 최대 0.6342(Table III/V)
  - 값 가용성 Stated(L679–681)
- **오류:**
  - AUROC_records에 Table V 기준선 AUROC(ClinicalBERT 0.6123, Deepr 0.6049, Patient2Vec 0.6119, Med2Vec 0.6167, MCE 0.6272, Supervised 0.6226 등)가 빠짐. level-1 쌍도 없음(OI-141과 같은 유형).
- **애매:**
  - TAPER 행의 계열 Feedforward: 분류기 머리만 본 코딩이고, 전체 모델은 transformer + BERT + BiGRU라 Hybrid 후보
  - 입력 형태 Not stated → "Events in the order recorded" 후보(방문 단위 코드 시퀀스 + 시각 인코딩)

#### R34 Deasy 2020 (EHM021)
- **원문과 일치:**
  - 21,143 ICU stays(L199, L309)
  - 반복 예측 매 1 h(L279–280), 6C 입원 이후 전체, in-hospital death(L15, L299)
  - 1 h 격자(L277), 분위수 binning(L141)
  - 검증 같은 자료(90/10 + 10-fold, L152–154)
  - 보정, AUPRC 없음
  - 최대 0.8463(L411)
- **오류:**
  - Cohort rules에 최소 재원이 빠짐: Fig.1 "Exclude ... Missing LOS / LOS < 48"(L210–212). 제한 목록도 함께 수정
  - 6A → Chosen by what happened after that time / minimum ICU stay to a set hour(48 h 재원이 필요한데 예측은 1 h부터 함). Reporting A → Stated
  - 첫 예측 → 1 h(L674–675)
  - 모델 비교 → yes, 단계 1: LSTM 대 MLP를 같은 10 fold에서 비교(L329–336, Fig.5a). Reporting G → Not stated
  - AUROC_records에 6 h 0.72(L593)가 빠짐
- **애매:**
  - 6E: 시간별로 따로 계산한 AUROC(6/12/48 h). OI-113과 같은 규칙 질문
  - 결측: NaN 토큰(L139–141)을 "A fixed value"로 볼지 "Marked with a 0/1 flag only"로 볼지
- Spec task "Sources disagree"는 "in-hospital"과 "prediction of mortality at 48 hours"(L688–689)가 함께 쓰여 있어 수용.

#### R35 El-Rashidy 2020 (EHM022)
- **원문과 일치:**
  - MIMIC-III, ICU death(L519, L592, L813–814)
  - 규칙: 첫 입원, 15세 초과, CSRU/MICU/SICU, ≥3 records(L534–538, L651–652)
  - 6/12/24 h 단일시점 3과제
  - min-max 정규화(L667)
  - 검증: 75/25 분할, 같은 자료(L823–831)
  - 보정 없음
  - AUPRC 없음(사망률 43%는 있음)
  - T01 0.920, T02 0.933(본문과 Table 15 일치)
  - 비교 단계 1, CI diff Not stated(Wilcoxon/Nemenyi 검정은 정확도에 대한 것)
- **오류:**
  - 입력 형태 → Summary values(L835–841, Table 4), Grid width 비움
  - AUROC_records 목록 누락: Table 8과 10의 24 h 값(LR 0.879, MLP 0.887, RF+FS 0.832, Bagging+FS 0.882, Boosting+FS 0.885). 최대값은 그대로
- **애매:** 계열, 코호트, T03 AUROC, 결측(아래 표 참조)
- **참고:**
  - AUROC_records 셀은 key ICU24 하나로 T01–T03을 모두 덮지만, 24 h 값만 담고 있음(구조 문제, 제안하지 않음)
  - Tree ensemble의 첫 0.832는 단일 DT임(파이프라인 관례)

#### R36 Feng 2020 (EHM023)
- **원문과 일치:**
  - MIMIC-III, 2562 + 2587 = 5,149(L510–511)
  - 단일 입원 환자(L432–433), 성인(관례상 lower age limit 아님)
  - 사망 장소 Sources disagree: "died in the hospital"과 "in-ICU mortality"(L505–508)
  - 6A: ICU 재원 중 노트 전체 사용(L509–510)
  - 입력은 시간순 노트(L444–445)
  - ClinicalBERT가 MIMIC으로 사전학습 → fitted beyond(L419–424)
  - 최대 0.78(Table 2)
- **오류:**
  - AUROC_records 계열 Attention or transformer → Hybrid network(CNN + transformer, L25–28, L259–283)
- **애매:**
  - 단위 "cases": OI-047 → other 후보
  - 5,149 대 5,147(Fig.2): OI-111 규칙
  - Table 3의 구조화 GRU "All" AUROC 0.92는 결과 이후 측정값을 포함하므로(L586–588) 예측 과제로 보지 않고 최대값에서 제외. 확인만 함

#### 미결 항목 결정
| ID | 결정 | 근거 |
|---|---|---|
| OI-031 / OI-114 (R35 계열) | 규칙 결정, 권고 A | stacking의 LR 메타분류기(L1059–1061)와 soft voting(L975–977)은 신경망 조합이 아니므로 Hybrid는 근거 없음 → Other. Hybrid 0.933 행 삭제, Studies/Tasks 계열에서 "Not stated" 삭제(구조가 기술되지 않은 모델이 없음) |
| OI-042 (R35 AUROC) | 유지(표 값) | Table 15: 6 h 0.917, 12 h 0.920, 24 h 0.933. 본문의 LR 0.922와 F1 0.905는 Table 7의 precision 열을 잘못 옮긴 것(MLP P 0.922, LR P 0.905). 본문 증분(0.026/0.027)은 0.919와도 맞지 않음 |
| OI-115 / OI-111 (보고서 안의 수치 충돌) | 규칙 결정 | R35 코호트: 10,644(L615, L811, Fig.1의 32194 − 21550)와 10,664(L32, L295, L1403, Fig.1 상자). 또 5000 + 4644 = 9,644(L811). S3 step 4를 그대로 따르면 "Sources disagree"이고 R21(OI-035, 현재 비움)과 같은 처리가 됨. tie-break 규칙이면 10,644. T03 AUROC도 같은 규칙(0.917 대 0.919). R36(5,149 대 5,147)에도 적용됨 |
| OI-116 / OI-117 (R35 격자) | **수정**(B) | "Each patient was represented with a feature vector that encodes summary information ... maximum, minimum, and mean"(L835–841) → Summary values, Grid width 비움 |
| OI-118 (backward filling) | 권고 A | "Another method". Interpolation은 원문에 없음(L653–657) → CF; Mean or median; Learned; Another method |
| OI-119 (1 h gap) | 유지 | Fig.3(PDF p.9)에서 time gap은 입력 창 뒤, 결과 창 앞에 있음 → 예측 시점은 입력 창의 끝(T01 12, T02 24, T03 6) |
| OI-047 (R36 단위) | 수정 권고 | "cases"(L511) → other (samples or records) |
| OI-048 (R33–R36) | 유지 | Sources disagree 셀(R33/R36 사망 장소, R35 who included, R33/R34/R36 spec task)은 모두 원문 충돌을 확인함 |

### R37–R40 전수 대조 (fork E)

#### R37 Gao 2020 (EHM024)
- 맞음: MIMIC-III; 코호트 규칙 Required measurements(L562–564, rev02 판정 유지); 척도화 One-hot(L367–368); 결측 Not stated; 계열 Deep learning; Regression; 내부 검증만(L459–462); 보정 yes(기울기/절편, Table 2 L798–874); AUPRC with death rate no(사망률 미기재); T01 DEC 24 h 창(L390–391), T02 IHM 48 h, 병원 사망(L375–381); AUROC_records 8행 모두 Table 1(L601–666)과 일치, 최대 0.9071/0.8658.
- 오류: 입력 형태 Summary values → Values on a time grid(주모델 GRU는 timestep 벡터, L365–368; 요약 통계는 LR/MLP 기준선 입력), Grid width → grid width not stated. 비교 단계 2 → 4(검증 분할로 모델 선택, 고정 시험셋, 모델별 bootstrap 95% CI; L459–466).
- 애매: Largest cohort 빈칸. "the cohort of 33,678 unique patients"(L364–365)는 네 과제 공통 코호트이고 과제별 수는 보충자료에만 있음. 공통 코호트를 사망 과제의 최대 분석 코호트로 볼지 결정 필요(채택 시 33,678 patients).

#### R38 Hu 2020 (EHM026)
- 맞음: 24,397 ICU stays(17,939+3,222+3,236; L202–208); 규칙 없음; 48개 timestamp 격자(폭 미기재); One-hot + Binned(L265–268); 계열 DL; Tree ensemble; AUROC 11개 값 Table II(L444–491)와 일치, 최대 0.856; Humana 청구자료 과제는 EHR/ICU가 아니라 제외 타당. OI-048: Place of death "Sources disagree" 확인(라벨은 ICU 입퇴실 사이 사망 L205–207, 과제명은 in-hospital L188).
- 오류: AUPRC with the death rate yes → no. 사망률 11.60%는 전체 코호트 값이고 분할이 무작위/층화라고 밝히지 않음(벤치마크 분할). J와 Reporting G AUPRC는 따라 바뀜.

#### R39 Kamal 2020 (EHM027)
- 맞음: MIMIC-III; 20,000 patients(Table 1, 5,000+15,000; L557–562); Another rule(1:3 연령/성별 대응 대조); 4개 end-anchored 과제(10/8/6/4 h hold-off, 직전 48 h; L521–529), 6B Detail 구간(10·8 h → 7–24 h, 6·4 h → 0–6 h); 10-fold CV(L686–691); One-hot + Binned(L229–232); 보정/AUPRC 없음; AUROC_records 20행 Table 3(L718–818)과 일치, 과제 최대 0.897/0.922/0.913/0.904.
- 오류: 입력 형태 Summary values → Events in the order recorded(PAVE는 시각이 붙은 사건열, L19–22, L241–245; 요약 벡터는 RF/LR/SVM 기준선 입력).
- 애매: (1) 주모델은 결측을 채우지 않는다고 명시(L22–23) — Reporting F Missing-value handling을 "Stated"로 볼지(Tasks E에는 '채우지 않음' 범주가 없음). (2) RETAIN을 Recurrent로 둠. 1라운드 OI-030(R164)에서 RETAIN을 Attention으로 옮긴 규칙을 적용하면 gap4 Recurrent 최대 0.895→0.884, gap6 0.875→0.873(과제 최대는 불변). (3) 대조군의 48 h 창 기준 시점이 미기재 — Specification: who is included Fully → Partly 후보. 참고: Cohort restrictions 문자열 "Threeage/gendermatchedcontrolspercase"는 공백이 빠진 표기(코딩값 아님).

#### R40 Kang 2020 (EHM028)
- 맞음: eICU(학습) + MIMIC-III(외부 시험); 198,167 "patients"(L63, L101; 보고서 표현대로 단위 유지, OI-047 해당 없음); 규칙 18세 이상, 입원당 첫 ICU 기록(L98–99); 결측 이전값 + 정상값(L121–122); 정규화 + One-hot(L111, L123–124); Beyond the development data / another site or database; 보정·AUPRC 없음; 48 h, 병원 사망; AUROC_records(Table 1 시험/외부, Table 2 벤치마크) 값 일치, 최대 0.899(학습셋 AUC 제외 확인).
- 오류: 입력 형태 Summary values → Values on a time grid, Grid width → one value per hour (1 h grid)(L118–121, L132–133; 요약 통계는 LR 기준선 입력).
- 애매: (1) 6A: 제외는 "첫 48시간 내 사망"뿐(L99–100). ICU에 48 h 머문다는 조건은 없으므로 "Still in the ICU and alive"/"minimum ICU stay as long as the history"가 원문 명시인지 결정 필요(후보 Another rule / another selection). (2) 비교 단계 1 → 3 후보(RNN 변형들이 같은 입력·분할·시험셋, 검증 분할로 튜닝; CI 없음).

#### 공통 관찰
- 세 연구(R37, R39, R40)에서 첫 입력이 주모델이 아니라 기준선(요약 통계) 입력으로 코딩됨. 같은 오류가 다른 연구에도 있을 수 있음.

VERDICT: ISSUES_FOUND
