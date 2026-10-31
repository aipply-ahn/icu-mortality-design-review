# 라운드 14 검수 (Claude)

## 확인한 범위
- 기준 워크북: `revisions/rev15_v5.88/Additional_File_1_rev15.xlsx`. 제안의 current는 모두 이 워크북의 셀 값과 대조해 일치를 확인했고, 제안 값은 같은 열에 이미 있는 범주만 썼습니다.
- (가) rev15 변경 셀 7개(`target_changed_cells.json`): 원문과 모두 일치합니다(R23, R123, R31-T01, R52-T01, R29 두 칸).
- (나) 미결 항목 97개(`target_open_items.json`, rev08 제기): 모두 원문을 다시 읽었습니다. 결과는 수정 제안 10건(OI 기준; error 7, ambiguous 3, 셀 14개), 저자 결정 대기 14건(D19 6, D21 2, D22 1, D23 5), 유지 73건(D23(2)에 걸리지만 어느 선택에서도 결과가 같은 OI-455 포함)입니다.
- D01–D17과 CODING_RULES.md는 확정 규칙으로 적용했습니다. D18–D25에 걸린 항목은 제안하지 않고 D 번호만 적었습니다.

## 오류(수정 제안, type=error)
- OI-404: Studies R117 Year 2025 → 2026 (D10=A; ETM106 L3, L6, L57). 연구 번호 재정렬은 D10에 따라 구조 단계 마지막에 합니다.
- OI-501: Studies R12 Year 2017 → 2018 (EHM217 L1), R89 Year 2023 → 2022 (EHM076 L2). D10=A가 아직 반영되지 않았습니다.
- OI-501: R157-T01이 D07=A 반영에서 빠졌습니다. Tasks 6B 'Not stated' → 'Once, with a set gap before the end', 6B Detail 빈칸 → '0–6 h before', Reporting B 'Not stated' → 'Stated'. T02, T03은 이미 이 값입니다(ETM156 L180-183, L291-294).
- OI-406–409: R1-T01 6D 'Not stated' → 'Death before the end of the stay', 6D Detail → 'ICU stay', Place of death counted → 'ICU death', Reporting D → 'Stated'. 보고서가 과제를 "ICU mortality prediction"이라고 부릅니다(EHM209 L97-98, L549-550). R30과 R177-T01 선례를 따랐습니다.
- OI-423: Studies R31 Algorithm families 'Regression' → 'Deep learning; Regression'. 2층 LSTM이 CNTF와 함께 학습되고, 그 표현 위에 lasso LR을 적합합니다(EHM017 L457-468, L502-506, L800-803). G7/G11과 R81 선례를 따랐고, Tasks 행은 연구 값을 따릅니다.

## 애매한 값(type=ambiguous, 규칙 결정 필요)
- OI-426, OI-427: R31-T01/T02 6C 'Everything since ICU admission' → 'Not stated'. 원문의 누적 기점은 병원 체류뿐입니다(L617-618, L804-807, L838-841, L859-861). 6C에 '병원 입원 이후 전부' 범주가 없어서 G12대로 하면 밝힌 이력을 잃습니다. 범주를 둘지 정해야 합니다.
- OI-499: Studies R173 Missing values filled by 'Interpolation' → 'Mean or median; Interpolation'. 다시 돌린 비교 모델 MeTra의 전체 평균 채움(EHM174 L589-590)도 연구 단위에 셀지(R74 선례)를 정하는 규칙이 문서로 없습니다.

## 저자 결정 대기(제안 안 함)
- D19: OI-490–495 (R99 표 5–7).
- D21: OI-456, OI-457 (R56-T01, 12–48시간 민감도 평가를 과제로 볼지).
- D22: OI-405 (R1-T01 결측 기록 삭제).
- D23: OI-397 (R103), OI-398 (R107), OI-421 (R28), OI-434 (R39), OI-445 (R49), 모두 Specification: evaluation. OI-455 (R55)는 D23(2)에 걸리지만 어느 선택에서도 '부분'이라 유지로 둡니다.
- D18(범위 참고): R21-T01 6A Detail.

