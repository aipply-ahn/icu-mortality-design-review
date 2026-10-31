# 라운드 검수 — gpt (Codex, 명령 실행 없이 자료를 프롬프트로 전달)

대상: R1, R5, R11, R12, R20, R28, R29, R31, R34, R37, R39, R41, R43, R44, R45, R48, R49, R52, R54, R55, R56, R59, R60, R65, R69, R70, R74, R75, R81, R83, R88, R89, R90, R94, R95, R97, R99, R101, R103, R115, R135, R140, R157, R164, R173; 미결 항목 214개
제안 98개

### 호출 1 (R1, R5, R11, R12)

제공된 R1·R5·R11·R12의 Studies, Tasks, Reporting 셀을 원문과 대조했다. 수정 제안은 5셀이다. AUROC_records·End_anchored의 실제 행과 rev16 변경 6셀 목록은 제공되지 않아 해당 행 및 변경 이력 대조는 완료하지 못했다.

미결 항목 중 저자 결정 대기 항목은 다음과 같다.

| OI | 결정 |
|---|---|
| OI-164, OI-206, OI-243, OI-330, OI-405, OI-504 | D22 |
| OI-172, OI-230, OI-520 | D18 |

나머지 미결 항목의 현재 값 유지 판단은 다음과 같다. 수정 5셀의 OI 번호는 위 JSON에 기록했다.

| OI | 셀 및 유지 값 | 원문 근거와 판단 |
|---|---|---|
| OI-509 | R5-T01 / 6A. Detail = another selection based on later events | R5 L174–175: “Patients were excluded if they had fewer than 100 non-stop words or were under the age of 18.” 전체 노트의 단어 수에 따른 선택으로 G13 적용. |
| OI-510 | R5-T04 / 6A. Detail = another selection based on later events | R5 L174–175, 위 인용과 동일. |
| OI-511 | R5-T07 / 6A. Detail = another selection based on later events | R5 L174–175, 위 인용과 동일. |
| OI-512 | R5-T02 / 6A. Detail = another selection based on later events | R5 L174–175, 위 인용과 동일. |
| OI-513 | R5-T05 / 6A. Detail = another selection based on later events | R5 L174–175, 위 인용과 동일. |
| OI-514 | R5-T08 / 6A. Detail = another selection based on later events | R5 L174–175, 위 인용과 동일. |
| OI-515 | R11 / Single-time-point prognosis tasks = 2 | R11 L423–425: “Note that we only consider patients that were predicted correct using their full history.” 전 체류 입력만으로 끝 기준 배치를 추론하지 않는 R15 적용. |
| OI-516 | R11 / End-anchored prediction tasks = 0 | R11 L410–413: “we explore how long before the actual moment of death the model starts to forecast that the patient will die. To accomplish this, we iteratively remove time frames of 4 hours starting from the moment of death and work backwards.” 끝 기준 배치는 별도의 경고시간 분석이며, 이 분석 자체의 AUROC는 명시되지 않음. G15·R15 적용. |
| OI-517 | R11-T02 / Design = Single-time-point prognosis | R11 L423–425의 “using their full history.” 위 두 항목과 같은 이유. |
| OI-518 | R11-T02 / 6A. Detail = EHR data to the end of the ICU stay required | R11 L60–61: “using their EMR data between ICU intake and discharge.” G13 적용. |
| OI-519 | R11-T02 / 6B = Not stated | R11 L423–425의 “using their full history.” 입력 범위는 명시하지만 AUROC 평가의 예측 배치 시점은 명시하지 않음. R15 적용. |
| OI-521 | R11-T02 / 6E = The one record of each ICU stay | R11 L414–415: “We obtain an AUC on the set aside test set of 0.78 from the Cox model”; L423–425의 “using their full history.” 단일 시점 설계의 현재 값 유지. |
| OI-522 | R11-T02 / Reporting B = Not stated | R11 L423–425의 “using their full history.” 평가의 예측 시점이 명시되지 않음. |
| OI-523 | R11-T02 / Reporting E = Set by the design | R11 L414–415 및 L423–425. 단일 시점 설계 유지에 따른 값. |

