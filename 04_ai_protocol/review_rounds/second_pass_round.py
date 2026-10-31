"""AF1 review loop, second full pass: after new_round.py made an empty round folder, write its scope (the cells changed in the latest
revision + the next 20 studies not yet checked in the second pass or in the round 17-21 samples) into both briefs.
Usage: python tools/af1_loop/second_pass_round.py additional_file_review/rounds/roundNN"""
from pathlib import Path
import sys, json, csv, re
R = Path(__file__).resolve().parents[2]; RD = R / sys.argv[1]; D = R / 'additional_file_review'
SP = json.loads((D / 'second_pass.json').read_text())
done = set(SP['done_in_samples']) | set(SP['checked'])
batch = [f'R{i}' for i in range(1, 184) if f'R{i}' not in done][:20]
rev = sorted(p for p in (D / 'revisions').iterdir() if p.is_dir())[-1]
CH, S = [], set()
for r in csv.DictReader(open(rev / 'changes_vs_previous.csv', encoding='utf-8-sig')):
    m = re.match(r'(R\d+)', r['Row key'])
    if m: S.add(m.group(1)); CH.append({'revision': rev.name.split('_')[0], **r})
(RD / 'target_changed_cells.json').write_text(json.dumps(CH, indent=0, ensure_ascii=False))
(RD / 'random_sample.json').write_text(json.dumps(batch))
st = sorted(S | set(batch), key=lambda s: int(s[1:]))
rel = RD.relative_to(R).as_posix() + '/'
scope = (f"2. **이번 라운드 연구 전수 대조:** {', '.join(st)}\n"
         f"   (두 번째 전수 대조 라운드입니다. (가) {rev.name.split('_')[0]}에서 바뀐 셀(`{rel}target_changed_cells.json`, {len(CH)}셀)이 원문과 맞는지 확인, "
         f"(나) 이번 묶음 {len(batch)}편({', '.join(batch)})은 Studies, Tasks, Reporting, AUROC_records의 모든 셀을 원문과 처음부터 대조. "
         "특히 같은 값이 본문·표·그림에서 다르게 인쇄된 AUROC(G2), 결측 처리 방법(최빈값·역방향 채움 = 다른 방법), 학습 자료 밖 적합 단계, 사망 장소·정의 세부, "
         "앞 라운드에서 수용했지만 엑셀에 빠진 값을 꼼꼼히 보십시오. 저자 결정 대기 항목(D18–D30)과 D10과 함께 반영할 연도는 문제로 세지 말고 제안하지도 마십시오. "
         "이미 판정한 항목을 다시 제기하지 마십시오(open_items.json, rounds/*/integration.md). AUROC_records에는 분석 규칙상 0.3–1 범위 AUROC만, 임상 점수는 행이 없습니다(G17). "
         "그 밖의 오류가 하나도 없으면 VERDICT: NO_ISSUES입니다.)\n")
for f in ('brief_claude.md', 'brief_gpt.md'):
    s = (RD / f).read_text()
    s = re.sub(r'2\. \*\*이번 라운드 연구 전수 대조:\*\*.*?\n(   .*?\n)?', lambda m_: scope, s, count=1, flags=re.S)
    (RD / f).write_text(s.replace('Tasks 324행, Reporting 324행', 'Tasks 329행, Reporting 329행').replace(
        'revisions/rev', 'revisions/rev'))
print(rev.name, len(CH), batch, f'{len(done)}/183 checked before this round')
