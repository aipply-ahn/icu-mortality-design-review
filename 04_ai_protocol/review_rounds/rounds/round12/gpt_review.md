# 라운드 검수 — gpt (Codex, 명령 실행 없이 자료를 프롬프트로 전달)

대상: R1, R5, R10, R11, R12, R18, R20, R21, R23, R24, R28, R29, R30, R31, R32, R34, R37, R38, R39, R40, R41, R43, R44, R45, R47, R48, R49, R52, R54, R55, R56, R57, R58, R59, R60, R66, R69, R83, R84, R85, R88, R89, R94, R99, R100, R101, R102, R108, R110, R114, R115, R120, R123, R124, R135, R140, R148, R150, R154, R157, R159, R160, R161, R162, R163, R164, R168, R169, R171, R172, R173, R176, R177, R180, R181, R182, R183; 미결 항목 472개
제안 134개

### 호출 1 (R1, R5, R10, R11)

제공된 R1·R5·R10·R11의 Studies, Tasks, Reporting 값과 원문을 대조했다. 명백한 수정은 위 1셀이다. 다만 target_changed_cells.json, AUROC_records 실제 행, D18–D25 결정문은 제공되지 않아 rev13 변경 셀 전수 검증과 정확한 D 번호별 적용을 완료했다고 할 수 없다.

미결 항목의 검수 결과는 다음과 같다. 여러 연구가 함께 적힌 항목은 이번 대상 연구 부분만 판정했다.

| 미결 항목 | 결정 또는 확인 결과 |
|---|---|
| OI-043, OI-053 | 현재 2과제 구조 유지. R10은 전체 시계열 평가와 마지막 창 평가를 구분한다. “extracting features from the whole time series”(L201–202), “the last window of each waveform”(L205–206). 생존 레이블과 이진 레이블을 별도 과제로 다시 추가하지 않는다. 현재 단일 시점 1개·끝 기준 1개 유지. |
| OI-055 | 현재 R10-T01의 간격 상세를 위 JSON처럼 비움. 현재 R10-T02는 full 과제이므로 과거 번호만 보고 같은 간격을 적용하면 안 된다. |
| OI-164, OI-206, OI-243, OI-330, OI-405, OI-504 | 코딩 불가 결측 관련 저자 결정 대상. 근거는 R1 “four entries were removed due to the presence of missing values”(L126–128). 제공 자료에 해당 D 번호의 명시적 연결이 없어 번호를 임의 배정하지 않았다. |
| OI-207–210, OI-244–247, OI-331–334, OI-406–409, OI-505–508 | 명시 수준 기준 관련 저자 결정 대상. R1은 “for ICU mortality prediction”(L98), “prediction of death in intensive care units”(L681)를 쓰지만 변수 정의는 “The occurrence of death”(L172)이다. 결정문 없이 R30의 적용 범위를 확대하지 않았다. |
| OI-169, OI-341–343 | 명시 수준 기준 관련 저자 결정 대상. R5는 “all notes written during the stay as a static entity for prediction”(L242–243), “not known a-priori”(L373–374)라고 밝힌다. Reporting의 Stated와 미래정보 사용 상세 사이의 매핑은 결정문 확인이 필요하다. |
| OI-171, OI-230, OI-248–253, OI-335–340, OI-410–415, OI-509–514 | R5 해당 셀의 현재 값 `another selection based on later events` 유지. 이 이름은 제공된 현재 워크북 값에 이미 있다. “Patients were excluded if they had fewer than 100 non-stop words”(L174–175)가 근거다. 6A 본답도 G13에 따라 유지한다. |
| OI-172 | D18. |
| OI-173 | 실제 AUROC_records 행이 없어 수정 여부 판정 불가. 과제 키만으로 설정을 합치면 안 된다. R5는 “baseline prediction, dynamic (time-varying) outcome prediction and retrospective outcome prediction”(L216–219)을 구분한다. 각 행의 Task ID와 Prediction setting을 확인해야 한다. |
| OI-309 | R5-T03/T06/T09의 Single-time-point prognosis 유지. “all notes written during the stay as a static entity for prediction”(L242–243)는 전체 체류 입력의 설명이다. 끝 기준 예측 배치를 별도로 명시하지 않았으므로 R15를 적용한다. |
| OI-501 | R10 부분은 현재 2과제 구조 유지. 근거와 판단은 OI-043·053과 같다. 다른 연구 부분은 이번 검수 범위 밖이다. |
| OI-515–523 | D18. |

추가 확인 사항:
- R5-T01–T03의 Death window 8760은 유지한다. “1 year post-discharge mortality”(L118–120)를 G1에 따라 환산한 값이다.
- R11 최대 코호트 2500 patients는 유지한다. “sample varying numbers of patients (ranging between 150 and 2500)”(L312–313). 별도 Cox 분석은 학습 1000명과 시험 967명이다(L402–406).
- R10의 AUPRC with the death rate는 유지한다. 평가 전체는 930기록 중 사망 56기록(L198–199)이며, 전체 자료의 5개 부분을 모두 평가한다(L213–215). 수치 AUC_PR도 표에 인쇄되어 있다(L240–286).
- R10 History의 17.07은 정확히는 1024분과 일치하지 않는다. 원문은 “each unit step is 60 seconds”(L145), “1024 unit steps as window size”(L206)이다. 정확한 시간은 256/15시간이다. 근사값 금지 규칙상 현재 값은 부적합하지만, 분수 또는 반복소수의 허용 저장 형식이 제공되지 않아 임의의 문자열이나 다른 근사값을 제안하지 않았다.

### 호출 2 (R12, R18, R20, R21)

제공된 R12·R18·R20·R21의 Studies, Tasks, Reporting 셀을 원문과 대조했습니다. 명백한 수정 제안은 R12의 Year 1셀입니다. 연구 단위 변경을 따르는 파생 셀은 중복 제안하지 않았습니다.

target_changed_cells.json의 실제 목록, AUROC_records 및 보충자료 본문은 제공되지 않아 rev13 변경 셀만을 식별한 확인이나 해당 자료의 독립 검증은 할 수 없습니다. 아래 판단은 제공된 현재 셀과 원문에 한정됩니다. R12 원문 전체는 제공된 줄 번호 L1로 인용합니다.

