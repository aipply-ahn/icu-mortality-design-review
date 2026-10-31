# 라운드 2 규칙 결정 초안 (open 항목 106개)

- 대상: `open_items.json`의 status가 open인 항목 106개(규칙 질문 87, ambiguous 13, accepted-pending 4, consistency 2).
- 기준 워크북: `revisions/rev03_v5.76/Additional_File_1_rev03.xlsx`. current 값은 이 워크북에서 직접 읽었습니다(round01 adjudicated 파일의 current와 다른 경우가 있음. 예: R12 step은 이미 1).
- 결과: `rule_decisions_draft.json`. 항목마다 rule_id, rule, decision, changes, quote, line, note가 있습니다.
- 집계: **change 68, keep 36, needs_author 2**. 셀 변경은 296건이며, 같은 셀이 여러 항목에 중복으로 들어간 경우(예: OI-036/OI-124, OI-114/OI-031) 값은 모두 같습니다.

## 일반 규칙 (같은 종류의 질문에는 같은 규칙을 적용)

| ID | 규칙 | 적용 항목 |
|---|---|---|
| G1 | 사망 창(h)은 길이가 명시되면 시작점(6D)과 관계없이 시간 단위로 씀. 일 24, 월 720(30일), 년 8760(365일), 반년 4380 | OI-050 |
| G2 | 보고서 안 수치 충돌은 tie-break로 고르지 않음. 수치 열에는 'Sources disagree' 값이 없으므로 빈칸으로 두고(단위도 빈칸) note에 충돌을 기록. 반올림 일치, 서로 다른 집합, 서로 다른 통계량은 충돌이 아님 | OI-035, 036, 042, 057, 111, 115, 124 |
| G3 | 최대 코호트는 한 사망 과제에서 실제로 분석된 수 가운데 인쇄된 가장 큰 값. train/val/test 분할은 합산. 따로 분석한 하위집합은 합산하지 않고, 근사 총계는 쓰지 않으며, 모든 모델이 표본으로만 적합·평가되었으면 데이터셋 수가 아니라 분석 표본 수를 씀 | OI-034, 037, 074, 125, 134 |
| G4 | 모델 비교는 같은 과제에서 2개 이상 모델의 AUROC가 있어야 함. 임상 점수는 그 과제의 AUROC가 비교군으로 보고된 경우에만 모델(및 계열 'Clinical score, as a comparator')로 셈. ablation도 AUROC가 있어야 함. step 2는 6개 조건이 모두 명시되어야 함 | OI-063, 072, 083, 088, 089, 121 |
| G5 | 공표된 고정 계수의 점수식은 임상 점수, 자료로 재보정한 같은 식은 회귀 모델 | OI-064 |
| G6 | 계열은 사망 예측을 평가받은 모델만 코딩(설명용 surrogate tree 제외). 이질 앙상블(stacking, voting, Super Learner)과 단일 결정나무는 'Other'(AUROC_records에서 빠짐). network/deep으로 기술된 모델은 'Deep learning'. 이름만 있는 경우는 'Not stated' 유지. AUROC_records 하위 계열은 그 보고서의 구조 기술을 따름(CNN+LSTM은 Hybrid) | OI-031, 033, 065, 100–108, 114, 122, 123, 126, 130, 132 |
| G7 | 전처리 적합 항목은 결측 채움, 척도화, 코딩, 이산화만 대상. 특징 선택, 임베딩, 토픽 모델, 비지도 특징층은 모델 단계 | OI-078, 086, 090 |
| G8 | backward filling은 'Another method'. 'imputation 없음' 명시는 S2의 'explicitly none'에 해당하지만 워크북 값이 없어 저자 결정 필요 | OI-118, 135, 131 |
| G9 | 평균 중심화만으로는 정규화가 아님. One-hot은 범주 변수의 0/1 코딩(이진 성별 포함)이며, 파생 지시변수와 결측 지시변수는 해당하지 않음 | OI-062, 140 |
| G10 | 보정은 예측 사망위험과 관측 사망빈도의 일치를 과제 평가 모델에서 본 것만 인정. 예측 클래스 확신도 그림과 연관성 모델의 HL은 제외 | OI-056, 058 |
| G11 | 첫 입력은 주 모델이 받는 입력이고, 주 모델이 없으면 처음 나열된 입력. 학습되는 특징층은 모델의 일부. 연속 구간별 요약을 이어 붙이면 시간 격자. 전 구간을 요약 하나로 만들면 요약값. 결합 모델에 격자 성분이 있으면 격자. 평가 구간은 입력 격자가 아님 | OI-061, 069, 073, 087, 095, 096, 099, 116, 117, 128, 129 |
| G12 | 'ICU 입실 후 설정 시각'과 First prediction은 ICU 입실 기준이 명시된 경우만. 시계 시각이나 불명확한 'stay'는 'another starting point'로 코딩하고 시각은 빈칸. 입력 창 뒤의 gap은 사망 창의 시작 | OI-075, 076, 091, 119 |
| G13 | 예측 시점 이후 자료(퇴원까지의 노트, 총 재원기간)를 요구하는 코호트 규칙이 있으면 6A는 'Chosen by what happened after that time'이 우선. 예측 시점 이전 시점 기준 제외는 'Another rule' | OI-051, 093, 094, 112 |
| G14 | 예측 시점별로 따로 계산한 AUROC는 'At selected prediction times only'. 'Every record'는 기록을 묶어 AUROC 하나로 계산한 경우만. end-anchored 과제의 6B는 설계 배치를 따름 | OI-027, 052, 113, 120 |
| G15 | 같은 평가를 레이블 형식만 바꿔 다시 코딩한 것은 한 과제. AUROC가 없는 경고시간 분석은 과제가 아님. 끝 기준 배치(최종 시점과 퇴원 전 스냅샷)는 end-anchored 우선. 'random time'은 기존 값이 없어 불가피하게 새 6B 값으로 추가(S2에 이미 있는 범주). 레이블이 사망으로 정의되지 않은 decompensation은 사망 과제가 아님 | OI-043, 053, 054, 055, 077, 079–082, 110, 127, 133, 138 |
| G16 | 과제의 AUROC는 그 과제 평가의 값(시점별 값과 본문의 best 포함). fold별 값과 코호트 내부 하위군 값은 제외 | OI-041, 066, 068, 071 |
| G17 | AUROC_records는 단일 시점 또는 모니터링 과제의 수치 AUROC를 모두 포함. unclassified, 임상 점수, 불명확 계열과 'Other'는 제외. 숨은 제외 규칙은 없음 | OI-049, 067, 141 |
| G18 | '자료 없음' 제외는 Required measurements. ICU 종류를 나열만 한 경우는 'Some ICU types excluded'가 아님. 과제 단위 landmark 제거는 코호트 규칙이 아님 | OI-084, 092, 097 |
| G19 | 이름 있는 비공개 다기관 자료는 "A hospital's own data"(새 DB 값을 만들지 않음) | OI-070, 098 |
| G20 | 레이블 충돌은 6D와 Reporting D에서 'Not stated'로 코딩(두 열에 'Sources disagree' 값이 없음) | OI-026, 085, 109 |
| G21 | 방법이나 매개변수 없이 이름만 있는 처리는 Partly. fold 구성이 명시되지 않으면 evaluation도 Partly | OI-059, 060 |
| G22–23 | 증거 상태 항목은 유지. 이미 수락된 결정은 해당 열에 반영 | OI-047, 048, 136, 137, 139 |

