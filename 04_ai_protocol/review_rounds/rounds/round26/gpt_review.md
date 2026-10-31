# 라운드 검수 — gpt (Codex, 명령 실행 없이 자료를 프롬프트로 전달)

대상: R67, R85, R87, R91, R93, R101, R106, R110, R111, R114, R115, R116, R117, R119, R120, R121, R122, R124, R127, R128, R129, R130, R131, R132, R133, R134, R136; 미결 항목 2개
제안 24개

### 호출 1 (R67, R85, R87, R91)

제공된 R67, R85, R87, R91의 Studies, Tasks, Reporting 코딩을 원문과 대조했다. R67의 사망 장소 3셀을 Hospital death로 수정할 것을 제안한다.

OI-779의 이번 대상인 R91-T01은 현재 값 유지다. “the records that involve transfers between different ICU wards … are excluded.”(687–689줄)는 이후 ICU 전동 여부에 따른 제외이므로, G13에 따라 이미 반영된 Chosen by what happened after that time / another selection based on later events가 맞다. 다른 연구에 해당하는 부분은 이번 판정 범위 밖이다.

그 밖에 제공 자료에서 확정할 추가 오류나 새 규칙 결정 사항은 찾지 못했다. AUROC_records의 현재 행, target_changed_cells.json 및 과거 integration.md 내용은 제공되지 않아 해당 행의 누락 여부와 과거 판정 중복 여부는 확인할 수 없다.

### 호출 2 (R93, R101, R106, R110)

제공된 R93, R101, R106, R110의 Studies·Tasks·Reporting 코딩값을 원문과 대조했습니다. OPEN_ITEMS는 없습니다.

수정 제안은 R93 결측 처리 방법 1셀입니다. 연구 단위 변경을 따르는 Tasks 셀은 별도로 나열하지 않았습니다.

R93의 최대 AUROC 빈칸은 유지합니다. 같은 MedCT-BERT가 Table III에서는 0.8921(677–680줄), Table IV에서는 0.8894(796–799줄)로 보고되어 G2에 해당합니다. R106의 backward filling에 해당하는 Another method는 이미 반영되어 있습니다.

추가 확인이 필요한 부분은 R101의 Algorithm families입니다. 원문은 LR·LSTM을 평가 비교군으로 명시하고(620–624줄), Table II에는 다른 계열도 보고합니다(640–688줄). G6·R32에 따른 계열 누락 가능성이 있으나, 제공된 자료에는 해당 계열의 정확한 워크북 범주명과 이전 판정 기록이 없어 셀 수정안을 확정하지 않았습니다.

AUROC_records 현재 행, rev27 변경 18셀 목록, 이전 integration 기록은 제공되지 않았습니다. 따라서 해당 행들의 누락·수치·계열과 이전 판정 중복 여부까지 전수 검증했다고 확정할 수는 없습니다. 저자 결정 대기 항목과 연도 변경은 제안하지 않았습니다.

### 호출 3 (R111, R114, R115, R116)

R111, R114, R115, R116의 제공된 Studies·Tasks·Reporting 셀을 원문과 대조했습니다. OPEN_ITEMS는 없습니다.

R115의 세부 설명 3셀에서 원문과 다른 시간 범위를 확인했습니다. 대응하는 수치 열은 이미 올바르므로 유지합니다. R111·R114·R116에서는 제공 자료로 확정할 추가 오류를 찾지 못했습니다. R114의 최대 AUROC 빈칸은 표의 0.96과 본문의 0.95가 충돌하므로 G2에 부합합니다.

AUROC_records의 현재 행, rev27 변경 18셀 목록, 이전 integration 기록과 저자 결정 D18–D30의 내용은 제공되지 않았습니다. 따라서 해당 부분의 전수 검증 및 이전 판정과의 중복 확인은 완료 여부를 확정할 수 없습니다.

### 호출 4 (R117, R119, R120, R121)

R117·R119·R120·R121의 제공된 Studies, Tasks, Reporting 전체 셀과 AUROC_records 누락 여부를 대조했습니다. OPEN_ITEMS는 없습니다.

