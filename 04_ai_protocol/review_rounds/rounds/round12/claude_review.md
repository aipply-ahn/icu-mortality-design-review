# Additional File 1 검수 라운드 12 — 검수자 claude

## 확인한 범위
- 기준 워크북: `revisions/rev13_v5.86/Additional_File_1_rev13.xlsx`. 모든 제안의 current는 rev13 셀에서 직접 읽었습니다(빈칸은 null).
- (가) rev13 변경 셀 112개(`target_changed_cells.json`)를 원문과 모두 대조했습니다. 결과는 맞음 92, 오류 9(제안 9건), D 대기 11입니다.
- (나) rev02–rev05에 올라온 오래된 미결 항목 101개(`target_open_items.json`)를 모두 결정했습니다. JSON 제안 1개 항목(OI-173), keep 93, D 대기 7입니다. keep 93에는 OI-147이 들어 있는데, 이 항목은 AUROC_records 일관성 제안(애매함)을 함께 냈습니다.
- 범위 밖 셀은 명백한 오류만 적었습니다. 하나는 11라운드에서 수락되었지만 반영되지 않은 R23 LR 행입니다.
- 적용한 근거: CODING_RULES.md(G1–G23, R1–R35), 저자 결정 D01–D17(choices.json), 브리프 3항. 저자 결정을 기다리는 D18–D25에 걸린 항목은 제안하지 않고 D 번호만 적었습니다.
- 제안은 20건이며 모두 `claude_proposals.json`에 있습니다(오류 18, 애매함 2).

## 오류(수정 제안)

### rev13 변경 셀의 오류
1. **R163 Cohort rules (Studies, Tasks R163-T01 A).** 현재 값은 'One ICU stay per patient; A minimum ICU stay; A lower age limit'이고, 'A lower age limit'로 바꾸기를 제안합니다.
   - 원문은 "only the first admission was retained ... excluded patients with a total length of stay of less than 12 h"(EHM161 L114-121)입니다.
   - 입원 하나로 제한한 것은 ICU 체류 하나가 아니고(R1/R14), 총 재원기간 기준은 최소 ICU 체류가 아닙니다(R2/R7).
   - 11라운드는 rev11에서 이 두 값을 뺀 것을 맞다고 보았습니다. rev13 빌드가 새 'Cohort restrictions as reported' 문구를 키워드로 매칭해 두 값을 다시 넣은 것으로 보입니다.
2. **R180 Cohort rules (Studies, Tasks R180-T01 A).** 현재 값은 'A lower age limit; Required measurements'이고, 'A lower age limit'로 바꾸기를 제안합니다.
   - 'at least one documented ICU admission'(EHM178 L247-251)은 측정 자료를 요구하는 조건이 아닙니다(G18).
   - 이것도 같은 키워드 매칭 문제로 보입니다. 빌드의 restriction 문구 → Cohort rules 자동 매칭을 워크북 전체에서 점검할 것을 권합니다.
3. **R160-T01 6B와 Reporting B.** 현재 값은 'Once, a set time after another starting point'와 'Stated'이고, 둘 다 'Not stated'로 바꾸기를 제안합니다.
   - 보고서는 마지막 방문을 예측 대상으로 쓴다고만 하고(EHM159 L1670-1677), 그 방문의 어느 시각에 예측하는지는 밝히지 않습니다.
   - 수락된 변경은 Design, 6E, Reporting E뿐이었습니다. 방문 단위 단일 시점 과제(R13, R41, R79, R97, R164, R180)는 모두 6B가 Not stated입니다.
4. **R123-T01 6A. Detail.** 현재 값은 'ICU stay longer than the prediction time'이고, 'another selection based on later events'로 바꾸기를 제안합니다.
   - 6A의 근거는 100일 초과 입원 제외(EHM120 L1191-1196, G13)이며, 원문에는 ICU 체류가 예측 시각보다 길어야 한다는 문장이 없습니다.
   - 11라운드 수락 값, 그리고 같은 문장을 쓰는 R124-T01·R89-T01과도 맞춥니다.
5. **R99-T01, R99-T02 G. Algorithm families.** 현재 값은 'Deep learning; Regression'이고, 'Deep learning'으로 바꾸기를 제안합니다.
   - 로지스틱 회귀는 별도 실험인 표 5·6(EHM094 L1977-1987, L2110-2130)에서만 평가되었습니다. 24시간·48시간 과제(표 1·2)에서는 Dual-VAE만 평가되었습니다.
   - Studies R99의 계열 변경은 아래 D19에 걸려 있습니다.