## 범위 밖 참고(제안 없음)
- R84-T01 6A는 R89-T01과 같은 벤치마크 제외 규칙(다중 ICU 체류, 전동)을 쓰는데, G13 값이 아닌 'Still in the ICU and alive at the prediction time'입니다.
- R81의 CAE+분류기 AUROC 값은 Tree ensemble, LR, SVM 칸에 들어가 있습니다. 두 단계 모델의 하위 계열을 정하는 규칙이 없습니다. 최대값이 바뀌지 않아 그림 7에는 영향이 없습니다.
- R44-T02 6E 셀은 'Only the record placed before the end'인데, End_anchored 비고에는 "D15 codes 6E as 'At selected prediction times only'"라고 되어 있습니다. 비고 문구를 정리해야 합니다.
- R20-T01/T02(1y, 30d)는 6D가 'Not stated'인데 Death window(8760, 720)는 들어 있습니다. 기점을 밝히지 않아서인지 확인이 필요합니다.
- OI-467에서 거론된 R27, R31, R90, R164의 input processing 'Fully specified'(결측 처리 Not stated)는 이번에 R69만 확인했습니다.

## 항목별 근거
### fork A: rev15 변경셀 7개 검증

- **Studies R23 Algorithm families 'Deep learning; Regression'**: 맞습니다. 사망 과제 모델 TimeNet-48(0.852)은 RNN 특징 위에 LASSO 선형 사상을 학습한 모델입니다("We consider a linear mapping from input TimeNet features zτ to the target label ... LASSO-regularized loss", EHM025 L285-293). 보고서는 자체 LR, HN-LR도 사망 과제에서 평가했습니다(L767-773, 그림 12). 표 1의 LR, LSTM은 [10]에서 옮겨 온 값이라("results of LR and LSTM are taken from [10]", L617-618) 모델 비교 'No model comparison'은 그대로입니다.
- **Tasks R23-T01 G. Algorithm families**: 연구 단위와 같이 맞습니다.
- **Studies R123 step '4. ... CI or SE for each model'**: 맞습니다. 같은 환자 단위 7:2:1 분할과 같은 시험 세트에서 평가했습니다("All results presented are based on the test set", EHM120 L662-664). 조기 종료는 검증 세트에서 했고(L1333-1335), 모델마다 부트스트랩 95% CI가 있습니다(L660-661, 표 A2 L1497-1530: GRU 0.94 (0.93, 0.94), LSTM 0.93 (0.92, 0.94) 등). 쌍별 차이의 불확실성은 없으므로 5단계는 아닙니다.
- **Tasks R31-T01 6A Detail 'another selection based on later events'**: 맞습니다(D13). 선택 규칙은 "adult patients with length-of-stay longer than 7 days, and 50% of them deceased"입니다(EHM017 L576-578). ICU 체류라고 하지 않은 재원기간 기준이라 R7에 따라 병원 체류로 읽고, 'ICU stay longer than the prediction time'은 해당하지 않습니다.
- **Reporting R52-T01 B 'Stated'**: 맞습니다. "The prediction has to use data available only within 24 h of admission."(EHM038 L29-30, L111-113). D16=B는 설계만 분류 불가로 둔 결정이고 B와는 관계가 없습니다.
- **AUROC_records R29 | day28 | Recurrent network '0.8382; 0.8451; 0.8368; 0.8505'**: 맞습니다. 본문에 "LSTM: 0.8382 ± 0.0158, and eLSTM: 0.8451"(EHM015 L592-594), 그림 5에 "LSTM (AUC = 0.8368) eLSTM (AUC = 0.8505)"(L762-767)가 있습니다.
- **AUROC_records R29 | day28 | Tree ensemble '0.8282; 0.8249'**: 맞습니다. 본문 RF 0.8282(L592), 그림 5 "RF (AUC = 0.8249)"(L762)입니다.

### fork A: 미결 항목

