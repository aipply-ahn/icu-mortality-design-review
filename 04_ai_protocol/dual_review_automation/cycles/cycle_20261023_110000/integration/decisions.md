# 통합 판정

현재 입력 SHA 177d5ea4698876e803014202f43a0b82d1f63d4f7035ef385a7ec6291fc2cb9e에서 재기준화했다. 구 283셀 감사는 적용하지 않았다. 두 원본 보고서·로그·교정본과 스냅샷 원장을 대조했다.

66건 중 R2 입력 지시변수 3셀만 채택하고 63건은 개별 보류했다. 모든 판정과 원제안 근거는 proposal_decisions.json에 있다. Studies U3, Tasks M3/M4를 공란에서 yes로 변경했다. EHM210.txt 실제 1행 Data preparation의 “These included binary indicator variables that marked the presence or absence of non-uniformly available measurements such as central venous pressure.”를 독립 재독했고 실제 열 정의와 대조했다. 후보 변수의 존재 보고를 반영하며 시간·반복 설계는 변경하지 않는다. N-23과 CX-R2-DAILY는 미결로 유지한다.

R19 퇴원 후 기준은 본문과 Appendix A.2가 충돌하므로 보존한다. R56의 2시간 반복 평가와 discharge/death 상대 정렬은 공존할 수 있다. 전체 가중 평균 범위와 ICU·병원 endpoint는 각각 INT-R56-WEIGHTED와 INT-R56-ENDPOINT로 별도 보류했다. 원문 재독 위치와 인용은 integration.json에 있다.

Claude의 최대 AUROC 보완 제안은 단독 제안이며 최대값 적격성·과제와 평가 범위를 독립 판정하지 못해 보류했다. R139는 C-04 혼동행렬 반론도 남아 있다. 보고 여부·연구 최대값의 연동 제안도 함께 보류했다. 보류 제안별 관련 반론을 기록했고 광범위 미결 항목을 제거하지 않았다. reviewer resolved_items는 통합 해결로 자동 승격하지 않았다.

기존 원장 536개 ID 및 양 검토자 미해결 ID 전부를 보존했다. 모든 관련 원문·보충자료 및 변경되지 않은 값의 전체 근거 검증이 끝나지 않았다. 전체 검증 연구는 0편으로 처리하며 validation_passed=false이다. 두 검토자 모두 full_scope_verified=false이다.

실제 변경 3셀은 선언 목록과 정확히 일치한다. 12개 시트와 행열수·수식·스타일·고유 ID·참조 및 AUROC 범위를 검증했다. 변경된 두 worksheet XML 이외의 ZIP 항목은 바이트 동일하므로 나머지 시트·서식·구조를 보존했다. artifact_validation_passed=true인 중간 통합본이며 최종 과학 승인이나 독립 검토자 합의를 뜻하지 않는다. 원고·정본·공유 원장·컨트롤러를 수정하거나 재빌드하지 않았다.
