# Additional File 1 검수 폴더

> 최근: rev31 (원고 6.04, 2026-10-24) — 저자 결정 D18–D31 반영, 335과제. 다음: 틀 개정 D27·D32–D39 추출 필드, R87·R72·R118 제외 여부, 최종 ID 재부여(D10, D25).

제출 파일 `paper/Additional_File_1_studies_and_tasks.xlsx`(Additional File 1)만 다루는 검수 작업 폴더입니다. 제출하지 않습니다.

## 구성

| 경로 | 내용 |
|---|---|
| `open_items.json` | 애매하거나 쟁점이 있는 셀의 원장. 항목마다 id, 시트, 키(R#, Task ID), 열, 상태(open, resolved, kept), 문제, 다음 할 일, 결정, 제기된 리비전과 해결된 리비전, 근거 파일 |
| `revisions/revNN_vX.YY/` | 리비전별 스냅샷. `Additional_File_1_revNN.xlsx`는 제출 파일과 같은 사본이고, `..._review.xlsx`는 검수본입니다. 검수본에서는 미결 셀이 노랑, 이번에 해결된 셀이 연두이며, 셀 메모에 항목 id와 문제가 적혀 있습니다. 맨 앞 시트 Open_items와 Changes가 함께 들어 있고, `changes_vs_previous.csv`(이전 리비전과 셀 단위 비교)와 `manifest.json`(SHA-256, 건수)도 있습니다 |
| `CHANGELOG.md` | 리비전별 변경 요약 |
| `inputs_from_reviewers/` | 검수자별 입력(Claude, GPT 재검토 목록 원본) |
| `source_rereads/revNN/` | 그 리비전에서 원문을 다시 읽은 결과(인용, 줄 번호) |

## 한 번의 리비전 진행 순서

1. 미결 항목(`open_items.json`의 status가 open인 것)이나 새 검수 의견을 원문에서 확인합니다. 결과는 `source_rereads/revNN/`에 둡니다.
2. 확정한 수정을 원장에 반영합니다.
   - 코딩값: `results/derived/prompt132_review/rev02_decisions.json` (다음 리비전은 같은 형식의 새 파일 또는 같은 파일에 추가)
   - 코호트 규모와 단위: `results/derived/prompt132_review/cohort_rev02.json`
   - 과제별 최대 AUROC: `results/derived/prompt132_review/task_auroc_override.json`
3. 처리한 항목의 status를 resolved(수정함) 또는 kept(원래 값 유지)로 바꾸고 decision을 적습니다. 새로 애매한 것은 open으로 추가합니다.
4. 빌드합니다: overrides 컴파일, 분석, 그림, AF1, 본문 수치, 재현 점검(`tools/reproduce_from_additional_file_1.py`가 118/118이어야 함).
5. 리비전을 남깁니다: `python tools/af1_review_revision.py revNN <원고 버전> "요약"`

판단 규칙: 원문에 명시된 것만 인정하고, 코드북(보충자료 표 S2)의 정의를 따르며, 수정마다 원문 인용과 줄 번호를 남깁니다.