### 범위 밖의 명백한 오류(수락되었지만 반영되지 않음)
6. **R23.** AUROC_records의 'R23 | IHM48 | Linear or logistic regression' 행을 삭제하고, Studies R23과 Tasks R23-T01의 계열을 'Deep learning; Regression'에서 'Deep learning'으로 바꾸기를 제안합니다.
   - 표 각주는 "results of LR and LSTM are taken from [10]"(EHM025 L615-618)입니다.
   - rev13은 같은 각주를 근거로 LSTM 0.855만 뺐고, LR 0.848은 남겨 두었습니다(R27/R32).

### 미결 항목에서 나온 제안
7. **OI-173, R5 AUROC_records.** R5의 SVM 행 6개를 새로 넣기를 제안합니다.
   - 2라운드에서 수락되었지만 rev13에도 R5 행이 하나도 없습니다(G17).
   - Columns 정의('a key can cover two tasks')에 따라 행은 키와 설정마다 하나로 했습니다.

   | 키 | 단일 시점 행 | 모니터링 행 |
   |---|---|---|
   | 1y | T01; T03, 최대 0.813 | T02, 최대 0.77 |
   | 30d | T04; T06, 최대 0.818 | T05, 최대 0.8 |
   | IHM | T07; T09, 최대 0.961 | T08, 최대 0.854 |

   - 값은 Table A.2(EHM214 L479-523)와 본문 best(L286-287, G16)에서 가져왔습니다. 평균값은 R28에 따라 뺐습니다.
   - 각 행의 최대값은 Tasks의 과제 최대 AUROC와 일치합니다.
   - OI-173이 지적한 R31 행('R31-T01; R31-T02')은 두 과제가 모두 Monitoring-oriented(반복, 끝 기준)이고 키도 같습니다. Columns 정의에 맞으므로 keep합니다.

## 애매한 값
- **OI-147, R29 AUROC_records Recurrent 행.** 0.8505를 추가하고 최대를 0.8505로 하기를 제안합니다(ambiguous).
  - Tasks와 Studies는 본문 best 0.8505(EHM015 L581-582, G16)를 쓰는데, 이 행의 최대는 0.8451이라 서로 어긋납니다.
  - 0.8505를 50회 반복 가운데 한 곡선 값(G16의 fold별 값 제외)으로 보면, 반대로 Tasks와 Studies를 0.8451로 바꿔야 합니다.
  - 어느 쪽이든 두 시트를 맞춰야 하며, 통합자의 판단이 필요합니다.

## 저자 결정 대기(D18–D25, 제안하지 않음)
- **D18 (끝에서 거꾸로 센 시간을 쓰는 비끝기준 과제):** OI-142(R21-T01 Design), OI-172(R11-T02 6B Detail), OI-229(남은 것은 R59-T01..T03 6A), OI-230(남은 것은 R21-T01 6A Detail. R5, R41, R56은 D13으로 반영됨).
- **D19 (R99-T03):** Studies R99 Algorithm families('Deep learning; Regression'). T03을 추가하면 유지하고, 추가하지 않으면 'Deep learning'입니다.
- **D21 (민감도·ablation 재실행 값):**
  - R164 State-space model 행에 추가된 12개 값은 표 5 ablation과 표 6 k 민감도 분석(EHM162 L948-1045)에서 왔습니다.
  - R177 Recurrent 행의 마지막 값 0.8865와 Convolutional 행의 마지막 값 0.8866은 표 6 ablation 값입니다. 나머지 값은 표 4와 일치합니다.
- **D22 (코딩할 수 없는 결측 처리):**
  - Studies R32 'None (stated)'. R32는 BoW 표현이 "robust to missing data"라고만 하고(EHM201 L123), 대치하지 않았다는 진술이 없으므로 D03의 세 연구와 다릅니다.
  - OI-151(R34 결측 토큰 "_NaN", EHM021 L139-141, L176).
  - OI-164(R1 결측 기록 제거, EHM209 L127).
- **D23 (명시 수준 기준):** 아래 항목은 사실관계만 확인했고, 수준 판단은 D23에 따릅니다.
  - R38 who is included Partly: 인용 파이프라인만 있음, L194.
  - R55 who is included Partly: 수정 파이프라인, L187-193.
  - R69 input processing Partly: 결측 처리 기술 없음.
  - R110 who is included Fully: 규칙 모두 명시, L518-523.
  - R120 task Fully: 상충 진술 없음, L204.
  - OI-212: R28 evaluation, 튜닝 자료를 밝혀야 Fully인지.
  - 참고로 R148 Partly, R154 Partly, R169 Sources disagree는 사실(상충 여부, 기준 미기재)로 판단해 맞음으로 보았습니다. D23 결과에 따라 다시 볼 수 있습니다.
