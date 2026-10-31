# D18–D31 반영에 따른 원고 문장·라벨 변경 목록

기준: rev30 워크북(과제 330개)에 `changes.json`, `auroc_cells.json`, `structural.json`을 모두 반영한 결과(과제 335개)와 비교했습니다. D25(R142 등 제외)와 D10(재번호·연도)은 넣지 않았습니다.
수치는 워크북에서 다시 계산했습니다. 그림 7B 쌍은 원고 방법의 쌍 규칙(`tools/analyse_prompt124.py`)을 워크북 AUROC_records로 다시 구현해 계산했고, 이 구현은 rev30의 AUROC_pairs 시트(90 / 4,006 / 2,510쌍, 중앙값 0.030 / 0.051 / 0.0636)를 정확히 재현합니다.
"현재 원고"는 작업 중 복사한 `paper/main.tex`(Manuscript version 6.05, 10-24 15:24) 기준입니다. 이 원고에는 아래 수치 대부분이 이미 반영되어 있습니다. 반영되지 않은 곳과 서로 맞지 않는 곳은 ⚠로 표시했습니다.

---

## 1. 방법: 규칙 문장(새로 넣거나 고칠 것)

### D18 (A): 6A 세부 '끝에서 거꾸로 센 시간'은 설계와 관계없이 씀
- 위치: 보충 표 S2(`supplement.tex` L65, Who is included at the prediction time 행의 비고).
- 현재: "The later-ICU-stay, counted-back and end-of-ICU-stay rules use information from after the prediction time"
- 제안(EN): "... use information from after the prediction time; they are coded for any design, because the placement of prediction times is coded separately."
- 제안(KO): "… 예측시점 이후 정보를 쓴다. 예측시점의 배치는 따로 코딩하므로, 이 규칙들은 설계와 관계없이 코딩한다."
- 결과 문장에는 바뀔 수치가 없습니다. 그림 6A 단일 시점 막대에 'time counted back from the end' 줄 1개(R21-T01)가 새로 생깁니다. 이 때문에 그림 6A 범례나 그림 생성 코드에 이 세부가 단일 시점에서도 나오도록 해야 합니다.

### D20 (C): 숫자 없는 'adult'도 연령 하한으로 셈
- 위치: 보충 표 S2 L67(Cohort restrictions 행). 방법 L76의 적격성 문장("a stated age limit was not required")은 그대로 둡니다.
- 제안(EN): 행 비고를 "Each restriction coded separately per cohort; a lower age limit includes a restriction to adults without a printed age (the printed limit, or 'adult (age not reported)', is kept as a separate field)"로 바꿉니다.
- 제안(KO): "제한은 코호트마다 따로 코딩한다. 숫자 없이 성인으로 제한한 경우도 연령 하한으로 세며, 인쇄된 하한(또는 '연령 미보고')은 별도 필드에 남긴다."
- 결과 L125(현재 원고): "a lower age limit in 203 tasks, 30 of them stating only that patients were adults, without a number" ✓ 이미 반영되어 있습니다. rev30 기준은 169개 과제였습니다(+30은 D20, +4는 D21의 R169 새 과제).
- 세부값 필드(D32)의 문장은 이 목록에 넣지 않았습니다.

### D21 (A): 재실행 값 포함, 창 변형 재학습은 별개 과제
- 위치 1: 방법 L79 "explicitly separate variants of a design are separate tasks".
  - 제안(EN): "..., explicitly separate variants of a design are separate tasks (including a model retrained with a different history or death window in a sensitivity analysis), and all counts use tasks."
  - 제안(KO): "… 명시적으로 구분된 설계 변형(민감도 분석에서 이력 길이나 사망 창을 바꿔 다시 학습한 경우 포함)은 별개 과제로 보고, 모든 수는 과제로 센다."
- 위치 2: 방법 L99 "It used numeric AUROCs linked to a coded ... task ..., taking the largest AUROC for each study, task and family."
  - 제안(EN): 앞에 "Every numeric AUROC of a task entered its cell, including ablations and re-runs of the same model under changed training conditions; " 를 넣습니다.
  - 제안(KO): "과제의 수치 AUROC는 ablation과 학습 조건만 바꾼 재실행 값을 포함해 모두 칸에 넣었다."
  - L94에는 값의 종류(main, ablation, sensitivity re-run …)가 이미 있습니다.

### D22 (A): 결측 마스킹 층 = 0/1 표시만
- 위치: 보충 표 S2 L75(Values and missingness 행). 현재 "…, learned imputation, mask; …"
- 제안(EN): "mask (a 0/1 missingness indicator or a masking layer over missing values)"; 비고에 "Removing records with missing values is a cohort rule (required measurements), not missing-value handling"을 추가합니다.
- 제안(KO): "마스크(0/1 결측 표시 또는 결측값을 가리는 마스킹 층)" / "결측값이 있는 기록을 지운 것은 결측 처리가 아니라 코호트 규칙(필요한 측정값)으로 센다."

