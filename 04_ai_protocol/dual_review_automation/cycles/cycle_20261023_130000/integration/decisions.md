입력 SHA-256: 71b1ebb954d230771e306c2b41a23100b5a2bf03aa9a69006e757b6365e95209

원본 전체 보고서·로그·수정 워크북·스냅샷을 읽고 대조했다. 제안 15건 중 3건(중복 O6 포함)을 적용하여 실제 2셀을 변경했고 12건은 보류했다. 구 SHA의 283셀 감사를 복사하지 않았다. 현 입력 셀 old 값과 두 수정 워크북의 실제 차이를 재검증했다. 과학적 검증 완료가 아니며 validation_passed=false, artifact_validation_passed=true이다.

R19: EHM009.txt L841–847의 “after being discharged from the hospital”과 부록 A.2 L3475–3480의 “between INTIME and DOD” 충돌을 다시 읽었다. 퇴원 기준 변경을 하지 않고 OI-026 및 모든 관련 항목을 유지한다.

R56 가중 평균 범위: EHM043.txt L625–637의 “complete time-series”, “between −120 hours and 0 hours”, “across all time-steps”만으로 전체 가중 평균과 표시된 시점 범위의 동일성을 확정하지 않는다. INT-R56-SCOPE·WEIGHTED를 별도 미결로 유지한다.

R56 종료점: EHM043.txt L252–254의 “ICU mortality label”·“during the ICU stay”와 L911 “Time to hospital discharge/mortality”가 혼재한다. CX-R56-END·INT-R56-ENDPOINT를 가중 평균 범위와 별개로 유지한다. 반복 2시간 간격과 종료 기준 배치는 공존하며 supplement.tex L80–83의 end-anchored 우선 정의를 따른다. OI-027 전체를 해결 처리하지 않는다.

CL130-BASELINE: 정본과 자동 입력 계통 차이는 기존 해결값을 일괄 복원할 근거가 아니다. 지정 입력 SHA만 기준으로 중간본을 만들었으며 기준본 문제를 미결 차단 항목으로 보존한다. 양 검토자의 결과는 존재하지만 모두 전수 검증 미완료이므로 완료 조건이 성립하지 않는다.

개별 제안의 전체 근거·관련 반론 ID는 proposal_decisions.json에 보존했다.

- claude Studies!I4: deferred — R3 자료원 삭제: HTML 전문 및 보충자료의 자료원 범위를 통합자가 독립 재검증하지 않았다. 기존 기준본 차이를 과학적 근거로 삼지 않고 보류한다.
- claude Tasks!G5: deferred — R3 자료원 연동: Studies I4 판정 전이다. 연구 단위 연동의 전제와 원문 전체 자료원 범위가 독립 확인되지 않아 보류한다.
- claude Tasks!AB6: applied — CX130-R4-EVAL 반론을 물리 p.4 §III.C와 Figure 3으로 독립 판정했다. 시점마다 산출한 AUROC이므로 G14 범주로 수정한다. N-05 최대값, AUROC_records 누락 및 입력 형태는 별도 미결로 유지한다.
- claude Tasks!AC6: deferred — N-05의 평균 0.80·중앙값 0.83 중 최대값 선정 규칙 및 과제 평가 집계 적격성은 독립 종결하지 않았다. 수치 보고 존재 확인만으로 0.83을 채우지 않는다.
- claude Tasks!S6: deferred — N-05의 과제 AUROC 최대값·결과 보고 연결 규칙을 독립 종결하지 않았다. O6 보고 존재 수정과 별개로 현 값을 유지한다.
- claude Reporting!O6: applied — R4 수치 AUROC 보고 존재를 test set 및 10겹 교차검증 진술과 직접 대조했다. N-05 최대값·CL130-R4-AUROCREC 누락·입력 형태 반론은 별도 미결이며 보고 존재를 부정하지 않는다.
- claude Studies!AC5: deferred — Tasks AC6 최대값 판정에 종속된다. N-05 및 CL130-R4-AUROCREC의 누락 범위가 미결이므로 연구 최대값을 변경하지 않는다.
- claude Studies!J12: deferred — R11 전체 과제에서 실제 분석한 최대 코호트와 patients 단위를 원문 전체에서 독립 확인하지 않았다. 13,923과 2,500을 각각 데이터셋·분석표본으로 구분하는 근거는 제안 근거로만 보존한다.
- claude Tasks!H26: deferred — R11 연구 단위 코호트 연동이며 Studies J12가 독립 미판정이다. 과제별 표본과 연구 최대 표본을 구분하여 보류한다.
- claude Tasks!H27: deferred — R11 연구 단위 코호트 연동이며 Studies J12가 독립 미판정이다. Cox의 1,000+967과 2,500을 혼합하지 않고 보류한다.
- claude Studies!R7: deferred — R6 구간별 통계의 연결과 첫 입력 정의를 통합자가 원문 전체와 독립 대조하지 않았다. CL130-R6-UNIT·N-02r의 단위/비교 쟁점은 별도 미결로 보존한다.
- claude Studies!S7: deferred — R6 시간 격자 형태 판정 R7에 종속된다. 2시간 범주 변환을 독립 확인하지 않았으므로 보류한다.
- claude Tasks!I16: deferred — R6 과제 입력 형태는 Studies R7과 같은 미판정 범위이다. 단독 검토자의 제안을 일치 근거 없이 채택하지 않는다.
- claude Tasks!J16: deferred — R6 과제 격자 폭은 Studies S7과 같은 미판정 범위이다. 자료 단위와 입력 격자를 별개로 보존하며 보류한다.
- codex Reporting!O6: applied — R4 수치 AUROC 보고 존재를 test set 및 10겹 교차검증 진술과 직접 대조했다. N-05 최대값·CL130-R4-AUROCREC 누락·입력 형태 반론은 별도 미결이며 보고 존재를 부정하지 않는다.
