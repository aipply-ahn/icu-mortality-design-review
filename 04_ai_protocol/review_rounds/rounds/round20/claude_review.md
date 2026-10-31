# 20라운드 검수 (Claude) — rev21_v5.94 수렴 확인

## 확인 범위
- (가) rev21에서 바뀐 셀 13개를 원문과 다시 대조했습니다.
- (나) 무작위로 뽑은 10편(R7, R41, R54, R61, R71, R123, R141, R158, R170, R178)의 Studies, Tasks, Reporting, AUROC_records 셀을 모두 처음부터 원문과 대조했습니다.
  - 이미지로만 된 표는 PDF를 렌더링해 읽었습니다: R71 7–8쪽, R170 5·8·12·13·16쪽, R7 9–10쪽.
  - R170의 PDF(RR0350.pdf)는 references/pdf에 없어 results/derived/prompt86b_review/screening/fulltext/RR0350.pdf를 썼습니다. SHA-256은 Sources 시트와 같습니다.
- open 항목(open_items.json)은 모두 저자 결정(D18–D30)이나 통합자 규칙 결정을 기다리는 상태이고, 이번 라운드에는 새 근거가 없어 다시 제안하지 않았습니다.
- 다시 제기하지 않은 항목:
  - open_items.json에서 kept나 resolved로 끝난 항목
  - 각 라운드 integration.md와 adjudicated 파일에서 이미 판정한 항목
  - D18–D30 대기 항목과 D10과 함께 반영할 연도

## (가) rev21 변경 셀 (13셀): 모두 원문과 일치
- **Studies R19와 Tasks R19-T01–T09 'Missing values filled by' / 'E. Filled by'에 'Another method' 추가:** 맞습니다.
  - 근거: EHM009 L807-810의 "forward and backward imputation ... mean imputation"
  - G8에 따라 backward 대치는 'Another method'입니다.
- **Tasks R31-T02 '6A. Detail' = 'time counted back from the end':** 맞습니다.
  - R31-T02는 퇴원 시점 평가(EHM017 L837-841, "Finally at discharge, all models achieve AUROC of 0.85 ... given the data accumulated over the whole hospital stay")로, end-anchored 과제입니다.
  - 'Chosen by what happened after that time'를 쓰는 end-anchored 과제 44행 가운데 38행이 같은 세부값을 씁니다.
  - 7라운드에 수용한 변경(rounds/round07/adjudicated_gpt.json)과도 같습니다.
  - 'EHR data to the end of the ICU stay required'는 이 연구가 병원 체류 자료를 쓰므로 맞지 않았습니다.
- **Tasks R118-T01 '6D. Detail' = 'hospital stay', 'Place of death counted' = 'Hospital death':** 맞습니다.
  - 근거: ji2025ehr.pdf 1쪽 초록의 "In-Hospital Mortality (IHM)"
  - 규칙: R30

## (나) 무작위 10편: 오류 (수정 제안, 3셀)
1. **Tasks R7-T01 'Largest AUROC of the task'**
   - 값: 0.786 → 빈칸
   - 근거: Figure 5의 raw data 모델에 대해 본문과 캡션의 AUROC가 다릅니다.
     - 본문 EHM216 L580-582: "For the same prediction based on raw values, the AUC for SVM is 0.770 and the AUC for ANN is 0.689."
     - 그림 5(b) 캡션 L607-608: "using raw data. The AUC for SVM is 0.786 while the AUC for ANN is 0.770."
     - PDF 9–10쪽에서도 같은 내용을 확인했습니다.
   - 같은 양을 두 값으로 인쇄했고, 반올림 차이가 아니며, 어느 쪽이 분석값인지 밝히지 않았습니다. 따라서 G2에 따라 빈칸입니다.
   - 선례: R35-T03, R83-T02
   - 재제기가 아닌 이유:
     - 1라운드(adjudicated_a.json)는 G2가 생기기 전이라 이 충돌을 "internal conflict, recorded here"라고 적기만 하고 0.786을 택했습니다.
     - 2라운드 G2는 R7의 코호트 수(3,287 대 3,288)에만 적용되었고, 이 AUROC 충돌은 이후 어느 라운드에서도 판정되지 않았습니다.
   - 'J. Results reported'는 OI-728에 따라 'AUROC for the task'를 유지합니다.
2. **AUROC_records 'R7 | day5death | Support vector machine'**
   - 값: '0.769; 0.77; 0.769; 0.786' → '0.769; 0.769'
   - 충돌하는 raw data 두 값(본문 0.770, 캡션 0.786)을 모두 뺍니다. R35 Bagging 0.916/0.911의 처리와 같습니다.
   - SOFA 입력 SVM 0.769는 본문과 캡션이 같습니다.
   - 따라서 'AUROC used (largest)'는 0.786에서 0.769로 바뀝니다.
3. **AUROC_records 'R7 | day5death | Feedforward network'**
   - 값: '0.689; 0.689; 0.689; 0.77' → '0.689; 0.689'
   - raw data ANN은 본문 0.689와 캡션 0.770이 충돌합니다. SOFA 입력 ANN 0.689는 본문과 캡션이 같습니다.
   - 따라서 'AUROC used (largest)'는 0.77에서 0.689로 바뀝니다.
- 위 변경을 반영할 때 함께 처리할 것:
  - AUROC_pairs에서 R7을 쓰는 행은 다시 계산해야 합니다.
  - Studies R7 'Largest AUROC'(0.786)는 과제 최대값이 G2 충돌일 때의 연구 최대값 문제가 됩니다. 이는 OI-766/OI-324(R83)와 같은 대기 결정(D29)이라 제안하지 않았습니다.

