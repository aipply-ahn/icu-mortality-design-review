입력 SHA-256: d2a2c118ccaeeb718f751ec08fa3415f7dc2109fc14da2e659911599e057fce0

양 검토자 보고서·근거·로그·수정 워크북과 입력 원장 655항목을 읽고 비교했다. 97개 제안 중 R6 입력 형태 및 격자 폭 4개를 적용하고 93개를 보류했다. 모든 개별 판정과 인용은 proposal_decisions.json에 있다. 검토자 수정 워크북은 각각 보고한 97셀·0셀과 정확히 일치했다. 구 SHA 283셀 감사를 적용하지 않았다.

주 모델 Random forest가 각 2시간 구간 통계를 이어 붙인 입력을 사용함을 원문 전체에서 독립 확인했다. G11에 따라 Values on a time grid 및 every 2 h or longer가 맞다. INT130-P11~P14의 독립 대조 미완료 반론을 종결한다. CL130-R6-UNIT(환자/체류 단위), N-02r(챌린지 점수와 AUROC 비교), CL130-R6-AUROCREC(레코드 누락), CL130-BASELINE(기준본 계통)은 이 4셀의 입력 형태 근거를 부정하지 않으며 모두 별도 미결로 보존한다.

근거: references/pdf/ghose2015improved.pdf 물리 p.3 §1 Method: “Data for every time series was further sampled at every second hour for the entire 48-hour period.” 이어 “The mean, maximum, minimum values and the standard deviation of each of these intervals within the 48-hour period, for each time series attribute and the static variables were concatenated to create the feature vector for a particular patient.” 독립 추출 전체: integration/R6_source.txt. CODING_RULES.md G11 및 supplement.tex 입력 격자 정의. 48시간 전체를 단일 요약한 것이 아니라 2시간 구간별 통계를 연결한 입력이다.

R19: EHM009.txt L841–847 “after being discharged from the hospital”과 Appendix A.2 L3475–3480 “between INTIME and DOD”가 충돌한다. 퇴원 기준 변경을 채택하지 않으며 OI-026 및 관련 항목을 이월했다.

R56 가중 평균 범위: EHM043.txt L625–637 “complete time-series”, “between −120 hours and 0 hours”, “across all time-steps”만으로 overall weighted-average의 정확한 포함 범위를 확정하지 않는다. SCOPE·WEIGHTED 항목을 유지한다.

R56 종료점: EHM043.txt L252–254 “ICU mortality label”, “during the ICU stay”와 L911 “Time to hospital discharge/mortality” 표현이 섞여 있다. ENDPOINT를 가중 평균 범위와 별개로 유지한다. 반복 2시간과 종료 기준 배치는 공존하며 supplement.tex L80–83의 end-anchored 우선 정의를 따른다. OI-027 전체를 해결하지 않는다.

CL130-BASELINE의 rev06 정본과 자동 입력 계통 차이는 미결이다. 지정 SHA만 기준으로 통합했으며 정본을 수정하지 않았다. 양 검토자 모두 전체 검증 미완료다. 변경하지 않은 항목도 검증된 것으로 간주하지 않는다.

검증: 실제 변경 4셀과 changes가 정확히 일치한다. 행수, 정규 ID 유일성, 세미콜론 Task ID 참조, 수치 범위, 수식, 스타일 및 미변경 시트 XML을 검사했다. artifact_validation_passed=true이며 과학적 전체 승인인 validation_passed=false이다. 미결 758개, 명시적 원문 판정 해결 기록 8개. 모든 기존 항목 및 양 검토자 미결 ID를 open_items 또는 resolved_items에 보존했다. 각 제안은 전체 반론 레지스트리와 대조 연결했으며 독립 원문 판정하지 않은 제안은 전부 보류했다.

