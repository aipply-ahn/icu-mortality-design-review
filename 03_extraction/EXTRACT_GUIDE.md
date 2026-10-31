# 전문 추출 지침

입력은 `references/md/<key>.md`, 출력은 `data/extraction/<key>.json`. 원문에 없는 것은 `null`.
페이지/표 번호 또는 근거 문구 위치를 `evidence`에 남긴다.

필수 축: 데이터셋/버전/역할, 코호트와 event 수, index time, observation window, horizon,
endpoint/censoring, 정적·시계열 표현, 변수와 전처리, 결측/불균형, 모델·튜닝, 분할 단위,
내부/시간/지역/외부검증, 모든 성능과 CI, calibration/utility, leakage 방지, 해석·공정성,
코드/모델/코호트 정의 공개, 저자 한계. 논문 단위와 model-result 단위를 구분한다.