- **OI-393 (R114-T01 Largest AUROC of the task, 지금 빈칸): 유지.** Full AGFN의 사망 AUC는 0.96(L62, 표 2 L976, 표 3)과 0.95("raising the mortality AUC to 0.95", EHM112 L1209-1210)로 실제로 상충합니다(R16). G2에 따라 빈칸이 맞습니다(R35-T03 선례). 0.93을 쓰면 과제 최대값을 실제보다 낮게 적게 됩니다. 어느 값을 택해도 과제 최대는 0.95 이상이기 때문입니다. D07=A로 R114-T01은 분류 불가가 되었고, AUROC_records 행도 이미 없습니다.
- **OI-394 (R115 step '2. ... six alignment conditions'): 유지.** 하이퍼파라미터는 "tune the model architecture and hyperparameters on the development test"로 개발 검증 분할에서 조정했고(EHM191 L845-847, L743-745), 이 분할 자체가 평가 코호트입니다. 등위 보정(isotonic)도 "A random sampling of 10% for each validation cohort (i.e., development validation split, external, temporal, and prospective) was used for model calibration"으로 평가 코호트에서 적합했습니다(L871-875). 그래서 등위 보정을 어떻게 보든 3단계(조정과 평가 분리)는 충족되지 않습니다.
- **OI-397 (R103 Specification: evaluation): D23 보류.** '평가 완전'의 요소 목록 문제입니다(검증 세트를 조정에 어떻게 썼는지 밝히지 않음). 지금 값은 'Partly specified'입니다.
- **OI-398 (R107 Specification: evaluation): D23 보류.** 분할 단위가 밝혀지지 않은 점이 R49와 같은 문제입니다. 지금 값은 'Partly specified'입니다.
- **OI-399 (R110 Specification: who is included 'Fully specified'): 유지.** 포함 기준이 모두 인쇄되어 있습니다: "patients aged over 18 years ... first 48 hours ... remained in the ICU for at least 48 hours and had at least one clinical note"(EHM105 L519-523). 단위 이름이 엇갈리는 것("24,070 ICU admissions", "20,713 patients survived", "16,996 ICU stays", L524-530)은 같은 수에 붙은 이름이 다를 뿐 포함 기준이 상충하는 것은 아닙니다. 이 문제는 이미 'Largest cohort unit = not stated'로 처리되어 있습니다.
- **OI-400 (R115 Cohort restrictions as reported): 유지(이미 반영됨).** rev15 목록에 4시간 주 분석 코호트 4개의 "ICUstay>=8h and<=30days || Required HR/RR/SBP/DBP/temperature/SpO2 records || Known basic information and outcomes"가 들어가 있습니다. 근거: "patients were excluded if they had missing records of basic information ... ICU for less than 8 h or more than 30 days were excluded"(EHM191 L710-716).
- **OI-401, OI-402, OI-403 (R115-T01–T03 Reporting F 'Stated'): 유지(D03=A 반영됨).** Tasks E는 'None (stated)'입니다. 근거: "model is engineered to not require data imputation for missing values"(L124), "This approach removed the need for imputation"(L810).
- **OI-404 (R117 Year): 수정 제안 2025 → 2026 (D10=A).** "Vol. 1, Issue 1, March 2026", DOI "…JICS_2026_1_8", "© 2026"(ETM106 L3, L6, L57)이며, 2025년 날짜는 없습니다. 번호 재정렬은 D10에 따라 구조 단계의 마지막에 합니다.
- **OI-501 (구조 변경 묶음): 대부분 반영됨. 두 가지가 남았습니다.**
  - R114-T01을 분류 불가로(D07): 반영됨(Design Unclassified, 6B, 6E Not classified, AUROC_records 행 없음, Studies Unclassified 1).
  - R157을 끝 기준으로(D07): T02, T03은 반영되었으나 **T01이 누락**되었습니다. Tasks 6B 'Not stated', 6B Detail 빈칸, Reporting B 'Not stated'입니다. D07=A는 세 과제 모두 'Once, with a set gap before the end'로 정했고, last-available-timepoint 프로토콜은 세 과제에 공통입니다(ETM156 L180-183, L291-294). 3셀 수정을 제안합니다.
  - R54(D06=B 끝 기준, D11=A 4과제): 반영됨(R54-T01–T04 End-anchored, History 16/24/48/8, Studies 끝 기준 4).
  - R76(D05=A): 반영됨(T01–T05 End-anchored, End_anchored 5행).
  - R31-T02(D06=B): 반영됨.
  - R12-T03(D09=A): 반영됨('Once, at a random time during the ICU stay', 단일 시점).
  - R10(D08=A): 반영됨(T01 TS 끝 기준, T02 full 단일 시점, Studies 1/1).
  - 연도: R12 2017과 R89 2023이 아직 반영되지 않았습니다. D10=A에 따라 R12 → 2018("AMIA Annu Symp Proc . 2018 Apr 16;2017", EHM217 L1), R89 → 2022("Available online 21 December 2022", EHM076 L2)로 수정을 제안합니다. R117은 OI-404에서 다룹니다. R49는 D10=A에 따라 2021 유지입니다.
