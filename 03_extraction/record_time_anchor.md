# 레코드 시각 기준(record time anchor) 코딩 요약

- 작성: 2026-10-28
- 대상: Design이 'End-anchored prediction'인 50과제(20연구)와 'Repeated prediction'인 49과제(31연구), 합계 99과제(47연구)
- 코딩 파일: `record_time_anchor.json`
  - 과제마다 `eval_anchor`, `train_anchor`, `min_gap_h`, `train_subsampled_rel_end`, `eval_sampled_rel_end`, `time_of_day_mentioned`를 담았다.
  - 원문 인용과 위치(`quotes`), 판단 근거(`note`)도 함께 담았다.
- 작업 방식: 원문 전문과 PDF를 연구별로 5개 묶음으로 나누어 병렬로 읽고, 마지막에 하나로 합쳤다.
- 손대지 않은 파일: workbook과 기존 결과 파일.

배경(저자 메모, 2026-10-28)에 따라 두 성질을 따로 코딩했다.
1. 레코드와 사망·퇴실 사이의 최소 간격(`min_gap_h`)
2. 표본 레코드의 시계 시각이 환자 사이에 통일되어 있는지(`eval_anchor` / `train_anchor`가 'Fixed clock time'인지)

## 1. 범주별 과제 수(연구 수)

### End-anchored prediction (50과제, 20연구)

| 범주 | 평가 레코드 (eval_anchor) | 학습 레코드 (train_anchor) |
|---|---|---|
| Relative to death or discharge | 50 (20) | 43 (13) |
| Every available time | – | 5 (5): R10, R28-T02, R44-T02, R56-T02, R145-T07 |
| Random times | – | 1 (1): R12-T02 |
| Not stated | – | 1 (1): R31-T02 |
| Fixed clock time | 0 | 0 |

- 시각(time of day)을 언급한 연구는 하나도 없다.
- R157의 'wall-clock training cost'는 학습 시간을 가리키므로 해당하지 않는다.

### Repeated prediction (49과제, 31연구)

| 범주 | 평가 레코드 (eval_anchor) | 학습 레코드 (train_anchor) |
|---|---|---|
| Relative to ICU admission | 17 (11) | 14 (8) |
| Every available time | 12 (11) | 15 (14) |
| Relative to death or discharge | 11 (2): R61, R70 | 11 (2) |
| Fixed clock time | 2 (2): R7, R77 | 2 (2) |
| Not stated | 7 (6) | 7 (6) |
| Random times | 0 | 0 |

끝 기준 표본추출:

| 항목 | yes | no | not stated |
|---|---|---|---|
| 학습 레코드를 끝 기준으로 표본추출 | 8 (R70 1연구) | 34 (24) | 7 (6) |
| 평가 레코드를 끝 기준으로 표본추출 | 8 (R70) | 34 (24) | 7 (6) |

시각을 언급한 과제는 5과제(3연구)다.
- R5 (T02, T05, T08): 노트 입력이 "around 06:00, 18:00 and 24:00"에 몰린다는 관찰. 이를 근거로 12시간 창을 택했지만, 창 자체는 입실 시점부터 센다.
- R7-T02: 매일 05:00 AM에 SOFA를 계산.
- R77-T01: 48시간 사망 예측의 기준 시점이 "end-of-day".

### 경계 판정 규칙(병합 때 통일함)

- 매시간 또는 모든 기록 시점의 예측을 모아 AUROC 하나를 계산하면 'Every available time'으로 코딩했다.
- 입실 후 정해진 시간·일(1일째, 24 h, 48 h 등)에서 AUROC를 계산하거나 그 기준으로 층화하면 'Relative to ICU admission'으로 코딩했다.
- 이 규칙에 따라 병합 단계에서 두 과제를 고쳤다.
  - R24-T01: 'Relative to ICU admission'에서 'Every available time'으로.
  - R28-T02 학습 레코드: 'Relative to ICU admission'에서 'Every available time'으로.
- R131-T01은 묶음 출력에서 빠져 있어 병합 때 직접 코딩했다. 매시간 예측이고 끝 기준 표본추출 여부는 not stated다.

## 2. 고정 시계 시각(Fixed clock time) 과제

| Task | 내용 | 인용 |
|---|---|---|
| R7-T02 (Houthooft 2015, movingdeath) | 매일 05:00 AM 기준 24시간 창으로 SOFA를 계산하는 5일 이동창. 모든 환자가 같은 시계 시각을 쓴다. | "every day after admission, at 5:00 AM" |
| R77-T01 (Soenksen 2022) | 48시간 사망 예측의 기준 시점이 end-of-day다. 다만 같은 논문에 "a single patient-admission EHR time point where an X-ray image was obtained"라는 서술도 있다. X선 촬영 시점이 실제 기준이라면 'Random times'가 된다. | "end-of-day for 48 h mortality predictions" |