- INT140-P001 claude Studies!L8: deferred — R7 Studies!L8: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P002 claude Tasks!F17: deferred — R7-T01 Tasks!F17: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P003 claude Tasks!F18: deferred — R7-T02 Tasks!F18: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P004 claude Studies!J8: deferred — R7 Studies!J8: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P005 claude Studies!K8: deferred — R7 Studies!K8: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P006 claude Tasks!H17: deferred — R7-T01 Tasks!H17: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P007 claude Tasks!H18: deferred — R7-T02 Tasks!H18: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P008 claude Studies!R8: deferred — R7 Studies!R8: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P009 claude Studies!S8: deferred — R7 Studies!S8: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P010 claude Tasks!I17: deferred — R7-T01 Tasks!I17: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P011 claude Tasks!J17: deferred — R7-T01 Tasks!J17: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P012 claude Tasks!I18: deferred — R7-T02 Tasks!I18: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P013 claude Tasks!J18: deferred — R7-T02 Tasks!J18: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P014 claude Studies!W8: deferred — R7 Studies!W8: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P015 claude Tasks!O17: deferred — R7-T01 Tasks!O17: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P016 claude Tasks!O18: deferred — R7-T02 Tasks!O18: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P017 claude Studies!X8: deferred — R7 Studies!X8: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P018 claude Studies!AD8: deferred — R7 Studies!AD8: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P019 claude Tasks!P17: deferred — R7-T01 Tasks!P17: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P020 claude Reporting!R17: deferred — R7-T01 Reporting!R17: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P021 claude Tasks!P18: deferred — R7-T02 Tasks!P18: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P022 claude Reporting!R18: deferred — R7-T02 Reporting!R18: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P023 claude Tasks!V17: deferred — R7-T01 Tasks!V17: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P024 claude Tasks!W17: deferred — R7-T01 Tasks!W17: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P025 claude Tasks!AD17: deferred — R7-T01 Tasks!AD17: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P026 claude Tasks!AD18: deferred — R7-T02 Tasks!AD18: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P027 claude Tasks!X22: deferred — R10-T01 Tasks!X22: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P028 claude Tasks!Y22: deferred — R10-T01 Tasks!Y22: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P029 claude Tasks!AF22: deferred — R10-T01 Tasks!AF22: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P030 claude Reporting!F22: deferred — R10-T01 Reporting!F22: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P031 claude Tasks!X23: deferred — R10-T02 Tasks!X23: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P032 claude Tasks!Y23: deferred — R10-T02 Tasks!Y23: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P033 claude Tasks!AF23: deferred — R10-T02 Tasks!AF23: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P034 claude Reporting!F23: deferred — R10-T02 Reporting!F23: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P035 claude Tasks!Z23: deferred — R10-T02 Tasks!Z23: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P036 claude Tasks!AA23: deferred — R10-T02 Tasks!AA23: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P037 claude Tasks!Z25: deferred — R10-T04 Tasks!Z25: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P038 claude Tasks!AA25: deferred — R10-T04 Tasks!AA25: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P039 claude Reporting!G25: deferred — R10-T04 Reporting!G25: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P040 claude Tasks!X24: deferred — R10-T03 Tasks!X24: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P041 claude Reporting!F24: deferred — R10-T03 Reporting!F24: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P042 claude Tasks!X25: deferred — R10-T04 Tasks!X25: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P043 claude Reporting!F25: deferred — R10-T04 Reporting!F25: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P044 claude Studies!AD11: deferred — R10 Studies!AD11: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P045 claude Studies!I4: deferred — R3 Studies!I4: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P046 claude Tasks!G5: deferred — R3-T01 Tasks!G5: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P047 claude Studies!X4: deferred — R3 Studies!X4: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P048 claude Studies!AD4: deferred — R3 Studies!AD4: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P049 claude Tasks!P5: deferred — R3-T01 Tasks!P5: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P050 claude Reporting!R5: deferred — R3-T01 Reporting!R5: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P051 claude Tasks!AC6: deferred — R4-T01 Tasks!AC6: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P052 claude Tasks!S6: deferred — R4-T01 Tasks!S6: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P053 claude Studies!AC5: deferred — R4 Studies!AC5: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P054 claude Studies!X5: deferred — R4 Studies!X5: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P055 claude Studies!AD5: deferred — R4 Studies!AD5: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P056 claude Studies!W5: deferred — R4 Studies!W5: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P057 claude Tasks!O6: deferred — R4-T01 Tasks!O6: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P058 claude Tasks!P6: deferred — R4-T01 Tasks!P6: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P059 claude Reporting!R6: deferred — R4-T01 Reporting!R6: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P060 claude Studies!R7: applied — 주 모델 Random forest가 각 2시간 구간 통계를 이어 붙인 입력을 사용함을 원문 전체에서 독립 확인했다. G11에 따라 Values on a time grid 및 every 2 h or longer가 맞다. INT130-P11~P14의 독립 대조 미완료 반론을 종결한다. CL130-R6-UNIT(환자/체류 단위), N-02r(챌린지 점수와 AUROC 비교), CL130-R6-AUROCREC(레코드 누락), CL130-BASELINE(기준본 계통)은 이 4셀의 입력 형태 근거를 부정하지 않으며 모두 별도 미결로 보존한다.
- INT140-P061 claude Studies!S7: applied — 주 모델 Random forest가 각 2시간 구간 통계를 이어 붙인 입력을 사용함을 원문 전체에서 독립 확인했다. G11에 따라 Values on a time grid 및 every 2 h or longer가 맞다. INT130-P11~P14의 독립 대조 미완료 반론을 종결한다. CL130-R6-UNIT(환자/체류 단위), N-02r(챌린지 점수와 AUROC 비교), CL130-R6-AUROCREC(레코드 누락), CL130-BASELINE(기준본 계통)은 이 4셀의 입력 형태 근거를 부정하지 않으며 모두 별도 미결로 보존한다.
- INT140-P062 claude Tasks!I16: applied — 주 모델 Random forest가 각 2시간 구간 통계를 이어 붙인 입력을 사용함을 원문 전체에서 독립 확인했다. G11에 따라 Values on a time grid 및 every 2 h or longer가 맞다. INT130-P11~P14의 독립 대조 미완료 반론을 종결한다. CL130-R6-UNIT(환자/체류 단위), N-02r(챌린지 점수와 AUROC 비교), CL130-R6-AUROCREC(레코드 누락), CL130-BASELINE(기준본 계통)은 이 4셀의 입력 형태 근거를 부정하지 않으며 모두 별도 미결로 보존한다.
- INT140-P063 claude Tasks!J16: applied — 주 모델 Random forest가 각 2시간 구간 통계를 이어 붙인 입력을 사용함을 원문 전체에서 독립 확인했다. G11에 따라 Values on a time grid 및 every 2 h or longer가 맞다. INT130-P11~P14의 독립 대조 미완료 반론을 종결한다. CL130-R6-UNIT(환자/체류 단위), N-02r(챌린지 점수와 AUROC 비교), CL130-R6-AUROCREC(레코드 누락), CL130-BASELINE(기준본 계통)은 이 4셀의 입력 형태 근거를 부정하지 않으며 모두 별도 미결로 보존한다.
- INT140-P064 claude Studies!J12: deferred — R11 Studies!J12: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P065 claude Tasks!H26: deferred — R11-T01 Tasks!H26: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P066 claude Tasks!H27: deferred — R11-T02 Tasks!H27: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P067 claude Studies!K13: deferred — R12 Studies!K13: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P068 claude Studies!L13: deferred — R12 Studies!L13: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P069 claude Tasks!F28: deferred — R12-T01 Tasks!F28: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P070 claude Tasks!F29: deferred — R12-T02 Tasks!F29: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P071 claude Tasks!F30: deferred — R12-T03 Tasks!F30: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P072 claude Studies!W13: deferred — R12 Studies!W13: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P073 claude Tasks!O28: deferred — R12-T01 Tasks!O28: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P074 claude Tasks!P28: deferred — R12-T01 Tasks!P28: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P075 claude Reporting!R28: deferred — R12-T01 Reporting!R28: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P076 claude Tasks!O29: deferred — R12-T02 Tasks!O29: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P077 claude Tasks!P29: deferred — R12-T02 Tasks!P29: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P078 claude Reporting!R29: deferred — R12-T02 Reporting!R29: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P079 claude Tasks!O30: deferred — R12-T03 Tasks!O30: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P080 claude Tasks!P30: deferred — R12-T03 Tasks!P30: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P081 claude Reporting!R30: deferred — R12-T03 Reporting!R30: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P082 claude Studies!X13: deferred — R12 Studies!X13: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P083 claude Studies!AD13: deferred — R12 Studies!AD13: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P084 claude Tasks!AC30: deferred — R12-T03 Tasks!AC30: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P085 claude Tasks!S30: deferred — R12-T03 Tasks!S30: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P086 claude Studies!AC13: deferred — R12 Studies!AC13: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P087 claude Tasks!AF28: deferred — R12-T01 Tasks!AF28: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P088 claude Tasks!X29: deferred — R12-T02 Tasks!X29: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P089 claude Tasks!Y29: deferred — R12-T02 Tasks!Y29: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P090 claude Tasks!AF29: deferred — R12-T02 Tasks!AF29: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P091 claude Tasks!AF30: deferred — R12-T03 Tasks!AF30: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P092 claude Tasks!T29: deferred — R12-T02 Tasks!T29: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P093 claude Tasks!U29: deferred — R12-T02 Tasks!U29: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P094 claude Tasks!T30: deferred — R12-T03 Tasks!T30: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P095 claude Tasks!U30: deferred — R12-T03 Tasks!U30: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P096 claude Reporting!D29: deferred — R12-T02 Reporting!D29: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
- INT140-P097 claude Reporting!D30: deferred — R12-T03 Reporting!D30: 원문 전체 범위·단위·시간 기준 및 관련 미결 반론을 통합자가 독립 종결하지 못했다. 현 값을 유지하고 제안을 보류한다. 단독 검토자 제안은 합의로 취급하지 않는다.