## Fork B (R1, R5, R20, R21, R28, R29, R31) 미결 항목

- **OI-405 (R1-T01, Reporting F. Missing-value handling)**: D22 보류. 결측 기록 4개 삭제(EHM209.txt L126-127 "four entries were removed due to the presence of missing values")를 결측 처리 명시로 볼지는 D22(옵션 B에서 R1-T01 F → Stated)에 걸림. 제안 안 함.
- **OI-406–409 (R1-T01, 6D / 6D Detail / Place / Reporting D)**: 수정(error). 라벨 변수는 "The occurrence of death"(L172)뿐이나 보고서가 과제를 "ICU mortality prediction"(L97-98), "predicting ICU mortality"(L549-550)로 부름. R30과 rev15 R177-T01 선례(과제 이름 'ICU mortality'만 → ICU stay, ICU death)에 따라 6D 'Death before the end of the stay', Detail 'ICU stay', Place 'ICU death', Reporting D 'Stated'.
- **OI-410–415 (R5-T01/T02/T04/T05/T07/T08, 6A Detail)**: 유지(keep). rev15 값이 이미 D13=A의 'another selection based on later events'(답 'Chosen by what happened after that time')임.
- **OI-416 (R20, Single-time-point prognosis tasks)**: 유지(keep). D04=A가 반영되어 R20-T01(1y, 8760), R20-T02(30d, 720), R20-T03(IHM48)이 있고 연구 값 3. 근거 EHM010.txt L829-831 "experiment done with multitask learning of in-hospital mortality, 30-…". (범위 밖 참고: R20-T01/T02의 6D가 'Not stated'인데 Death window는 8760/720이 들어 있음. 기점 미명시 때문인지 통합자가 확인 바람.)
- **OI-417, OI-418 (R21-T01, 6E / Reporting E)**: 유지(keep). rev15에서 이미 Single-time-point, 6E 'The one record of each ICU stay', Reporting E 'Set by the design'(R15 적용; 끝 배치는 "three latest SOFA scores" 입력으로만 암시, EHM202.txt L35, L424). 같은 과제의 6A Detail('ICU stay longer than the prediction time')은 D18 보류.
- **OI-421 (R28, Specification: evaluation)**: D23 보류(평가 '완전'의 요소 기준). 현재 'Partly specified' 그대로 둠.
- **OI-422 (R29-T01, 6A Detail)**: 유지(keep). 코호트 규칙 "length of stay ≥10 days"(EHM015.txt L159-161)는 ICU/병원 구분 없는 재원기간 → D13=A의 'another selection based on later events'가 이미 들어 있음.
- **OI-423 (R31, Algorithm families)**: 수정(error). 'Regression' → 'Deep learning; Regression'. 2층 LSTM이 CNTF와 함께 학습되는 정칙화 성분(EHM017.txt L457-468, L502-506)이고 그 표현으로 lasso LR을 적합(L800-803). G7/G11(학습되는 특징층은 모델의 일부), rev15 R81(CAE+분류기에 Deep learning) 선례. AUROC_records 칸은 분류기 계열 유지. 텐서 분해 자체의 'Other' 추가는 규칙 근거가 없어 제안 안 함.
- **OI-424 (R31-T01, 6A Detail)**: 유지(keep). "adult patients with length-of-stay longer than 7 days"(L577-578)는 구분 없는 재원기간 → 'another selection based on later events'(D13=A) 이미 반영.
- **OI-425 (R31-T02, 6A Detail)**: 유지(keep). D06=B로 끝 기준(퇴원 시점) 과제이며 "at discharge … data accumulated over the whole hospital stay"(L838-841)로 체류 끝까지의 자료를 요구 → G13 우선 규칙에 따라 'EHR data to the end of the ICU stay required'(다른 끝 기준 과제 R10, R76 등과 같은 세부). 세부 이름의 'ICU stay'와 원문의 'hospital stay'가 다르다는 점만 참고.
- **OI-426, OI-427 (R31-T01/T02, 6C)**: 애매(ambiguous) 제안 'Everything since ICU admission' → 'Not stated'. 누적 기점은 병원 체류뿐(L617-618 "over the hospital stay", L804-807, L838-841, L859-861 "early stage of the hospital admission"), ICU 입실 기점은 원문에 없음. 6C에 '입원 이후 전부' 범주가 없어 G12(ICU 기점 명시 시에만 ICU 기점 값)와 맞추면 Not stated이나 밝힌 이력을 잃음. 범주 결정 필요. 채택 시 Reporting C도 따라 바뀜.
### Fork C (R37, R39, R41, R43, R44, R45, R49, R52) — 제안 0건