미결 항목별 판단:

| OPEN_ITEM | 결정값 또는 처리 | 원문 인용·줄 번호와 note |
|---|---|---|
| OI-082 | 현재 값 `Once, at a random time during the ICU stay` 유지 | “using a single window of data occurring at a random time during a patient’s ICU stay” — R12 L1. 무작위 시점의 단일 기록이다. |
| OI-084 | 현재 값 `A minimum ICU stay; A lower age limit; Required measurements` 유지 | “an ICU stay shorter than four hours, no data present in the patient flowsheet” 및 “age less than 16” — R12 L1. G18에 따라 flowsheet 자료 부재 제외는 Required measurements다. 장기기증자·입실 당시 치료 제한 제외는 제한사항 서술에 이미 기록되어 있다. |
| OI-110, OI-165, OI-211, OI-254, OI-344, OI-416, OI-524 | 현재 값 `3` 유지 | “multitask learning of in-hospital mortality, 30-day readmission, 30-day and 1-year mortality” — R20 L829–831. “All AUC scores shown in C are testing data only.” — L862. 사망 결과 세 가지가 평가되므로 현재 세 과제를 유지한다. 그림의 수치를 추정하지 않고 추가 두 과제의 AUROC 빈칸도 유지한다. |
| OI-137 | `2018`로 수정 | “2018 Apr 16;2017:994–1003.” — R12 L1. 위 JSON 참조. |
| OI-138 | 현재 값 `Single-time-point prognosis` 유지 | “using a single window of data occurring at a random time” — R12 L1. 연속 적용 가능성에 관한 설명은 실제 AUROC 평가의 단일 기록 설계를 바꾸지 않는다. |
| OI-142, OI-255, OI-345 | 현재 값 `Single-time-point prognosis` 유지 | “patients’ three latest SOFA scores recorded during an individual ICU stay as input” — R21 L35–36. 끝 기준 예측시점은 명시되지 않았으므로 R15를 적용한다. |
| OI-256, OI-346 | 현재 값 `0` 유지 | 같은 근거 — R21 L35–36. 입력이 마지막 세 점수라는 이유만으로 End-anchored 과제를 추가하지 않는다. |
| OI-257, OI-347 | 현재 값 `0` 유지 | “three latest SOFA scores recorded during an individual ICU stay as input” — R21 L35–36. 현재 단일 시점 과제 분류를 유지한다. |
| OI-258, OI-348, OI-417 | 현재 값 `The one record of each ICU stay` 유지 | “each record’s outcome was added to the dataset as a binary variable of mortality or survival of ICU stay” — R21 L227–228. 세 SOFA 점수를 한 입력으로 구성하는 현재 설계와 맞는다. |
| OI-259, OI-349, OI-418 | 현재 값 `Set by the design` 유지 | “three latest SOFA scores recorded during an individual ICU stay as input” — R21 L35–36. 단일 시점 설계의 Reporting E 규칙을 적용한다. |
| OI-170 | R18-T01–T04의 현재 값 `Values on a time grid` 유지 | “‘cumulative’. … using both measurements from that day and from all prior days” — R18 L303–305. “Each ‘day’ is one of the consecutive 24 hour periods after admission” — L261–262. 일별 요약을 이어 붙인 누적 입력은 G11의 시간 격자다. Studies의 첫 입력 `Summary values (no time order)`와 구분하여 유지한다. |
| OI-307 | R12 Year 부분은 `2018`로 수정 | “2018 Apr 16;2017:994–1003.” — R12 L1. 함께 열거된 다른 연구는 이번 호출 범위 밖이다. |
| OI-392 | R12-T03 Design 유지, R12 Year는 `2018`로 수정 | “using a single window of data occurring at a random time” 및 “2018 Apr 16;2017:994–1003.” — R12 L1. 다른 연구 부분은 이번 호출 범위 밖이다. |
| OI-688 | D18 | |
| OI-751 | D18 | |

주요 수치와 기존 보류값도 확인했습니다.

- R12-T01 AUROC 빈칸 유지: Table 3의 “GB 0.927”과 Discussion의 “The benchmarking experiment … GB achieved an AUROC of 0.920”이 충돌합니다(R12 L1). G2에 따라 하나를 선택하지 않습니다.
- R18의 9개 과제 최대 AUROC는 Table 2와 일치합니다(R18 L623–637). 연구 최대값 0.895도 유지합니다.
- R20의 최대 AUROC 0.949는 Table 1에 명시되어 있습니다(R20 L435–436). 30일·1년 사망 과제의 시작점은 제시된 본문만으로 확정하지 않고 현재 6D `Not stated`를 유지합니다.
- R21의 코호트 수·단위 빈칸 유지: “select 1,304 patients”(L226)와 “4,500 patients were included in our analysis”(L364)가 충돌합니다. 최대 AUROC 0.9146은 L499에 명시되어 있습니다.
- AUPRC 수치만 보고한 R12는 평가 자료의 사망률이 제시되지 않아 `AUPRC with the death rate = no`를 유지합니다. 네 연구에서 추가 보정 평가를 인정할 근거는 확인되지 않았습니다.

제공된 범위에서 위 1셀 외에 명백한 오류로 확정할 추가 수정은 없습니다.

### 호출 3 (R23, R24, R28, R29)

제공된 R23·R24·R28·R29의 Studies, Tasks, Reporting 셀과 원문을 대조했다. 셸 명령이나 외부 검색은 사용하지 않았다. rev13 변경 셀 목록, AUROC_records 현행 행, 보충자료는 제공되지 않아 해당 부분의 변경 전후 전수 확인은 할 수 없다. 위 AUROC_records의 current=null은 기존 셀이 빈칸이라는 뜻이 아니라 현행 값 확인 불가라는 뜻이다.

