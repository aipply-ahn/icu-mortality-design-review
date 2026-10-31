# Additional File 1 검수 라운드 4: 검수자 claude

- **대상:** `revisions/rev05_v5.78/Additional_File_1_rev05.xlsx`의 Studies, Tasks, Reporting 시트와, 해당 연구의 AUROC_records, End_anchored 행
- **기준:**
  - 코드북(보충자료 표 S2)과 AF1 Columns 시트
  - 통합자 규칙 G1–G23과 3라운드 규칙 R1–R4(`CODING_RULES.md`)
- **원문:** `source_map.json`의 텍스트를 `grep -a`로 확인했습니다. 줄 번호는 원 파일 기준입니다. 그림이나 이미지 표에만 있는 값은 `references/pdf/`의 PDF로 확인했습니다(R71 표 V–X, R73 그림 2, R77 그림 2, R78 그림 3).
- **제안 파일:** 전체 제안(인용, 줄 번호, 근거)은 `claude_proposals.json`에 있습니다.
  - 셀 단위 96개: **error 65개, ambiguous 31개**
  - structural 1개(R75 과제 병합, OI-185)
- **current 값 확인:** 모든 current 값을 rev05 워크북에서 다시 읽어 일치를 확인했습니다. AUROC_records 행의 key는 `R# | Task | Algorithm family` 형식입니다.
- **proposed 값:** 같은 열에 이미 있는 범주 이름만 썼습니다. 예외는 자유 텍스트 열(Cohort restrictions as reported, AUROC 값 목록)뿐입니다. 새 범주는 없습니다.
- **한 셀에 한 제안:**
  - R72 Recurrent 행의 값 목록에는 확정 부분(ablation, error)과 애매 부분(attention RNN 비교 모델, 아래 3절)이 함께 있습니다. 둘을 한 항목(error)으로 합치고 애매 부분은 note에 적었습니다.
  - 연구 단위 값을 따르는 과제 셀(Tasks A–J, Reporting F/G)은 따로 쓰지 않고 note에 적었습니다.

## 1. 확인한 범위

### 전수 대조 R61–R80(20편)
- Studies, Tasks, Reporting의 모든 코딩 셀을 원문 전문(방법, 코호트, 결과, 표)과 대조했습니다.
- 대조한 열:
  - 연구와 코호트: 데이터베이스, 코호트 규모와 단위(G3), 코호트 규칙과 제한 목록(R1, R2), 설계와 과제 수
  - 과제 설계: 6A–6E와 Detail, 첫 예측, 반복 간격, 이력, 사망 창(G1), 사망 장소
  - 입력 처리: 입력 형태와 격자(G11), 결측값과 플래그(R3), 척도화(G9)
  - 모델과 평가: 알고리즘 계열(G6), 모델 비교와 3.6 단계(G4, R4), 검증, 보정(G10, Brier만으로는 아님), AUPRC와 사망률, 과제별·연구별 최대 AUROC(G16)
  - 명세와 보고: 명세 상태(G21), 경보 항목, Reporting 상태
- AUROC_records(G17)와 End_anchored 행도 함께 대조했습니다. End_anchored 행이 있는 연구는 R75뿐입니다.

### 원문의 한계
- 보충자료 텍스트가 없는 연구:
  - R62: Table S1/S2(분할별 통계)
  - R65: Supplementary A/C
  - R66: MIMIC-IV 표
  - R69: Table S1–S3
  - R70
  - R71–R75
  - R77: Supplementary Table 3(결측 처리)
- 그림에만 있는 값:
  - R64 ablation(그림 2, 3, 5, 6)
  - R65 rebalancing(그림 2)
  - R69 AUROC(그림에만 있고 수치 인쇄 없음, pdftotext로 확인)
- R70 표 I–IV는 이미지입니다. 캡션에는 c-index라고 되어 있습니다.

### 미결 항목
이 20편에 해당하는 open 항목은 OI-145, OI-158, OI-163, OI-232(R66)와 OI-185(R75 선례)입니다. 원문을 다시 읽었고 결과는 4절에 있습니다. 나머지 open 항목은 이번 연구 범위 밖이라 다루지 않았습니다.

