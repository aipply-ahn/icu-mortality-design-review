"""Start a review round of the Additional File 1 loop: pick the next 20 studies, write one brief per reviewer.
State: additional_file_review/loop_state.json. Usage: python tools/af1_loop/new_round.py  -> prints the round folder."""
from pathlib import Path
import json, datetime
R = Path(__file__).resolve().parents[2]; D = R / 'additional_file_review'; SP = D / 'loop_state.json'
st = json.loads(SP.read_text()) if SP.exists() else {'round': 0, 'next_study': 1, 'chunk': 20, 'history': []}
st['round'] += 1; n = st['round']; a = st['next_study']; b = min(a + st['chunk'] - 1, 183)
studies = [f'R{i}' for i in range(a, b + 1)] if a <= 183 else []
st['next_study'] = b + 1 if a <= 183 else a
revs = sorted(p for p in (D / 'revisions').iterdir() if p.is_dir()); last = revs[-1]
af1 = next(last.glob('Additional_File_1_rev??.xlsx')).relative_to(R)
rd = D / 'rounds' / f'round{n:02d}'; rd.mkdir(parents=True, exist_ok=True)
T = (R / 'tools/af1_loop/brief_template.md').read_text()
def fill(t, **k):
    for a, b in k.items(): t = t.replace('{' + a + '}', str(b))
    return t
for who in ('claude', 'gpt'):
    (rd / f'brief_{who}.md').write_text(fill(T, ROUND=n, REVIEWER=who, RDIR=rd.relative_to(R), AF1=af1,
        STUDIES=(', '.join(studies) if studies else '(전 연구 대조 완료: 이번 라운드는 미결 항목과 직전 라운드 수정 셀만 확인)')))
st['history'].append({'round': n, 'started': datetime.datetime.now().isoformat(timespec='minutes'), 'revision': last.name, 'studies': studies})
SP.write_text(json.dumps(st, indent=1, ensure_ascii=False)); print(rd.relative_to(R))