R12-T01의 최대 AUROC 빈칸은 유지한다. R12 L1의 Table 3에는 “GB 0.927 [0.925, 0.929]”가 있지만, Discussion은 benchmarking experiment에 대해 “GB achieved an AUROC of 0.920”이라고 쓴다. G2에 따라 충돌을 임의로 해소하지 않는다. R12 연구 최대 AUROC 0.92는 random 과제의 독립된 수치 근거가 있으므로 유지한다.

R5의 1년 사망 창 8760시간과 R11 최대 분석 코호트 2500명은 원문에 부합한다. 그 밖의 제공된 셀에서는 이번 제한 범위에서 추가로 제안할 명백한 오류를 확인하지 못했다.

### 호출 2 (R20, R28, R29, R31)

제공된 R20·R28·R29·R31의 Studies, Tasks, Reporting 전체를 대조했습니다. 범주값 제안은 기존 코딩값의 표현을 사용했습니다.

- 명백한 오류 1셀: R31-T02의 `6B. Detail = 0–6 h before`는 원문 근거가 없어 빈칸을 제안합니다.
- 미결 19항목을 모두 다뤘습니다. 동일 셀의 중복 OI는 note에 함께 적었습니다. OI-528·OI-530은 현재 값 유지를 확인했습니다.
- R28 평가 명세 항목은 D23, R31 모델 계열 항목은 ‘2단계 계열’로 보류했습니다.
- OI-526은 이미 제공된 끝 기준 과제 분리를 전제로 AUROC 목록 분리를 제안했습니다. 실제 AUROC_records 행이 없어 현재 목록과의 일치 여부는 확인하지 못했습니다.
- 나머지 범주·규칙 질문은 D18–D25 본문 및 대응 번호가 제공되지 않아 결정값을 제안하지 않았습니다.

rev16 변경 6셀 목록도 제공되지 않았으므로, 그 6셀을 특정한 변경 검증은 완료로 처리할 수 없습니다. 제공되지 않은 보충자료의 내용은 추정하지 않았습니다.

### 호출 3 (R34, R37, R39, R41)

제공된 R34·R37·R39·R41의 Studies, Tasks, Reporting 코딩과 원문을 대조하고, OPEN_ITEMS 19개를 모두 검토했습니다. 셸 명령과 외부 검색은 사용하지 않았습니다.

- 미결 항목 중 6개는 현재 값 유지로 판단했습니다: OI-538–541, OI-544, OI-736.
- 결측 토큰 관련 4개는 D22, 평가 명세 관련 5개는 D23으로 보류했습니다.
- OI-536–537의 분석 코호트 인정 범위와 OI-542의 임베딩 내부 척도화는 결정 보류입니다. D18–D25 전체 내용이 없어 대응 D 번호는 지정하지 않았습니다.
- 그 밖의 제공된 셀에서는 확정적으로 수정할 명백한 오류를 찾지 못했습니다. R34의 임상 점수 AUROC는 다른 연구에서 계산한 값이고(L665–666), 변형 모델 그림의 수치가 제공되지 않아 모델 비교를 추가하지 않았습니다.

rev16 변경 6셀의 목록이 본문에 없으므로 그 6셀을 특정한 변경 검증은 수행하지 못했습니다. AUROC_records·End_anchored 등의 실제 행과 원문 보충자료도 제공되지 않아 해당 부분은 검수 범위에 포함하지 못했습니다. JSON의 보류 항목에서 proposed=current는 유지 확정을 뜻하지 않습니다.

### 호출 4 (R43, R44, R45, R48)

제공된 R43·R44·R45·R48의 Studies, Tasks, Reporting 셀과 OPEN_ITEMS 14개를 대조했습니다. 셸 명령이나 외부 자료는 사용하지 않았습니다.

