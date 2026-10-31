# 22라운드 검수 (Claude) — rev23_v5.96, 두 번째 전수 대조 첫 라운드

## 확인 범위
- (가) rev23에서 바뀐 셀 15개(R34, R143, R145, R92)를 원문과 다시 대조했습니다.
- (나) 이번 묶음 20편(R1, R2, R3, R6, R8, R9, R10, R11, R12, R13, R14, R15, R17, R18, R21, R22, R23, R25, R26, R27)은 Studies, Tasks, Reporting, AUROC_records의 모든 셀을 처음부터 원문과 대조했습니다.
  - 20편을 4편씩 다섯 묶음으로 나누어 병렬로 검토했습니다.
- 이미지로만 된 표와 그림은 PDF를 렌더링해 확인했습니다.
  - ghose2015improved.pdf 5쪽: R6 그림 1 범례
  - aperstein2019improved.pdf 8쪽: R21 표 5/6 체크 표시
  - feng2019dcmn.pdf 7쪽: R22 표 II
  - feng2019dcmn.pdf 8쪽: R22 그림 3A 막대 수치
  - gupta2020transfer.pdf 22쪽: R23 그림 12
  - R26 표 2: PDF가 없어 PMC 이미지로 확인했습니다.
  - R12: PDF가 없어 그림 2 수치는 확인하지 못했습니다(T02는 빈칸 유지).
- open 항목(open_items.json)은 모두 저자 결정(D18–D30)이나 통합자 규칙 결정을 기다리는 상태입니다. 이번 라운드에 새 근거가 없어 다시 제안하지 않았습니다.
- 다시 제기하지 않은 항목:
  - kept나 resolved로 끝난 항목
  - 각 라운드 integration.md와 adjudicated 파일에서 판정한 항목
  - D18–D30 대기 항목: R21 6A/설계(D18), '성인'만 있고 나이 기준이 없는 코호트 규칙(D20; R6, R8, R11, R15), R1 결측 기록 제거(D22)
  - D10과 함께 반영할 연도(R12)

## (가) rev23 변경 셀 (15셀): 모두 원문과 일치
- **R34:** 맞습니다.
  - Studies 'Largest AUROC'와 Tasks R34-T01 'Largest AUROC of the task'가 빈칸입니다.
  - AUROC_records 'R34 | IHM | Recurrent network'는 '0.72; 0.77'이고, 최대값 0.77, 첫 값 0.72입니다.
  - 근거: EHM021 L411 0.8463과 그림 5a 0.8472가 G2 충돌이고, 0.72(L593)와 0.77(L596)이 남습니다. 21라운드 결정 그대로입니다.
- **R143 'Another method' 추가 (Studies와 T01):** 맞습니다. ETM140 L371-373에 "mean, mode, or zero"가 있습니다.
- **R145 'Another method' 추가 (Studies와 T01–T06):** 맞습니다. EHM142 L234-236에 "median ... or mode ... from the training set"이 있습니다.
- **R92-T01 'A step fitted beyond the training data':** 맞습니다. EHM083 L969-971에서 eICU 이상 기준을 "20-percentile ... 80-percentile of all records"로 정합니다.

## (나) 수정 제안 (19셀: 오류 14, 애매 5)

### 오류 (type "error")
1. **R2 | daily | Linear or logistic regression 'Model AUROC records':** SAPSII a 검증 AUROC 0.809; 0.839; 0.849; 0.826; 0.805를 덧붙여야 합니다.
   - 위치: EHM210 fold 300 L51, 표 4
   - SAPSII a는 SAPS II 식에 서비스 지시변수 2개를 더해 날짜별로 학습한 로지스틱 모델입니다. 표 3에 학습 관측 수와 자유도 20이 나옵니다(L42-49).
   - 따라서 고정 임상 점수가 아니라 회귀 모델입니다(G5, G17).
   - 최대값 0.887과 첫 값 0.876은 그대로입니다.
2. **R9 Studies 'Grid width':** '1 h grid'를 'finer than 1 h'로 바꿔야 합니다.
   - 첫 입력은 1분 단위 HR/BP 시계열입니다(EHM213 L108-110, L117-119; G11).
   - D12=A로 범주가 생길 때 같은 저자, 같은 자료인 R8은 옮겼지만 R9는 빠졌습니다.
   - Tasks의 'D. Grid width'는 이 값을 따릅니다.
3–4. **Reporting R9-T01, R9-T02 'F. Value transformation':** 'Not stated'를 'Stated'로 바꿔야 합니다.
   - 근거: "HR and BP time series were detrended."(L128-129)
   - R8의 같은 문장은 1라운드에서 'Stated'로 판정했고, 그 note에 R9에도 같게 적용하라고 적혀 있었지만 반영되지 않았습니다.