- 명백한 오류: R29의 원문 코호트 제한 목록에서 “length of stay ≥10 days”가 누락됐다.
- 유지 제안: R23 코호트 수·단위의 빈칸, R24의 환자당 체류 제한 미포함, R29의 반복 과제 하나와 최대 AUROC 0.8505.
- 애매한 값의 결정 제안: R29의 미래 입력 패딩은 최신 값을 전파하는 채움으로 명시되어 있으므로 Carry the last value forward를 추가한다.
- R28: OI-174는 이번 대상인 R28 부분만 처리했다. 본문에서 순환망 AUROC 목록을 확인했으며, LR·RF의 수치는 보충 Tables S4–S5가 없어 추출할 수 없다(L505–509). 나머지 대상 연구 R85·R150·R168은 이번 호출 범위 밖이다.

저자 결정 대기 항목:
- OI-212, OI-260, OI-350, OI-421, OI-525: D23.
- OI-351, OI-422, OI-528: D22.

R24의 수치 AUROC와 AUPRC가 들어 있는 Figure 2 표는 제공 텍스트에서 빠져 있다. 따라서 기존 최대값 0.911·0.777·0.870의 정확성과 AUPRC with the death rate의 변경은 확정하지 않았다. 보정 yes는 신뢰도 그림의 정의와 설명으로 확인된다(R24 L417–425, L491–494). R29는 분석 코호트의 사망자 수와 수치 AUPRC가 있지만, 평가 자료의 사망률 또는 무작위·층화 분할이 명시되지 않아 AUPRC with the death rate=no를 유지한다.

### 호출 4 (R30, R31, R32, R34)

제공된 R30·R31·R32·R34의 Studies, Tasks, Reporting 값을 원문과 대조했다. 셸 명령이나 외부 자료는 사용하지 않았다. rev13 변경 셀 목록과 AUROC_records 실제 행은 제공되지 않아 변경 셀 112개의 소속 여부와 AUROC_records 반영 상태는 확인하지 못했다.

수정 제안은 R30의 multi-hot 코딩, R31의 모델 계열과 명시되지 않은 이력 길이 목록, R32의 비교 모델 평균 대치다. 연구 수준 변경을 따르는 Tasks·Reporting 셀은 중복 기재하지 않았다.

미결 항목별 처리:
- OI-150: R30 수정, R31 유지. 위 JSON 참조.
- OI-352/OI-423/OI-529: 모델 계열 수정. 위 JSON 참조.
- OI-151/OI-262/OI-263/OI-533/OI-534/OI-535: D22.
- OI-353/OI-354/OI-424/OI-425/OI-530: D22.
- OI-426/OI-427/OI-531/OI-532: D22.
- OI-736: D20.

D 번호는 요청문에 열거된 D18–D25의 순서에 따른다. decisions.json 본문은 제공되지 않았다.

R31의 모델 비교 yes와 단계 1은 유지한다. “all models achieve AUROC of 0.85”(837–838줄)는 여러 모델의 수치 AUROC를 명시한다. R32의 AUPRC 보고도 유지한다. 수치 AUPRC(1383–1400줄), 평가 자료의 양성·음성 수(657줄), 무작위 분할과 코호트 사망률(641줄, 162줄)이 제공된다.

R34의 모델 비교 no는 유지한다. 변형 비교 그림의 수치 AUROC는 제공 텍스트에 없고, 임상 점수 값은 다른 논문에서 계산한 값이라고 명시한다(585줄, 665–668줄). “calibrated uncertainty”는 사망위험과 관측 사망빈도의 일치 평가가 아니므로 Calibration reported = no도 유지한다.

### 호출 5 (R37, R38, R39, R40)

제공된 R37–R40의 Studies·Tasks·Reporting 코딩과 OPEN_ITEMS를 대조했습니다. rev13 변경 셀 목록, AUROC_records 및 D18–D25 결정문은 제공되지 않아 해당 파일의 전수 확인은 하지 못했습니다.

수정 제안은 R37 코호트 수와 단위 2셀입니다. 사망 과제별 분석 인원이 확인되지 않아 G3에 따라 빈칸을 권고합니다. 보충자료에서 실제 인원이 확인되면 그 수와 단위로 확정해야 합니다.

미결 항목 결정:
- R37 코호트 관련 OI-153, 216–217, 264–265, 355–356, 428–429, 536–537: 위 2셀 제안으로 통합합니다.
- R39 결측 처리 관련 OI-154–157, 159–162, 218–221, 266–269, 357–360, 430–433, 538–541: 현재 Reporting의 `Stated` 유지. “we don’t need to impute the missing values”(L22–23), “we don’t need to impute the missing values”(L124–126)로 명시되어 있습니다. 현재 제공된 워크북에는 이미 `None (stated)`가 있으므로 과거의 ‘범주 부재’ 질문은 해소되었습니다.
- OI-163: R40의 `A lower age limit` 유지. “18 years or older”와 “the first ICU record of each admission”(L98–99)은 각각 연령 제한과 입원당 첫 ICU 기록을 뜻합니다. 후자는 통합 규칙 R1·R14에 따라 `One ICU stay per patient`의 근거가 아닙니다.
- OI-222, 542: R39의 `One-hot coded; Binned into categories` 유지. 인구학적 입력의 one-hot·연령 구간화가 명시되어 있습니다(L227–232). 문제의 min–max 항은 “value embedding layer”(L267–283)의 수식(L321–340)이므로 G7에 따라 모델 단계로 읽습니다.
- OI-270, 361, 434: D23.
- OI-308의 R38 해당분: 현재 6D `Not stated`, 사망 장소 `Sources disagree` 유지. 제목의 “In Hospital Mortality”(L188)와 정의의 “between the ICU admission and discharge time”(L205–207)이 충돌하며, G20·R8이 이미 반영되어 있습니다.

R39의 끝 기준 배치와 사망 창 해석: D18.

추가 확인에서 R37의 보정 `yes`는 보정 기울기·절편 및 예측확률 대비 관측빈도 설명(L483–488, L510–514)으로 뒷받침됩니다. R38은 수치 AUPRC와 전체 사망률을 보고하지만(L207–208, L444–491), 평가 자료의 사망률이나 무작위·층화 분할을 명시하지 않아 `AUPRC with the death rate = no`를 유지합니다. R40의 최대 AUROC 0.899는 Test Set 값(L241–246)으로 확인됩니다.

