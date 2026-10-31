# 라운드 28 검수 (Claude) — 두 번째 전수 대조 마지막 묶음

기준 워크북: `revisions/rev29_v6.02/Additional_File_1_rev29.xlsx`. 제안: `claude_proposals.json` (2개, 모두 ambiguous, 한 사안).

## 확인한 범위
- (가) rev29 변경 셀 14개: 모두 원문과 일치.
  - R140: 코호트 제한 문구에 'no multiple ICU admissions/transfers'를 추가했고, R140-T01 6A는 '이후 사건 기반 선택'(G13/OI-779)으로 바꿨음. 근거는 "Cases with multiple ICU admissions or transfers within the ICU are excluded"(EHM134 L350-351).
  - R110 절제 값: 순환망 셀에 0.8443(X만), 주의 셀에 0.8748(N만)이 들어갔음(EHM105 L776, L783, L823). 주의 셀 최대값도 0.8748로 바뀌었음.
  - R145 D15 분리:
    - 기존 dynamic24 셀의 48값이 dynamic24 28값과 to_discharge24 20값으로 빠짐없이 나뉘었음.
    - R145-T01 최대 AUROC는 0.944, 새 끝 기준 과제 R145-T07은 0.99임. 퇴실 시점 98.9(EHM142 L718-719, L986-987)와 보충 표 S2/S3에 맞음.
    - T07의 6A–6E, Reporting, End_anchored 행, 'Monitoring-oriented' 설정은 R28-T02·R44-T02와 같은 방식임.
    - Studies의 끝 기준 과제 수 1과 최대 AUROC 0.99도 맞음.
- (나) 12편 전수 대조: R164, R165, R166, R172, R174, R175, R177, R179, R180, R181, R182, R183.
  - Studies, Tasks, Reporting, AUROC_records, End_anchored의 모든 셀을 원문과 처음부터 대조했음.
  - 그림·표가 이미지로만 있는 경우 PDF 페이지를 렌더링해 확인했음. R180은 yan2026deep.pdf p.5, p.10(그림 2), R182는 p.8, p.12(그림 3, 7: AUROC 수치 없음).
- 미결 항목(1번)의 open 143개는 모두 저자 결정 대기 항목, 규칙 질문, 또는 대기 중인 ID·연도 변경이어서 이번에 새로 제안하지 않았음. 예외로 OI-779는 아래와 같이 R180을 확인했음.

## OI-779 (R180): 적용되지 않음
- R180의 제외 규칙은 "No inter-hospital transfer records"와 "No multiple ICU readmissions within a single calendar day"임(EHM178 L249-251, 그림 1 "transfers between hospitals").
  - 이는 벤치마크의 '여러 ICU 체류·ICU 내 전실 제외'가 아님.
  - 이 연구는 오히려 여러 ICU 입실을 입력으로 씀(L121-123, L278-301).
- 예측 시점도 명시되지 않음(6B Not stated). 따라서 G13을 적용할 기준 시점이 없음.
- 6A 'Not stated'를 유지함. 두 규칙은 이미 'Cohort restrictions as reported'에 있음.

## 오류(수정 제안)
- 없음.

## 애매한 값
- **R172 (Studies 'Also 0/1 missingness flag', Tasks R172-T02 'E. 0/1 missingness flag'): 빈칸 → yes?**
  - 원문: MIMIC-IV 특징은 채널·창마다 'was ever measured'(측정 여부 0/1) 요약을 포함하고, 결측은 모집단 평균으로 채움(UPD001 L716-719).
  - eICU 과제(R172-T01)에서는 이 요약을 뺐다고 밝힘(L2021-2022). 따라서 R172-T01은 빈칸을 유지함.
  - 규칙 결정이 필요한 점: 창별 '측정 여부' 요약 특징을 0/1 결측 지시변수로 볼지. 워크북에 같은 특징을 쓴 선례가 없음.

## 검토했으나 제기하지 않은 것
- **R177-T01, R179-T01의 'Preprocessing fit (coded)'**: 'A step fitted beyond the training data'로 읽을 여지가 있으나, 그렇게 보려면 추론이 필요해 Not stated를 유지함.
  - R177: "the global mean value was used for imputation"(EHM183 L1049). 'global'이 어느 자료인지 밝히지 않음.
  - R179: "Site-specific z-score normalisation"(EHM177 L136-143). 외부 eICU 병원이 자기 통계로 정규화했다고 명시하지 않음.
- **R172의 'population mean' 채움**: 같은 이유로 Not stated를 유지함.
- **G2 상충 점검: 새 상충 없음.**
  - R180: 초록의 0.95는 0.945를 반올림한 값임.
  - R181: LSTM 0.9126과 본문 0.9226은 라운드 11에서 이미 G2로 처리했음.
  - R177: 0.843/0.8400 등은 OI-701–705로 결정된 사항임.
  - R165: 표 1(단일 분할)과 표 3(50회 평균)은 서로 다른 실험임.
- **저자 결정은 확정되었으나 rev29에 아직 반영되지 않은 값(결정 저장 시각이 rev29 생성 후)**: 문제로 세지 않았음. 반영할 때 참고하기 위해 적어 둠.
  - D21=A: R181의 학습자료 20% 값은 주의 셀에 DOCD 0.9276·Transformer 0.7573, 순환 셀에 LSTM 0.7889를 넣음(EHM179 L1344-1350). R183 표 10–11의 가중치 재실행 값(0.889, 0.890, 0.882; 0.882, 0.890, 0.887)은 D21 셀 목록에 없어 통합자 판단이 필요함. 모두 0.891 미만이라 최대값은 그대로임.
  - D24=B: R183 합성곱 셀은 '0.862; 0.62'가 됨(XLNetCNN, 표 2, EHM181 L867-875).
  - D22=A: R180 마스킹 층 결측 처리.
- **그 밖에 제기하지 않은 것**: 아래는 모두 이미 결정되었거나 결정 대기 중인 항목임.
  - D03: R164 결측 '없음(명시)'.
  - D06/D35: R164 6A·6B.
  - OI-716: R165 사망 장소.
  - OI-697/698, D20/D32: R174의 사망 창·사망 장소, 비교 단계, 성인 규칙.
  - OI-781: R181 최근 입원.
  - OI-764/770: R182 연도 변경.
  - 대기 중인 ID·연도 변경.

VERDICT: ISSUES_FOUND