## 애매한 값 (2셀, type "ambiguous")
- **AUROC_records 'R141 | IHM48 | Recurrent network'와 'R141 | IHM48 | Hybrid network'**
  - 대상: FT-LSTM의 값 0.8428(MIMIC-III, 표 2)과 0.4863(MIMIC-IV, 표 10). 지금은 Recurrent network 행에 있습니다.
  - 원문 EHM133 L2009-2016의 기술: "FT-LSTM (Flexible Time-aware LSTM Transformer) ... At the base level, it uses a pre-trained ClinicalBERT model ... time-aware layer"
  - 같은 연구에서 같은 구조(BERT + 순환층)인 다음 두 모델은 Hybrid network로 코딩되어 있습니다(1라운드 판정).
    - HierTrans(L1996-2001)
    - Flat(BERT + LSTM)
  - G6/R33(하위 계열은 보고서의 구조 기술을 따름)을 적용하면 Hybrid로 옮겨야 합니다.
  - 애매한 이유: L975-977은 "we implement Bert-tiny ... as the text encoder across all baselines"라고 합니다. 이렇게 읽으면 MedFuse 같은 다중 모달 기준 모델도 모두 BERT와 다른 망의 결합이 됩니다. 그런데 MedFuse는 1라운드에 Recurrent로 판정되었습니다.
  - 정해야 할 규칙: 공통 텍스트 인코더를 하위 계열 판정에 넣는가, 아니면 보고서가 그 모델의 구조로 기술한 것만 보는가.
  - 두 행 모두 최대값(0.8602, 0.8815)과 첫 값은 바뀌지 않습니다.

## 오류 없음으로 확인한 연구
- **R41:**
  - 코호트 7,537명과 두 번 이상 방문 규칙(L151, L186-188)
  - 사망 장소 'Death in any place'(병원 기록과 사회보장 사망 기록, L188-191)
  - 표 2 AUROC: RETAIN은 "built on an RNN model"(L212)이므로 Recurrent
  - 최대값 0.89
- **R54:**
  - 코호트 36,283명과 코호트 규칙 4개(L260-268)
  - 결측: LOCF와 −1(L649-651)
  - 표 3과 표 5의 AUROC_records 5행
  - 과제 최대값 0.88/0.88/0.91/0.88, 연구 최대값 0.91
  - 6D/사망 장소 'Sources disagree'(G20, 3라운드)
- **R61:**
  - 세 결과를 묶은 AUROC 하나이므로 최대값은 빈칸, AUROC_records 행은 없고 J는 'None of these'(OI-040, 4라운드)
  - 사망 창 8760/720 h
- **R71:**
  - 표 I–X(PDF 7–8쪽)의 Recurrent 12개와 Attention 20개 값
  - 최대값 0.8598, 코호트 13,998명
  - 0으로 채움과 학습 기반 대치, 0/1 플래그
- **R123:**
  - 표 A2–A5의 Recurrent 32개 값과 최대값 0.94
  - 결측: LOCF, LOCB('Another method'), 중앙값, 고정값
  - 표 4 시험셋 사망률과 함께 AUPRC 'yes'
- **R141 (애매한 2셀 외):**
  - 코호트 빈칸(G2)
  - LOCF와 고정값
  - 최대값 0.8815
  - 5개 AUROC_records 행이 표 2·4·5·10·11과 값 단위로 일치
- **R158:**
  - 6,677 ICU stays, 1 h 격자, Hybrid 행(표 1·2·4)
  - 6D 'ICU stay'/'ICU death'
- **R170:**
  - 넓은 eICU 코호트 93,478(9라운드), 시기 분할 포함 검증
  - 보정 'yes'(표 4 기울기)
  - AUPRC 'yes'(층화 분할, 시험셋 사망률 9.9%)
  - Tree ensemble 20개 값과 LSTM 0.696
  - NEWS2는 G17에 따라 행이 없음
- **R178:**
  - 과제 최대값 0.863과 0.685(학습 AUC 제외, R24)
  - T02 사망 장소 'Sources disagree'(G20)
  - 사망 창 672 h, 연도 2026

## 문제로 세지 않은 항목 (언급만)
- **R123 연도(2025 대 2024):** D10과 함께 반영할 사항입니다(OI-764, OI-770).
- **R123-T01 '6B. Detail' 빈칸:** OI-727에서 보류 중입니다.
- **R178 'Specification: task' = 'Fully specified':** D30(OI-622) 대기입니다.
  - 참고: R178은 모든 과제에서 Reporting B와 C도 'Not stated'입니다. 따라서 D30을 적용할 때 6A만이 아니라 B와 C도 확인해야 합니다.
- **R41 'Specification: evaluation':** D23 대기입니다(OI-271, OI-543).
- **R54 관찰 창 변형 과제:** D06/D11에 따른 것입니다. R54-T01은 D18 대기입니다(OI-229).
- **R61 'Two or more models compared' = 'yes':** 묶은 AUROC 하나에 근거한 값입니다. 4라운드에 언급되었지만 판정은 없었습니다. R43과 R151에서도 'yes'를 유지하고 있어 제안하지 않았습니다.
- **R7 'Largest AUROC'(연구):** 위 오류 1을 반영하면 D29 대기 결정을 따릅니다.

VERDICT: ISSUES_FOUND