### D23 (A) + D30 (A): 명시 수준 4열의 요소
- 위치: 방법 L101 끝("... were fully specified.") 다음, 그리고 보충 표 S2 L79(Full specification 행 비고).
- 제안(EN): "Who is included was fully specified when the inclusion criteria were printed, or when the report stated that a whole public database or cohort was used without restriction; a cohort taken from a cited pipeline without printed criteria was partly specified. The task was fully specified when questions 1–4, including who is included at the prediction time, were answered. Input processing was fully specified when the input form, missing-value handling (unless the input could not be missing, such as presence indicators or text) and value transformation were stated, and evaluation when the split method and its unit were stated."
- 제안(KO): "누구를 넣나는 포함 기준이 인쇄되었거나, 공개 데이터베이스나 코호트 전체를 제한 없이 썼다고 밝혔을 때 완전으로 보았다. 기준 없이 인용한 파이프라인의 코호트를 쓴 경우는 부분으로 보았다. 과제는 예측시점에 누구를 넣나를 포함해 질문 1–4의 답이 모두 있을 때, 입력 처리는 입력 형태, 결측 처리(유무 표시나 텍스트처럼 결측이 생길 수 없는 입력은 제외), 값 변환이 밝혀졌을 때, 평가는 분할 방법과 그 단위가 밝혀졌을 때 완전으로 보았다."
- 결과 수치: '선택한 실험을 완전히 명시한 연구 1개'(L152)는 그대로입니다. 열별 완전 연구 수는 바뀝니다(본문에 나오면 고칠 것). 누가 포함 104 → 103, 과제 67 → 52, 입력 처리 9 그대로, 평가 17 그대로.

### D24 (B) + D26 (A): 모델 계열
- 위치: 방법 L99 "a model whose algorithm family was coded (clinical scores and models of unclear family excluded)" 다음, 또는 보충 표 S2의 계열 행.
- 제안(EN): "The family followed the structure described in the report; a component named only in a model name or a cited title was not used. A two-stage model whose representation was learned by a neural network counted as deep learning among the study's algorithm families, and its AUROC was placed in the family of the classifier that produced the mortality prediction."
- 제안(KO): "계열은 보고서가 기술한 구조를 따랐고, 모델 이름이나 인용 제목에만 나오는 성분은 쓰지 않았다. 신경망이 표현을 학습한 2단계 모델은 연구의 알고리즘 계열에서 딥러닝으로 셌고, 그 AUROC는 사망을 예측한 분류기의 계열 칸에 넣었다."

### D27 (C): 6C 범주 이름 변경
새 범주 이름: **"Everything since admission (ICU or hospital)"** (KO: "입원 이후 전부(ICU 또는 병원)"). 숫자는 바뀌지 않습니다(33개 과제).
나타나는 곳:
- 워크북 Tasks '6C. Hours of history per record' 33칸(`changes.json`), R31-T01/T02 '6C. Detail' = "since hospital admission".
- Columns 시트에는 6C 값 이름이 따로 적혀 있지 않습니다(그림 6C 답이라고만 적혀 있음). 고칠 칸이 없습니다.
- 그림 6C 범례·막대 라벨: 빌더 `tools/build_prompt125_s8_xlsx.py`의 f6C는 이미 새 이름을 돌려줍니다. 그림 생성 코드(그림 6 라벨 대응표)도 같은 이름으로 맞춰야 합니다.
- ⚠ 본문 L79(EN): "(3) ... a set number of hours, everything since ICU admission, or a combination" → "a set number of hours, everything since admission (ICU or hospital), or a combination". KO L77: "ICU 입실 이후 전부" → "입원 이후 전부(ICU 또는 병원)". 현재 원고에는 아직 반영되지 않았습니다.
- ⚠ 본문 L132(EN): "repeated-prediction tasks most often used all data since ICU admission" → "all data since admission". KO L130: "ICU 입실 이후 자료 전부" → "입원 이후 자료 전부". 아직 반영되지 않았습니다.
- 표 1 L184: 관찰값 라벨 "since admission 7% / 22%"는 이미 맞습니다(KO L182 "입원 이후 전부"도 맞음). 반복 예측 '참조 설계' 칸의 "Everything since ICU admission, or a stated number of hours"는 권고이므로 바꾸지 않아도 됩니다. 일관성을 위해 바꿀지는 저자가 정하면 됩니다.
- ⚠ 보충 표 S2 L70: "a set number of hours, everything since ICU admission, combined, ..." → "everything since admission (ICU or hospital)". 아직 반영되지 않았습니다.