## 주요 변경과 영향

- **사망 창 1년·1개월(G1)**: 16셀. R5-T01–T03, R19-T01/T02, R43-T01, R51-T01/T02, R61-T02, R76-T01, R151-T04/T06, R156-T01은 8760. R151-T03/T05는 720(1개월). R156-T02는 4380(반년).
- **수치 충돌은 빈칸(G2)**: R7(3,287과 3,288), R35(10,644과 10,664, R35-T03 AUROC 0.917과 0.919, LR 0.922와 0.898), R141(Table 1과 Table 7). R21은 빈칸 유지. rev02의 OI-006 tie-break 결정을 뒤집습니다. 그림 5C와 7A에서 3개 연구와 1개 과제가 빠집니다.
- **R11 코호트**: 13,923 → 2,500(실제 분석 표본).
- **과제 구조**: R10-T02/T04 삭제, R173-T01(decompensation) 삭제, R157 3과제는 Unclassified에서 End-anchored로, R12-T03은 Unclassified에서 Single-time-point로(새 6B 값 'Once, at a random time during the ICU stay'). 본문 수치가 바뀝니다. 과제 수 324 → 321, single-time-point 209 → 208, end-anchored 37 → 39, unclassified 31 → 27.
- **Specification**: R9 input processing과 evaluation을 Partly로 바꾸어 'Selected experiment fully specified'가 2 → 1이 되며, 본문 3.6과 Reproduce 시트를 갱신해야 합니다.
- **모델 비교**: R4와 R15가 yes, step 1이 되고, Reporting G CI는 'Not stated'.
- **AUROC_records**: R5(SVM 6행), R6, R31, R72(RF, LR), R173 MedFuse(Hybrid)를 추가하고, R133 GRU 값을 보완합니다. R19 Super Learner 값과 R35 stacking 행, R35 LR 행은 제외합니다. R1 고정 SAPS II(0.7984)를 제거합니다. 그림 7B와 S4는 다시 계산해야 합니다. R28, R85, R150, R168은 모델별 AUROC를 다시 읽어 추가해야 합니다.

