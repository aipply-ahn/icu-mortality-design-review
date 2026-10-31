# 라운드 검수 — gpt (Codex, 명령 실행 없이 자료를 프롬프트로 전달)

대상: R1, R5, R10, R12, R20, R21, R23, R28, R29, R31, R37, R39, R41, R43, R44, R45, R49, R52, R54, R55, R56, R59, R60, R65, R69, R70, R74, R75, R76, R78, R81, R83, R89, R90, R95, R97, R99, R103, R107, R110, R114, R115, R117, R123, R157, R164, R173; 미결 항목 248개
제안 71개

### 호출 1 (R1, R5, R10, R12)

셸 명령 없이 제공된 R1·R5·R10·R12의 Studies, Tasks, Reporting 값을 대조했습니다. AUROC_records·End_anchored의 실제 코딩 행과 rev15 변경 7셀 목록은 제공되지 않아 해당 행 및 변경 이력의 대조는 완료로 표시할 수 없습니다.

명백한 수정은 2셀입니다.

- R12 Year: 2018. OI-770에 지정된 D10 일괄 반영 대상입니다.
- R12-T01 J. Results reported: AUROC for the task. Table 3에 수치 AUROC가 있습니다. benchmark GB 값의 본문 충돌은 G2에 따라 별도로 처리해야 합니다.

미결 항목 처리:

- OI-164·206·243·330·405·504: D22.
- OI-230: D18.
- OI-406–409·505–508: R1의 결과 변수 정의만으로 장소·시간 범위를 확정할 수 없어 현재 값 유지 의견입니다. 다만 D18–D25 결정문 자체가 없어 저자 결정 대상 여부와 해당 D 번호는 확인하지 못했습니다.
- OI-410–415·509–514: R5의 현재 6A Detail 유지 의견입니다. 제공된 next_step에 따르면 OI-230의 나머지 미결 범위는 D18 대상입니다.
- OI-501: 제공된 현재 값에는 R10의 2과제 구조와 R12-T03의 Single-time-point prognosis가 반영되어 있습니다. R10 L173–174·202–206은 마지막 창 평가와 전 구간 특징 평가의 구분을, R12 L1의 Table 4는 “using a single window”를 뒷받침합니다.
- OI-770: R12 연도 수정 근거를 확인했습니다.

R5-T01–T03의 Death window 8760은 “1 year post-discharge mortality”(L118–120)와 G1에 부합합니다. R10에서는 추가적인 명백한 오류를 확정하지 않았습니다.

### 호출 2 (R20, R21, R23, R28)

제공된 R20·R21·R23·R28의 Studies, Tasks, Reporting 셀과 원문을 대조했다. 확정적인 추가 오류는 발견하지 못했다. 위 제안 중 R28 AUROC_records는 현재 행이 제공되지 않아 반영 여부 확인이 필요하다.

미결 항목 판정:
- OI-142: D18
- OI-212: D23
- OI-260: D23
- OI-350: D23
- OI-416: 현재 3과제 유지.
- OI-417: D18
- OI-418: D18
- OI-421: D23
- OI-524: 현재 3과제 유지.
- OI-525: D23
- OI-526: 현재 두 과제 구조에 맞춰 AUROC 목록 분리 제안.
- OI-688: D18
- OI-751: D18

주요 유지 근거:
- R21 최대 코호트와 단위 빈칸: “select 1,304 patients”(L226)와 “case records of 4,500 patients were included in our analysis”(L364)가 충돌하므로 G2 적용.
- R23 최대 AUROC 0.852 및 모델 비교 no: 본 연구 TimeNet-48은 0.852(L614–616). 비교군 LR·LSTM은 “results ... are taken from [10]”(L617–618)이므로 제외한다. 다른 사망 모델 비교 그림에는 제공된 자료상 수치가 없어 비교 근거로 추가하지 않는다.
- R23 AUPRC with the death rate=no: 수치 AUPRC 0.519(L616)는 있으나 42,276명·10.63%(L555–557)가 사망 평가 자료의 사망률임을 명시하지 않는다.
- R28 사망 정의의 혼합 범주: “primary outcome was in-hospital mortality”와 퇴원 후 7일 안에 사망한 호스피스 퇴원자를 사망으로 처리한다는 정의(L434–435)가 함께 있다.
- R28 반복 과제 6E 유지: “At each hour, all ICU stays were included” 및 짧은 체류의 최종 예측값 재사용(L531–532)은 시간별 AUROC 평가다.