### 호출 6 (R41, R43, R44, R45)

제공된 R41·R43·R44·R45의 Studies, Tasks, Reporting 전체 셀을 대조했습니다. 셸이나 외부 도구는 사용하지 않았습니다.

수정 제안은 R43의 3셀입니다. 본문 L411–412의 “80% AuROC”는 근사 표현 없이 명시된 수치이므로 1년 사망 과제에 0.8을 인정했습니다. 반면 R45의 “≈0.82”는 이번 지시의 근사치 제외 규칙에 따라 빈칸을 유지합니다.

미결 항목은 JSON의 note에 중복 ID를 묶어 연결했습니다. R44의 전처리 적합 자료는 “datasets”만으로 범위를 확정할 수 없어 Not stated를 유지하며, R45의 최근접 관측값 채움은 Another method를 유지합니다. R41의 6A 상세는 현재 범주가 원문과 맞으므로 유지합니다.

저자 결정에 걸린 항목은 제안하지 않았습니다.

- D18: OI-176, OI-194, OI-229의 R44 부분, OI-276–279, OI-366–369, OI-439–442, OI-548–551.

OI-271/OI-543은 ‘명시 수준 기준’ 저자 결정 대상이므로 제안을 보류합니다. 다만 제공 자료에는 D18–D25의 번호별 대응표가 없어 이 주제의 정확한 D 번호를 확정할 수 없습니다. 성인 연령 하한 관련 셀도 같은 이유로 변경하지 않았습니다.

target_changed_cells.json의 실제 112셀 목록과 AUROC_records·End_anchored의 현재 행은 제공되지 않았습니다. 따라서 rev13 변경 셀의 개별 확인 여부와 해당 시트의 전수 대조 완료는 인증할 수 없습니다. 위 결과는 제공된 코딩 JSON과 원문 범위의 검수 결과입니다.

### 호출 7 (R47, R48, R49, R52)

제공된 R47·R48·R49·R52의 Studies, Tasks, Reporting을 대조했습니다. 셸 명령과 외부 검색은 사용하지 않았습니다. rev13 변경 셀 목록과 AUROC_records 실제 행은 제공되지 않아, 해당 목록의 개별 변경 확인까지 완료했다고 판정하지 않았습니다.

미결 항목 결정:
- OI-178–181: R47 전처리 적합 현재 값 유지. “dataset”만으로 전체 자료에서 평균 대치를 적합했다고 판단할 수 없습니다.
- OI-182–183: R48 현재 값 유지. 최소 병원 재원기간을 최소 ICU 재원기간으로 바꾸지 않습니다.
- OI-198–199: R49 Missing-value handling = Stated 유지. 대치 시행은 명시되었고 방법만 미기재입니다.
- R52 구조 관련 OI-184, OI-282–286, OI-373–377, OI-447–452, OI-556–561: 단일 시점 설계로 수정 제안합니다. SMOTE 표본이 평가 자료에 포함되었는지의 불확실성은 시간별 반복 예측 여부와 별개입니다.
- OI-372/OI-445/OI-554/OI-654: D23.
- OI-555: D23.
- OI-446: 결정 보류. 제공된 R49 원문은 arXiv:2011.12349v2(L43), 2020년 11월 표기(L16–21)입니다. 저널 보고서의 최초 온라인 날짜와 preprint 포함 여부가 제공되지 않아 2021 유지나 2020 변경을 확정할 수 없습니다.

추가 명백한 오류는 R52 History (h) = 24입니다. 이전 입원 이력을 포함하므로 비워야 합니다.

주요 유지 확인:
- R47은 AUROC 대신 AUPRC를 사용한다고 명시했습니다(L639–649). 모델 비교 no와 AUROC 빈칸은 유지합니다. 수치 AUPRC(L624–625), 사망률(L315–317), 사망률을 맞춘 분할(L460–464)이 있어 AUPRC with the death rate = yes도 유지합니다.
- R48은 수치 AUPRC와 전체 코호트 사망률이 있지만 무작위·층화 분할을 명시하지 않았습니다(L643–645, L674–676). 따라서 현재 no를 유지합니다.
- R49 최대 AUROC 0.8835 및 0.8755는 각각 L830과 L819에 부합합니다. 층화 분할(L341–343), 과제별 사망률(L356–363), 수치 AUPRC가 있어 yes를 유지합니다.
- R52 최대 AUROC 0.872는 L1074–1083에 부합합니다. AUPRC는 있으나 평가 자료의 사망률 또는 무작위·층화 분할이 명시되지 않아 현재 no를 유지합니다.

D23 번호는 요청에 나열된 D18–D25의 순서에 따라 대응했습니다. decisions.json 본문은 제공되지 않아 번호 대응 자체는 확인하지 못했습니다.

### 호출 8 (R54, R55, R56, R57)

제공된 R54–R57의 Studies, Tasks, Reporting 코딩과 원문을 대조하고, OPEN_ITEMS 21개를 모두 검토했습니다. 셸 명령은 실행하지 않았습니다.

- OI-187은 통합 규칙 R3으로 해결됩니다. R57의 Another method를 유지합니다.
- OI-231은 R55의 Another rule only와 현재 제한조건 서술을 유지합니다.
- R54 관찰창 변형 관련 10개와 R56 민감도 분석 관련 4개는 D21에 해당하여 결정값을 제안하지 않았습니다.
- R55 포함 대상 명시 수준 관련 5개는 D23에 해당하여 결정값을 제안하지 않았습니다.
- 그 밖에 이번 자료만으로 확정할 명백한 셀 오류는 제시하지 않았습니다.

target_changed_cells.json의 실제 변경 목록과 AUROC_records·End_anchored 행은 제공되지 않았으므로, rev13 변경 셀을 특정한 검증과 해당 시트의 검수 완료를 주장하지 않습니다. 위 proposed의 null은 저자 결정 대기 표시이며, 셀을 비우라는 제안이 아닙니다.

### 호출 9 (R58, R59, R60, R66)

