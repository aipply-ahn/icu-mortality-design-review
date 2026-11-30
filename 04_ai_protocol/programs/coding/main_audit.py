"""Main-text tables and figures referred to in the body but missing from the coding input (2026-11-21; author's v2
review: input completeness). For every included report (621): labels 'Table N' / 'Figure N' / 'Fig. N' (arabic or roman, compared as numbers)
referred to in the body text vs transcribed objects (transcription_v4 objects, by label) and, after the input fix of
2026-11-21, vs the objects coding_render adds from the structured full text ([XT##]/[XF##] lines; column missing_after_fix).
Output runs/v2/main_audit.csv.
Usage: main_audit.py"""
import csv, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_render as CR
REF = re.compile(r'\b(Table|Fig(?:ure)?\.?)\s+((?:\d+|[IVX]+)\b)', re.I)
ROM = dict(I=1, V=5, X=10)
SUPW = re.compile(r'(supplement\w*|appendix|additional\s+file\s*\d*|online|electronic|e-?)\s*[:,]?\s*$', re.I)
def num(n):
    n = n.upper()
    if n.isdigit(): return int(n)
    v = [ROM[c] for c in n]; return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0]))
def key(kind, n): return ('T' if kind.lower().startswith('tab') else 'F') + str(num(n))
out = []
INC = sorted({r['paper_id'] for r in csv.DictReader(open(CR.SUPS))})   # the 621 included reports
for fid in INC:
    t = CR.render(fid); body = t.split('\n# TABLES AND FIGURES')[0].split('\n# SUPPLEMENTARY MATERIAL')[0]
    # 'Supplementary/Supplemental/Appendix/Additional file ... Table N' refers to supplementary material, not a main table
    refs = {key(m.group(1), m.group(2)) for m in REF.finditer(body) if not SUPW.search(body[max(0, m.start() - 25):m.start()])}
    od = os.path.join(CR.TV4, fid, 'objects'); have = set()
    if os.path.isdir(od):
        for f in os.listdir(od):
            if f.startswith('SUP'): continue
            o = json.load(open(os.path.join(od, f))); m = REF.search(o.get('label') or '')
            if m: have.add(key(m.group(1), m.group(2)))
    miss = sorted(refs - have)
    add = {key(m.group(1), m.group(2)) for l in t.split('\n') if re.match(r'\[X[TF]\d+\] ', l) for m in [REF.search(l.split(' — ')[0])] if m}
    out.append(dict(paper_id=fid, refs=len(refs), objects=len(have), missing=' '.join(miss), missing_after_fix=' '.join(sorted(set(miss) - add))))
with open(os.path.join(HERE, 'runs', 'v2', 'main_audit.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
m = [x for x in out if x['missing']]
print('reports', len(out), 'with missing main tables/figures', len(m), 'missing tables', sum(sum(1 for k in x['missing'].split() if k[0] == 'T') for x in m),
      'missing figures', sum(sum(1 for k in x['missing'].split() if k[0] == 'F') for x in m))
m = [x for x in out if x['missing_after_fix']]
print('after the input fix: with missing', len(m), 'missing tables', sum(sum(1 for k in x['missing_after_fix'].split() if k[0] == 'T') for x in m),
      'missing figures', sum(sum(1 for k in x['missing_after_fix'].split() if k[0] == 'F') for x in m))
