# 전수조사 — 검색원·검색식·흐름·한계

검색 개시 2026-09-12. 자동 생성 수치는 `results/raw/`와 `results/derived/`에서 갱신한다.

## 검색 설계

초록에 ML 또는 mortality를 쓰지 않은 연구를 잃지 않도록 1차는 데이터셋명 전체 말뭉치를 받는다.
서버 측 교차검색은 전문검색 보완층으로만 쓴다.

| 층 | 검색원 | 범위 |
|---|---|---|
| A | Europe PMC | 데이터셋명이 title/abstract에 있는 전건 |
| B | Europe PMC | any-field 데이터셋명 AND mortality/survival AND ML/prediction |
| C | PubMed | 데이터셋명 title/abstract 전건; EPMC 누락 efetch |
| D | OpenAlex | 데이터셋명 phrase별 title/abstract 검색; 비의학·학회·preprint 보완 |
| E | 스노볼링 | 포함 연구 및 기존 리뷰의 참고/인용문헌 |

초기 데이터셋 표기는 `tools/common.py`, ML/시계열/생존 사전은 `tools/census_screen.py`가
authoritative하다. 새 데이터셋은 후보 논문의 데이터 설명을 확인한 뒤 사전에 추가하고 전 파이프라인을 재실행한다.

### 검색식 수정 기록

- 2026-09-12 최초 시험에서 `TITLE_ABS:"MIMIC"` 단독은 데이터셋 약어뿐 아니라 일반 동사
  *mimic*까지 포함해 Europe PMC 137,549건을 반환했다. 실행을 중단하고 MIMIC-II/III/IV,
  정식명·`MIMIC database/dataset`, 또는 ICU/critical care/EHR/database 문맥을 동반한 MIMIC으로 제한했다.

## 재현

```bash
python tools/census_epmc.py
python tools/census_pubmed.py
python tools/census_openalex.py
python tools/census_merge.py
python tools/census_screen.py
python tools/make_refs.py
python tools/fetch_pdf.py
python tools/make_paper_md.py
```

## 현재 한계

- Scopus/Web of Science/Embase 구독 검색은 아직 시작하지 않았다.
- 데이터셋 약어(특히 PIC)는 오탐이 많아 정식명/문맥 확인이 필수다.
- 공개 데이터셋명 기반 검색은 이름을 초록에 쓰지 않은 단일기관 ICU 연구를 회수하지 않는다(Q2).
- 검색 API 결과는 색인 지연과 메타데이터 결측이 있으므로 최종 원고 전 업데이트 검색이 필요하다.

## 1차 수집 현황 — 2026-09-12

| 단계 | 건수 |
|---|---:|
| Europe PMC A 데이터셋명 title/abstract | 7,994 hits / 7,995 retrieved |
| Europe PMC B 전문 교차 보완층 | 9,034 |
| Europe PMC A+B 고유 | 14,128 |
| PubMed 데이터셋명 title/abstract | 6,860 (EPMC 누락 190 efetch) |
| OpenAlex 16개 데이터셋 표기 검색 고유 | 13,986 |
| 3원 병합·중복제거 말뭉치 | 20,652 (초록 18,457) |
| 로컬 선별 T1 (자료원+사망/생존+명시적 ML) | 2,667 |
| 로컬 선별 T2 (자료원+사망/생존+예측, ML명 불명확) | 3,305 |
| 로컬 선별 T3 (고감도 보류층) | 11,490 |
| 초기 수동 판정 | INCLUDE 23 / EXCLUDE 2 |
| 초기 포함 PDF 공개 원문 확보 | 18 / 23 |

최초 OpenAlex 익명 요청은 일일 한도(HTTP 429)로 eICU-CRD 600/861에서 중단됐으나,
두 개의 유효한 API key를 연결한 뒤 같은 커서에서 재개해 eICU 잔여분과 AmsterdamUMCdb,
HiRID, SICdb, PIC 검색을 완료했다. `openalex_20260912.json`은 `partial: false`이다.
다만 업데이트 검색 전이므로 위 건수는 최종 PRISMA 수치가 아니다.

T1/T2 미판정 후보는 40건 단위 150개 배치로 `results/derived/review/`에 생성했다.

## 최종 PRISMA 검색흐름 복원 — 2026-09-23

초기 raw API 결과, 3원 중복제거 corpus, 보충 PubMed 587건 전건 선별표와 citation-search 8건을 결합해 최종 흐름을 복원했다.

| 단계 | 건수 |
|---|---:|
| Europe PMC identified | 14,128 |
| PubMed identified, initial + update | 7,447 |
| OpenAlex identified | 13,986 |
| Database records identified | 35,561 |
| Citation-search records identified | 8 |
| Duplicate records removed | 14,453 |
| Unique records screened | 21,116 |
| Records excluded before retrieval | 20,899 |
| Reports sought | 217 |
| Reports not retrieved | 8 |
| Full-text reports assessed | 209 |
| Full-text reports excluded | 26 |
| Studies included | 183 |

산술검증은 `35,561+8-14,453=21,116`, `21,116-20,899=217`, `217-8=209`, `209-26=183`이다. 정본 원장은 `results/derived/prisma_search_flow_v5_1.csv`와 `.json`, 재생성 코드는 `tools/build_prisma_reconstruction_v5_1.py`다.
