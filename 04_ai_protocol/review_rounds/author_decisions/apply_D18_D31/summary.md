# D18–D31 반영 목록 — 독립 대조 결과 (이 세션, 2026-10-24)

이 폴더의 목록(changes.json, auroc_cells.json, structural.json, text_changes.md)은 rev30을 기준으로 고른 선택지(choices.json)를 셀 단위로 풀어 쓴 것이다.
작성 뒤 확인해 보니 다른 세션이 이미 rev31(v6.04, D18–D31 반영)과 rev32(v6.05, 틀 개정 2단계)를 만들었다. 이 목록은 **반영하지 않았고**, rev31과의 독립 대조 자료로만 남긴다.

## rev31과 일치
- 새 행 10개(R99-T03, R169-T02..T05와 Reporting 행), 나머지 셀과 AUROC 칸은 모두 일치.

## rev31과 다른 점 (확인 권장)
1. D30: 이 목록은 R106 'Specification: task'를 Fully로 둠(rev27에서 R106-T01 6A가 명시값으로 바뀜). rev31은 Partly.
2. D21, R181 Attention 칸: 이 목록은 0.9276, 0.7573을 표 I 값과 표 III 값 사이에 둠(p.9 왼쪽 단 문단이 먼저). rev31은 끝에 붙임(최대·첫 값 같음).
3. D21, R183 Attention: 이 목록은 표 10–11 하이퍼파라미터 민감도 값 6개를 추가(D21=A 원칙). rev31에는 없음.
4. D27: 이 목록은 'Everything since ICU admission' → 'Everything since admission (ICU or hospital)' 35칸. rev31에는 없음(rev32에서 처리됐는지 확인 필요).

## 이 목록에서 확인이 필요하다고 표시한 점
- D19: R99 표 5의 LR 0.848은 Harutyunyan 2019 그림 2의 IHM LR 값과 같음 → 인용값(R27)이면 'Regression'을 빼야 함(Studies 1, Tasks 3칸).
- D20: 결정 문서의 19편만 바꿈. R6은 자료원 설명에만 'adult'가 나와 경계가 애매함.
- D21, R181 LSTM: 본문 0.9226과 표 I 0.9126이 상충(G2) → 0.7889만 넣음.
- D21, R169 Task ID: 새 키를 기존 키 뒤로 정렬되게 둠(T02 = 12 h, T03 = 18 h, T04 = 사망 창 24 h, T05 = 72 h).

## 원고 6.05에서 결정과 별개로 맞지 않는 곳 (대조 당시)
- 초록 0.052 대 본문 0.051; 그림 7 캡션 수준 1 '65 studies' 대 91; 3.1 '127 / 30' 대 워크북 122 / 33; 보정 '50 tasks' 대 53; 비교 집합 134 / 214는 빌드로 다시 계산해야 함.
- D27 라벨이 main.tex L79, L132와 supplement L70(KO L77, L130)에 아직 없음.