- OI-428, OI-429 (Studies R37 Largest cohort 33678 / unit 'patients'): **유지(keep)**. "We process the raw data according to Harutyunyan et al. We use the cohort of 33,678 unique patients." (EHM024.txt L364-365). 과제별 표본 수는 부록에만 있다(L370-371). 33,678명은 Harutyunyan 벤치마크의 decompensation 코호트 환자 수와 같고(R88 근거 EHM074 L150-153의 '33,678 patients'), R37-T01(decompensation)은 D01=C 기준에 따라 사망 과제로 남아 있으므로 G3의 '분석한 수'로 볼 수 있다. 바꿀 근거 없음.
- OI-430–OI-433 (Reporting R39-T01–T04 F. Missing-value handling 'Stated'): **유지(keep)**. 이미 D03=A가 반영됨(Studies 'None (stated)', Tasks E 'None (stated)', Reporting F 'Stated'). 근거: "Because only the observed values are embedded into vectors, we don't need to impute the missing values and thus avoids the imputations bias." (EHM027.txt L22-23).
- OI-434 (Studies R39 Specification: evaluation 'Partly specified'): **D23 보류**. '평가 완전'의 요소 목록은 저자 결정 D23(1)에 걸려 있어 제안하지 않음.
- OI-435 (Tasks R41-T01 6A. Detail 'another selection based on later events'): **유지(keep)**. D13=A 반영 값. 근거: "We require two or more encounters because we remove the last encounter while making predictions, requiring us to have at least one other encounter with data." (EHM029.txt L186-188) — ICU 체류 길이가 아닌 이후 사건 기반 선택.
- OI-436–OI-438 (Studies R43 Largest AUROC 빈칸, Tasks R43-T01 Largest AUROC 빈칸, J 'None of these'): **유지(keep)**. D17=A(근사값 미사용). 근거: "the Joint-VRNN method uses 2% labels to obtain 80% AuROC for 1-year mortality prediction" (EHM031.txt L411-412), 그림 곡선을 읽은 근사값뿐이고 수치 AUROC 없음.
- OI-439–OI-442 (Studies R44 End-anchored 1, Tasks R44-T02 Design 'End-anchored prediction', R44-T01 Largest AUROC 0.85, R44-T02 0.88): **유지(keep)**. D15=A 반영 값. 근거: "we also evaluated the predictive performance relative to the time of discharge (figure 3). At time of discharge from the ICU, the model achieved an AUROC of 0·88 (0·87–0·89) in the holdout test dataset" (EHM199.txt L299-302); 입실 후 시간 순 평가 최대 0·85 (L431 표 행). 참고(범위 밖, 제안 없음): R44-T02 6E는 'Only the record placed before the end'인데 End_anchored 시트 비고는 "D15 codes 6E as 'At selected prediction times only'"라고 적어 서로 다르다. 같은 세부('at several times before the end')를 가진 다른 끝 기준 과제(R28-T02 등)도 'Only the record placed before the end'라 워크북 관례로 보이며, 비고 문구만 정리하면 된다.
- OI-443, OI-444 (Studies R45 / Tasks R45-T01 Largest AUROC 빈칸): **유지(keep)**. D17=A 반영(AUROC_records의 R45 행도 없음). 근거: "our model could provide comparable performance, where AUC-ROC≈0.82 and AUC-PR≈0.46" (EHM032.txt L360-362).
- OI-445 (Studies R49 Specification: evaluation 'Partly specified'): **D23 보류**. D23(1)이 바로 R49를 다룸. 근거 문장: "we split the data based on class distribution with 70%/10%/20% ratio" (EHM198.txt L343).
- OI-446 (Studies R49 Year 2021): **유지(keep)**. D10=A(R49는 2021 유지). arXiv 표기 "arXiv:2011.12349v2" (EHM198.txt L43)는 선행 프리프린트이며 D10=A가 저널 연도를 택함.
- OI-447–OI-452 (Studies R52 단일 시점 0 / 분류 불가 1, Tasks R52-T01 Design 'Unclassified', 6B 'Not classified (number of records not stated or conflicting)', 6E 'Not classified', Reporting E 'Not stated'): **유지(keep)**. D16=B(분류 불가 유지). 근거: "in our implementation we use it at pre-processing stage to balance our classes" (EHM038.txt L646-647), 표의 Death=1 "4779(10%)" → "43017(50%)" (L695-710). 인공 표본이 평가 자료에 섞였을 수 있음.
### Fork D (R54, R55, R56, R59, R60, R65, R69, R70) — 제안 0건