- R43: 본문에 명시된 80% AUROC를 수록하는 3셀 변경을 제안합니다. 곡선에서 값을 추정한 것은 아니지만, 해당 본문 수치를 인정할지에 관한 미결 판단이므로 ambiguous로 표시했습니다.
- R44: 퇴원 기준 평가를 별도 End-anchored 과제로 유지하고, T01의 0.85와 T02의 0.88을 유지합니다.
- R45: ≈0.82는 근사치이므로 AUROC 빈칸을 유지합니다.
- R48: 필수 자료 제외 기준의 판정 창이 불명확하여 포함 대상 명세를 Partly specified로 제안합니다.
- OI-229는 D18, OI-771·773은 D20으로만 표시했습니다. 보류 항목의 proposed=null은 셀 삭제 제안이 아닙니다.

그 밖의 제공 셀에서는 추가로 제안할 명백한 오류를 확인하지 못했습니다. target_changed_cells.json의 6셀 목록과 D18–D25 결정 본문은 제공되지 않아 rev16 변경 셀의 식별 및 나머지 D 번호 연결은 확인하지 못했습니다. AUROC_records·End_anchored의 실제 행도 제공되지 않아 해당 시트의 누락 여부는 검증하지 않았습니다.

### 호출 5 (R49, R52, R54, R55)

제공된 R49·R52·R54·R55의 Studies, Tasks, Reporting 값을 원문과 대조했다. 셸 명령은 실행하지 않았다. 명백한 오류로 5셀 수정을 제안한다.

미결 17항목의 처리:
- OI-186, OI-289, OI-380, OI-455, OI-564: D23.
- OI-372, OI-445, OI-554, OI-654: D23.
- OI-556–561: 저자 결정 목록 D18–D25의 내용이 제공되지 않아 해당 D 번호를 확인할 수 없다. SMOTE와 과제 설계의 관계에 대한 결정값은 제안하지 않는다.
- OI-562–563: 관측 창 변형의 과제 분리·통합에 해당하는 D 번호가 제공되지 않았다. 구조 변경과 History 통합은 제안하지 않는다.

주요 유지 확인:
- R49 AUPRC with the death rate = yes: 층화 분할을 명시하고(L341–343), 사망률 10.5%·7%를 보고한다(L356–363). 수치 AUPRC도 있다(L819–836).
- R52 최대 코호트 47,796 hospital admissions 유지: “In total 47796 admissions were used for training and testing”(L535–536). SMOTE 후 86,034로 대체하지 않는다.
- R54 최대 AUROC 0.91 유지: 전체 eICU 평가값이다(L889–893). ICU 하위군의 0.92는 G16에 따라 제외한다.
- R54 사망 정의의 충돌 코딩 유지: ICU 사망 정의(L671–675)와 hospital_expire_flag 사용(L271–273)이 함께 보고된다.
- R55 AUPRC with the death rate = yes 유지: 환자 ID 무작위 분할(L212–217), 비사망 91%(L300–303), 수치 AUPRC(L259–291)가 명시되어 있다.

rev16 변경 6셀의 목록과 AUROC_records·End_anchored 행은 제공되지 않았다. 따라서 변경 6셀의 특정 대조 및 해당 시트 검수 완료는 확인할 수 없다.

### 호출 6 (R56, R59, R60, R65)

제공된 R56·R59·R60·R65의 Studies, Tasks, Reporting 값을 원문과 대조했습니다. 위 제안은 3셀입니다. 연구 단위 변경에 따른 Tasks·Reporting 파생 셀은 생략했습니다.

미결 항목 처리:
- OI-233·465·466·573·574: R65의 시간 분할을 인정하는 변경 제안입니다.
- OI-456·457·565·566: D21.
- OI-383·568: D18.
- OI-725·752·753·754·755·756·757: D18.
- OI-567: 위의 조건부 제안입니다. 단일 환자 경보 예시를 포함할지에 관한 해석이 필요합니다.
- OI-569·570·571·572: D18–D25와의 연결 확인이 필요합니다. 제공된 자료에는 해당 결정들의 전문과 항목별 대응표가 없어 결정값을 제안하지 않습니다. R60은 “died in 48 hours after the admission”(L271–272), “48 hours before discharge”(L281–282), “clinical notes since the patient was admitted to hospital”(L429–430)을 함께 기술합니다.