rev15 변경 7셀의 목록은 본문에 제공되지 않아 변경 셀별 확인 완료 여부는 판정할 수 없다. 보충자료, End_anchored 및 현재 AUROC_records 행도 제공되지 않았으므로 해당 내용까지 검수가 끝났다고 보지는 않는다.

### 호출 3 (R29, R31, R37, R39)

제공된 R29·R31·R37·R39의 Studies, Tasks, Reporting 셀을 원문과 대조했습니다. 셸 명령이나 외부 검색은 실행하지 않았습니다. 확정적인 변경 제안은 없으며, R39의 결측값 처리 보고 상태 4셀은 유지를 확인했습니다.

저자 결정 대기:
- OI-270, OI-361, OI-434: D23.

다음 항목은 D18–D25의 내용과 항목별 대응표가 제공되지 않아, 저자 결정 대상인지 확인하거나 D 번호를 지정할 수 없습니다. 임의의 결정값은 제안하지 않습니다.

| 미결 항목 | 원문 확인 결과 |
|---|---|
| OI-527, OI-735 | R29 L462–471: “the values for coming days are padded by the latest available data”. 미래 입력 패딩을 결측값 채움에 포함하는지 규칙이 필요합니다. 실제 결측값의 선형 보간은 L555–560에 명시되어 있습니다. |
| OI-422, OI-528 | R29 L159–161: “age >15 years and length of stay ≥10 days”. LOS를 ICU 체류로 명시하지 않았습니다. 미래 사건 기반 선택의 6A Detail 범주 결정이 필요합니다. |
| OI-352, OI-423, OI-529, OI-765 | R31 L457–461: “we use a two-layer LSTM network”, “the RNN model is jointly learned with the CNTF model”. 최종 분류기는 L802–803의 “lasso regularized logistic regression”입니다. 표현 학습기의 계열 포함 여부가 필요합니다. |
| OI-424, OI-530 | R31 L577–578: “4,590 adult patients with length-of-stay longer than 7 days”. 비한정 LOS에 대한 6A Detail 범주 결정이 필요합니다. |
| OI-425 | R31 L837–841: “Finally at discharge”, “data accumulated over the whole hospital stay”. 병원 퇴원 기준을 ICU 종료 기준 Detail에 매핑할지 결정이 필요합니다. |
| OI-426, OI-531 | R31 L804–807: “We measure the AUROC on different days in an accumulated manner”, “within the first two days”. 병원 입원 기준 누적 이력을 기존 6C 범주에 매핑하는 규칙이 필요합니다. |
| OI-427, OI-532 | R31 L840–841: “data accumulated over the whole hospital stay”. ‘Everything since ICU admission’을 그대로 인정할 근거는 부족하지만, 대응 범주 결정 없이 대체값을 확정하지 않았습니다. |
| OI-428, OI-429, OI-536, OI-537 | R37 L365: “We use the cohort of 33,678 unique patients.” L370–372는 과제별 표본 수를 보충자료로 안내합니다. 공유 코호트를 사망 과제의 실제 분석 코호트로 인정할지 결정이 필요합니다. |
| OI-542 | R39 L304–305: “vmin and vmax are the minimum and maximum values of the corresponding variable”; L321–340의 식에 min-max 변환이 있습니다. 임베딩 내부 변환을 Scaling or coding에 포함할지 결정이 필요합니다. |

R29의 최대 AUROC 0.8505는 L581–582와 L765–766에 직접 인쇄되어 있습니다. 표의 0.8451은 반복 실험 평균(L836–850)이므로 두 값은 G2의 수치 충돌이 아닙니다. R37의 보정 ‘yes’는 보정 그림·기울기·절편 평가(L483–488, L510–518)로 뒷받침됩니다. R39의 과제별 최대 AUROC는 L815–818과 일치합니다.