제공된 JSON을 기준으로 R117과 R120의 수치 AUROC 기록 누락을 확인했습니다. R120은 하위 계열별 행으로 나눠 반영해야 하며, 해당 범주 이름 목록이 제공되지 않아 기존 상위 범주로 추출 목록을 표시했습니다.

R117의 보정은 Brier뿐 아니라 예측·관측 사망률을 비교한 보정곡선으로 뒷받침됩니다(254–259, 386–391줄). R119의 모의 확률 ROC 값은 R19에 따라 제외하고, R121의 C-index는 AUROC로 추가하지 않습니다.

그 밖의 직접적인 셀 오류는 확인하지 못했습니다. 연도 관련 사항은 제안하지 않았습니다. rev27 변경 목록과 이전 integration.md 내용은 제공되지 않아, 해당 변경의 확인과 과거 판정과의 중복 검증은 수행할 수 없었습니다.

### 호출 5 (R122, R124, R127, R128)

VERDICT: ISSUES_FOUND

R122, R124, R127, R128의 제공된 Studies·Tasks·Reporting 셀을 원문과 대조했다. 수정 제안은 6셀이고, R127 코호트 규칙은 유지 제안이다. 연구 단위 변경에 따른 종속 셀은 중복 기재하지 않았다.

OI-689의 이번 대상인 R124는 `A lower age limit`을 유지한다. 원문 885–886줄의 “cases involving patients under 18 or with unclear discharge outcomes were excluded.”가 명시적인 연령 하한을 뒷받침한다. R126 및 다른 연구는 이번 자료에 없어 판정하지 않았다.

R124의 역방향 채움·최빈값을 포함한 결측 처리 범주는 현재 값이 맞다. AUPRC는 수치가 있지만 무작위·층화 분할 또는 평가 자료 사망률이 명시되지 않아 현재 `no`를 유지한다. R128의 최대 AUROC 빈칸도 초록과 본문의 수치 충돌 때문에 유지한다. Brier 점수와 temperature scaling 시행만으로 보정 평가를 인정하지 않았다.

AUROC_records의 현재 행, rev27 변경 18셀 목록, 이전 integration 기록 및 D18–D30의 내용은 제공되지 않았다. 따라서 AUROC_records 전수 대조와 이전 판정·저자 대기 항목과의 중복 배제는 완료했다고 단정할 수 없다. 위 제안은 제공된 셀과 원문의 직접 대조 결과이며, 통합 시 해당 기록과 대조해야 한다.

### 호출 6 (R129, R130, R131, R132)

제공된 R129–R132의 Studies, Tasks, Reporting 코딩을 원문과 대조하여 수정 3셀을 제안합니다. OPEN_ITEMS는 없습니다.

- R130: 원래 시험 자료에서 평가한 Gaussian Naive Bayes와 KNN의 계열 Other가 빠져 있습니다.
- R132: 두 사망 과제의 사망 장소를 ICU death로 제안합니다. 사망 창의 시작점은 불명확하므로 6D는 유지합니다.
- R129·R131: 추가 수정 제안은 없습니다.

검수 한계: AUROC_records 현행 행, rev27 변경 셀 목록, 이전 integration.md와 D18–D30의 세부 내용은 제공되지 않아 해당 자료와의 대조 및 기판정 중복 여부는 확인하지 못했습니다. 그림 안 수치도 제공된 텍스트에 없는 경우 확인하거나 추정하지 않았습니다.

### 호출 7 (R133, R134, R136)

R133·R134·R136의 제공된 Studies, Tasks, Reporting 셀을 원문과 대조했습니다. OPEN_ITEMS는 없습니다.

수정 제안은 5셀입니다. R134는 결론에서 ICU 내 사망을 명시하므로 사망 정의·장소·보고 상태를 수정해야 합니다. R136은 현재 코딩된 데이터베이스와 단일 과제 범위에서 CDSL의 AUROC 0.9608이 최댓값입니다.

AUROC_records의 현재 행, rev27 변경 18셀 목록, 이전 integration 기록은 제공되지 않아 해당 부분의 일치 여부와 기존 판정 중복 여부는 확인할 수 없습니다. 추가 규칙 결정은 제안하지 않습니다.

VERDICT: ISSUES_FOUND