주요 유지 확인:
- R56의 사망 장소 충돌 유지: “died during the ICU stay”(L252–254)와 “in-hospital mortality”(L605)가 공존하므로 6D의 Not stated 및 장소의 Sources disagree를 유지합니다.
- R59의 최대 코호트 빈칸 유지: 초록 21,738명(L95)과 결과 21,732명(L223)이 충돌합니다.
- R59의 AUPRC with the death rate = no 유지: 수치 AUPRC는 있지만(L308), 평가 코호트 사망률이 L223·240–242와 L348에서 충돌합니다. 어느 값을 선택하지 않습니다.
- R65의 Calibration reported = no 유지: 제시된 근거는 Brier 점수입니다(L237–242, L482–532).
- R60의 최대 AUROC 0.861 유지: Table 3의 Multi-atten 값입니다(L763–765).

rev16 변경 6셀의 목록과 D18–D25 전문은 제공되지 않았습니다. 따라서 변경 셀을 특정한 검증과 저자 결정 대기 항목의 완전한 분리는 완료했다고 확인할 수 없습니다. AUROC_records·End_anchored의 현재 행도 제공되지 않아 해당 시트의 셀 대조는 포함하지 않았습니다. 셸 명령이나 외부 자료는 사용하지 않았습니다.

### 호출 7 (R69, R70, R74, R75)

제공된 R69·R70·R74·R75의 Studies, Tasks, Reporting 값을 원문과 대조했습니다. 셸이나 외부 자료는 사용하지 않았습니다. 명백한 수정 제안은 위 5셀입니다.

다만 rev16 변경 6셀 목록과 D18–D25의 내용·OI 대응표는 제공되지 않았습니다. 따라서 변경 6셀을 특정한 검증 및 저자 결정 대기 항목의 D 번호 표기는 완료할 수 없습니다. 아래 규칙성 미결 항목에는 확정값을 제안하지 않습니다.

| 미결 항목 | 원문 확인 결과 및 처리 |
|---|---|
| OI-469, OI-576 | R70 L816–818: “the achieved survival curves … are closer to the real survival curves”. 예측·관측 곡선 비교는 명시하지만 곡선 구성 방법과 관측 빈도 산출 방법은 제시하지 않습니다. 이를 G10의 보정으로 인정할지는 저자 규칙 결정 대상입니다. |
| OI-575 | 제공된 R69의 현재 값은 이미 `Partly specified`이며 이슈에 적힌 `Fully specified`와 다릅니다. L122–126은 이산화·코딩 및 훈련 자료 적합을 명시하지만 결측 처리 방법은 명시하지 않습니다. 결측 처리 미보고 시 완전 명세 인정 여부는 저자 규칙 결정 대상입니다. |
| OI-577 | R74 L243: “The EHR data consists of patients’ time-ordered records.” 순서 있는 입력은 명시됩니다. 규칙적 시간 격자는 명시되지 않습니다. 이 문장만으로 `Events in the order recorded`를 인정하는지는 저자 규칙 결정 대상입니다. |
| OI-578 | R75 L202: “a fixed time window W (8h, 16h, 24h, and 48h)”. 관찰창 네 변형은 확인됩니다. 한 과제로 통합할지는 저자 규칙 결정 대상입니다. |
| OI-579 | OI-578과 같은 결정에 종속됩니다. History 통합값을 별도로 제안하지 않습니다. |
| OI-638 | R70 L965–967: “modeling the in-hospital survival statuses”; L974: “disease-caused mortality”. 병원 체류와 원인별 사망이 모두 명시됩니다. 두 정보를 보존할 열의 규칙 결정이 필요합니다. |

추가로 통합자가 확인해야 할 명백한 누락·불일치는 다음과 같습니다.