## 2. 연구별 개수

| 연구 | error | ambiguous |
|---|---|---|
| R61 | 0 | 1 |
| R62 | 2 | 3 |
| R63 | 7 | 0 |
| R64 | 6 | 1 |
| R65 | 2 | 2 |
| R66 | 7 | 4 |
| R67 | 0 | 0 |
| R68 | 0 | 0 |
| R69 | 3 | 2 |
| R70 | 0 | 3 |
| R71 | 5 | 0 |
| R72 | 4 | 0 |
| R73 | 5 | 2 |
| R74 | 2 | 1 |
| R75 | 6 | 5 |
| R76 | 1 | 0 |
| R77 | 4 | 2 |
| R78 | 0 | 3 |
| R79 | 4 | 0 |
| R80 | 7 | 2 |
| 합계 | 65 | 31 |

## 3. 오류(수정 제안) 요약

### 코호트 규칙과 코호트
- **R63, R64:** 제외 기준이 "hospitalized for less than 48 h"입니다(EHM049 L738–740, EHM050 L836–838). R2 규칙(병원 체류 최소 기준은 'A minimum ICU stay'가 아님)과 R48 선례를 따라 다음과 같이 바꿉니다.
  - Cohort rules: 'A minimum ICU stay' → 'Another rule only'
  - 6A: 'Still in the ICU and alive…' / 'minimum ICU stay as long as the history' → 'Another rule' / 'another selection'
  - 참고: 같은 문장에 "first 48 h of the ICU stay"가 있어 ICU 체류 기준을 뜻했을 수 있습니다. 그래도 원문 표현은 병원 체류이므로 규칙대로 제안합니다.
- **R69:** 'Some ICU types excluded'는 근거가 없습니다(MetaVision 자료원 제한일 뿐).
- **R73:**
  - Databases에 개발 자료인 MIMIC-III와 eICU를 추가합니다.
  - Cohort rules에 'A minimum ICU stay'(ICU ≥72 h)를 추가하고, 빈칸인 제한 목록을 채웁니다.
- **R74:** 포함·제외 기준이 전혀 없습니다. 'Required measurements' → 'No cohort rule stated'로 바꾸고 제한 목록은 빈칸으로 둡니다.
- **R75:** Cohort rules에 'A minimum ICU stay'(ICU ≥48 h)를 추가합니다.
- **R80:**
  - 코호트: 빈칸 → 23,944(분할 16,760 + 2,394 + 4,790 합산, G3), 단위 'other (samples or records)'
  - 같은 MIMIC-Extract 코호트인 R65(OI-008 결정 23,944)와 일치합니다.

### 입력, 결측, 척도화
- **입력 형태:**
  - R62: 'Values on a time grid'(시간 단계별 x_t와 decay)
  - R73: 'Values on a time grid', 'every 2 h or longer'(주 모델 M3가 12 h 시점별 SOFA를 씀, G11)
  - R80: 'Values on a time grid', 'grid width not stated'(BiGRU에 24단계 시계열)
  - R75: grid width 'one value per hour (1 h grid)'(첫 채널인 활력징후 1 h, 검사값은 8 h)
- **결측:**
  - R65: 'Missing values filled by' '0/1 flag only'와 플래그 yes(채움 방법 없이 mask만 있음)
  - R80: 'Another method'(fancyimpute 이름만 있음, R3)
  - R76: 0/1 missingness flag yes(정적 특징 mask, EHM192 L318–319, L377)
- **척도화:** R66은 이산 변수 one-hot 코딩이 명시되어 있어 'One-hot coded'를 추가합니다.