rev15 변경 7셀 목록, D18–D25 원문, End_anchored 및 AUROC_records의 현재 행은 제공되지 않았습니다. 따라서 변경 셀 식별, 저자 결정 적용, 해당 시트의 셀 대조까지 완료했다고 판단할 수는 없습니다.

### 호출 4 (R41, R43, R44, R45)

제공된 R41·R43·R44·R45의 Studies, Tasks, Reporting 값을 원문과 대조했습니다. 셸 명령과 외부 검색은 사용하지 않았습니다. 명백한 오류는 R45의 성인 제한 코딩 1셀입니다.

미결 항목 확인 결과:
- OI-271, OI-543: D23.
- OI-771: D20.
- OI-229: D18. 항목 설명상 R44 관련 구조 변경은 이미 적용된 부분입니다.
- OI-435, OI-544: 미래 encounter를 요구한다는 근거는 R41 186–188줄의 “we remove the last encounter while making predictions”입니다. 상위 6A 값은 뒷받침되지만 세부 범주의 허용 여부는 별도 결정이 필요합니다.
- OI-436–438, OI-545–547: R43 411–412줄에 “the Joint-VRNN method uses 2% labels to obtain 80% AuROC for 1-year mortality prediction”이라고 명시되어 있습니다. 이 곡선 설명의 80%를 추출 가능한 수치로 인정할지 결정이 필요합니다.
- OI-439–442, OI-548–551: R44 299–305줄은 퇴원 기준 평가와 AUROC 0.88을 명시합니다. 현재 T01=0.85, T02=0.88은 각각 입실 기준 평가와 퇴원 기준 평가의 인쇄 수치에 부합합니다. 별도 과제 유지 여부는 구조 규칙 결정 사항입니다.
- OI-443–444, OI-552–553: R45 361–362줄은 “AUC-ROC≈0.82 and AUC-PR≈0.46”입니다. 이번 지시의 근사치 불인정 기준으로는 AUROC 빈칸 유지가 타당합니다. AUPRC와 사망률 역시 근사치여서 해당 보고값은 no 유지가 타당합니다.

다만 D18–D25 결정 문서와 rev15 변경 7셀 목록은 제공되지 않았습니다. 따라서 위 미결 쟁점 중 D 번호가 제시되지 않은 항목은 저자 결정 대기 항목인지 확정할 수 없어 셀 제안을 보류했습니다. D 번호를 추정하지 않았으며, rev15 변경 7셀의 개별 검증을 완료했다고 주장하지 않습니다.

### 호출 5 (R49, R52, R54, R55)

제공된 R49·R52·R54·R55의 Studies, Tasks, Reporting 코딩값을 원문과 대조했다. 명백한 오류로 5셀 수정을 제안한다. 셸 명령은 실행하지 않았다.

미결 항목 26개의 처리:
- OI-186, OI-289, OI-380, OI-455, OI-564: D23.
- OI-372, OI-445, OI-554, OI-654: D23.
- OI-446: 사전공개본을 출판연도에 포함하는 규칙 결정이 필요하다. 제공 자료에는 대응 D 번호가 없어 결정값을 제안하지 않는다.
- OI-447–452, OI-556–561: SMOTE 평가자료와 과제 설계 분류의 관계에 대한 결정이 필요하다. 제공 자료에는 대응 D 번호가 없어 결정값을 제안하지 않는다.
- OI-453–454, OI-562–563: 관측창 길이별 평가를 과제로 분리하는 규칙 결정이 필요하다. 제공 자료에는 대응 D 번호가 없어 결정값을 제안하지 않는다.

주요 유지 확인:
- R49: 최대 AUROC 0.8835·0.8755는 Table 4(L819, L830)와 일치한다. 층화 분할(L341–343), 사망률(L356–363), 수치 AUPRC(L819–836)가 있어 AUPRC with the death rate = yes를 유지한다.
- R52: Largest cohort = 47796은 실제 분석 입원 수(L532–538)이며 SMOTE 후 86034로 바꾸지 않는다. 최대 AUROC 0.872는 L1074–1083과 일치한다. 사망률은 있으나 무작위·층화 분할 또는 평가자료 사망률이 명시되지 않아 AUPRC with the death rate = no를 유지한다.
- R54: 최대 AUROC 0.91을 유지한다. ICU 유형별 0.92는 내부 하위군 결과이므로 제외한다(G16). 사망 장소의 상충 코딩도 유지한다. ICU 사망 정의(L671–674)와 MIMIC-IV의 hospital_expire_flag 사용(L271–273)이 함께 보고된다.
- R55: 31542 ICU stays(L191–193), 과제별 최대 AUROC 0.78·0.83(L265–267, L288–291), ICU 체류당 한 결과의 평가(L231–242)는 현재 값과 일치한다. 무작위 환자 분할(L212–217), 생존 91%(L300–303), 수치 AUPRC가 있어 AUPRC with the death rate = yes를 유지한다.