제공된 R58·R59·R60·R66의 Studies, Tasks, Reporting 셀과 OPEN_ITEMS를 대조했다. 셸 명령이나 외부 자료는 사용하지 않았다. target_changed_cells.json의 실제 목록, D18–D25 결정문, AUROC_records 및 보충표 내용은 제공되지 않아 해당 자료까지 검수 완료했다고 확인할 수는 없다.

수정 제안은 3셀이다.
- R58-T01 사망 창 설명: within 48–72 h → within 48 h.
- R59 Alarm use simulated: no → yes. 단일 환자 예시에서도 임계값에 따른 경보 작동을 명시한다.
- R60-T01 History (h): 48 → 빈칸. 48시간 입력 외에 입원 이후 노트를 추가하므로 전체 이력이 48시간으로 고정되지 않는다.

저자 결정 대상은 제안에서 제외했다.
- D18: OI-725, OI-752–757.
- D23: OI-189. 정규화 언급의 명시 수준을 판단하는 항목이다.

R59 AUPRC with the death rate=no는 유지한다. 수치 AUPRC는 L308에 있지만 사망률은 L223·L240–242와 L348 사이에 충돌한다. 수치를 선택하거나 근사하지 않았다.

R66의 Brier 점수는 보정 보고로 인정하지 않았다. 임상 점수 AUROC는 다른 연구에서 가져왔다고 명시하므로(L290–292) 평가 모델 계열에 추가하지 않았다. OI-232는 이번 대상인 R66 부분만 판단했다. 나머지 제공 셀에서는 추가로 확정할 명백한 오류를 찾지 못했다.

### 호출 10 (R69, R83, R84, R85)

제공된 R69·R83·R84·R85의 Studies, Tasks, Reporting 셀과 OPEN_ITEMS 16개를 대조했다. 셸 명령이나 외부 자료는 사용하지 않았다.

- 명백한 수정: R69 예측시점·사망창 상세 및 이력 수치, R83 반복 과제의 사망창 길이·상세, R85 값의 사용 가능 시점.
- R85 Reporting A–D의 적용 제외 질문 8개는 R13으로 해소한다. 모델 비교가 없어도 각 항목의 명시 여부를 코딩한다.
- R69 입력 형태와 격자 폭은 현재 값 유지 제안이다. 불균등 구간 요약에 대한 G11과 정규 격자 요건의 관계는 추가 명료화가 필요하다.
- R69 입력 처리 명세 관련 3개 항목: D23.
- R83 연구 최대 AUROC 관련 3개 항목은 G2에 따라 빈칸 제안이다. 충돌한 최대값 대신 다른 과제의 최대값을 사용하면 연구 최대값의 의미가 바뀐다.
- R84는 제공된 현재 값에서 추가로 확정할 명백한 오류를 찾지 못했다.

target_changed_cells.json, AUROC_records의 현재 행, D18–D25 결정문 전문은 제공되지 않았다. 따라서 rev13 변경 셀을 식별한 별도 검증과 AUROC_records의 누락·중복 검증은 완료로 판정하지 않는다. R85의 문헌 비교 AUROC는 원논문에서 가져왔다고 명시하므로(R85:173–175), 자체 모델의 0.897 및 모델 비교=no 유지는 타당하다.

### 호출 11 (R88, R89, R94, R99)

제공된 R88·R89·R94·R99의 Studies, Tasks, Reporting 값을 원문과 대조했다. 셸 명령과 외부 검색은 사용하지 않았다. 변경 셀 목록 및 AUROC_records·AUROC_pairs의 실제 값은 제공되지 않아, rev13 변경분의 식별이나 해당 시트의 전수 검증은 할 수 없다.

명백한 오류는 R89의 최초 온라인 출판연도 1셀이다. OI-764의 R89 부분은 2022가 맞으며 D10의 일괄 반영 절차를 유지한다. 다른 연구의 연도는 이번 확인 범위에 포함하지 않았다.

미결 항목의 결정은 다음과 같다. 같은 셀의 중복 항목은 함께 표시했다.

| 미결 항목 | 셀 | 결정값 | 원문 근거 및 적용 |
|---|---|---|---|
| OI-483, OI-590 | R89-T01 / 6A. Who is included at the prediction time | Chosen by what happened after that time 유지 | “any admission with multiple ICU stays or ICU unit transfer is excluded” (R89 L235–237). 입원 전체의 ICU 체류·전동 여부를 사용하는 제외이므로 G13을 적용한다. |
| OI-591 | R89-T01 / 6A. Detail | another selection based on later events 유지 | 위와 같은 제외 기준(R89 L235–237). |
| OI-584 | R88-T01 / 6D. What counts as death | Death within a set time after the prediction time 유지 | “These two clinical risks are defined by Harutyunyan et al. in [10].” (R88 L94–95). D01 적용. |
| OI-585 | R88-T01 / Death window (h) | 24 유지 | “over the next 24 hours” (R88 L99), 위 벤치마크 정의 채택 및 D01 적용. |
| OI-586 | R88-T01 / Reporting D | Stated 유지 | 벤치마크 정의 채택 명시(R88 L94–99), D01 적용. |
| OI-587 | R88-T01 / Largest AUROC of the task | 0.9661 유지 | Table 2의 “Proposed model3” 및 “0.9661” (R88 L302–304). |
| OI-588 | R88-T01 / J. Results reported | AUROC for the task 유지 | Table 2의 “Decompensation” 및 “AUROC” 아래 수치 보고(R88 L261–304). |
| OI-589 | R88 / Largest AUROC | 0.9661 유지 | Table 2 “0.9661” (R88 L304), Table 3에서도 “0.9661” (L348). |
| OI-592 | R94-T01 / 6D. What counts as death | Death within a set time after the prediction time 유지 | “based on the benchmark of [15]” (R94 L180–181), “in the next 24 hour” (L432). D01 적용. |
| OI-593 | R94-T01 / Death window (h) | 24 유지 | “in the next 24 hour based on the current time step” (R94 L432–433), D01 적용. |
| OI-594 | R94-T01 / Reporting D | Stated 유지 | 벤치마크 채택 및 시간 창 명시(R94 L179–181, L431–433), D01 적용. |
| OI-595 | R94-T01 / Largest AUROC of the task | 0.913 유지 | Table III “Decompensation”, “AUC”, “0.913” (R94 L792–799). |
| OI-596 | R94-T01 / J. Results reported | AUROC for the task 유지 | Table III의 decompensation AUC 수치(R94 L792–799). |
| OI-597 | R94 / Largest AUROC | 0.913 유지 | Table III “0.913” (R94 L799), Table IV에서도 “0.913” (L994). |

