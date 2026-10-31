# Additional File 1 검수 라운드 12 — 검수자 claude

프로젝트 루트: /data2/project/ahnbi_c2/paper_EHR_survival_review. 이 라운드에서는 **쓰기를 이 라운드 폴더(`additional_file_review/rounds/round12`) 안으로만** 하십시오. 프로젝트의 다른 파일은 고치지 마십시오.

## 대상
- 최신 리비전: `additional_file_review/revisions/rev13_v5.86/Additional_File_1_rev13.xlsx` (시트 Columns가 각 열의 정의, Studies 183행, Tasks 329행, Reporting 329행)
- 코드북: `paper/supplement.tex`의 표 S2(“codebook”으로 검색)와 AF1의 Columns 시트
- 원문 텍스트: `additional_file_review/source_map.json`(R# -> 텍스트 경로, 프로젝트 루트 기준). 바이너리로 인식되는 파일이 있으니 `grep -a`를 쓰고, 숫자는 "21,139", "21 139", "21, 139" 형태도 찾으십시오. 그림, 표 이미지만 있는 값은 `references/pdf/`의 PDF로 확인할 수 있습니다.
- 미결 항목 원장: `additional_file_review/open_items.json` (status가 open인 항목)
- 통합자가 확정한 코딩 규칙: `additional_file_review/CODING_RULES.md` (그대로 적용하십시오)

## 할 일
1. **미결 항목:** open 항목마다 원문을 읽고 결정(수정할 값 또는 원래 값 유지)을 제안하십시오. 근거로 원문 인용과 줄 번호를 남깁니다.
2. **이번 라운드 연구 전수 대조:** R1, R5, R10, R11, R12, R18, R20, R21, R23, R24, R28, R29, R30, R31, R32, R34, R37, R38, R39, R40, R41, R43, R44, R45, R47, R48, R49, R52, R54, R55, R56, R57, R58, R59, R60, R66, R69, R83, R84, R85, R88, R89, R94, R99, R100, R101, R102, R108, R110, R114, R115, R120, R123, R124, R135, R140, R148, R150, R154, R157, R159, R160, R161, R162, R163, R164, R168, R169, R171, R172, R173, R176, R177, R180, R181, R182, R183
   (전 연구 대조는 끝났습니다. 이 연구들에서는 다음 두 가지만 확인하십시오: (가) rev13에서 바뀐 셀(`additional_file_review/rounds/round12/target_changed_cells.json`, 112셀)이 원문과 맞는지, (나) 오래된 미결 항목 101개(`additional_file_review/rounds/round12/target_open_items.json`; rev02–rev05에 올라온 것)에 대해 원문 근거로 결정값을 제안하거나 현재 값 유지를 확인. 저자 결정 대기 중인 규칙(author_decisions/decisions.json의 D18–D25: 끝에서 거꾸로 센 시간의 비끝기준 과제, R99-T03, '성인' 연령 하한, 민감도 재실행, 코딩 불가 결측, 명시 수준 기준, 인용 제목 계열, R142)에 걸린 항목은 제안하지 말고 해당 D 번호만 적으십시오. 그 밖의 셀은 명백한 오류만 쓰십시오.)
3. 규칙: 원문에 명시된 것만 인정합니다. 추론하지 않습니다. 코드북 정의를 그대로 적용합니다. Brier 점수만으로는 보정에 해당하지 않습니다. AUPRC와 사망률은 수치 AUPRC와, 평가 자료의 사망률(또는 무작위나 층화 분할을 밝힌 경우 분석 코호트의 사망률)이 함께 있어야 합니다. 근사치는 인정하지 않습니다.

4. 제안 값은 워크북에 이미 있는 범주 이름을 그대로 쓰십시오(Columns 시트와 같은 열의 다른 행 참고). 자유 서술은 note에 쓰십시오. 한 셀에 하나의 제안만 쓰고, 여러 열이 함께 바뀌면 열마다 따로 쓰십시오.
5. 연구 단위 값이 바뀌면 그 값을 따르는 과제 행(Tasks, Reporting)의 셀은 따로 쓰지 않아도 됩니다. 원문과 직접 다른 셀만 쓰십시오.

## 산출물 (라운드 폴더 안)
- `claude_proposals.json`: 리스트. 항목마다 {"sheet","key"(R# 또는 Task ID),"column","current","proposed","type":"error"|"ambiguous","quote","line","note"}. 문제가 없으면 빈 리스트 `[]`.
- `claude_review.md`: 한국어 요약. 확인한 범위, 오류(수정 제안) 목록, 애매한 값 목록(왜 애매한지, 어떤 규칙 결정이 필요한지), 마지막 줄에 정확히 `VERDICT: NO_ISSUES` 또는 `VERDICT: ISSUES_FOUND`.