End-anchored 과제 중에는 고정 시계 시각이 없다. 50과제 모두 평가 레코드를 사망·퇴실 시각에 맞춰 놓았으므로, 레코드의 시계 시각이 결과(사망 또는 퇴실 시각)와 함께 변한다.

## 3. 기존 간격 코딩(hours_by_task)과의 비교

- 50과제 중 44과제는 기존 값과 같다. 수치 0, 1–4, 10, 24, 0-1/1-3/3-6/6-12, 그리고 R168의 NOT_STATED가 여기에 해당한다.
- 기존 값과 모순되는 과제는 없다.
- 나머지 6과제 가운데 아래 5과제는 기존 'SEVERAL'을 최소값과 범위로 구체화한 것이다.

| Task | 기존 | 새 코딩 (min_gap_h) |
|---|---|---|
| R12-T02 | SEVERAL | 0 (사망 예: 0, 4, 8, 16, 24 h. 생존자는 무작위 시점) |
| R28-T02 | SEVERAL | 0 (0–100 h 곡선) |
| R44-T02 | SEVERAL | 0 (ICU 퇴실 전 72 → 0 h, 12시간 간격) |
| R56-T02 | SEVERAL | 0 (퇴실·사망 전 0–120 h, 2시간 간격) |
| R145-T07 | SEVERAL | 0 (ICU 퇴실 전 0, 4, 8, 12, 16 h) |

기존 간격 값은 맞지만 시각 기준이 결과에 따라 다른 과제가 있다. 평가 레코드를 '사망 쪽만 끝 기준'으로 놓은 경우이며, `note`에 적어 두었다. 이 경우 생존(음성) 레코드의 시계 시각은 퇴실 시각에 묶이지 않는다.

| Task | 음성(생존) 레코드의 위치 |
|---|---|
| R12-T02 | 생존자는 입원 중 무작위 시점 |
| R27-T01 | 음성은 "half-way of their data" |
| R102-T01–T04 | ICU 생존자는 "the data within 48 h after admission"(입실 기준). 사망자만 사망 전 무작위 간격. |
| R162-T01–T03 | 음성은 "matched pseudo-reference point rather than the discharge time". 사망자의 입실 후 시간 분포에서 뽑는다(사실상 입실 기준). Results p. 5의 "death or discharge reference time"과 Methods p. 15가 서로 어긋난다. |

그 밖의 참고사항:
- R54: 사망자의 끝점이 마지막 측정 시각이어서 실제 사망 시각보다 앞설 수 있다.
- R10: 끝점이 파형 기록의 끝이다.
- R28-T02, R56-T02: 입력은 ICU 자료인데 끝점은 병원 퇴원·사망이어서 실제 간격이 명목 값보다 길 수 있다.
- R143: 마지막 24시간에 자료가 없으면 그 전 24시간을 쓰므로 간격이 24 h가 된다.

## 4. 불확실한 코딩(재확인 권장)

- **R2-T02, R29-T01, R31-T01**: 'day'가 달력 날짜인지 입실 후 24시간 블록인지 원문에 없다.
  - 달력 날짜라면 고정 시계 시각(자정 경계)에 가깝다.
  - R2-T02는 Not stated로, R29와 R31은 입실 기준으로 코딩했다.
- **R70 (Hong 2022)**: 날짜 단위 방문 시퀀스를 마지막 방문까지 쓰고, 사건 창이 그 시점부터 시작한다. 그래서 끝 기준(yes/yes)으로 코딩했지만, 어떤 방문을 평가하는지는 명시되어 있지 않다. 평가 지표는 c-index뿐이다.
- **R61 (Zaghir)**: 레코드가 이전 입원 전체이므로 그 입원의 퇴원 시점에서 끝난다. 결과(다음 입원)의 시각과는 묶이지 않는다. 범주 목록과 잘 맞지 않는다.
- **R77**: 위 2절 참조.
- **R83-T02/T03**: t0을 어떻게 고르는지 쓰여 있지 않다. "a minimal 12-hour gap between the end of data collection and death"라는 문구만 있다.
- **평가 레코드가 Not stated인 과제**: R37, R100, R147, R159. R131은 근거가 "e.g., hourly"뿐이다.
- **R145-T01, R150-T01**: 입실 기준 매시간 격자라서 'Relative to ICU admission'으로 볼 수도 있다. 위 규칙에 따라 'Every available time'으로 두었다.
- **R70 인용문**: 아래첨자가 평탄화되어 있어 원문과 완전히 같지는 않다.
- **인용 위치**: R2, R12, R26, R85는 HTML 전문이라 위치를 절(section) 단위로만 적었다.
