# 라운드 16 검수 요약 (검수자 claude)

## 확인한 범위
- 대상 워크북: `revisions/rev17_v5.90/Additional_File_1_rev17.xlsx`. 제안의 current 값은 모두 이 워크북의 셀에서 직접 읽어 대조했습니다.
- (가) rev17에서 바뀐 8셀(`target_changed_cells.json`): R70-T01–T08의 Tasks '6D. Detail' 값 'which stay not clear' → 'hospital stay'.
- (나) 남은 미결 항목 65개(`target_open_items.json`). 저자 결정 대기(D18–D30)에 걸린 59개는 D 번호만 적고 제안하지 않았습니다. 나머지 6개(OI-726, OI-735, OI-762, OI-763, OI-764, OI-770)는 원문으로 확인했습니다.
- 작업은 세 갈래(R70 / R29·R96 / 출판 연도)로 나누어 병렬로 진행했습니다. CODING_RULES.md와 D01–D17은 확정된 것으로 보고 그대로 적용했습니다.

## (가) rev17 변경 셀 8개: 모두 원문과 맞음
- R70-T01–T05(MIMIC-III): "the remaining 1,353 patients (59.37%) were right-censored (i.e., discharged from the hospital and lost to follow-up)" (EHM057 L717-719)
- R70-T06–T08(eICU): "the remaining 2,993 patients (56.80%) were right-censored (i.e., discharged from the hospital and lost to follow-up)" (EHM057 L725, L736-737)
- 고찰: "by modeling the in-hospital survival statuses" (EHM057 L965-967)
- 병원 퇴원 시점에 추적이 끝나므로, 6D 답 'Death before the end of the stay' 아래 세부값 'hospital stay'가 맞습니다. 'hospital stay'는 이미 워크북에 있는 값입니다.
- 연관 셀도 일관됩니다. Death window (h)는 빈칸, Place of death counted는 'Cause-specific death'(OI-638에 따라 유지), Reporting D는 'Stated'입니다.

## (나) 오류(수정 제안): 8셀, `claude_proposals.json`

### R96-T04 (OI-726, OI-762, OI-763)
원문 근거:
- "We conduct the prediction based on the first 48 h of an ICU stay" (EHM087 L520)
- "we compare the model performance when the observation window length is 8/16/24/36/40 h" (L1202-1206)
- 그림 4의 범례는 32 h입니다(round 11의 판독. 그림 텍스트가 추출되지 않아 이번에 다시 확인하지는 못했습니다).

판단:
- 관찰 창은 ICU 입실부터 셉니다. 같은 연구의 R96-T02/T03/T05/T06도 'Once, a set time after ICU admission'으로 코딩되어 있습니다.
- 32 h와 36 h는 둘 다 'at 13–47 h (not 24 h)' 구간에 들고, 둘 다 'another length'입니다. 범주 값은 충돌하지 않고 정확한 시간만 충돌합니다. 그래서 G2에 따라 숫자 셀(First prediction, History (h))만 빈칸으로 둡니다.
- Columns 시트는 First prediction을 "명시되지 않은 경우" 빈칸으로 정의하므로, 시간 없이 구간만 적는 경로가 생깁니다.
- 세 제안값은 모두 워크북에 이미 있는 범주입니다.

| 열 | 현재 | 제안 |
|---|---|---|
| 6B. When is the prediction made | Once, a set time after another starting point | Once, a set time after ICU admission |
| 6B. Detail | (빈칸) | at 13–47 h (not 24 h) |
| 6C. Detail | length not stated | another length |

### 출판 연도 (OI-764, OI-770)
- Columns 시트는 Year를 '처음 온라인에 나온 해'로 정의합니다.
- 이 다섯 셀은 round 11과 12에서 수락되었지만, 'D10과 함께 마지막에 적용' 사유로 보류되어 왔습니다. D10(A)은 확정되었으므로 원문 쪽에서 남은 쟁점은 없습니다.
- 다섯 셀 모두 D10의 R# 재정렬과 함께 적용해야 합니다. Study 표기('… 2023a' 등)도 따라 바뀝니다.