## 저자 결정 필요 (needs_author)

- **OI-131 (R164)**: 'imputation 없음 명시'. S2에는 'explicitly none'이 있으나 워크북 값이 없습니다. 'None (stated)' 값을 추가할지 결정해야 합니다(권고: 추가).
- **OI-110 (R20)**: 보충 실험의 30일·1년 사망 레이블을 과제로 추가할지 결정해야 합니다(권고: 추가. AUROC는 그림에만 있어 빈칸. 6A–6E는 다시 읽어야 함).

## 후속 확인

- R88-T01과 R94-T01: decompensation이 사망으로 정의되는지 다시 읽고, 정의가 없으면 G15에 따라 삭제합니다.
- 다른 연구에서 backward fill을 Interpolation으로 매핑한 사례(G8)와 stacking을 Hybrid로 코딩한 사례(G6)를 점검합니다.
- R12-T03의 6A를 G13으로 다시 읽습니다(무작위 시점을 고를 때 퇴원 시각을 씀).
- R31(“all models … 0.85”)과 R168(기준 모델 AUROC가 있음)의 'Two or more models compared = no'를 G4로 다시 확인합니다. 둘 다 open 항목이 아니어서 이번 변경에는 넣지 않았습니다.
- R137 DAFT, R141 SeFT, R27 'linear classifier'는 'Not stated'를 유지합니다(이름만 있음).

## 3라운드에서 추가한 규칙
- R1 입원당 ICU 체류 하나(환자는 여러 입원 가능)는 "One ICU stay per patient"가 아니다. 환자도 함께 제한할 때만 그 범주로 코딩한다.
- R2 병원 체류 최소 기준은 "A minimum ICU stay"가 아니다(다른 규칙).
- R3 방법 없이 "대치했다"만 밝힌 경우 "Another method"로 코딩한다.
- R4 두 모델의 p값만 있고 차이의 신뢰구간이 없으면 비교 단계는 4까지다.

## 4라운드에서 추가한 규칙
- R5 C-index만으로 비교한 연구는 AUROC 비교가 아니다(G4).
- R6 같은 알고리즘의 두 변형이라도 같은 과제에서 AUROC가 둘 이상 인쇄되어 있으면 모델 비교다.
- R7 "48시간 미만 입원 제외"처럼 병원 체류로 쓴 기준은 보고서가 ICU 체류로 정의하지 않는 한 병원 체류 규칙(R2)으로 읽는다.
- R8 6D에서 사망 장소가 서로 다르게 보고되면(Sources disagree) 6D는 Not stated(G20).

## 5라운드에서 추가한 규칙
- R9 AdaCare는 순환 신경망(Recurrent network)이다.
- R10 PR-AUC만으로 비교한 연구는 AUROC 비교가 아니다(G4).
- R11 포함한 ICU 종류를 나열한 것은 "Some ICU types excluded"가 아니다(제외를 밝혀야 함).
- R12 decompensation처럼 사망으로 정의하지 않은 결과의 과제는 사망 예측 과제가 아니다(삭제, 구조 단계).
- R13 Reporting A–D에는 "Does not apply"를 쓰지 않는다(모든 과제가 명시 또는 명시 안 됨).

