# 25라운드 검수 (Claude) — rev26 두 번째 전수 대조 4묶음

## 확인한 범위
- (가) rev26에서 바뀐 19셀(`target_changed_cells.json`): 모두 rev26 값이 After와 같고 원문과도 맞습니다. 함께 바뀌어야 하는 셀도 일관됩니다.
  - R66-T01, R84-T01: 6A '이후 사건 기반 선택'. 근거는 여러 ICU 체류·전실 입원 제외(EHM196 L124-126, EHM070 L173-178)입니다. Reporting A는 '밝힘'입니다.
  - R67-T01..T03: 6A '이후 사건 기반 선택'. 근거는 ICU 30일 초과 체류 제외(EHM054 L90-91)입니다. Reporting A는 '밝힘'입니다.
  - R82-T01: 6A 세부가 바뀌었습니다. 순환망 AUROC 기록에서 0.875가 빠졌습니다(본문 0.877 대 표 0.875, G2). 최대값은 0.877 그대로입니다.
  - R80: 코호트 규칙이 '명시 안 됨'이고, 제한 서술 칸은 빈칸입니다. 포함·제외 기준은 원문에 없습니다.
- (나) 20편(R85, R86, R87, R88, R90, R91, R93, R94, R95, R96, R97, R98, R99, R101, R102, R104, R105, R106, R107, R109)
  - Studies, Tasks, Reporting, AUROC_records의 모든 셀을 원문과 처음부터 대조했습니다(병렬 5묶음).
  - 그림·표 이미지만 있는 값은 PDF 페이지를 렌더링해 확인했습니다: R86 p4-5, R91 p5, R95 p6, R96 p10, R98 p8, R106 Fig. 2.
  - 앞 라운드에서 수용한 값(rounds/*/accepted_*.json, adjudicated_*.json)이 rev26에 반영되었는지도 연구마다 확인했습니다.
- OI-779: R91-T01, R101-T01, R106-T01을 확인했습니다. 세 연구 모두 원문이 여러 ICU 체류·전실 제외를 직접 밝힙니다.

## 오류 (수정 제안, 14셀)
1. **OI-779 / G13·OI-667: 벤치마크식 '여러 ICU 체류·전실' 제외** — R89·R123·R124·R66·R84와 같은 처리입니다.
   - **R91-T01** (EHM082 L687-689: "the records that involve transfers between different ICU wards ... are excluded")
     - 6A: 'Not stated' → 'Chosen by what happened after that time'
     - 6A 세부: 빈칸 → 'another selection based on later events'
     - Reporting A: 'Not stated' → 'Stated'
   - **R101-T01, R101-T02** (EHM095 L250-253: "who were in the ICU only once, and who did not move between ICU wards or wards during the same hospital stay"). 이 단계는 모든 과제가 쓰는 기본 코호트에 적용됩니다(Fig. 1 설명).
     - T01 6A: 'Still in the ICU and alive at the prediction time' → 'Chosen by what happened after that time'
     - T01 6A 세부: 'minimum ICU stay to a set hour (e.g. 48 h)' → 'another selection based on later events'. 이 decompensation 과제는 4시간부터 예측하므로 지금 세부 값은 근거도 없습니다.
     - T02 6A: 'Not stated' → 'Chosen by what happened after that time'
     - T02 6A 세부: 빈칸 → 'another selection based on later events'
     - T02 Reporting A: 'Not stated' → 'Stated'
     - 참고: OI-612(kept)는 과제를 추가하는 문제였고, 6A 값을 정한 것은 아닙니다.
   - **R106-T01** (EHM100 L220-221: "patients who were readmitted to the ICU or transferred between ICUs were excluded")
     - 6A: 'Not stated' → 'Chosen by what happened after that time'
     - 6A 세부: 빈칸 → 'another selection based on later events'
     - Reporting A: 'Not stated' → 'Stated'
2. **R87 Studies 'Largest cohort unit': 빈칸 → 'patients'**
   - 5라운드에서 Largest cohort 366504를 수용하면서 함께 딸린 값으로 단위 'patients'도 수용했지만, 단위만 반영되지 않았습니다.
   - 근거: EHM073 표 1 L403-404 "patients of MIMIC-IV 366504"
   - rev26에서 Largest cohort 값이 있는데 단위가 없는 연구는 R87 하나뿐입니다.
3. **R85-T01 Reporting 'F. Value transformation': 'Not stated' → 'Stated'**
   - 8라운드 수용 메모는 "Reporting F. Value transformation stays Stated"인데, rev10 재빌드에서 'Not stated'로 바뀌었습니다.
   - 근거: EHM071 L106-113 "centered value", "centered one-hot encoding"
   - R2, R4, R8, R9, R83처럼 Scaling이 'None of these stated'이면서 F가 'Stated'인 선례가 있습니다.
4. **R93-T01 Tasks 'J. Results reported': 'None of these' → 'AUROC for the task'**
   - 과제 AUROC가 표 I–IV에 인쇄되어 있고 AUROC_records도 4행 있습니다.
   - 최대 AUROC가 빈칸인 것은 G2 상충(MedCT-BERT 0.8921 대 0.8894) 때문일 뿐입니다.
   - G2로 비운 다른 과제(R7-T01, R12-T01, R34-T01, R35-T03, R83-T02, R114-T01)는 모두 'AUROC for the task'를 유지합니다.

## 애매한 값
1. **R99-T02 'Largest AUROC of the task' 0.877 → 빈칸(G2)?**
   - 표 3은 같은 모델을 양성·음성 클래스를 바꾸어 다시 인쇄했는데, In 48h ROC가 0.875입니다. 표 1은 0.877입니다(EHM094 L1469-1500, L1588-1611). 24시간은 두 표 모두 0.876입니다.
   - 클래스를 바꾸어도 AUROC는 변하지 않으므로, 같은 값을 다르게 인쇄한 것(G2)일 수 있습니다.
   - 그러나 표 3이 표 1과 같은 평가 자료라고 명시하지는 않습니다.
   - 결정할 것: 두 표를 같은 평가로 보고 G2를 적용할지.
   - 연구 단위 Largest AUROC는 D19·D29 대기라 제안하지 않았습니다.

## 참고 (제안하지 않음)
- R109: 48시간 코호트가 본문(L1311)은 20,070, 표 1은 24,070입니다. 최대 코호트는 39,097이므로 영향받는 셀이 없습니다.
- R104: 본문은 Transformer-GAT가 가장 좋다고 쓰지만, 표 III의 최고는 MPNN 0.872입니다. 인쇄된 수치끼리 상충하는 것은 아닙니다. 과제는 Unclassified라 AUROC_records 행이 없습니다.
- R94: 원문은 "Following [15]"라고만 쓰고 여러 ICU 체류 제외를 직접 밝히지 않으므로 6A를 유지합니다.
- R88: 'Specification: task' = 'Sources disagree'는 원문과 모순되지 않아 유지합니다.

## 문제 없는 연구와 중점 확인 사항
R86, R88, R90, R94, R95, R96, R97, R98, R102, R104, R105, R107, R109는 문제가 없습니다.
- **AUROC, G2**
  - 표·본문·그림과 일치: R88 DEC24/IHM48, R94 12행, R95 24값 2행, R96 mort48와 그림 4 범례 최대값, R102(0.6760/0.6761은 R16 반올림), R106 22값, R107, R109
  - 이미 G2로 제외한 값: R91 그림 4 0.718 대 본문 0.728
- **결측 처리**
  - R95 방법 없는 imputation → Another method(R3)
  - R102 앞값 채움 + 고정값 + 역방향 복사 → Another method(G8)
  - R106 역방향 채움 → Another method
  - R87 학습형 대치 + 0/1 표시
  - R99 고정값 + 표시
  - R104 앞값 채움 + 평균
- **학습 자료 밖 적합 / 학습 자료로만 적합**
  - R96 전체 환자 평균 → 'A step fitted beyond the training data'
  - R106 학습 표본 평균·표준편차 → 학습 자료로만 적합
- **사망 장소·정의**
  - Sources disagree(G20): R96, R105
  - ICU 사망(R30): R106, R102, R104, R109
  - 원내 사망: R86 7일 = 168 h, R91 원내, R107 퇴원 상태
- **G17**: Unclassified 과제(R87, R99, R104)와 그림에만 있는 AUROC(R86, R98, R105)에는 AUROC_records 행이 없습니다.
- **다른 논문에서 옮겨 온 비교값(R27)은 제외**: R85, R88, R101
- **결정 대기·이미 판정한 항목은 다시 제기하지 않음**: R95 D12, R97/R107 D23, R99 D19, R90 코호트, R94 단위

VERDICT: ISSUES_FOUND