- **OI-453, OI-454 (R54-T01 6C. Detail, History (h))**: 유지(keep). D11=A(창마다 별개 과제)와 D06=B(R54 끝 기준)가 rev15에 이미 반영됨: R54-T01 mort16(History '16', 6C Detail 'another length'), T02 mort24('24 h'), T03 mort48('48 h'), T04 mort8('another length'), 모두 End-anchored. 근거 EHM041.txt L988 "Table 5. Performance of the GRU model with different observation windows (TO = 8/16/24/48)", L821-822. 16 h, 8 h는 6C Detail 범주에 없어서 'another length'가 맞음.
- **OI-455 (R55 Specification: who is included)**: 유지(keep), D23(2) 관련. 현재 값 'Partly specified'. 원문 EHM042.txt L187-193 "we extract the MIMIC IV dataset using a modified version of the preprocessing pipeline introduced in [9] ... This results in 31,544 ICU stays, of which two are removed as outliers". 인용한 파이프라인을 고쳐 썼다고만 하고 포함 기준은 인쇄하지 않음. 11라운드에서 이미 '부분'으로 바꿨고, D23의 어느 선택지(A/B/C)에서도 R55는 '부분'으로 남음. 일반 규칙은 D23 결정을 기다림.
- **OI-456, OI-457 (R56-T01 History (h), First prediction)**: **D21 보류**(제안 안 함). 원문 EHM043.txt L608-614 "we further report the prediction performance at different time periods after the ICU admission, ranging from 12 to 48 hours ... all the predictions have only access to the respective (limited) time frame", L732-735 "Figure 3 depicts the evolution of both the AUROC and AUPRC from 12 to 48 hours (in steps of 2 hours)". 수치는 그림에만 있음(R23). 예측 시점과 관찰 창을 바꾼 민감도 평가를 별개 과제로 볼지(D11=A를 어디까지 적용할지)는 D21(2)의 결정 사항. 현재 값(History '48', First prediction 48)은 그대로 둠.
- **OI-458 (R59 Alarm use simulated)**: 유지(keep) 'no'. 원문 EHM197.txt L327 "In the mortality prediction model, 12 hours before the event, the alarm is turned on with only the 12-hour model", L329 "An illustrative example of the prediction of the models ... threshold ... set by a sensitivity of 0.85". 환자 한 명을 예시로 보인 그림이고, 평가 집단에서 경보를 모의하거나 결과를 집계하지 않음. 코드북(Columns: "the study simulated alarms from the model output")은 모의를 요구함. 원문에 명시된 것만 인정하는 규칙에 따라 'no' 유지.
- **OI-459–OI-464 (R60-T01 6A, 6A Detail, 6C, 6C Detail, History, Reporting C)**: 유지(keep). 원문 EHM046.txt L271-272 "predict whether the patient died in 48 hours after the admission", L289-290 "mortality label in 48 hours, which means whether the patient dies in hospital before discharge", L349-351 "keep the temporal value frequency of 48 hours before discharge", L427-429 "non-chronic patients, we only include clinical notes within 48 hours before discharge. For chronic patients, clinical notes since the patient was admitted to hospital will be introduced in addition", L638-639 "patients stayed in the ICU for at least 48 hours are selected".
  - 예측 시점 배치가 상충함(입원 후 48시간 대 퇴원 전 48시간). 이미 6B 'Not stated', Reporting B 'Not stated', Specification: task 'Sources disagree'로 처리되어 있음.
  - 6A 'Chosen by what happened after that time'와 Detail 'another selection based on later events': 퇴원 시점에 맞춘 입력과 ICU 48시간 이상 조건이라 G13과 D13=A에 맞음.
  - 6C 'Several lengths combined'와 History '48': 시계열·노트는 48 h이고 만성질환자는 입원 이후 노트를 더하므로 맞음. 두 독해 모두 48 h 길이는 같아 상충이 아님.
  - Reporting C 'Stated'도 맞음.