- **D24 (인용 제목으로 정하는 계열):** R183 XLNetCNN 0.62가 Attention 행에서 빠졌는데 다른 행에도 들어가지 않아 지금 워크북에 없습니다. D24 결과에 따라 Hybrid 행으로 넣거나 계속 뺍니다.

## rev13 변경 셀 중 맞음으로 확인한 것(요약)
- **D03 'None (stated)':** R39(EHM027 L22-23), R115(EHM191 L124, L810-814), R135(ETM129 L115-116), R164(EHM162 L384).
- **R60-T01 6C:** 'Several lengths combined'와 Detail 빈칸. 근거는 EHM046 L280-286, L424-428.
- **J 'AUROC for the task' 추가:** R83-T02(L531-532), R114-T01(L964). 최대값은 G2에 따라 빈칸입니다.
- **6A와 Detail(G13, D13):** R89-T01 6A·Detail, R29-T01 Detail, R123-T01 6A, R124-T01 6A·Detail, R159-T01 Detail. Reporting A는 R123-T01, R124-T01이 'Stated'입니다.
- **계열:**
  - R100 'Deep learning; Survival model'(EHM167 L414-415, L437).
  - R177 'Deep learning; Tree ensemble; Other'. SVM-GLM과 DNN-XGB는 이질 앙상블입니다(L150-187, G6).
- **코호트:**
  - R108 빈칸(22,246 대 22,625, G2).
  - R114 200,859 ICU stays(표 1 'Cohort size', L464-470).
  - R176 156,466(그림 1A, 결과 미상 1,417명 제외 뒤 수).
- **Cohort restrictions as reported 문구:** R123, R124(나이 18 명시, D20 무관), R161, R163, R180, R181, R182. R181 Cohort rules 'Required measurements'(R1/R14)도 맞습니다.
- **R160 설계:** 단일 시점(환자당 마지막 방문 하나, L1670-1677)으로 바뀐 Studies 개수, Design, 6E, Reporting E.
- **R171:** eICU 외부 검증(L209-211, L556-572). 0.867 행을 Attention or transformer로 옮겼고(R33) 값 손실은 없습니다.
- **R172:** Alarm use simulated yes(UPD001 L2237-2242).
- **R180:** 0.945(그림 2A, PDF 10쪽 렌더링), J, Recurrent·Attention 새 행.
- **Reporting:**
  - R148 value availability(재원기간이 예측변수, ETM146 L276-278).
  - R162 T01–T03 'Every step training-only'(EHM160 L734-738).
  - R163과 R169 value availability 'Not stated'.
- **AUROC_records:**
  - R21의 LR, FFN, SVM 행(표 4·5·6, EHM202 L377-379, L497-501).
  - R23 RNN 0.852.
  - R88 DEC24 3행과 R94 DEC24 6행(D01 C에 따라 과제 유지, 같은 연구 IHM48 과제와 같은 계열 매핑).
  - R177 Tree ensemble과 Hybrid 행(표 4를 행마다 대조).
  - R177 SVM 행 제거.

## 미결 항목 keep 목록(OI, 근거)
- **이미 저자 결정이 rev13에 반영됨:**
  - D08: OI-043, OI-053, OI-055(R10은 2과제).
  - D09: OI-082, OI-138(R12-T03 'Once, at a random time during the ICU stay').
  - D04: OI-110, OI-165, OI-211(R20은 3과제, EHM010 L829-831).
  - D07: OI-127(R157 끝 기준 3과제, ETM156 L180-182).
  - D03: OI-131, OI-166, OI-167, OI-227(R164, L384), OI-154–157, OI-159–162, OI-218–221(R39, L22-23).
  - D14: OI-168, OI-228(R173 CDSL은 넣지 않음, 0.922 L709).
  - D13: OI-171.
  - D15: OI-176, OI-194(R44 T01/T02 분리, EHM199 L297-304).
  - D16 B: OI-184(R52 Unclassified).
  - D11: OI-185, OI-200(R54는 창마다 과제, 표 5 L984-988).
  - D17: OI-191–193(R43, L411-412), OI-196–197(R45, L361-362).