rev15 변경 7셀 목록과 D18–D25 결정문 전문은 제공되지 않아 변경 셀의 개별 확인 및 미결 항목 전체의 D 번호 배정은 완료하지 못했다. AUROC_records와 End_anchored 시트의 실제 행도 제공되지 않아 해당 시트의 셀 대조는 확인 범위에 포함하지 않았다.

### 호출 6 (R56, R59, R60, R65)

제공된 R56·R59·R60·R65의 Studies, Tasks, Reporting 값을 원문과 대조했다. 명백한 수정 제안은 R65의 6A Detail 2셀이다. 첫 번째 제안의 note도 두 번째와 같은 한국어 설명으로 적용하면 된다.

다만 target_changed_cells.json의 7셀 목록과 author_decisions/decisions.json의 D18–D25 내용이 제공되지 않았다. 따라서 rev15 변경 셀 검증 완료나, 모든 미결 항목의 저자 결정 해당 여부를 확정할 수 없다. AUROC_records와 End_anchored의 실제 코딩 행도 제공되지 않아 해당 시트는 검증 범위에서 제외했다.

미결 항목 검토:
- OI-383: D18.
- OI-459–464, OI-568–572: R60 입력·예측시점 충돌 관련 항목이다. 원문은 “clinical notes within 48 hours before discharge”(L427–428), “clinical notes since the patient was admitted to hospital”(L429–430)를 명시하지만, “died in 48 hours after the admission”(L271–272)과 충돌한다. D18–D25 전문이 없어 적용 결정 번호를 확정하거나 변경값을 제안하지 않았다.
- OI-725, OI-752–757: 비끝기준 과제의 “time counted back from the end” 문제로, 제공된 설명상 D18 관련이다. D18.
- OI-456–457, OI-565–566: R56은 “from 12 to 48 hours (in steps of 2 hours) after ICU admission”(L734–735)을 명시한다. 그림에 수치 AUROC가 없다는 사실만으로 이 평가 설계까지 제외할 수는 없다. 그러나 이를 기존 과제에 통합할지는 연동되는 설계·시점·이력 셀의 결정이므로, D18–D25 해당 여부 확인 전 제안을 보류했다.
- OI-458, OI-567: R59는 “the alarm is turned on with only the 12-hour model”(L327), “An illustrative example”(L329)을 명시한다. 단일 환자 예시를 Alarm use simulated로 인정할지에 대한 D18–D25 해당 여부가 확인되지 않아 제안을 보류했다.
- OI-233, OI-465–466, OI-573–574: R65 초록은 “Data is split temporally”(L19), “simulated prospective hold-out validation”(L20–21)을 명시한다. Methods의 80/20 분할 설명(L130–136)은 시간 분할을 부정하지 않는다. 다만 이 미결 규칙의 D18–D25 해당 여부를 확인할 수 없어 변경 제안은 보류했다.

주요 유지 확인:
- R56 사망 장소 충돌: “died during the ICU stay”(L253–254)와 “in-hospital mortality”(L605)가 병존하므로 6D Not stated와 Place Sources disagree 유지.
- R59 최대 코호트 빈칸: 초록 21,738명(L95)과 본문 21,732명(L223)이 충돌하므로 유지.
- R59 AUPRC with the death rate=no: 수치 AUPRC는 L308에 있으나 사망률은 L223과 L348이 충돌하므로 유지.
- R60 최대 코호트 빈칸 및 AUPRC with the death rate=no: 분석 코호트의 정확한 수와 수치 사망률이 제공 원문에 없다.
- R65 Calibration reported=no: “present Brier scores”(L238–240)만으로는 보정 평가 인정 조건을 충족하지 않는다.

