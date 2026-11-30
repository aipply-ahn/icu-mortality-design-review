"""Input completeness of the coding input (2026-11-21; author: v2 review '원문 미제공과 논문 자체의 미보고를 분리',
'원본·보충자료 완전성 확인'). For every included report with obtained supplements: what of the obtained supplementary
files did not reach the coding input.
  sup_images      embedded images in the supplementary files (pdf: images per page via PyMuPDF; docx/pptx/xlsx:
                  media entries of the zip container; image files themselves count 1). Their printed content is not in
                  the input unless the figure was transcribed (SUP-F objects in transcription_v4).
  sup_fig_objects transcribed supplementary figure/table objects (transcription_v4/reports/<FT>/objects/SUP-*.json)
  sup_fig_refs    distinct 'Supplement(ary) Figure/Fig. X' (also eFigure, Figure S X) labels referred to in the body
  cut_pieces      supplementary text pieces left out by the input length limit (coding_render.SUPP_CAP)
  not_text        supplementary files not read as text (kind) / file_not_found
Files are data: opened read-only, nothing executed. Output: coding_v1/runs/v2/input_audit.csv
Usage: input_audit.py"""
import csv, io, json, os, re, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_render as CR, supp_text as ST
import pymupdf
OUT = os.path.join(HERE, 'runs', 'v2', 'input_audit.csv')
IMG = ('.jpg', '.jpeg', '.png', '.gif', '.tif', '.tiff', '.bmp', '.emf', '.wmf')
REF = re.compile(r'(?:Supplement(?:ary|al)?\s+(?:Figure|Fig\.?)|eFigure|Figure\s+S|Fig\.?\s+S)\s*(\d+[A-Za-z]?)', re.I)


def path_of(row, rel):
    slug = row['id'].replace('/', '_').replace('.', '_').replace('-', '_').replace('(', '_').replace(')', '_')
    base = os.path.join(ST.SUPP, 'files'); cand = [d for d in os.listdir(base) if d.lower() == slug.lower()]
    p = os.path.join(base, cand[0], rel) if cand else None
    if (not p or not os.path.exists(p)) and os.path.exists(os.path.join(os.path.dirname(ST.SUPP), rel.split('search_v3/')[-1])):
        p = os.path.join(os.path.dirname(ST.SUPP), rel.split('search_v3/')[-1])
    return p if p and os.path.exists(p) else None


def images(name, b):
    n = name.lower()
    if n.endswith(IMG): return 1
    if n.endswith('.pdf'):
        try:
            d = pymupdf.open(stream=b, filetype='pdf'); return sum(len(pg.get_images(full=False)) for pg in d)
        except Exception: return 0
    if n.endswith(('.docx', '.pptx', '.xlsx')):
        try: return sum(1 for m in zipfile.ZipFile(io.BytesIO(b)).namelist() if '/media/' in m and m.lower().endswith(IMG))
        except Exception: return 0
    if n.endswith('.zip'):
        try:
            z = zipfile.ZipFile(io.BytesIO(b)); return sum(images(m, z.read(m)) for m in z.namelist() if not m.endswith('/') and '__MACOSX' not in m)
        except Exception: return 0
    return 0


def main():
    rows = [r for r in csv.DictReader(open(CR.SUPS)) if r['status'] == 'obtained']
    out = []
    for r in rows:
        fid = r['paper_id']; img = 0
        for rel in [f.strip() for f in r['files'].split('|') if f.strip()]:
            p = path_of(r, rel)
            if p: img += images(rel, open(p, 'rb').read())
        od = os.path.join(CR.TV4, fid, 'objects')
        so = [f for f in os.listdir(od) if f.startswith('SUP')] if os.path.isdir(od) else []
        t = CR.render(fid)
        body = t.split('\n# TABLES AND FIGURES')[0].split('\n# SUPPLEMENTARY MATERIAL')[0]
        refs = sorted({m.group(1).upper() for m in REF.finditer(body)})
        cut = sum(int(m.group(1)) for m in re.finditer(r'\[\.\.\. (\d+) further pieces', t))
        sp = os.path.join(CR.SUPT, f'{fid}.json')
        nt = [f"{f['kind']}:{f['status']}" for f in json.load(open(sp))['files'] if f['status'] != 'text'] if os.path.exists(sp) else ['no supp_text']
        out.append(dict(paper_id=fid, title=r['title'], sup_files=r['n_files'], sup_images=img, sup_fig_objects=len(so),
                        sup_fig_refs=len(refs), sup_fig_ref_labels=' '.join(refs), cut_pieces=cut, not_text='; '.join(nt)))
        print(fid, img, len(so), len(refs), cut, len(nt), flush=True)
    with open(OUT, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    n = lambda c: sum(1 for x in out if c(x))
    print('reports', len(out), 'with supp images', n(lambda x: x['sup_images'] > 0), 'with supp figure refs', n(lambda x: x['sup_fig_refs'] > 0),
          'refs but no transcribed SUP objects', n(lambda x: x['sup_fig_refs'] > 0 and x['sup_fig_objects'] == 0),
          'text cut', n(lambda x: x['cut_pieces'] > 0), 'not_text files', n(lambda x: x['not_text']), flush=True)


if __name__ == '__main__':
    main()