5. **R12 | benchmark | Tree ensemble 'Model AUROC records':** '0.927'을 빈칸으로 바꿔야 합니다(행 삭제).
   - 5라운드가 GB를 G2 충돌로 판정해 R12-T01 최대값을 비웠습니다. 표 3과 초록은 0.927, Discussion의 benchmarking 문단은 0.920입니다.
   - 그 note에 "AUROC_records R12 benchmark rows need the same G2 check"라고 남았지만 처리되지 않았습니다.
   - R7(rev22)과 R34(rev23) 선례에 따라 기록 셀에서도 충돌 값을 빼야 합니다.
6. **R17 | IHM24 | Linear or logistic regression 'Model AUROC records':** 표 2 외부 검증 값 9개를 추가해야 합니다.
   - MPMC 학습 행: 0.781, 0.714, 0.823, 0.803
   - BIDMC 학습 행: 0.867, 0.729, 0.888, 0.814, 0.857
   - 위치: EHM205 L434-483
   - 1라운드(adjudicated_b)는 25개 전체를 수용했지만, rev03에는 본문 값, UCSF 행, 통합 값 12개만 들어갔습니다.
   - 중복을 한 번만 세면 21개입니다. 최대값 0.923과 첫 값 0.923은 그대로입니다.
7–8. **R22 | next24 | Linear or logistic regression / Tree ensemble:** 그림 3A의 단일 양식 막대 값을 추가해야 합니다.
   - LR: '0.8562; 0.8376; 0.8125'
   - XGboost: '0.8655; 0.8472; 0.8246'
   - 위치: feng2019dcmn.pdf 8쪽 그림, 본문 EHM011 L919-921, L934
   - 코호트, 예측시점, 레이블, 5-fold CV가 같고 입력 양식만 다릅니다. 따라서 규칙 R31(가린 양식은 같은 과제의 변형)과 R23(수치가 인쇄된 그림)이 적용됩니다.
   - 최대값과 첫 값은 그대로입니다.
9–10. **R25-T01 '6B' / 'First prediction':** 6B를 'Once, a set time after another starting point'로 바꾸고, First prediction 48은 빈칸으로 바꿔야 합니다.
   - 근거: "at least 48 hours of hospital stay ... every 2 hour in the first 48 hours"(EHM013 L584-586)
   - 48시간 창이 ICU 입실에 묶여 있지 않습니다(G12).
11–12. **R27 Studies 'Two or more models compared' / 'Model comparison: highest step met':** 'yes'를 'no'로, '1. Compared…'를 'No model comparison'으로 바꿔야 합니다.
   - 근거: "Model performance is measured by accuracy"(EHM014 L791), 표 III은 정확도만 보고합니다(L905, L928).
   - AUROC가 없으므로 G4상 비교가 아닙니다.
   - Tasks의 'H. Models compared'와 Reporting G의 CI 셀('Does not apply')은 이 값을 따릅니다.
13. **R27-T01 'Preprocessing fit (coded)':** 'At least one step training-only, not all stated'를 'Not stated'로 바꿔야 합니다.
   - 학습 자료 한정이라고 밝힌 것은 Word2vec 임베딩뿐입니다(L781-783). G7(2라운드 규칙)에 따르면 임베딩은 모델 단계입니다.
   - 1라운드의 수용은 G7보다 앞선 판정이라, 이 제안은 규칙을 적용한 것이고 다시 제기하는 것이 아닙니다.
   - 원핫 코딩(L559)과 단어 선택(L885-891)이 어떤 자료로 적합되었는지는 원문에 없습니다.

### 애매 (type "ambiguous")
1. **R12 | benchmark | Linear or logistic regression:** '0.897; 0.892; 0.896'을 '0.897'로 바꾸는 제안입니다.
   - 5라운드가 GB에 쓴 것과 같은 benchmarking 문단(L81-82)에 LR 0.892와 LASSO 0.888이 있습니다. 표 3에서는 LR 0.896, LASSO 0.892입니다.
   - 그런데 결론(L94)은 0.920과 0.892를 실시간 실험 값으로, 0.896을 24 h 값으로 밝힙니다.
   - 정해야 할 규칙: 문단 위치로만 실험에 묶인 값이 그 문단의 모든 모델에 G2 충돌을 만드는가?
   - L94를 근거로 하면 GB의 5라운드 판정도 다시 볼 여지가 있습니다. 다만 그 판정은 이미 정해진 것이라 오류 5는 그 판정을 따랐습니다.
   - 어느 쪽으로 정해도 최대값과 첫 값 0.897은 그대로입니다.
2. **R14-T01 'Preprocessing fit (coded)':** 'Not stated'를 'A step fitted beyond the training data'로 바꾸는 제안입니다.
   - 근거: 데이터 전처리 절에서 "the dataset"을 군집 + EM + copula로 대치한 뒤 10-fold CV를 합니다(EHM005 L143-159, L332-333).
   - 선례는 R83("whole sample")과 R84("entire dataset")입니다.
   - 애매한 이유: "the dataset"만 있고, 근거가 단계의 순서뿐입니다.