- **OI-465, OI-466 (R65 Validation (strongest route), Validation details)**: 유지(keep) 'Only on the same data'와 빈칸. 초록 EHM051.txt L19-21에는 "Data is split temporally, and evaluations utilize tenfold cross-validation (stratified splits) followed by simulated prospective hold-out validation"이라고 되어 있음. 그러나 방법 L130-135는 "the data set is split 80/20%, utilizing the larger cohort for cross-validation and smaller cohort for simulated prospective hold-out testing"뿐이고 기간 경계나 시간 순서를 밝히지 않음. 'simulated prospective'는 보지 않은 hold-out을 뜻하는 표현으로도 쓰임(L99-100). 시간 분할(R18)이 명시되었다고 볼 수 없음.
- **OI-467 (R69 Specification: input processing)**: 유지(keep). rev15 값이 이미 'Partly specified'여서 질문이 해소됨(Missing values filled by 'Not stated'와 일치). 같은 질문에 걸린 R27, R31, R90, R164는 이 fork의 범위 밖임. rev15 'Fully specified'는 9편.
- **OI-468 (R70 Algorithm families)**: 유지(keep) 'Deep learning; Survival model'. 규칙 R22(신경망 생존 모델은 구조로, Cox·생존 나무 같은 고전적 생존 모델은 Survival model)를 적용함. 원문 EHM057.txt L742-778: CHP·cs-Cox·Fine-Gray(Cox 계열)와 RSF("random forests model for the analysis of survival data")는 Survival model. DeepSurv("deep neural network"), DRSA("deep recurrent"), DeepHit, Dynamic DeepHit, 제안 모델(LSTM 인코더, L339)은 Deep learning.
- **OI-469 (R70 Calibration reported)**: 유지(keep) 'no'. 경계 사례임. 원문 EHM057.txt L733 "Comparison of survival curves between the proposed model and benchmark models", L815-817 "the achieved survival curves of our proposed model ... are closer to the real survival curves". 그림은 모델 간 곡선 모양을 비교할 뿐, 예측 곡선을 어떻게 만들었는지(집단 평균인지), 'real' 곡선이 무엇인지, 위험군별 예측과 관측의 일치를 밝히지 않음. 평가 지표는 c-index뿐임(L808-810). G10(예측 사망위험과 관측 사망빈도의 일치)을 명시했다고 볼 수 없음. 저자가 집단 수준의 예측 대 관측 생존곡선 비교도 보정으로 인정하는 규칙을 원하면 'yes'로 바뀔 수 있음.
## Fork E (R74, R75, R78, R81, R83, R89, R90, R95, R97, R99, R164, R173)