### D28 (A): 초록에만 있는 분할은 코딩하지 않음
- 위치: 보충 표 S2 L77(Validation route 행 비고).
- 제안(EN): "Development and evaluation data sets named separately; a split described only in the abstract and not in the methods is not coded."
- 제안(KO): "초록에만 있고 방법에서 확인되지 않는 분할 방식은 코딩하지 않는다."
- 수치 변화는 없습니다(3.1절 140 / 31 / 12 그대로).

### D29 (A): 연구 최대 AUROC의 빈칸 규칙
- 원고 본문 문장은 없습니다. 연구 'Largest AUROC'는 그림·본문 수치에 쓰이지 않습니다.
- 워크북 Columns 시트 'Studies | Largest AUROC'의 Meaning을 바꿉니다(`changes.json`의 Columns 항목): "...; blank when a conflicting printed value (G2) could be the largest."

### D19 (A), D31 (B)
규칙 문장은 바뀌지 않습니다(이미 있는 규칙을 적용한 것). 아래 수치만 바뀝니다. D31로 D17=A가 R45에 한해 뒤집히므로, 저자 결정 기록이나 Evidence 시트에 그 사실을 남겨야 합니다.

---

## 2. 결정 때문에 바뀌는 수치 (rev30 → 반영 후)

| 위치 | rev30 | 반영 후 | 원인 | 현재 원고(6.05) |
|---|---|---|---|---|
| 과제 수(초록, 3.1, 그림 3·4·5·8 캡션) | 330 | 335 | D19 +1, D21 +4 | 335 ✓ |
| 단일 시점 과제 | 207 | 211 | D21 | 211 ✓ |
| 분류 불가 과제(초록, 3.2, 그림 6 캡션, 한계) | 24 | 25 | D19 | 25 ✓ |
| 2024–2026 과제(그림 4A, 3.2) | 139 | 144 | D19, D21 | 144 ✓ |
| 연령 하한 과제 / 연구(그림 5A, 3.3) | 169 / 75 | 203 / 94 | D20 +30 과제(19편), D21 +4 | 203 ✓ ("30개는 숫자 없이 성인") |
| 'Another rule only' 연구 / 과제 | 29 / 49 | 22 / 41 | D20 | 문장 없음 |
| 'No cohort rule stated' 과제 | 47 | 48 | D19 | 48 ✓ |
| 결측 Not stated / 0/1 flag only 과제(그림 5E) | 98 / 5 | 97 / 6 | D22 | – |
| 결측 Filled in 과제 | 218 | 223 | D19, D21 | 223 ✓ |
| 딥러닝 과제 / 연구(그림 5G, 3.3) | 273 / 160 | 280 / 161 | D26 +2, D19 +1, D21 +4 | 280 ✓ |
| 회귀 과제 / 연구(그림 5G) | 134 / 68 | 141 / 69 | D19 +3, D21 +4 | – |
| 모델 비교 연구의 과제(그림 5H) | 265 | 273 | D19 +3, D31 +1, D21 +4 | – |
| 모델 비교 연구(3.6) | 142 | 144 | D19, D31 | 144 ✓ |
| 1단계 연구 / 비교 없음 | 119 / 41 | 121 / 39 | D19, D31 | – |
| 'Only on the same data' 과제(그림 5I) | 242 | 247 | D19, D21 | 247 ✓ |
| AUROC 보고 과제(그림 5J) | 254 | 260 | D19, D21, D31 | – |
| 보정 보고 과제 | 49 | 53 | D21 | ⚠ 본문 "50 tasks (29 studies)" — 워크북으로 다시 확인 필요 |
| AUPRC with the death rate 과제 | 79 | 84 | D19, D21 | 84 ✓ |
| 그림 6A 단일 시점 'Chosen by …' | 57 | 61 | D21 | – |
| 그림 6A 단일 세부 'ICU stay longer than the prediction time' | 25 | 28 | D18 −1, D21 +4 | – |
| 그림 6A 단일 세부 'time counted back from the end' | 0 | 1 | D18 (R21-T01) | 새 줄 |
| 분류 불가 6A: Not stated / Another rule / Chosen | 19 / 3 / 2 | 20 / 0 / 5 | D18 (R59 ×3), D19 | 그림 밖 |
| 그림 6B 단일 '24 또는 48시간' | 107 / 207 | 109 / 211 | D21 | 109 ✓ |
| 그림 6C 'Everything since …' 과제 | 33 | 33 (이름만 변경) | D27 | ⚠ 라벨 미반영 (L79, L132, S2 L70) |
| 그림 7A AUROC 있는 과제 | 246 | 252 | D19 +1, D21 +4, D31 +1 | 252 ✓ |
| 그림 7A 단일 시점 n / 중앙값 | 151 / 0.8713 | 156 / 0.8711 | D21, D31 | 0.871 ✓ |
| 그림 7A 분류 불가 n / 중앙값 | 20 / 0.8775 | 21 / 0.878 | D19 | – |
| 그림 7B 수준 1 쌍 / 중앙값 | 90 / 0.030 | 91 / 0.030 | D31 (R45 CNN 0.8207 대 RNN 0.84) | 91 ✓ |
| 그림 7B 수준 2 쌍 / 중앙값 / 0.2 초과 | 4,006 / 0.051 / 202 | 4,050 / 0.051 / 203 | D21 (R169), D26 (R23 → LR), D31 | 4,050 ✓ |
| 그림 7B 수준 3 쌍 / 중앙값 / 0.2 초과 | 2,510 / 0.0636 / 177 | 2,524 / 0.0637 / 177 | 같음 | 2,524 ✓, 0.064 ✓ |
| 딥러닝 대 다른 계열 수준 1 쌍(높은 쪽 딥러닝) | 43 (34) | 43 (34) | 변화 없음 | 34/43 ✓ |
| 표 S4 b(내부 검증만) 쌍 | 74 / 2,594 / 1,531 | 75 / 2,631 / 1,543 | D21, D31 | 확인 필요 |
| 표 S4 d(첫 값) 수준 2 중앙값 | 0.0585 | 0.05845 | D21 등 | 0.058 (반올림 경계에 걸림) |
| 그림 8 A 명시 과제 | 213 | 217 | D21 | – |
| 그림 8 C 명시 과제 | 277 | 281 | D21 | – |
| 그림 8 F 결측 처리 명시 과제 | 232 | 238 | D22 +1, D19 +1, D21 +4 | – |
| 그림 8 G 차이 CI: Not stated / Does not apply | 261 / 65 | 269 / 62 | D19, D31, D21 | – |
| 명시 수준 완전: 누가 포함 / 과제 / 입력 / 평가 / 선택 실험 | 104 / 67 / 9 / 17 / 1 | 103 / 52 / 9 / 17 / 1 | D23, D30 | "1 study" ✓ |
| 연구 'Largest AUROC'가 있는 연구 | 145 | 144 | D29 −2, D31 +1 | 본문 없음 |
| 표 1 단일 시점 관찰값: 6A 명시 안 됨 / 사후 선택 | 37% / 28% | 36% / 29% | D21 | ⚠ 원고 36% / 30%, 살아서 ICU 13%. 이 결정들만으로는 14%가 나옴(차이는 이후 stage2 6A 변경 때문으로 보임) |
| 표 1 단일: 이력 24시간 / task AUROC / AUPRC / 보정 | 31% / 75% / 27% / 14% | 32% / 76% / 28% / 16% | D21, D19, D31 | ✓ |
| AUROC 비교 집합 연구 / 과제(3.5) | 135 / 231 | 136 / 236 | D31 +1 연구, D21 +4, D31 +1 과제 | ⚠ 원고 "134 studies and 214 tasks" — 정의가 다를 수 있어 빌드로 다시 계산 필요 |
| 과제 1개 연구 / 3개 이상 연구(3.1) | 123 / 31 | 122 / 33 | D19 (R99 2 → 3), D21 (R169 1 → 5) | ⚠ 원고 "127 ... 30"은 워크북과 맞지 않음 |

### 원고 안에서 서로 맞지 않는 곳(이번 결정과 별개, 같이 고칠 것)
- ⚠ 초록 L42: "0.052 (0.041–0.062) between studies"인데, 본문 3.5와 표 S4는 0.051입니다(워크북 재계산 0.051). KO 초록 L40도 0.052입니다.
- ⚠ 그림 7 캡션 L149: 수준 1을 "(65 studies)"라고 썼지만, 본문은 "91 studies"이고 재계산 결과도 91쌍(91개 연구)입니다.
- ⚠ 3.1 L107: "127 studies had one task and 30 had three or more"인데, 반영 후 워크북은 122와 33입니다(rev30은 123과 31).

---

## 3. 원고에 넣지 않는 것
- D25(R142·R87·R72·R118 제외)와 D10(재번호·연도)은 최종 ID 재부여 때 반영합니다. 이 목록의 R#은 모두 rev30 번호입니다.
- D20의 세부값 필드(인쇄된 숫자 / '연령 미보고')의 문구는 D32와 함께 정합니다.