R99-T03 관련 저자 결정 대기 항목:

| 미결 항목 | 결정 |
|---|---|
| OI-319–323 | D19 |
| OI-328–329 | D19 |
| OI-490–495 | D19 |
| OI-603–608 | D19 |
| OI-670–675 | D19 |
| OI-758–761 | D19 |

추가로 확인한 주요 유지 근거는 다음과 같다.

- R88의 AUPRC with the death rate = no 유지: 수치 AUPRC와 전체 코호트의 사망률은 있지만, 평가 자료의 사망률이나 무작위·층화 분할은 명시되지 않았다. 전체 코호트 비율만으로 요건을 충족하지 않는다(R88 L120–158, L261–304).
- R89의 Calibration reported = yes 유지: Brier 점수 외에 “average of predicted probabilities vs. actual probabilities in each bin”으로 보정도를 평가했다(R89 L775–783).
- R89의 AUPRC with the death rate = yes 유지: 무작위 분할을 명시하고(R89 L640–645), 분석 코호트 사망률을 “0.1097”로 제시하며(L869–871), 수치 AUPRC도 보고한다(L827).
- R89의 Specification: evaluation = Sources disagree 유지: 환자 단위 train/test 분할(R89 L245–247)과 ICU stays를 무작위로 70/15/15 분할했다는 기술(L640–645)이 함께 있다.
- R99의 AUPRC with the death rate = yes 유지: 평가 표본을 “positive and negative samples in equal proportions”으로 구성했다고 명시하고(R99 L1448–1451), Table 2에 수치 PRC를 보고한다(L1619–1647). 데이터베이스 전체의 11.5%를 평가 사망률로 간주할 필요가 없다.

제공된 나머지 셀에서는 추가로 확정할 명백한 오류를 찾지 못했다. 저자 결정 대기 항목은 현재 값 유지로 확정한 것이 아니라 보류한 것이다.

### 호출 12 (R100, R101, R102, R108)

제공된 R100·R101·R102·R108의 Studies, Tasks, Reporting 셀을 원문과 대조했습니다. 셸 명령과 외부 검색은 사용하지 않았습니다.

명백한 수정은 3셀입니다.

- R100: 미래 측정값으로 backward fill하므로 값의 가용성 관련 Reporting 2셀을 수정합니다.
- R101: 직접 비교한 Logistic Regression이 있으므로 Algorithm families에 Regression을 추가합니다.

OPEN_ITEMS 13개(OI-609–621)는 현재 값을 유지할 수 있습니다. DEC24는 이미 R101-T01에 반영되어 있습니다. 미결 항목에 남은 과거 키 R101-T02를 현재 IHM48 행에 적용하면 안 됩니다.

추가 확인의 한계와 보류 사항은 다음과 같습니다.

- rev13 변경 셀 목록이 제공되지 않아 112셀 중 이번 대상 셀을 특정한 변경 검증은 할 수 없습니다.
- AUROC_records, AUROC_pairs, End_anchored의 실제 행과 원문 보충자료·그림 내부 수치가 제공되지 않아 해당 부분은 검증 완료로 처리하지 않습니다. 특히 R108의 0.9986은 제공된 본문에서 확인되지 않지만, 그림에 인쇄되었을 가능성이 있어 삭제를 제안하지 않습니다.
- R102-T04의 최대 AUROC 0.6467은 전체 평가 자료의 Table 6에 명시되어 있어 유지합니다(L1128). 병원 자료의 0.6453과는 평가 집합이 다릅니다.
- R100의 Brier 점수만으로 Calibration reported를 yes로 바꾸지 않습니다.
- 명시 수준 판정: D23.
- 인용 비교 모델의 계열 포함 범위: D24.

제공된 범위에서 R102·R108의 추가 확정 수정은 제안하지 않습니다.

### 호출 13 (R110, R114, R115, R120)

제공된 R110·R114·R115·R120의 Studies, Tasks, Reporting 셀과 OPEN_ITEMS 10개를 대조했다. 셸 명령이나 외부 자료는 사용하지 않았다. 변경 셀 목록, D18–D25 결정문, 보충자료 및 AUROC_records는 제공되지 않아 해당 자료까지 검증했다고 볼 수 없다.

명백한 수정은 5셀이다. R114의 첫 입력 형식과 격자 폭, R115-T02의 사망 창 설명, R115-T03의 반복 간격 설명과 사망 창 설명이다. 연구 단위 변경을 따르는 Tasks 셀은 중복 기재하지 않았다. R120에서는 추가로 확정할 명백한 오류를 찾지 못했다.

미결 항목 판단:
- OI-393: 최대 AUROC는 빈칸 유지. 0.96과0.95의 충돌을 비충돌 ablation 값0.93으로 대체하지 않는다.
- OI-394: 비교 단계2 유지. 평가 코호트에서 재보정을 적합했고 독립 평가 부분을 명시하지 않았다.
- OI-399: Fully specified 유지. 포함 조건과 코호트 단위 혼용을 구분한다.
- OI-400: 현재 문자열에 주4시간 분석 조건이 이미 포함되어 있다. 보충자료의48·96시간 조건은 검증 보류.
- OI-401·402·403·623·624·625: 저자 결정 대기 대상으로 제안을 보류한다. 관련 원문은 “so no feature values were imputed.”(R115:813–814)이다. 요청된 D 번호의 정확한 대응표가 제공되지 않아 번호를 임의로 지정하지 않았다.

R114의 반복 예측 설계는 “continuously refines predictions throughout the ICU stay”(1439행)와 현재 Unclassified 값 사이에 재검토 여지가 있다. 다만 이 기술을 설계 명시로 인정하는 수준은 저자 대기 규칙과 겹칠 수 있어 변경값을 제안하지 않았다.

### 호출 14 (R123, R124, R135, R140)