D18–D25 내용이 없는 상태에서 나머지 항목에 임의의 D 번호를 부여하지 않았다.

### 호출 7 (R69, R70, R74, R75)

제공된 R69·R70·R74·R75의 Studies, Tasks, Reporting 셀을 원문과 대조했다. 셸 명령이나 외부 자료는 사용하지 않았다. 명백한 오류 수정은 4셀이고, 미결 항목 8개는 현재 값 유지 근거를 제시했다. 연구 단위 수정의 종속 셀은 중복 제안하지 않았다.

다음 항목은 결정을 보류한다.

- OI-469·OI-576: R70은 “the achieved survival curves … are closer to the real survival curves”(816–818줄)라고 명시한다. 다만 실제 Figure 3 그림이 제공되지 않았고, 생존곡선 비교의 보정 인정 여부에 관한 저자 결정도 없어 yes/no를 확정하지 않았다.
- OI-474·OI-475·OI-578·OI-579: R75는 “a fixed time window W (8h, 16h, 24h, and 48h)”(202줄)를 사용한다. 창 변형을 한 과제로 합칠지에 관한 통합 규칙이 필요하므로 과제 수와 History 변경을 제안하지 않았다.
- OI-638: R70의 Cause-specific death는 유지할 근거가 있다(713–717, 723–725줄). 병원 범위 역시 “in-hospital survival statuses”(966줄)로 명시된다. 두 정보를 담는 채널 결정은 보류하되, 현재 “which stay not clear”라는 상세값은 이 명시와 맞지 않는다.

D18–D25의 실제 내용과 OI 대응표가 제공되지 않았다. 따라서 위 보류 항목에 D 번호를 임의로 붙이지 않았으며, 유지 의견도 해당 D 적용 여부를 확인하기 전에는 확정 반영하면 안 된다. rev15 변경 7셀 목록 역시 제공되지 않아 그 변경분만의 검증 완료 여부는 판정할 수 없다.

R70의 C-index 비교와 R75의 AUPRC 비교는 AUROC 모델 비교로 세지 않는 현재 코딩을 유지한다. R74의 사망 장소 충돌 처리와 과제별 최대 AUROC 0.7712·0.7675·0.7673도 원문과 일치한다. R75의 AUPRC와 사망률은 수치 결과, 9.75% 사망률, 층화 분할이 함께 명시되어 현재 yes를 유지한다.

### 호출 8 (R76, R78, R81, R83)

제공된 R76·R78·R81·R83의 Studies, Tasks, Reporting 코딩을 대조했다. 명백한 오류로 6셀 수정을 제안한다. 연구 단위 값의 종속 셀은 중복 제안하지 않았다.

미결 항목 검토:
- OI-476: 현재 계열 유지. R22로 해결된다. New-DL은 순방향 신경망이며, 별도의 Cox·RSF가 Survival model에 해당한다.
- OI-772: D20.
- OI-477·OI-580: CAE가 실제 평가 파이프라인에 포함된 근거는 R81:481–494이며, 구조는 “1D convolutional layers”(449줄), “backpropagated during optimization”(459줄)이다. 다만 D18–D25의 내용과 항목별 연결이 제공되지 않아, 저자 결정 대상인지 확인하거나 해당 D 번호를 지정할 수 없다. 계열 및 AUROC_records 배정값 제안은 보류한다.
- OI-324·OI-478·OI-581·OI-766: 동일한 최대 AUROC 규칙 문제다. R83 본문은 “AUC = 0.789 ± 0.002”(532줄), Table 2는 “0.785 ± 0.002”(664줄)로 충돌한다. 비충돌 값 “0.783 ± 0.003”도 본문 576줄과 표 678줄에 명시되어 있어 현재 연구 최대값 0.78은 타당하지 않다. 다만 빈칸과 0.783 중 선택하는 저자 결정의 D 번호가 제공되지 않아 최종값 제안을 보류한다.