## 6라운드에서 추가한 규칙
- R14 ICU 체류 수가 환자 수보다 많거나 "단일 체류 기록만 유지"처럼 환자를 제한하지 않으면 "One ICU stay per patient"가 아니다(R1을 그대로 적용).
- R15 끝 기준 배치가 전 체류 요약 입력으로만 암시되면 G15를 적용하지 않는다(단일 시점 유지). 보고서가 끝 기준 예측시점을 밝혀야 끝 기준이다.
- R16 인쇄 정밀도에서 반올림 차이만 나는 값(0.6760 대 0.6761)은 G2의 상충이 아니다. 실제로 다른 값(0.96 대 0.95)은 상충이다.
- R17 "같은 방법론"이라는 표현만으로는 반복 예측 설계로 보지 않는다.
- R18 한 자료원 안에서 기간으로 나눈 분할은 이후 시기 검증(later time period)이다.
- R19 모의 확률로 계산한 AUROC는 쓰지 않는다.
- R20 SMOTE 등 재표본추출 뒤의 표본 수는 분석 코호트가 아니다. 재표본추출 전 수를 쓴다.
- R21 decompensation 과제는 보고서가 MIMIC-III 벤치마크 정의(다음 24시간 안 사망)를 쓰는지 저자 판단이 필요하다(삭제 보류).

## 7라운드에서 추가한 규칙
- R22 신경망 생존 모델은 보고된 신경망 구조로 계열을 정한다(DeepSurv는 순방향, Dynamic DeepHit는 순환). Cox, 생존 나무 같은 고전적 생존 모델은 Survival model이다.
- R23 그림으로만 보고된 AUROC는 수치가 그림에 인쇄되어 있을 때만 쓴다. 수치가 없으면 모델 비교의 근거가 아니다.
- R24 학습 자료의 AUC는 과제 최대 AUROC에 쓰지 않는다.
- R25 비교군으로 AUROC를 보고한 임상 점수도 과제 최대 AUROC의 후보에 들어간다(모든 보고 모델 중 최대).
- R26 반복 기록을 밝혔으면 AUROC 계산 기록을 밝히지 않았어도 설계는 반복 예측이고 6E는 Not stated다.
- R27 이 연구가 같은 분할로 다시 학습해 평가한 문헌 모델은 이 연구의 평가로 센다. 다른 논문에서 옮겨 온 값은 세지 않는다.
- R28 여러 모델의 평균 AUROC는 어느 모델의 AUROC도 아니므로 쓰지 않는다.
- R29 일부 변수(예: 동적 변수)만 사용 가능 시점을 밝히면 Value availability는 Not stated다.

## 저자 결정 (2026-10-23)
- D01(C) decompensation 과제는 보고서가 Harutyunyan 등의 MIMIC-III 벤치마크를 인용해 그 정의(다음 24시간 안 사망)를 따를 때 사망 예측 과제로 포함한다(R88-T01, R94-T01 유지). 벤치마크 정의를 따른다고 볼 수 없는 R173-T01은 삭제한다(구조 단계에서 반영). R21을 대체한다.

## 8라운드에서 추가한 규칙
- R30 라벨 이름이 사망 장소를 밝히면("ICU mortality", "in-hospital mortality") 6D를 그 장소의 사망으로 코딩한다.
- R31 같은 코호트, 예측시점, 라벨에서 입력 일부를 가린(masked modality) 평가는 같은 과제의 모델 변형이다.
- R32 비교 모델 값이 이 연구의 평가 자료에서 보고되면 다시 학습했다고 밝히지 않아도 센다. 다른 논문에서 옮겨 왔다고 밝힌 값만 제외한다(R27).
- R33 계열은 각 보고서가 기술한 구조를 따른다(같은 이름의 모델도 보고서마다 다를 수 있다, 예: MedFuse).
- R34 KNN 등 목록에 없는 알고리즘은 Other다.
- R35 반복 간격이 서로 다르게 보고되면(예: 1시간 대 4시간) G2에 따라 비운다.