| 연구 | 현재 | 제안 | 원문 근거 |
|---|---|---|---|
| R12 | 2017 | 2018 | "AMIA Annu Symp Proc . 2018 Apr 16;2017:994–1003." (EHM217 L1) |
| R89 | 2023 | 2022 | "Available online 21 December 2022" (EHM076 L2) |
| R123 | 2025 | 2024 | "Available online 24 November 2024" (EHM120 L95) |
| R155 | 2026 | 2025 | "Available online 3 November 2025" (EHM153 L109-121) |
| R182 | 2026 | 2025 | "Available online 27 November 2025" (EHM180 L59) |

## 유지 (keep, JSON 제안 없음)
- **OI-735 (Studies R29 'Missing values filled by' = 'Interpolation'): keep.**
  - 결측 처리로 밝힌 것은 선형 보간뿐입니다: "The missing values are filled by linear interpolation imputation method" (EHM015 L555-558).
  - 마지막 값으로 채우는 부분은 "the values for coming days are padded by the latest available data to acquire complete sequences" (L463-468)입니다. 이는 아직 오지 않은 날을 채워 일별 예측용 고정 길이 서열을 만드는 입력 구성일 뿐, 결측값 처리로 기술되지 않았습니다.
  - 'Carry the last value forward'를 더하는 것은 추론이므로 유지합니다. R29-T01의 E 열과 Reporting F('Stated')도 그대로 둡니다.

## 저자 결정 대기 (제안하지 않음, D 번호만)
| D | 해당 OI |
|---|---|
| D18 | OI-688, OI-725, OI-751, OI-752, OI-753, OI-754, OI-755, OI-756, OI-757 (R21-T01, R59-T01–T03의 6A. OI-688은 D13이 확정되었지만, 'time counted back from the end' 적용은 D18에 걸려 있음) |
| D19 | OI-670, OI-671, OI-672, OI-673, OI-674, OI-675, OI-758, OI-759, OI-760, OI-761 (R99-T03 추가 여부와 연동 셀) |
| D20 | OI-689, OI-719, OI-733, OI-734, OI-736 ('adult'만 밝힌 코호트의 연령 하한: R124, R126, R171, R149, R34) |
| D21 | OI-707, OI-748, OI-749, OI-750 (민감도 결과의 AUROC_records 포함, R169 관찰 창·사망 창 변형의 과제화) |
| D22 | OI-712, OI-723 (R180 마스킹 층) |
| D23 | OI-654 (R49 Specification: evaluation) |
| D24 | OI-730 (R183 XLNetCNN 계열) |
| D25 | OI-682, OI-737, OI-738, OI-739, OI-740, OI-741, OI-742, OI-743, OI-744, OI-745, OI-746, OI-747 (R142 분류 불가 과제 여부와 연동 셀) |
| D26 | OI-765 (R31 2단계 모델 계열) |
| D27 | OI-426, OI-427, OI-531, OI-532 (R31-T01/T02 6C) |
| D28 | OI-233, OI-465, OI-466, OI-573, OI-574 (R65 초록에만 있는 시간 분할) |
| D29 | OI-324, OI-478, OI-581, OI-766 (R83 Largest AUROC와 G2) |
| D30 | OI-622 (R103 Specification: task와 6A) |

합계는 D 대기 59개, 원문 판단 6개(수정 5개 OI → 8셀, 유지 1개)로 65개입니다.

## 애매한 값
- 없음. 다만 R96-T04의 32 h는 그림 4 범례에만 있어 텍스트로 다시 확인하지 못했습니다. 범주 제안은 32 h든 36 h든 같으므로 결론에는 영향이 없습니다.

VERDICT: ISSUES_FOUND
