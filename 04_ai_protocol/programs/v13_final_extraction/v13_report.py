"""Markdown report (Korean, for the author) of one validation step: coding_v1/v13_validation/report_step<STEP>.md,
built from results_step<STEP>.json (v13_compare). Usage: python -I v13_report.py STEP"""
import collections, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = '/data2/project/ahnbi_c2/paper_EHR_survival_review/results/derived/search_v3/coding_v1/v13_validation'
MK = {'claude': 'Opus', 'codex': 'Sol'}


def pct(a, b): return f'{a}/{b} ({100 * a / b:.1f}%)' if b else '0/0'


def main(step):
    R = json.load(open(os.path.join(OUT, f'results_step{step}.json')))
    L = [f'# v13 검증 {step}단계 결과', '', f"대상 {R['studies']}편. 추출·검증 모델: claude-opus-5-5 (high), gpt-6.2-sol (high). 설계는 프로그램(schema_design_v13.derive)이 계산.", '']
    m = R['mechanical']
    L += ['## A. 기계적 검사', '', '| 항목 | 결과 |', '|---|---|']
    rec = collections.Counter(); inv = collections.Counter()
    for k, v in m['records'].items():
        w, what = k.split('|')
        (rec if what == 'records' else inv)[w] += v
    for w in rec: L.append(f'| 스키마 적합 ({w}) | {pct(rec[w] - inv[w], rec[w])} |')
    q = collections.defaultdict(collections.Counter)
    for k, v in m['quotes'].items():
        w, s = k.split('|'); q[w][s] += v
    for w, c in q.items(): L.append(f"| 인용문이 해당 위치에 존재 ({w}) | {pct(c['ok'], sum(c.values()))}; 기타: {', '.join(f'{a} {b}' for a, b in c.items() if a != 'ok') or '없음'} |")
    rp = m['reproducible']; L.append(f"| 같은 사실 → 같은 분류 (재계산) | {pct(rp.get('same', 0), sum(rp.values()))} |")
    for t, v in m['tests'].items(): L.append(f"| {t} | exit {v['exit']}: {' / '.join(v['tail'])} |")
    L += ['', '첫 시도 실패 후 재시도한 호출: ' + ', '.join(f'{k} {v}' for k, v in R['calls'].items() if '|fail|' in k) if any('|fail|' in k for k in R['calls']) else '첫 시도 실패 없음', '']
    L += ['## B. 모델별 사실 추출 정확도 (참조 레코드 대비)', '', '| 항목 | Opus | Sol |', '|---|---|---|']
    A = R['accuracy']
    rows = [('과제 상태', 'task status correct', 'task status n'), ('평가 레코드 누락', 'evaluation missing', 'evaluations n'),
            ('설계 수준 사실 전체 일치 (설계·구조·플래그·t·k·이력)', 'design-level facts correct', 'evaluations n'),
            ('설계+세부 구조 일치', 'design+structure correct', 'evaluations n'), ('설계 일치', 'design correct', 'evaluations n'),
            ('모든 핵심 사실 일치 (모든 필드가 확정된 평가만)', 'all key facts correct', 'all key facts n'), ('라벨·AUROC 행 과제 배정', 'labels correct', 'labels n')]
    for nm, a, b in rows: L.append(f"| {nm} | {pct(A.get('claude', {}).get(a, 0), A.get('claude', {}).get(b, 0))} | {pct(A.get('codex', {}).get(a, 0), A.get('codex', {}).get(b, 0))} |")
    keys = sorted({k[4:-2] for w in A for k in A[w] if k.startswith('key ') and k.endswith(' n')})
    for k in keys: L.append(f"| 사실: {k} | {pct(A.get('claude', {}).get(f'key {k} correct', 0), A.get('claude', {}).get(f'key {k} n', 0))} | "
                            f"{pct(A.get('codex', {}).get(f'key {k} correct', 0), A.get('codex', {}).get(f'key {k} n', 0))} |")
    L += ['', '설계 일치·누락의 분모는 참조가 확정된 평가 수(누락 포함), 사실별 분모는 그 사실이 확정되고 모델 레코드가 있는 평가 수.']
    L += ['', '검증자가 지적한 오류 유형 (추출한 모델 기준, 두 검증자 모두 지적 / 한 검증자만 지적):', '']
    for w, v in R['verifier_error_types'].items(): L.append(f"- {MK.get(w, w)}: " + ', '.join(f'{k} {n}' for k, n in sorted(v.items(), key=lambda x: -x[1])))
    L += ['', '## C. 프로그램 설계 vs 기존 코딩 (V1, AI 판정 이전)', '', '| 변화 | 평가 수 |', '|---|---|']
    for k, v in sorted(R['design_vs_earlier'].items(), key=lambda x: -x[1]): L.append(f'| {k} | {v} |')
    L += ['', '## E. 과제·AUROC 연결', '', '| 항목 | 수 |', '|---|---|']
    for k, v in sorted(R['linkage'].items()): L.append(f'| {k} | {v} |')
    wrong = [x for x in R['linkage_rows'] if x['kind'] == 'AUROC row' and x.get('v1_linkage') and 'correct design' not in (x['v0_linkage'], x['v1_linkage']) or (x['kind'] == 'AUROC row' and x.get('v1_linkage') and x['v0_linkage'] != x['v1_linkage'])]
    if wrong:
        L += ['', 'AUROC 행의 설계가 참조 과제 설계와 다른 경우 (연구·과제별로 묶음):', '', '| 연구 | 행 수 | 참조 과제(설계) | V0 과제(설계) | V0 판정 | V1 과제(설계) | V1 판정 |', '|---|---|---|---|---|---|---|']
        g = collections.Counter((x['study'], ', '.join(x['reference_tasks']), '/'.join(x['reference_design']), ', '.join(x['v0_tasks'] or []), str(x['v0_design']), x.get('v0_linkage'),
                                 ', '.join(x['v1_tasks'] or []), str(x['v1_design']), x.get('v1_linkage')) for x in wrong)
        for k, n in sorted(g.items(), key=lambda z: (z[0][0], -z[1])):
            L.append(f'| {k[0]} | {n} | {k[1]} ({k[2]}) | {k[3]} ({k[4]}) | {k[5]} | {k[6]} ({k[7]}) | {k[8]} |')
    if R['cases']:
        C = R['cases']
        L += ['', '## D. 4단계 68건', '']
        n = len(C); agree = sum(1 for c in C if c.get('models_agree_before_audit')); au = [c for c in C if c.get('author')]
        L.append(f"- 두 모델의 최초 추출에서 같은 항목 값이 도출된 사례: {pct(agree, n)} (기존: 68건 모두 불일치, v12 시험: 일치 25건)")
        L.append(f"- 참조 값이 저자 결정과 일치: {pct(sum(1 for c in au if c.get('matches_author')), len(au))}")
        L.append(f"- 참조 과제 중 미확정(저자 판독): {sum(1 for c in C if c.get('open_tasks'))}건")
    L += ['', '## 미확정 (저자 판독 대상)', '', '설계 수준 사실이나 레코드 구성이 다른 과제:', '']
    for f, v in R['open'].items(): L.append(f'- {f}: {", ".join(v)}')
    if R.get('field_open'):
        L += ['', '설계에 영향이 없는 필드만 다른 평가 (필드별 수):', '']
        c = collections.Counter(x['field'] for v in R['field_open'].values() for x in v)
        L.append(', '.join(f'{k} {n}' for k, n in c.most_common()))
    fn = os.path.join(OUT, f'report_step{step}.md'); open(fn, 'w').write('\n'.join(L) + '\n'); print(fn)


if __name__ == '__main__': main(sys.argv[1])