## 저자 결정 D18–D31 (2026-10-24, 5103 앱)
- D18=A: 끝 기준이 아닌 과제도 원문이 끝에서 거꾸로 센 시간으로 환자를 고르면 6A '이후 사건으로 선택' / 'time counted back from the end'(R21-T01, R59-T01..T03). 빌드 보류 해제.
- D19=A: R99 표 5–7은 별도 분류 불가 과제 R99-T03(최대 AUROC 0.902; 회귀 계열 포함; 모델 비교 예).
- D20=C: 숫자 없이 'adult'만 밝힌 코호트도 'A lower age limit'. 세부값(Studies 'Lower age limit (as reported)')에 원문 숫자 또는 'adult (age not reported)'. 연령 범위 분석에는 숫자만 씀.
- D21=A: 학습 조건만 바꾼 재실행(민감도·강건성) AUROC는 AUROC_records에 넣음. 관찰 창·사망 창을 바꿔 재학습한 변형은 별개 과제(R169-T02..T05, D11과 같은 원칙).
- D22=A: 신경망 마스킹 층은 S2 'mask' = '0/1 flag only'. 결측 기록 삭제는 코호트 규칙으로만.
- D23=A: 평가 '완전'은 분할 방법과 단위 명시 필요. 인용 파이프라인·코호트만 있고 기준이 없으면 '누가 포함' 부분(R147).
- D24=B: 인용 제목에만 구조가 있는 모델은 보고서 본문이 설명한 구조의 계열(R183 XLNetCNN → Convolutional).
- D25=C: R142는 전문 검토 단계 제외(적격 여부 확인 불가). 반영은 최종 ID 재부여 때. 같은 잣대의 추가 후보(R87, R72, R118)는 저자 확인 대기.
- D26=A: 신경망이 만든 표현 + 고전 분류기 → 연구 계열에 Deep learning 포함, AUROC 값은 분류기 계열 칸(R31, R23).
- D27=C: 6C 'Everything since admission'은 ICU 입실과 병원 입원 기점을 함께 담고, 기점은 세부 필드(D36)에 보존.
- D28=A: 초록에만 있는 시간 분할은 '이후 시기' 검증으로 보지 않음(R65 내부 유지).
- D29=A: G2 상충값이 연구 최대일 수 있으면 연구 'Largest AUROC'도 비움(R83, R12).
- D30=A: 'Specification: task' 완전에는 6A가 필요. 입력 처리 완전에는 결측 처리가 필요하되 결측이 생기지 않는 입력(유무 0/1, 텍스트)은 해당 없음.
- D31=B: R45 그림 3 범례 값(CNN 0.8207, LSTM 0.84) 반영, 모델 비교 예.

## Author decisions D40–D45 (2026-10-24)
- **D40=A** Specification: input processing = Fully only if I1 missing-value handling, I2 scaling/coding, I3 fitted on training data only and I4 time each value became available are all stated (or do not apply).
- **D41=A** Specification: evaluation = Fully only if E1 split unit, E2 assignment method, E3 ratio/folds, E4 tuning kept apart from test data and E5 held-out or external test are stated; repeated splits without a fixed test set (OI-669), feature selection on the whole dataset and unclear partition use are further elements that keep Partly.
- **D42=A** Database version is not required for Specification: who is included = Fully (W1 = data source named); the version is recorded as an element in the Evidence sheet.
- **D43=A** Per-site values of an external cohort (e.g. R167 eICU hospitals 1–8) are external values, not G16 subgroups.
- **D44=A** Value type follows the definition, not the authors' wording: an external cohort the authors call their primary evaluation stays 'external'.
- **D45=A** Value type 'ablation' covers variants of any model (proposed or comparison) with a component, input group or backbone removed, added or replaced; slices of an evaluation that pools every record (e.g. by time from start) are 'other'; per-time values of a task evaluated at selected prediction times are 'main'.
- **D46=A** Selected experiment: the proposed model's main evaluation; when a study presents several tasks or analyses as equals, its first task in reporting order (fixed before judging, never chosen by completeness or AUROC).
- **D47=B** Unit names: when the same count is called patients, admissions or ICU stays, 'who is included' is Fully if the context fixes the unit (e.g. one stay per patient stated), otherwise Sources disagree.
- **D48=A** I4 (time each value became available) is stated only when the report says when values were recorded or became usable; a history window alone is not stated.