- **OI-470–473 (R74, R74-T01–T03 Form)**: 유지(keep), 현재 값 'Events in the order recorded'. 입력은 진찰 시점마다 남은 기록을 순서대로 둔 것이다. "The EHR data consists of patients' time-ordered records ... Xp = [Xp1,…,XpTp] ... Tp is the number of records"(EHM060 L243-252)이고, "Different physiological variables ... are examined at different times"(L46-48), 그림 1은 "Record 1…"로 보여 준다. 격자, 재표본추출, 간격을 맞췄다는 말이 없으므로 시간 격자가 아니라 기록 순서 사건(S2 'events in the order recorded')이다.
- **OI-474, OI-475 (R75 End-anchored tasks, R75-T01 History)**: 유지. D11=A(창마다 다른 과제)가 이미 반영되어 있다. R75-T01–T04가 각각 16/24/48/8 h이고 End-anchored 4. 근거: "a fixed time window W (8h, 16h, 24h, and 48h)"(EHM062 L202).
- **OI-476 (R78 Algorithm families)**: 유지, 'Deep learning; Survival model'. 규칙 R22에 따라 New-DL은 "feed-forward neural networks ... partial likelihood"(ETM065 L145-148)이므로 Deep learning이고, New-Cox와 New-RSF는 고전적 생존 모델이므로 Survival model이다("The Cox regression, random survival forest (RSF), and DL methods", L43).
- **OI-477 (R81 Algorithm families)**: 유지. 현재 값에 이미 'Deep learning'이 들어 있다(CAE: "used a CAE model to learn latent feature representation. Afterward, we applied shallow classifiers", EHM067 L481-486, G7/G11). 남은 문제: CAE+분류기 값(표 4, L617-640: 0.7486, 0.8638, 0.6989, 0.7621, 0.509, 0.4472)이 지금 AUROC_records의 Tree ensemble, LR, SVM 칸에 섞여 있다. 두 단계 모델의 하위 계열을 정하는 채택 규칙은 없다(D18–D25에도 해당 없음). 각 칸의 최대값과 첫 값은 바뀌지 않아 그림 7에는 영향이 없다. 그래서 제안하지 않고 통합자 판단에 맡긴다.
- **OI-478 (R83 Largest AUROC)**: 유지, 0.78. R83-T02의 최대값은 표 2의 0.785(L664)와 본문의 0.789(L532)가 서로 다르다(G2). 그래서 과제 값은 빈칸이고, 연구 최대값은 남은 과제 값으로 다시 계산했다(R83-T03 0.78, L533/L687). R35 선례와 같다(R35-T03 빈칸, 연구 최대 0.933 = R35-T02).
- **OI-479 (R90 Largest cohort)**: 유지, 30000. "50 hospitals were randomly selected ... then 600 patients were randomly selected from each hospital. Patients from each hospital were split into training, validation"(ETM079 L151-153). 인쇄된 정확한 병원별 분석 수(600)를 50개 병원에 대해 더한 값이다. G3에서 분할을 더하는 것과 같은 산술이고 근사치가 아니다.
- **OI-483 (R89-T01 6A)**: 유지. 현재 값 'Chosen by what happened after that time' / 'another selection based on later events'(D13). "any admission with multiple ICU stays or ICU unit transfer is excluded"(EHM076 L234-236): 같은 입원 안의 이후 ICU 체류나 전동은 예측 시점 뒤의 정보이므로 G13에 해당한다. 참고(범위 밖): R84-T01은 같은 벤치마크 제외('no ICU/ward transfers')인데 6A가 'Still in the ICU and alive at the prediction time'이다. R84는 이번 라운드 대상이 아니라 제안하지 않았다.
- **OI-486 (R95 Grid width)**: 유지, 'finer than 1 h'. D12=A가 반영되어 있다(Studies와 R95-T01). "four time points"(EHM086 L404-406).
- **OI-487–489 (R97-T01 6D, 6D Detail, Reporting D)**: 유지. 현재 값 'Death within a set time of another starting point' / 'per hospital stay', Reporting D 'Stated'이고 R147, R159, R160 선례와 같다. 라벨은 방문(입원) 단위이고 사망 창이 없다: "for each visit t ... 1 denotes mortality"(EHM088 L411-415), "mortality prediction at the last hospital stay"(L702-703), "mortality prediction at the next visit"(L792-793).
- **OI-490–495 (R99 Two or more models compared, step, Unclassified tasks, Largest AUROC, R99-T01/T02 Reporting G CI)**: **D19 보류**(표 5–7을 R99-T03으로 둘지). 제안하지 않는다.
- **OI-496 (R164-T01 F. Missing-value handling)**: 유지, 'Stated'. D03=A가 반영되어 있다(Studies 'None (stated)', Tasks E 'None (stated)'). "without additional data imputation"(EHM162 L384).
- **OI-499 (R173 Missing values filled by)**: **수정 제안(ambiguous)**: 'Interpolation'을 'Mean or median; Interpolation'으로. MeTra 비교 모델은 "if a parameter is missing it is filled with the overall mean"(EHM174 L589-590)이다. 비교 대치법을 연구 단위에 센 R74 선례를 따른 것이다. 다만 이 규칙은 명문화되어 있지 않다.

VERDICT: ISSUES_FOUND
