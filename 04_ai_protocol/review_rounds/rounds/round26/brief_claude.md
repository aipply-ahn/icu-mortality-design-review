# Additional File 1 검수 라운드 26 — 검수자 claude

프로젝트 루트: /data2/project/ahnbi_c2/paper_EHR_survival_review. 이 라운드에서는 **쓰기를 이 라운드 폴더(`additional_file_review/rounds/round26`) 안으로만** 하십시오. 프로젝트의 다른 파일은 고치지 마십시오.

## 대상
- 최신 리비전: `additional_file_review/revisions/rev27_v6.00/Additional_File_1_rev27.xlsx` (시트 Columns가 각 열의 정의, Studies 183행, Tasks 329행, Reporting 329행)
- 코드북: `paper/supplement.tex`의 표 S2(“codebook”으로 검색)와 AF1의 Columns 시트
- 원문 텍스트: `additional_file_review/source_map.json`(R# -> 텍스트 경로, 프로젝트 루트 기준). 바이너리로 인식되는 파일이 있으니 `grep -a`를 쓰고, 숫자는 "21,139", "21 139", "21, 139" 형태도 찾으십시오. 그림, 표 이미지만 있는 값은 `references/pdf/`의 PDF로 확인할 수 있습니다.
- 미결 항목 원장: `additional_file_review/open_items.json` (status가 open인 항목)
- 통합자가 확정한 코딩 규칙: `additional_file_review/CODING_RULES.md` (그대로 적용하십시오)

## 할 일
1. **미결 항목:** open 항목마다 원문을 읽고 결정(수정할 값 또는 원래 값 유지)을 제안하십시오. 근거로 원문 인용과 줄 번호를 남깁니다.
2. **이번 라운드 연구 전수 대조:** R67, R85, R87, R91, R93, R101, R106, R110, R111, R114, R115, R116, R117, R119, R120, R121, R122, R124, R127, R128, R129, R130, R131, R132, R133, R134, R136
   (두 번째 전수 대조 라운드입니다. (가) rev27에서 바뀐 셀(`additional_file_review/rounds/round26/target_changed_cells.json`, 18셀)이 원문과 맞는지 확인, (나) 이번 묶음 20편(R110, R111, R114, R115, R116, R117, R119, R120, R121, R122, R124, R127, R128, R129, R130, R131, R132, R133, R134, R136)은 Studies, Tasks, Reporting, AUROC_records의 모든 셀을 원문과 처음부터 대조. 특히 같은 값이 본문·표·그림에서 다르게 인쇄된 AUROC(G2), 결측 처리 방법(최빈값·역방향 채움 = 다른 방법), 학습 자료 밖 적합 단계, 사망 장소·정의 세부, 앞 라운드에서 수용했지만 엑셀에 빠진 값을 꼼꼼히 보십시오. 저자 결정 대기 항목(D18–D30)과 D10과 함께 반영할 연도는 문제로 세지 말고 제안하지도 마십시오. 이미 판정한 항목을 다시 제기하지 마십시오(open_items.json, rounds/*/integration.md). AUROC_records에는 분석 규칙상 0.3–1 범위 AUROC만, 임상 점수는 행이 없습니다(G17). 그 밖의 오류가 하나도 없으면 VERDICT: NO_ISSUES입니다.)
3. 규칙: 원문에 명시된 것만 인정합니다. 추론하지 않습니다. 코드북 정의를 그대로 적용합니다. Brier 점수만으로는 보정에 해당하지 않습니다. AUPRC와 사망률은 수치 AUPRC와, 평가 자료의 사망률(또는 무작위나 층화 분할을 밝힌 경우 분석 코호트의 사망률)이 함께 있어야 합니다. 근사치는 인정하지 않습니다.

4. 제안 값은 워크북에 이미 있는 범주 이름을 그대로 쓰십시오(Columns 시트와 같은 열의 다른 행 참고). 자유 서술은 note에 쓰십시오. 한 셀에 하나의 제안만 쓰고, 여러 열이 함께 바뀌면 열마다 따로 쓰십시오.
5. 연구 단위 값이 바뀌면 그 값을 따르는 과제 행(Tasks, Reporting)의 셀은 따로 쓰지 않아도 됩니다. 원문과 직접 다른 셀만 쓰십시오.

## 산출물 (라운드 폴더 안)
- `claude_proposals.json`: 리스트. 항목마다 {"sheet","key"(R# 또는 Task ID),"column","current","proposed","type":"error"|"ambiguous","quote","line","note"}. 문제가 없으면 빈 리스트 `[]`.
- `claude_review.md`: 한국어 요약. 확인한 범위, 오류(수정 제안) 목록, 애매한 값 목록(왜 애매한지, 어떤 규칙 결정이 필요한지), 마지막 줄에 정확히 `VERDICT: NO_ISSUES` 또는 `VERDICT: ISSUES_FOUND`.