제공된 R123, R124, R135, R140의 Studies·Tasks·Reporting 모든 코딩 셀을 대조했습니다. 수정 제안은 명백한 오류 3셀과 추가 근거 확인이 필요한 1셀입니다. 연구 단위 변경을 따르는 파생 셀은 중복 기재하지 않았습니다.

미결 항목은 요청에 따라 값 제안 없이 결정 번호만 표시합니다.

| 항목 | 결정 번호 |
|---|---|
| OI-502 | D22 |
| OI-503 | D24 |
| OI-626 | D22 |
| OI-689 | D20 |

유지 확인:
- R123의 최대 코호트 124326 hospital admissions는 1182–1183줄의 “124,326 admissions, representing 106,776 unique patients”와 일치합니다.
- R124의 최대 AUROC 0.8995는 1355–1359줄과 일치합니다. 코호트 사망률과 수치 AUPRC는 있지만 무작위·층화 분할 또는 평가 자료 사망률이 명시되지 않아 `AUPRC with the death rate = no`를 유지합니다(887–894, 1037–1038줄).
- R135의 최대 AUROC 0.855는 Table 1과 일치합니다(181–187줄). 환자의 복수 체류 제외도 명시되어 있습니다(106–107줄).
- R140의 최대 코호트 21139는 17903+3236과 일치합니다(373–374줄). 최대 AUROC 0.785도 일치합니다(972줄). 두 분할 기술이 달라 evaluation의 `Sources disagree`를 유지합니다(373–374, 960–963줄).

검수 한계: 112개 변경 셀 목록, 실제 AUROC_records·AUROC_pairs 행 및 일부 별도 보충자료는 제공되지 않았으므로 해당 목록별 검증이나 행별 완전성 확인은 하지 못했습니다.

### 호출 15 (R148, R150, R154, R157)

已逐项对照 R148、R150、R154、R157 所提供的 Studies、Tasks、Reporting 编码及原文。提出 2 个直接修改单元格，均涉及 R148 的 6A；未重复列研究级派生单元格。

未决项：
- OI-127：维持三个结束基准任务；主要最终时点评价支持现有 6E。History 不应由评价箱宽度推得。
- OI-128：第一输入形式维持 Not stated。
- OI-129：Grid width 维持空白。

重点核对：
- R148 的 ECE 定义为 accuracy–confidence 差异（235–238 行）；Brier 单独不足以认定保准，当前 Calibration reported=no 可维持。
- R150 明确逐小时预测 ICU 出院前死亡（178–183 行）；AUPRC 同时给出对应评价集死亡率基线（610–656 行），现值可维持。
- R154 的 Fig. 5 明示 empirical positive rate 与 predicted probability 的可靠性图（1650–1690 行），支持 Calibration reported=yes；仅有 AUPRC/ACC 比较，不支持 AUROC 模型比较。
- R154、R157 虽有分析队列死亡率，但未明示随机或分层分割，不能据此把 AUPRC with the death rate 改为 yes。

D21：R157 敏感度实验与最大 AUROC 的取值范围。

核验限制：提供材料没有 target_changed_cells.json 的具体清单、完整 D18–D25 决定文本，以及 AUROC_records、End_anchored 的当前行。因此不能确认这四项研究在 112 个变更单元格中的逐格覆盖，也不能审计未提供的记录行。

### 호출 16 (R159, R160, R161, R162)

R159–R162의 제공된 Studies, Tasks, Reporting 전체 셀을 원문과 대조했다. OPEN_ITEMS는 0개다. 변경 셀 목록은 제공되지 않아 rev13 변경 여부는 따로 구분하지 않았다.

명백한 오류는 1셀이다. R161의 결측 대치 방법에는 중앙값뿐 아니라 성별의 최빈 범주 대치도 포함해야 한다.

주요 유지 확인:
- R159: 최대 AUROC 0.82 유지(855–879줄). 위험 분포의 분리만으로 보정을 인정하지 않으므로 Calibration reported = no 유지(646–649줄).
- R160: 최대 코호트와 단위의 빈칸 유지. Table 10의 MIMIC-IV 사망 코호트 합계는 10,000명이지만(1555–1582줄), 표본 설명은 양성 2,152명과 음성 10,000명이다(1692–1694줄). G2에 따라 충돌을 임의로 해소하지 않는다. AUROC 비교 없음도 유지한다(736–739줄).
- R161: 보정은 calibration curves가 명시되어 있어 yes 유지(1194–1198줄). 수치 AUPRC와 평가 자료 사망률이 함께 있어 해당 yes도 유지한다(1100–1104줄). 비교 단계 5는 AUROC 차이의 신뢰구간으로 뒷받침된다(1142–1148줄).
- R162: 최대 AUROC 0.988 유지(186–195줄). 수치 AUPRC는 있으나 평가 자료의 사망률 또는 무작위·층화 분할이 명시되지 않아 AUPRC with the death rate = no 유지(774–776줄).

저자 결정 대기:
- R162의 끝에서 거꾸로 센 시간 및 생존자의 비끝기준 배치 관련 셀: D18.
- R159의 사망 정의 및 R160의 정확한 예측시점·사망 정의에 요구되는 명시 수준 관련 셀: D23.

위 대기 항목에는 변경값이나 유지 결정을 제안하지 않았다.

### 호출 17 (R163, R164, R168, R169)

제공된 R163·R164·R168·R169의 Studies, Tasks, Reporting 값을 원문과 대조했습니다. 셸 명령이나 외부 자료는 사용하지 않았습니다. 변경 셀 목록과 AUROC_records·End_anchored 실제 행은 제공되지 않아 해당 행의 전수 확인은 하지 못했습니다.

수정 제안은 6셀입니다. R163의 일반 재원기간 제한은 최소 ICU 재원기간으로 인정할 수 없습니다. R168은 끝 기준 예측시점을 명시하지 않았으므로 R15에 따라 단일 시점으로 변경하도록 제안합니다. 위 JSON의 note는 통합 작업을 위한 설명입니다.

