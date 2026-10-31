"""GPT (Codex CLI) reviewer of one Additional File 1 review round, without shell commands.
Codex's own sandbox cannot start on this server (bubblewrap needs user namespaces), so the reviewer gets everything in the prompt: the
codebook (Columns sheet), the workbook rows of 4 studies at a time and their numbered source texts, plus the open items. Codex runs in the
read-only sandbox and is told not to run commands; this script writes gpt_proposals.json and gpt_review.md from its answers.
Usage: python tools/af1_loop/run_gpt_packed.py additional_file_review/rounds/roundNN"""
from pathlib import Path
import sys, json, re, subprocess
import openpyxl
R = Path(__file__).resolve().parents[2]; RD = R / sys.argv[1]
brief = (RD / 'brief_gpt.md').read_text()
af1 = R / re.search(r'최신 리비전: `([^`]+)`', brief).group(1)
studies = re.findall(r'\bR\d+\b', brief.split('전수 대조:**')[1].split('\n')[0])
SRC = json.loads((R / 'additional_file_review/source_map.json').read_text())
OI = [x for x in json.loads((R / 'additional_file_review/open_items.json').read_text())['items'] if x['status'] == 'open']
wb = openpyxl.load_workbook(af1, read_only=True)
def rows(n):
    r = list(wb[n].iter_rows(values_only=True)); return r[0], [dict(zip(r[0], x)) for x in r[1:]]
codebook = '\n'.join(f'{a} | {b} | {c}' for a, b, c in list(wb['Columns'].iter_rows(values_only=True))[:200] if a or b)
_, ST = rows('Studies'); _, TK = rows('Tasks'); _, RP = rows('Reporting')
def numbered(s):
    t = (R / SRC[s]).read_bytes().decode('utf-8', 'replace').split('\n')
    return '\n'.join(f'{i}: {l}' for i, l in enumerate(t, 1))
def oi_for(ss): return [x for x in OI if any(re.search(rf'\b{s}\b', x['key']) for s in ss)]
RULES = brief.split('## 할 일')[1].split('## 산출물')[0]
_RULEMD = [R / 'additional_file_review/CODING_RULES.md']   # coding rules adopted by the integrator so far
if _RULEMD: RULES += '\n## 통합자가 확정한 코딩 규칙 (그대로 적용)\n' + _RULEMD[-1].read_text()[:20000]
def call(ss, items, tag):
    data = {s: {'Studies': [r for r in ST if r['Study #'] == s], 'Tasks': [r for r in TK if r['Study #'] == s], 'Reporting': [r for r in RP if r['Study #'] == s]} for s in ss}
    prompt = (f"당신은 체계적 문헌고찰 Additional File 1의 독립 검수자(gpt)입니다. 셸 명령을 실행하지 마십시오. 필요한 자료는 모두 아래에 있습니다.\n\n## 검수 규칙과 할 일\n{RULES}\n"
              f"이번 호출의 대상 연구: {', '.join(ss)} (이 연구들의 모든 코딩 셀을 원문과 대조). 미결 항목: 아래 OPEN_ITEMS.\n\n## 코드북 (Columns 시트: Sheet | Column | Meaning)\n{codebook}\n\n"
              f"## 코딩값 (JSON)\n{json.dumps(data, ensure_ascii=False, default=str)}\n\n## OPEN_ITEMS\n{json.dumps(items, ensure_ascii=False)}\n\n"
              + ''.join(f"\n## 원문 {s} (줄 번호: 내용)\n{numbered(s)}\n" for s in ss) +
              "\n## 답변 형식\n먼저 ```json 블록에 리스트로 제안을 쓰십시오. 항목: {\"sheet\",\"key\",\"column\",\"current\",\"proposed\",\"type\":\"error\"|\"ambiguous\",\"quote\",\"line\",\"note\"}. 원문 인용은 그대로, line은 위 줄 번호. 문제가 없으면 [].\n"
              "이어서 ```markdown 블록에 한국어 요약(확인 범위, 오류, 애매한 값과 필요한 규칙 결정)을 쓰십시오.")
    out = RD / f'gpt_raw_{tag}.txt'
    p = subprocess.run(['codex', 'exec', '--skip-git-repo-check', '-s', 'read-only', '-C', str(R), '-o', str(out), '-'], input=prompt, text=True, capture_output=True, timeout=3000)
    (RD / f'gpt_log_{tag}.txt').write_text(p.stdout[-20000:] + '\n--- stderr\n' + p.stderr[-5000:] + f'\nexit {p.returncode}\n')
    txt = out.read_text() if out.exists() else ''
    m = re.search(r'```json\s*(.*?)```', txt, re.S); md = re.search(r'```markdown\s*(.*?)```', txt, re.S)
    try: props = json.loads(m.group(1)) if m else None
    except Exception: props = None
    return props, (md.group(1).strip() if md else txt.strip())
props, md, failed = [], [], []
chunks = [studies[i:i + 4] for i in range(0, len(studies), 4)]
oi_studies = []   # AF1 review loop: only the open items about this round's studies are sent (they ride with the study chunks)
done_oi = set()
for k, ss in enumerate(chunks + [oi_studies[i:i + 4] for i in range(0, len(oi_studies), 4)], 1):
    items = [x for x in oi_for(ss) if x['id'] not in done_oi]; done_oi |= {x['id'] for x in items}
    if k > len(chunks) and not items: continue
    p_, m_ = call(ss, items, f'{k:02d}')
    if p_ is None: failed.append(ss); md.append(f'### 호출 {k} ({", ".join(ss)}): 답변을 해석하지 못함\n\n{m_[:2000]}')
    else: props += p_; md.append(f'### 호출 {k} ({", ".join(ss)})\n\n{m_}')
(RD / 'gpt_proposals.json').write_text(json.dumps(props, indent=1, ensure_ascii=False))
verdict = 'NO_ISSUES' if not props and not failed else 'ISSUES_FOUND'
(RD / 'gpt_review.md').write_text(f"# 라운드 검수 — gpt (Codex, 명령 실행 없이 자료를 프롬프트로 전달)\n\n대상: {', '.join(studies)}; 미결 항목 {len(done_oi)}개\n"
    f"제안 {len(props)}개" + (f"; 해석 실패 호출 {len(failed)}개: {failed}" if failed else '') + '\n\n' + '\n\n'.join(md) + f'\n\nVERDICT: {verdict}\n')
print('gpt proposals', len(props), 'failed', failed, verdict)