- **R70 패혈증 과제 누락:** L713–714에 “517 patients (22.68%) died of septicemia”가 있고, Figure 3에도 septicemia 평가가 포함됩니다(L733–735). 현재 MIMIC-III 과제에는 나머지 네 원인만 있습니다. 과제 추가 및 ID 부여가 필요한 구조 오류입니다.
- **R75 격자 폭:** 원문은 활력징후 1시간, 검사값 8시간 격자를 각각 명시합니다(L212–217). 현재의 1시간 단일 격자 표기는 전체 입력을 정확히 나타내지 않습니다. 제공된 범주에서 복수 격자를 나타내는 값을 확인할 수 없어 새 범주를 제안하지 않았습니다.
- **R69 History:** L114–115는 입실 후 0–4시간과 입실 전 여러 구간, 그리고 “180 days-any time prior”를 명시합니다. 현재 `4; 168; 720; 4320`은 구간 경계를 역사 길이로 옮긴 값이며 무제한 과거 구간도 빠져 있습니다. 이를 정확한 유한 역사 길이 목록으로 인정할 수 없습니다.

유지 근거가 분명한 주요 값도 확인했습니다. R69의 코호트 38,867명은 Table 1 네 연도군 합계와 일치하며, 예측시점 4시간·사망 창 168시간도 맞습니다. R70은 C-index만 보고하므로 AUROC 모델 비교 `no`를 유지합니다(L808–815). R74의 과제 최대 AUROC 0.7712·0.7675·0.7673은 Table II와 일치합니다(L991–997). R75는 수치 AUPRC, 사망률 9.75%, 층화 분할을 모두 보고하므로 `AUPRC with the death rate=yes`를 유지합니다(L458–471, L615–632).

### 호출 8 (R81, R83, R88, R89)

제공된 R81·R83·R88·R89의 Studies, Tasks, Reporting 셀을 원문과 대조했습니다. 셸 명령이나 외부 자료는 사용하지 않았습니다.

- 미결 항목 15개를 위 11개 셀 항목에 대응했습니다. 같은 셀에 걸린 OI는 note에 함께 적었습니다.
- R88의 6개 미결 항목은 D01(C)에 따라 모두 현재 값 유지입니다. 평가 자료의 사망률이나 무작위·층화 분할 설명이 없으므로 수치 AUPRC만으로 보고 상태를 바꾸지 않습니다.
- R81의 모델 계열은 요청대로 ‘2단계 계열’로 보류했습니다.
- R83 최대 AUROC와 R89의 6A는 D18–D25 내용이 제공되지 않아 정확한 D 번호를 확인할 수 없습니다. 위의 ‘D18–D25’는 결정값이 아닌 보류 표시입니다. R83의 0.789 대 0.785 충돌과 별도의 0.783 보고를 확인했습니다.
- R89의 최초 온라인 출판 연도는 2022입니다. OI-764의 기존 지시대로 D10 단계 반영 대상으로 남겼습니다.

rev16 변경 6셀의 목록과 AUROC_records·AUROC_pairs 현재 행은 제공되지 않았으므로 해당 변경 이력 및 행별 대조는 검증하지 못했습니다. 그 밖에 이번 범위에서 추가로 확정할 명백한 오류는 제안하지 않습니다.

### 호출 9 (R90, R94, R95, R97)

제공된 R90·R94·R95·R97의 Studies, Tasks, Reporting 전체 셀과 미결 13개를 대조했습니다. 셸 명령과 외부 자료는 사용하지 않았습니다.

- R94 미결 6개는 D01로 이미 해결되어 현재 값을 유지합니다.
- R95 격자 폭은 시간당 네 시점이라는 원문과 현재 범주가 일치합니다.
- R90의 30000 patients는 정확한 표본 합계이나, G3에서 곱셈 합산을 허용하는지 규칙 확인이 필요합니다.
- R97 사망 정의 관련 3셀은 명시된 사망 창이 없어 Not stated·빈칸을 제안합니다.
- R97 평가 명세는 Partly specified 유지 제안입니다. 환자 단위 표본은 명시되어 있으며, 반복 시 재분할 여부가 남은 불확실성입니다.

미결 외 셀에서는 추가로 확정할 명백한 오류를 찾지 못했습니다.