미결 항목:
- OI-131: D22
- OI-166: D22
- OI-167: D22
- OI-227: D22
- OI-298: D22
- OI-390: D22
- OI-496: D22
- OI-627: D22
- OI-628: D22
- OI-748: D21
- OI-749: D21
- OI-175: 현재 Reporting 값 `Stated` 유지. R164 원문 803–809줄은 “we conduct paired bootstrap significance tests using the test-set predictions” 및 “The 95% confidence interval is determined using the 2.5th and 97.5th percentiles of the bootstrap difference distribution”이라고 명시합니다. Table 3의 AUROC 차이와 95% CI도 직접 보고되어 있습니다(563–575줄 등). 별도 ledger 채널 구축 여부는 워크북 구조 작업입니다. 개별 모델의 SD는 CI나 SE가 아니므로 비교 단계 3을 높이는 근거로 사용하지 않았습니다.

R169의 현재 최대 AUROC 0.881은 free-form 모델 변형의 사망 AUROC로 직접 확인됩니다(747–751줄: “0.876 vs. 0.881 for mortality”). 하위군 값 0.887은 G16에 따라 제외합니다. 24시간 horizon의 0.884 포함 여부는 위 D21에 따릅니다.

D18–D25의 원문 결정 파일은 제공되지 않았으므로, 위 D21·D22 번호는 요청에 나열된 주제 순서에 대응시켰습니다. 나머지 제공 셀에서는 추가로 확정할 명백한 오류를 찾지 못했습니다.

### 호출 18 (R171, R172, R173, R176)

제공된 R171·R172·R173·R176의 Studies, Tasks, Reporting 전체 셀을 대조했다. 셸이나 외부 도구는 사용하지 않았다. 위 JSON의 중국어 note 두 항목은 각각 “동일 코호트의 수치 충돌이므로 G2에 따라 수와 단위를 비움”을 뜻한다.

명백한 오류는 R176 최대 코호트와 단위 2셀이다. 142628+13838=156466이지만 표2와 방법은157883을 보고하므로 빈칸으로 제안한다. R176의 AUPRC는 수치가 있으나 평가 자료 사망률이나 무작위·층화 분할이 명시되지 않아 현재 no를 유지한다. 연구 단위 변경에 따른 Tasks·Reporting 파생 셀은 중복 제안하지 않았다.

미결 항목은 다음과 같이 처리한다.

- OI-168, OI-228, OI-299, OI-637: CDSL 추가 없이 현재 ICU 과제 최대 AUROC 0.922 유지 제안.
- OI-300–OI-306: 같은 CDSL 적격성 문제다. 과제를 추가하지 않으므로 새 과제 셀도 만들지 않는다. 원문은 “first five days of hospitalization data”(R173:311)이며 ICU 과제로 명시하지 않는다.
- OI-391, OI-499, OI-629: Interpolation 잠정 유지. 비교 모델의 평균 대치까지 연구 단위 처리에 포함하는 규칙이 필요하다.
- OI-630–OI-636: D01로 해결된 과거 decompensation 항목이다. 원문은 “clinical decompensation”(R173:270–272)으로 쓰며 사망으로 정의하지 않는다. 삭제 결정을 유지하되 현재 R173-T01은 재번호된 IHM48이므로 삭제하면 안 된다. 현재 과제는 “in-hospital mortality based on the first 48 h of ICU stay”(R173:264–266)에 해당한다.
- OI-719, OI-734: D20.

rev13 변경 셀 목록, AUROC_records 및 D18–D25 결정문 전문은 제공되지 않았다. 따라서 변경 112셀의 식별·완전성, AUROC_records 누락 여부, 성인 연령 문제 이외 항목의 정확한 D 번호는 확인할 수 없다. 위에서 지적한 사항 외에는 제공 자료에서 확정할 명백한 추가 오류를 찾지 못했다.

### 호출 19 (R177, R180, R181, R182)

제공된 R177·R180·R181·R182의 Studies, Tasks, Reporting 전체 셀을 원문과 대조했습니다. 명백한 오류로 R182의 최초 온라인 출판연도 1셀을 제안합니다.

미결 항목은 OI-712·OI-723을 D23, OI-750을 D21로 보류했습니다. JSON의 D 번호는 셀에 입력할 범주값이 아니라 저자 결정 참조입니다. OI-750의 현재 AUROC_records 값은 제공되지 않아 null로 표시했습니다.

R177의 Brier 점수만으로 Calibration을 yes로 바꾸지 않았으며, 수치가 인쇄되지 않은 R182의 그림에서 AUROC를 추정하지 않았습니다.

제공되지 않은 rev13 변경 셀 목록, 과거 미결 101건, AUROC_records 전체 및 보충자료는 검증 범위에 포함하지 못했습니다. 그 밖의 제공 셀에는 명백한 오류에 해당하는 추가 변경을 제안하지 않습니다.

### 호출 20 (R183)

R183의 제공된 Studies·Tasks·Reporting 전체 셀과 OI-730을 원문에 대조했습니다. 추가 수정이 필요한 명백한 오류는 확인하지 못했습니다. rev13 변경 셀 목록과 AUROC_records 실제 행은 제공되지 않아 해당 셀의 변경 전후 검증은 포함하지 않았습니다.

- OI-730: D23·D24. 저자 결정 대기 항목이므로 계열 변경값은 제안하지 않습니다. 본문은 XLNetCNN에 대해 “convolution-based local feature extraction”만 기술합니다(902–904줄). 참고문헌 제목에는 “combining global context understanding of xlnet with local context capture through convolution”이 있습니다(1279–1281줄).
- 사망 정의의 현재 충돌 코딩은 유지합니다. “death during ICU stay”(49줄)와 “died during the hospital stay”(631–632줄)가 상충하므로 6D 및 Reporting D의 Not stated가 타당합니다.
- 최대 AUROC 0.891은 Table 3과 일치합니다(888줄). 수치 AUPRC는 있으나 평가 자료의 정확한 사망률은 제시되지 않아 AUPRC with the death rate = no를 유지합니다.
- “over 60,000 ICU admissions”(740–741줄)은 데이터베이스의 근사 규모이며 실제 분석 코호트 수가 아니므로 Largest cohort의 빈칸을 유지합니다.

VERDICT: ISSUES_FOUND