- **D10:** OI-137(R12 Year 2017). D10 A로 2018이 확정되었지만, 결정문대로 연구 번호 재정렬과 함께 마지막 단계에서 반영하므로 이번에는 제안하지 않습니다.
- **규칙으로 정해진 것:**
  - OI-084: R12 cohort rules. 'flowsheet 자료 없음'은 Required measurements(G18)이고, 'Another rule'은 단독 값('Another rule only')으로만 존재합니다.
  - OI-128, OI-129: R157 form Not stated, grid 빈칸. 1시간 구간은 평가 구간입니다(G11, ETM156 L291-293).
  - OI-143, OI-144: R23 cohort 빈칸. 42,276은 사망률 분모일 뿐입니다(EHM025 L555-556, G3).
  - OI-145, OI-158, OI-163, OI-232: 'One ICU stay per patient'가 R24, R40, R66, R84, R89, R101, R102, R140, R120에서 모두 제거되었습니다(R1/R14). R24는 EHM012 L576-577, R40은 EHM028 L98, R84는 EHM070 L174, R89는 EHM076 L235, R101은 EHM095 L252-256입니다.
  - OI-147: R29 최대 0.8505(G16, EHM015 L581-582). AUROC_records 쪽은 위의 애매함 항목을 보십시오.
  - OI-148, OI-213, OI-214: R29는 반복 과제 하나입니다. 전체 서열 평가는 D10 시점이며 0.8505를 유지합니다(L462-472).
  - OI-149, OI-215: R29 Interpolation(L555-556). 미래 날짜 padding은 예측 설계이며 결측 대치가 아닙니다(L466-468).
  - OI-150: R30 One-hot coded(EHM016 L377-380, G9).
  - OI-153, OI-216, OI-217: R37 33,678 patients(EHM024 L364-365, G3).
  - OI-169, OI-170, OI-174, OI-175: 과제 단위 값과 행이 이미 반영되었습니다. R28 LR·RF 값은 보충 표에만 있습니다(EHM204 L505-507). R164의 쌍별 CI는 L803-808입니다.
  - OI-173(R31 부분): 위 설명과 같습니다.
  - OI-177–181: R44 'Not stated', R47 'At least one step training-only'.
    - 'population means in the datasets'(EHM199 L191-193)와 'mean value from the dataset'(EHM034 L404-406)은 적합 자료(분할)를 밝히지 않습니다.
    - R84처럼 'entire dataset'이라고 명시한 경우와 다르므로 추론하지 않습니다.
  - OI-182, OI-183: R48 'Another rule / another selection'. 병원 재원 기준입니다(EHM035 L618-620, R2/R7).
  - OI-186: R55 Partly는 이미 반영되었습니다. D23 결과에 따라 다시 확인할 수 있습니다.
  - OI-187: R57 'Another method'(EHM044 L936-937, R3).
  - OI-188: R58 step 4. Wilcoxon p값만 있고 차이의 CI가 없습니다(EHM045 L489-497, R4).
  - OI-189: R59 'Normalised or standardised'("Gaussian noise at normalized features", EHM197 L213).
  - OI-190, OI-204: R60-T01 6B와 Reporting B는 Not stated. 48시간 after admission(L271-272)과 48 hours before discharge(L349-350)가 상충합니다(G20 유추). D18 결과에 따라 다시 볼 수 있습니다.
  - OI-195: R45 'Another method'. "values from the closest time point"(EHM032 L332-333)이므로 G8과 같습니다.
  - OI-198, OI-199: R49 Reporting F Stated. MIMIC-Extract가 "imputing missing data"를 밝히지만 방법은 없습니다(EHM198 L218-223, R3).
  - OI-201: R59 alarm no. 한 환자 예시만 있습니다(EHM197 L325-329).
  - OI-202, OI-203, OI-205: R60-T01 6C 'Several lengths combined', History 48, Reporting C Stated(EHM046 L349-350, L424-428).
  - OI-206–210: R1. 라벨은 "The occurrence of death"(EHM209 L172)뿐이므로 R30을 적용하지 않습니다. 결측 기록 제거는 코호트 규칙입니다(G18). Reporting F의 결측 처리 분류는 D22와도 관련됩니다.
  - OI-222: R39 min-max는 값 임베딩 함수 안에 있으므로 모델 단계입니다(EHM027 L300-337, G7).
  - OI-223–226: R85 Reporting A–D에는 'Does not apply'를 쓰지 않습니다(R13).
  - OI-231: R55 restriction 문구에 측정 키워드가 남아 있지 않습니다.

## 참고(통합자에게)
- rev13 빌드가 'Cohort restrictions as reported' 문구에서 Cohort rules 범주를 키워드로 다시 만든 흔적이 있습니다(R163, R180). 이번 라운드에서 문구가 바뀐 R123, R124, R161, R181, R182는 Cohort rules가 원문과 맞습니다. 그래도 빌드 단계의 매칭 로직은 확인이 필요합니다.
- 범위 밖이라 제안하지 않은 것: R157-T01 6B는 Not stated인데 T02·T03은 '0–6 h before'입니다. D07 반영과 관련이 있는지 확인이 필요합니다.

VERDICT: ISSUES_FOUND