추가 확인 사항:
- R76의 끝 기준 설계는 유지할 근거가 있다. “[CLS] token equal to the total ICU length of stay”(457–459줄). 그러나 현재 6B Detail의 ‘0–6 h before’ 중 6시간은 제공 원문에서 확인되지 않는다.
- R76-T01의 8760시간은 “1-year mortality”(374–375줄)와 G1에 부합한다.
- R78의 AUROC 공란·모델 비교 no는 유지한다. 보고된 비교 통계는 C-index이며(179–185, 255–266줄), 보정은 실제 calibration curves로 확인된다(333–336줄).
- R83 반복 과제의 6D Detail ‘within 24 h’도 12시간 gap을 생략하므로 위 사망 창 수정과 함께 설명을 정정해야 한다.
- rev15 변경 7셀 목록, D18–D25 원문, AUROC_records 및 End_anchored 코딩은 제공되지 않았다. 따라서 변경 셀 식별 검증과 이 시트들의 현재 값 대조는 완료했다고 판정할 수 없다.

### 호출 9 (R89, R90, R95, R97)

제공된 R89·R90·R95·R97의 Studies, Tasks, Reporting 코딩값을 원문과 대조했습니다. 다만 target_changed_cells.json의 7셀 목록, D18–D25의 내용, AUROC_records의 현재 행은 제공되지 않아 해당 부분의 검수를 완료했다고 판단할 수 없습니다.

미결 항목별 확인 결과는 다음과 같습니다.

- OI-479·582·583: R90은 “50 hospitals were randomly selected”와 “600 patients were randomly selected from each hospital.”이라고 보고합니다(151–152줄). 30,000은 정확한 곱셈 결과이나 인쇄된 총계는 아닙니다. 곱셈 허용 여부에 관한 저자 결정과 D 번호 확인이 필요하므로 변경값 제안을 보류합니다.
- OI-483·590·591: R89은 “any admission with multiple ICU stays or ICU unit transfer is excluded”라고 명시합니다(235–237줄). 그러나 이것만으로 예측시점 이후 정보를 이용한 제외라고 확정하는 것은 규칙 해석입니다. 해당 저자 결정과 D 번호 확인 전에는 현재 6A와 detail의 유지·변경을 확정하지 않습니다.
- OI-486·598: R95의 현재 “finer than 1 h”는 시간당 네 시점이라는 원문과 일치합니다. 위 JSON에 유지 의견을 기록했습니다.
- OI-487·488·489·599·600·601: R97은 “mortality prediction at the last hospital stay”(702–703줄), “0 denotes absence of mortality and 1 denotes mortality”(414–415줄)라고만 명시합니다. 사망 창이나 사망 장소를 명시한 근거는 확인되지 않습니다. 현재의 “Death within a set time of another starting point”를 뒷받침할 명시적 시간 창은 없지만, 요청된 저자 결정 대기 규칙을 확인할 수 없어 세 열의 변경 제안을 보류합니다.
- OI-602: R97은 “stratified random split”과 70%·20%·10% 분할을 명시하고(328–331줄), 검증자료를 이용한 튜닝 및 15회 반복을 보고합니다(703–706줄). 반복마다 다시 분할했는지는 명시하지 않습니다. Fully specified의 필수 요건에 관한 해당 D 번호 확인이 필요합니다.
- OI-764: R89의 “Available online 21 December 2022”(2줄)는 최초 온라인 출판연도 2022를 명확히 뒷받침합니다. 이미 명시된 D10 일괄 반영 대기 사항으로 처리하며 별도 변경 제안은 중복하지 않습니다.

그 밖에 명백한 추가 오류는 확정하지 않았습니다. R89의 보정은 예측확률과 실제 빈도를 비교한 calibration plot(773–783줄)으로 뒷받침됩니다. AUPRC와 사망률도 수치 AUPRC(827줄), 코호트 사망률 0.1097(869–871줄), 무작위 분할 명시(640–645줄)가 있어 현재 yes와 부합합니다.

D18–D25가 누락되어 각 보류 항목에 정확한 D 번호를 붙일 수 없습니다. 번호를 추정하지 않았으며, 위 결과는 미결 항목 전체의 최종 판정이 아닙니다.

### 호출 10 (R99, R103, R107, R110)