### 계열, 모델 비교, 최대 AUROC
- **R66 계열:** 단일 결정나무(DT)를 'Other'로 추가합니다(G6).
- **연구·과제 최대 AUROC:**
  - R66: 0.837 → 0.865(RF가 제안 모델보다 높음, Table 4, L280)
  - R63: 0.8731 → 0.875(MERGE# with S)
  - R71: 0.8534 → 0.8598(표 VIII, BRITS 대치 입력)
  - R77: 빈칸 → 0.912(그림 2b/2c에 수치가 인쇄됨). J. Results reported도 'AUROC for the task'로 바꿉니다.
- **모델 비교 no / 'No model comparison'(G4):**
  - R69: 수치 AUROC가 없고 그림에만 있습니다.
  - R75: AUPRC와 F1만 보고하고 AUROC가 없습니다.
- **R79:** 레이블이 입원 기록별 사망(1)과 퇴원(0)으로 정의됩니다(L423–424, L636–638).
  - 6D: 'Not stated' → 'Death before the end of the stay' / 'hospital stay'
  - Reporting D: 'Stated'
- **R80 AUPRC with the death rate:** yes → no. 사망률은 전체 자료의 값뿐이고 무작위 분할이라는 서술이 없습니다(L533–543).
- **R71 Specification: evaluation:** Fully → Partly. fold 구성이 명시되어 있지 않습니다(G21).
- **R75-T03 6A:** 나머지 세 창과 같은 'Chosen by what happened after that time' / 'time counted back from the end'로 바꿉니다.

### AUROC_records(G17, 그림 7B와 S4 재계산 필요)
- **값 보완:**
  - R62: CNN 행에 Table 6 ablation 8개
  - R63: Recurrent와 Hybrid 행에 Table 3–7 값. 최대값이 0.8678과 0.875로 바뀝니다.
  - R71: Attention 행에 표 V–X 값 8개
  - R72: Recurrent 행에 IM+Bi-GRU 값. 최대값 0.9792 → 0.9801
  - R79: Recurrent 행에 기준 RNN 5개. first-listed가 0.8318로 바뀝니다.
- **새 행:**
  - R64: Recurrent(GRU-D, ConCare, GRASP, TERTIAN_GRU)와 Convolutional(IseeU). TimeLine과 Transformer는 기존 Attention 행에 추가합니다.
  - R66: LR 0.838, RF 0.865, SVM 0.822
  - R77: Tree ensemble 0.912; 0.889
  - R80: Tree ensemble(CaliForest 0.8307)
- **계열 변경:** R72 MTSSP는 GRU-B, BiGRU, 1D CNN을 결합한 구조이므로 'Convolutional network' → 'Hybrid network'(G6)입니다.

## 4. 미결 항목 결정 제안

- **OI-145, OI-158, OI-163, OI-232(R66):** 원래 값 유지를 제안합니다.
  - 원문은 "any hospital admission with multiple ICU stays or transfers"를 제외합니다(EHM196 L123–130).
  - 최종 코호트는 환자 18,094명, ICU 체류 21,139건이므로(L131–134) 환자당 하나로 제한하지 않았습니다.
  - rev05는 이미 R1 규칙대로 'One ICU stay per patient'가 없습니다('A minimum ICU stay; A lower age limit; Required measurements'). R66에 대해서는 이 네 항목을 kept로 닫을 수 있습니다.
- **OI-185(R75 선례), structural:**
  - R75의 네 창(8/16/24/48 h)은 같은 19,414명, 같은 예측 시점(마지막 기록), 같은 ICU 사망 레이블, 같은 5-fold 평가를 씁니다. 다른 것은 이력 길이뿐입니다(EHM062 L155–159, L199–211, L536–546).
  - Columns 정의('History: several values = several histories')와 R12-T01, R26 선례에 따르면 한 과제(History 8; 16; 24; 48, 6C 'Several lengths combined')입니다. R75-T02–T04와 End_anchored 행 3개를 삭제하게 됩니다.
  - 예측 시점 자체가 달라지는 경우(R74: 입실 후 24/36/48 h)는 별개 과제로 유지합니다.
  - R54와 R162에 같은 규칙을 적용해야 하므로 통합자의 규칙 결정이 필요합니다.

## 5. 애매한 값(규칙 결정 필요)

### C-index만으로 비교한 연구
- 대상: R70(c-index만, 표 I–IV 캡션 L808–815)과 R78(C-index만, 그림 3 범례)
- 문제: G4를 글자 그대로 적용하면 'Two or more models compared = no', 'No model comparison'입니다. 이진 결과의 C-index를 AUROC로 인정할지 규칙 결정이 필요합니다.
- 같은 유형이 범위 밖에도 있습니다: R100, R121, R156 등 생존모형 연구
- 함께 바뀌는 셀: Tasks H, Reporting G CI('Does not apply')

### R77 모델 비교
XGBoost 두 모델(다중 모달 0.912, 최고 단일 모달 0.889)을 'Two or more models compared = yes', 단계 1로 볼지가 쟁점입니다. 같은 알고리즘이고 입력만 다릅니다.

### AUROC_records의 범위와 계열
- R61: OI-040 결정으로 과제·연구 최대 AUROC는 빈칸(묶은 3-class 값)인데, AUROC_records에는 같은 묶음 값(GRU 0.9247, FFN 0.8709)이 남아 있습니다. 행을 삭제할지 결정이 필요합니다(이 행을 근거로 한 '비교 yes'도 같이 봐야 합니다).
- R64 AttDMM: 'State-space model'과 'Hybrid network' 가운데 무엇으로 볼지
- R72: Dipole, RETAIN, RetainEX(보고서가 RNN+attention으로 기술)를 Recurrent 행에 넣을지. AdaCare는 계열이 불분명합니다. 이 부분은 R72 Recurrent 값 목록 항목의 note에 있습니다.
- R80:
  - Hybrid 행에 RNN+CNN 기준 모델과 PM2F2N ablation을 넣을지
  - 시계열만 쓰는 BiGRU ablation(0.8879)으로 Recurrent 새 행을 만들지

### 입력 형태
- R69: 불규칙 구간 요약을 이어 붙인 입력을 G11에 따라 격자로 볼지
- R70, R74: 시각이 붙은 기록 서열(LSTM 입력)을 'Events in the order recorded'로 볼지

### 모델 비교 단계
- R62: 단계 2 → 3 후보(기준 모델을 validation 자료에서 튜닝)
- R65: 단계 1 → 4 후보(같은 hold-out 자료, 교차검증 튜닝, 모델별 bootstrap CI). LR과 RF의 입력 처리 기술이 없어 정렬 조건 충족이 불확실합니다.
- R73: 단계 1 → 2 후보. 검증 자료에서 여섯 조건을 충족하지만 튜닝도 같은 자료에서 했습니다.

### 그 밖의 항목
- R62:
  - grid width 1 h는 추론입니다.
  - 6A의 24시간 미만 제외를 'Chosen by what happened after that time'으로 볼지 결정이 필요합니다.
- R65: 초록의 'split temporally / simulated prospective hold-out'을 later period 검증('Beyond the development data')으로 볼지
- R66:
  - 최근접 값 채움을 Interpolation과 Another method 가운데 무엇으로 볼지
  - 토의의 MIMIC-IV 보충 실험을 Databases에 넣을지와 외부 검증으로 볼지(검증 값은 유지를 제안)
- R69: 결측 처리가 미기재인데 input processing을 Fully specified로 둘지
- R73: 같은 66,709가 patients와 admissions 두 단위로 쓰여 단위 'not stated' 후보
- R75: 한계 절에 창을 사망·퇴원 시각을 알고 정했다는 서술이 있어 Value availability를 'uses later or record-end information'으로 볼지(과제 4개). 다른 끝 기준 과제 35개는 'Not stated'입니다.
- R78: 'ICU hospitalization', 'ICU mortality risk'와 'during hospitalization'이 섞여 있어 사망 장소 'Sources disagree' 후보

## 6. 일관성 메모(제안에 넣지 않음)
- R71의 'AUPRC with the death rate = no'는 R53 선례와 같습니다. 그러나 비슷한 R10은 yes로 결정되어 두 선례가 엇갈립니다.
- R69 최대 코호트 38,867은 연도별 네 집단의 합이며, 합계 자체는 인쇄되어 있지 않습니다. G3상 분할 합산으로 유지했습니다.
- R67(OI-039, OI-121)과 R68은 원문과 모두 일치합니다.

VERDICT: ISSUES_FOUND