검수 한계: rev16 변경 6셀 목록, AUROC_records·AUROC_pairs의 실제 코딩값, D18–D25 결정문은 제공되지 않았습니다. 따라서 변경 6셀의 개별 검증과 저자 결정 대기 항목의 D 번호 매핑은 완료하지 못했습니다. 위 ambiguous 제안 중 저자 결정 대상에 해당하는 항목은 해당 결정문 확인 전 적용을 보류해야 합니다.

### 호출 10 (R99, R101, R103, R115)

제공된 R99·R101·R103·R115의 Studies, Tasks, Reporting 코딩값을 원문과 대조했다. 셸 명령은 실행하지 않았다. rev16 변경 6셀의 목록과 author_decisions/decisions.json은 제공되지 않아 변경 셀을 특정하거나 미제공 D 번호를 확인할 수 없다. AUROC_records·AUROC_pairs 및 원문에서 숫자가 추출되지 않은 표도 검증 범위에서 제외된다.

명백한 오류는 R101의 Algorithm families 누락 1셀이다. Table II에는 회귀·생존·트리 앙상블 모델의 AUROC가 있으며, R32에 따라 포함한다.

미결 항목의 처리 결과는 다음과 같다.

| OI | 결정 |
|---|---|
| OI-319–323, OI-328–329, OI-490–495, OI-603–608, OI-670–675, OI-758–761 | D19 |
| OI-397 | D23 |
| OI-622 | 저자 결정 대기. 해당 D 번호가 제공되지 않아 번호 특정 불가 |
| OI-623–625 | 현재 `Stated` 유지 확인. 다만 관련 저자 결정이 여전히 대기 중이라면 그 D에 종속 |

OI-623–625의 직접 근거는 R115 L810–814의 “This approach removed the need for imputation” 및 “so no feature values were imputed.”이다. 제공된 현재 코딩에 이미 `None (stated)`가 존재하므로, 원문상 결측 처리 보고 상태 `Stated`는 맞는다. 이 확인은 범주 도입에 관한 저자 결정을 대신하지 않는다.

R101의 OI-609–621은 과거 과제 ID와 현재 ID가 다르다. 현재 DEC24는 R101-T01이고, R101-T02는 IHM48이다. 따라서 아래 확인값을 현재 T02에 덮어쓰면 안 된다.

| OI | 현재 코딩 기준 확인값 | 원문 근거 |
|---|---|---|
| OI-609 | Repeated prediction tasks = 1 유지 | L1037–1041: “For each hour as a prediction time point” 및 “more than one sample can be made.” |
| OI-610 | Studies Largest AUROC = 0.913 유지 | Table V, L763–766: “Max pooling / 0.913 ± 0.021” |
| OI-611 | DEC24의 Design = `Repeated prediction` 유지 | L1033–1034: “a prediction of mortality in the next 24 hours … is done every hour.” |
| OI-612 | DEC24의 6A = `Still in the ICU and alive at the prediction time` 유지 | L1033–1034: “for patients in the ICU” |
| OI-613 | DEC24의 First prediction = 4 유지 | L787–789: “every hour, 4h after the beginning of the ICU stay” |
| OI-614 | DEC24의 Repeat interval = 1 유지 | L787–789: “a prediction time point every hour” |
| OI-615 | DEC24의 6C = `A set number of hours up to the prediction time` 유지 | L306–309: “the data from t hours before the prediction time point” |
| OI-616 | DEC24의 History = 320 유지 | L787–789: “and t = 320h.” |
| OI-617 | DEC24의 6D = `Death within a set time after the prediction time` 유지 | L1037–1039: “whether the patient died within 24 hours of that hour.” |
| OI-618 | DEC24의 Death window = 24 유지 | L1037–1039, 위 인용 |
| OI-619 | DEC24의 Place of death = `Not stated` 유지 | L1033–1039는 대상 환자의 ICU 재실을 밝히지만 사망 장소는 명시하지 않음 |
| OI-620 | DEC24의 6E = `Not stated or sources disagree` 유지 | L1040–1041의 “more than one sample can be made”는 반복 표본만 명시하며 AUROC 집계 기록은 명시하지 않음 |
| OI-621 | DEC24의 Largest AUROC = 0.913 유지 | Table V, L763–766 |