제공된 R99·R103·R107·R110의 Studies, Tasks, Reporting 값을 원문과 대조했다. 확정적인 추가 셀 오류는 발견하지 않았다. 위 4건은 현재 값 유지 의견이며, 새로운 specification 규칙을 확정한 것은 아니다.

R99의 다음 미결 항목은 모두 D19:
OI-319, OI-320, OI-321, OI-322, OI-323, OI-328, OI-329,
OI-490, OI-491, OI-492, OI-493, OI-494, OI-495,
OI-603, OI-604, OI-605, OI-606, OI-607, OI-608,
OI-670, OI-671, OI-672, OI-673, OI-674, OI-675,
OI-758, OI-759, OI-760, OI-761.

확인 한계:
- target_changed_cells.json의 7셀 목록과 변경 전후 값이 제공되지 않아 rev15 변경 셀을 특정한 검증은 수행할 수 없다.
- decisions.json의 D18–D25 내용이 제공되지 않았다. 따라서 위 specification 4항목이 저자 결정 대기 대상인지 확인할 수 없으며, 해당 대상이면 제안 적용을 보류해야 한다.
- R103의 수치 결과 표는 제공 원문에 표 제목만 있어 최대 AUROC 0.858을 독립적으로 확인할 수 없다. 이를 오류로 판단하거나 삭제하지 않았다.
- AUROC_records와 AUROC_pairs의 현재 행은 제공되지 않아 해당 시트의 셀 대조는 수행하지 않았다.

### 호출 11 (R114, R115, R117, R123)

제공된 R114·R115·R117·R123의 Studies, Tasks, Reporting 값을 원문과 대조했습니다. 셸 명령과 외부 검색은 사용하지 않았습니다.

미결 10개 항목은 중복 질문을 묶어 7개 셀로 검토했습니다. OI-393은 AUROC 빈칸 유지, OI-394는 비교 단계 2 유지가 타당합니다. OI-400의 주 분석 코호트 제한 누락은 현재 값에서 이미 해소되어 있습니다. 결측 대치 없음은 원문에 명시되어 Reporting의 Stated를 뒷받침합니다. R117은 제공 원문상 2026년이지만 최초 온라인 공개일은 확인되지 않습니다.

추가 명백 오류는 R123의 최초 온라인 출판연도(2024)와 보정 보고 여부(no)입니다. INSPIRE 분석은 수술실 퇴실 시점의 수술 사례 분석이므로, ICU 사망 과제의 최대 AUROC를 그 분석의 0.95로 바꾸지는 않았습니다.

검수 한계: target_changed_cells.json의 7셀 목록과 D18–D25 결정 내용이 제공되지 않았습니다. 따라서 rev15 변경 셀의 개별 확인과 미결 항목의 D 번호 매핑은 완료하지 못했습니다. 위 ambiguous 항목이 D18–D25에 해당하면 해당 제안은 적용하지 않고 D 번호만 남겨야 합니다. 제공되지 않은 AUROC_records·AUROC_pairs 및 보충자료의 셀도 확인 완료로 간주하지 않았습니다.

### 호출 12 (R157, R164, R173)

제공된 R157·R164·R173의 Studies, Tasks, Reporting 셀과 미결 항목 13개를 대조했다. 셸 명령과 외부 검색은 사용하지 않았다.

명백한 오류는 R157-T02/T03의 예측시점 상세값 “0–6 h before” 2셀이다. 원문에는 이 시간 범위가 없다. 두 과제의 6B 범주도 마지막 관측시점 및 퇴원 전 시간별 평가를 반영하는 기존 범주로 재확인해야 한다.

OI-630–636은 D01로 해결된 과거 decompensation 행을 가리킨다. 현재 같은 ID의 행은 IHM48이므로 삭제하거나 decompensation 값으로 덮어쓰면 안 된다. 현재 IHM48 값은 유지한다.

OI-496·627·628, OI-499·629, OI-637은 원문 근거를 확인했으나 D18–D25의 내용과 대응표가 없어 결정값 및 해당 D 번호를 확정하지 않았다.

rev15 변경 7셀 목록과 End_anchored·AUROC_records·AUROC_pairs의 실제 행은 제공되지 않아 해당 변경 이력과 행별 검증은 완료로 표시할 수 없다.

VERDICT: ISSUES_FOUND