3–4. **R2-T01, R2-T02 '6A' / '6A. Detail' (4셀):** 'Not stated'와 빈칸을 'Another rule'과 'another selection'으로 바꾸는 제안입니다.
   - 근거: "limited to the first 7 ICU days and episodes where the patients received full treatment (i.e., full code). Periods after dialysis was started were also excluded."(EHM210 fold 300 L19-20)
   - 예측시점까지의 정보로 기록을 제외하므로 G13에 해당합니다.
   - 애매한 이유: 원문이 이것을 예측시점의 포함 규칙이 아니라 자료 범위의 제한으로 서술합니다.
   - Reporting A가 이 값을 따릅니다.

## 오류 없음으로 확인한 연구 (주요 근거)
- **R1:**
  - 코호트 13,164명. 18세 미만, 화상, 우회술을 제외했습니다(L124-128).
  - [−1,1] 척도화와 1-of-C 코딩입니다(L364-369).
  - 2/3–1/3 무작위 분할을 30회 했습니다.
  - 표 5 시험 AUC가 FFN·LR 셀과 일치하고, 최대값은 0.8712입니다. 계수를 고정한 SAPS II 0.7984는 행이 없습니다(G17).
  - 초록의 범위는 반올림으로 일치하므로 G2가 아닙니다.
- **R3:**
  - 마지막 값 반복과 정상값 가정이므로 'Carry the last value forward; A fixed value'입니다.
  - z-score를 썼고, 70/30 + 5-fold입니다.
  - 코호트 수가 "approximately ten thousand"로만 나오므로 빈칸입니다.
  - 미분류 과제라 AUROC_records 행이 없습니다.
- **R6:**
  - 결측은 0으로 채웠고 2 h 격자입니다(L164-170).
  - RF와 10-fold CV입니다.
  - 본문 0.79와 그림 1 범례 0.79가 같습니다.
  - SAPS-I은 AUROC 없이 비교되므로 '비교 없음'입니다.
- **R8:**
  - 1분 MAP, 'finer than 1 h'입니다.
  - Gaussian 잡음으로 채웠으므로 'Another method'입니다.
  - 표 1과 본문의 AUROC가 일치하고, 최대값은 0.74입니다.
  - SAPS-I 0.65는 행이 없습니다.
- **R10:**
  - 표 1의 6개 행이 일치합니다.
  - 930개 파형, ICU 사망, 마지막 창(17.07 h), 5-fold입니다.
  - AUPRC와 코호트 사망률이 함께 있으므로 'yes'입니다.
- **R11:**
  - hold 원칙이므로 'Carry the last value forward'입니다.
  - 원핫 코딩과 [0,1] 척도화입니다.
  - LR 0.84, Cox 0.78입니다. KNN은 'Other'라 행이 없습니다.
- **R13:**
  - 7,537명, 층화 1/3 시험 분할입니다.
  - 표 1 값이 모두 일치하고, 최대값은 0.865입니다.
  - 사망 장소가 없으므로 6D는 'Not stated'입니다.
- **R15:**
  - 17,274명(12,091 + 5,183)입니다.
  - 구간화했으므로 'Binned into categories'입니다.
  - 70/30 분할이고, LR 개발과 시험이 모두 0.80이므로 '0.8; 0.8'입니다.
  - SAPS-I 0.72는 행이 없습니다.
- **R18:**
  - 21,911건입니다.
  - 0 채움과 MICE이므로 'A fixed value; Learned or multiple imputation'입니다.
  - 대치를 fold 이전에 했으므로 'A step fitted beyond the training data'입니다.
  - 표 2의 36개 셀이 일치합니다.
- **R21:**
  - 코호트는 G2로 빈칸입니다(1,304 대 4,500).
  - 표 4–6의 LR, ANN, SVM 값이 일치합니다. 0.9146은 단일 Poly SVM의 값입니다(PDF 8쪽).
  - 결과는 ICU 생존이므로 ICU 사망입니다.
- **R23:**
  - 0/1 마스크와 원핫입니다.
  - TimeNet-48 0.852만 해당합니다. 참고문헌 [10]의 값은 제외합니다.
  - 그림 12에는 수치가 없습니다.
- **R26:**
  - 결측을 −1,000으로 채웠습니다.
  - 24 h부터 6 h마다 예측합니다.
  - Hosmer-Lemeshow가 보고되었습니다.
  - AUPRC 0.381과 사망률 1.2%가 무작위 분할과 함께 나오므로 'yes'입니다.
  - 표 2의 0.883/0.887/0.896/0.905가 본문과 같습니다.
- 위 제안 셀을 뺀 R2, R9, R12, R14, R17, R22, R25, R27의 나머지 셀도 원문과 일치합니다.
  - R2: 코호트 10,066, 28 h 유지 후 채움, INR 정상 가정, 0/1 표시
  - R17: 101,196명, 중앙값 대치, AUPRC와 보정 'yes'
  - R22: 6,177건, 2 h 격자, 앞값 채움과 마스크, min-max
  - R25: 13,998명, z-score, 5-fold, 표 I 16개 값
  - R27: 10,000명, 마지막 노트 20개

VERDICT: ISSUES_FOUND
