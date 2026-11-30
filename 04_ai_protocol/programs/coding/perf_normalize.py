"""Mechanical normalisation of the performance rows for analysis (2026-11-24; from the sample verification of
perf_verify.py: CI/SD confusion was the main value error of Claude-only rows, dispersion and count rows the main metric
error of Codex-only rows). perf_rows_final.jsonl is not changed; this writes runs/v2/perf_rows_analysis.jsonl with, per row:
  estimate     the point value (the part before '±' / '+/-' of value; value itself otherwise)
  spread       the '±' part from value or ci (a printed ± term is a spread - SD, SE or other - not a confidence
               interval; spread_kind = sd / se / unstated from the row's metric label and the report never inferred)
  ci           kept only when it is an interval (two numbers), not a ± term
  metric_kind  estimate | dispersion_only (the row is only the SD / variance / SE of another metric) | count
               (confusion-matrix cell or other count: printed result, not a summary metric)
  flags        from perf_verify_flags.jsonl (duplicate_row, same_result_twice, label_collision, possibly_cited)
  dup_drop     true for the second and later rows of a duplicate_row group (same labels, value, CI, evidence)
Summary printed. Usage: CODING_ITEMS=v2 perf_normalize.py"""
import collections, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN
OUT = RUN.OUT
PM = re.compile(r'\s*(?:±|\+/-|\+-)\s*')
NUM = re.compile(r'-?\d+(?:[.,·]\d+)?')
SDW = re.compile(r'\b(SD|S\.D\.|std|stdev|standard deviation|variance)\b', re.I)
SEW = re.compile(r'\b(SE|SEM)\b|\bstandard error\b')   # case-sensitive: 'Se' = sensitivity
DISP_ONLY = re.compile(r'(^|[\s,(])(SD|[Ss]td|stdev|standard deviation|SE|SEM|standard error|s)\s*\)?\s*$|\b(SD|SE) of\b|(?<!explained )\bvariance\b|\bstd\b')
MEAN = re.compile(r'\bmean\b|±|\+/-', re.I)
COUNT = re.compile(r'^\s*(TP|TN|FP|FN)\b|\b(true|false) (positives|negatives)\b(?! rate)|confusion[- ]matrix (count|cell)|^\s*number of\b|\bcount\b', re.I)


def main():
    R = [json.loads(l) for l in open(os.path.join(OUT, 'perf_rows_final.jsonl'))]
    F = {x['idx']: x['flags'] for x in map(json.loads, open(os.path.join(OUT, 'perf_verify_flags.jsonl')))}
    # analysis labels set by an author decision on performance.estimate (FT0291, 의견요청25 v4): matched by value + evidence ID
    OVR = {}
    for r in map(json.loads, open(os.path.join(OUT, 'final_items.jsonl'))):
        if r['item'] == 'performance.estimate' and (r.get('how') or '').startswith('author_v4') and r['final']:
            for v in r['final'].get('values', []):
                m = dict(re.findall(r'(\w+)=([^;]*)', str(v.get('value'))))
                if m.get('analysis') and m.get('value') and m.get('evidence'):
                    for e in m['evidence'].split(','): OVR[(r['paper_id'], m['value'].strip(), e.strip())] = m['analysis'].strip()
    seen = set(); out = []; c = collections.Counter()
    for i, r in enumerate(R):
        v, ci, m = str(r['value'] or ''), str(r['ci'] or ''), str(r['metric'] or '')
        est, spread = v, ''
        if PM.search(v): est, spread = [s.strip() for s in PM.split(v, 1)]
        if PM.search(ci) and len(NUM.findall(ci)) < 2 or ci.strip().startswith(('±', '+/-')):
            spread = spread or PM.sub('', ci).strip(); ci = ''
        kind = 'sd' if SDW.search(m) else 'se' if SEW.search(m) else 'unstated'
        mk = 'count' if COUNT.search(m) and 'rate' not in m.lower() else 'dispersion_only' if DISP_ONLY.search(m) and not MEAN.search(m) and not spread else 'estimate'
        key = (r['paper_id'],) + tuple(str(r[k]).strip().lower() for k in ('task', 'model', 'analysis', 'dataset_role', 'dataset_or_split', 'subgroup', 'metric', 'value', 'ci', 'threshold', 'evidence_id'))
        dup = key in seen; seen.add(key)
        a = OVR.get((r['paper_id'], v.strip(), r['evidence_id']))
        if a and a != r['analysis']: r = dict(r, analysis=a, analysis_before_author=r['analysis']); c['analysis_by_author'] += 1
        out.append(dict(r, estimate=est, spread=spread, spread_kind=kind if spread else '', ci=ci, ci_raw=r['ci'], metric_kind=mk, flags=F.get(i, []), dup_drop=dup))
        c[mk] += 1; c['spread'] += bool(spread); c['ci_interval'] += bool(ci); c['dup_drop'] += dup
    with open(os.path.join(OUT, 'perf_rows_analysis.jsonl'), 'w') as f:
        for x in out: f.write(json.dumps(x, ensure_ascii=False) + '\n')
    print('rows', len(out), dict(c), flush=True)
    import random; rnd = random.Random(1)
    for mk in ('dispersion_only', 'count'):
        print(mk, [x['metric'] for x in rnd.sample([x for x in out if x['metric_kind'] == mk], min(15, c[mk]))])


if __name__ == '__main__':
    main()
