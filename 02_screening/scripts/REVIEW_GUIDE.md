# 제목·초록/전문 판정 지침

## 포함

ICU EHR 데이터셋을 실제 사용하고, mortality/survival을 예측하며, ML/DL 모델을 실제 적합한
평가 가능한 완전한 연구. 정적·시계열·생존모형을 모두 포함한다.

## 제외 코드

- `NOT_ICU_EHR`: 데이터셋을 언급만 하거나 ICU 환자수준 EHR가 아님
- `NO_MORTALITY`: 사망/생존 endpoint가 없음
- `NO_ML`: 통상 logistic/Cox 또는 점수 평가만 수행
- `NO_PREDICTION`: 연관성/인과/서술 분석이며 개별 위험 예측이 아님
- `REVIEW`, `ABSTRACT_ONLY`, `OTHER`

애매하면 추정하지 말고 `UNCERTAIN`. 함께 `dataset`, `dataset_role`, `population`, `endpoint`,
`horizon`, `representation(static|temporal|multimodal)`, `models`, `task`를 가능한 범위에서 기록한다.