R99의 AUPRC 보고는 유지할 수 있다. 자연 비율의 11.5%가 분석 평가군에 정확히 대응한다고 추론할 필요 없이, L1448–1451이 평가 자료의 양성·음성 “equal proportions”를 명시하고 Table 2 L1627–1640이 수치 PRC를 함께 보고한다.

R103의 최대 코호트 26,226은 L787–789의 18,845 + 2,138 + 5,243과 일치한다. 다만 최대 AUROC 0.858은 제공된 원문의 Table 2 숫자가 누락되어 독립 확인할 수 없으며, 이를 오류로 제안하지 않았다.

R115의 보정은 Brier 점수만으로 인정한 것이 아니다. L875–876에 “Calibration performance was evaluated by the Brier score and calibration curve.”가 명시되어 있어 `yes` 유지가 타당하다. 그 밖의 셀에서는 이번 범위에서 확정할 명백한 오류를 추가하지 않았다.

### 호출 11 (R135, R140, R157, R164)

제공된 R135·R140·R157·R164의 Studies, Tasks, Reporting 전체 코딩과 미결 5항목을 대조했습니다. 셸과 외부 자료는 사용하지 않았습니다.

명백한 수정은 R157의 세 과제에 들어간 “0–6 h before” 삭제입니다. 원문은 최종 관측 시점과 퇴원 전 1시간 구간을 명시하지만, 0–6시간 범위는 명시하지 않습니다.

미결 5항목은 저자 결정 관련 규칙이므로 값 제안을 보류했습니다. D18–D25의 내용과 대응표가 제공되지 않아 정확한 D 번호를 기재할 수 없습니다. 이 항목들의 proposed: null은 삭제 지시가 아닙니다.

추가 확인 한계:
- rev16 변경 6셀 목록이 없어 변경 셀을 특정한 검증은 불가능합니다.
- AUROC_records 현재 행과 R140 Table 2의 수치 본문이 없어 OI-503의 현재 값 및 PatchTST 0.738을 확인할 수 없습니다.
- R135의 AUPRC 수치는 확인되지만 평가 자료의 사망률은 제공된 본문에서 확인되지 않습니다. 원문이 참조한 Appendix B/Table B2가 없어 현재 yes를 확정하거나 명백한 오류로 판정하지 않았습니다.
- 나머지 제공 셀에서는 이번 범위에서 확정할 명백한 오류를 추가로 발견하지 못했습니다.

### 호출 12 (R173)

제공된 R173의 Studies·Tasks·Reporting 셀과 미결 항목 9개를 대조했다. 셸 명령이나 외부 자료는 사용하지 않았다. rev16 변경 6셀의 목록과 AUROC_records는 제공되지 않아 별도 대조하지 못했다.

확정적인 셀 수정은 없다. OI-630–636은 삭제 전 decompensation 과제의 식별자를 참조한다. D01은 이미 그 과제를 삭제하도록 확정했으며, 현재 R173-T01은 IHM48이므로 현행 값을 유지한다. 위 항목의 type=error는 현행 셀 오류가 아니라 미결 항목의 참조 오류를 뜻한다.

OI-629는 비교 모델의 평균 대치를 연구 단위 결측 처리에 포함하는지 결정이 필요하다. OI-637은 비ICU CDSL 과제의 포함 범위 결정이 필요하다. D18–D25의 내용이 없어 대응 D 번호를 추정하지 않았다.

그 밖의 제공 셀에서는 명백한 오류를 발견하지 못했다. 특히 AUPRC와 평가 자료 사망률은 함께 보고되어 있으며, 전체 환자를 사용한 약물 정규화(479–481행)는 현재 Preprocessing fit의 “A step fitted beyond the training data”를 뒷받침한다.

VERDICT: ISSUES_FOUND
