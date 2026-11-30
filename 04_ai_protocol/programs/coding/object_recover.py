"""Recovery of tables and figures that the report refers to but that are not in the coding input (2026-11-21; external
review of 의견요청25 v3: input gaps are our processing problem, not the report's non-reporting; recover what the coding
needs and re-code those reports). Two sources of gaps:
  main  main-text tables / figures referred to in the body with no transcribed object and no structured-full-text cells
        (main_audit.csv, column missing_after_fix)
  sup   supplementary figures referred to in the body ('Supplementary Figure 3', 'Figure S3', 'eFigure 3' ...) and not
        transcribed (input_audit.csv); the obtained supplementary files are searched for the caption
Stage 1 resolve (no model): the page images that carry the object
  - article PDF (registered PDF, or the publisher PDF kept in fulltext/files_elspdf for text/XML routes): pages whose text
    layer has a line starting with the label (arabic or roman number); none -> pages mentioning the label (at most 3)
  - JATS XML with the table / figure only as an image: the <graphic> of the table-wrap / fig with that label, taken from
    the Europe PMC zip in transcription_v4/work/<FT>/assets
  - supplementary files: PDF pages with the caption; docx / pptx / xlsx / doc / rtf are converted to PDF first with
    LibreOffice headless (in its own empty directory; files are data, nothing in them is run); a PDF without a text layer
    is searched by the model page by page (at most 12 pages)
Stage 2 transcribe (model): Claude transcribes the object from the page image(s) exactly as printed (table: rows of cells
with header rows and notes; figure: type and every printed text / number as lines, plotted values only as '~value (read
from plot)'); Codex checks the transcription against the same images and lists every wrong, missing or invented piece;
Claude revises once and Codex checks again. Pieces still disputed are kept and listed (rendered as 'disputed').
Output: coding_v1/recovered/<FT>/<key>.json (key: T3 / F2 for main, ST? / SF3 for supplementary), recovered/manifest.json,
model answers in coding_v1/recovered/raw (transcription_v4 lineage format, v4_common.ask). coding_render.py adds the
recovered objects to the coding input as [RT##] / [RF##] (main) and [RS##] (supplementary).
Usage: object_recover.py resolve | run [--workers N] [FT ...] | widen (then run again)"""
import csv, glob, json, os, re, shutil, subprocess, sys, zipfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); S3 = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(S3, 'transcription_v4'))
import v4_common as C
import pymupdf
OUT = os.path.join(HERE, 'recovered'); C.RAW = os.path.join(OUT, 'raw')
MAN = os.path.join(OUT, 'manifest.json')
ROMAN = {1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5: 'V', 6: 'VI', 7: 'VII', 8: 'VIII', 9: 'IX', 10: 'X', 11: 'XI', 12: 'XII', 13: 'XIII', 14: 'XIV',
         15: 'XV', 16: 'XVI', 17: 'XVII', 18: 'XVIII', 19: 'XIX', 20: 'XX', 21: 'XXI'}
SUPREF = re.compile(r'(?:Supplement(?:ary|al)?\s+(?:Figure|Fig\.?)|eFigure|Figure\s+S|Fig\.?\s+S)\s*(\d+)[A-Za-z]?', re.I)
CONV = ('.docx', '.doc', '.pptx', '.ppt', '.xlsx', '.xls', '.rtf', '.odt')
IMG = ('.jpg', '.jpeg', '.png', '.gif', '.tif', '.tiff', '.bmp')


def label_res(kind, n, sup):
    """Regexes for the printed caption label of object kind ('T'/'F') number n."""
    num = f'(?:{n}|{ROMAN.get(n, "#")})'
    if not sup:
        w = r'(?:Table|TABLE)' if kind == 'T' else r'(?:Fig(?:ure|\.)?|FIG(?:URE|\.)?)'
        return re.compile(rf'^\s*{w}\s*{num}(?![\d])', re.M), re.compile(rf'\b{w}\s*{num}(?![\d])')
    w = (r'(?:Supplement(?:ary|al)?\s+(?:Figure|Fig\.?)|e-?Figure|(?:Figure|Fig\.?)\s*S|(?:Figure|Fig\.?)\s*A|Additional\s+file\s+\d+\s*:?\s*Figure|(?:Figure|Fig\.?))'
         if kind == 'F' else r'(?:Supplement(?:ary|al)?\s+Table|e-?Table|Table\s*S)')
    return re.compile(rf'^\s*{w}\s*S?\s*{n}(?![\d])', re.M | re.I), re.compile(rf'\b{w}\s*S?\s*{n}(?![\d])', re.I)


def pdf_pages(pdf, kind, n, sup, maxp=3):
    """(pages with a caption line, pages mentioning the label, text layer present)."""
    d = pymupdf.open(pdf); cap, men = label_res(kind, n, sup); a, b = [], []
    chars = 0
    for i, pg in enumerate(d):
        t = pg.get_text(); chars += len(t.strip())
        if cap.search(t): a.append(i)
        elif men.search(t): b.append(i)
    return a, b[:maxp], chars > 200 * max(1, len(d)) / 4, len(d)


def render_pages(pdf, pages, outdir, tag):
    os.makedirs(outdir, exist_ok=True); out = []
    for p in pages:
        o = os.path.join(outdir, f'{tag}_p{p + 1:03d}.png')
        if not os.path.exists(o): C.render(pdf, p, o, long_px=2400, max_dpi=300)
        out.append(o)
    return out


def article_pdf(fid):
    rid = C.PAPER[fid]['id']; f = C.FILES.get(rid, '')
    if f.endswith('.pdf'): return os.path.join(C.FT, f)
    # Elsevier text route: the publisher PDF (files_elspdf; sometimes only the first page) or the author manuscript PDF
    # listed as AAM-PDF object in the Elsevier XML (files_elsaam, fetched 2026-11-21 with the project's Elsevier key)
    alts = [p for p in (os.path.join(C.FT, d, C.safe(rid) + '.pdf') for d in ('files_elspdf', 'files_elsaam')) if os.path.exists(p)]
    return max(alts, key=lambda p: len(pymupdf.open(p))) if alts else None


def jats_image(fid, kind, n):
    rid = C.PAPER[fid]['id']; f = C.FILES.get(rid, '')
    if not f.endswith('.xml'): return None
    x = open(os.path.join(C.FT, f), encoding='utf-8', errors='replace').read()
    tag = 'table-wrap' if kind == 'T' else 'fig'
    els = list(re.finditer(rf'<{tag}\b.*?</{tag}>', x, re.S))
    def labelled(m):
        lab = re.search(r'<label>(.*?)</label>', m.group(0), re.S)
        return lab and re.search(rf'\b{n}\b|\b{ROMAN.get(n, "#")}\b', re.sub('<[^>]+>', '', lab.group(1)))
    hit = [m for m in els if labelled(m)]
    if not hit and len(els) >= n and not re.search(r'<label>\s*\S', els[n - 1].group(0)): hit = [els[n - 1]]   # unlabelled n-th element (FT0416 Fig. 3)
    for m in hit:
        g = re.search(r'<graphic[^>]*href="([^"]+)"', m.group(0))
        if not g: return None
        base = os.path.splitext(os.path.basename(g.group(1)))[0]
        for z in glob.glob(os.path.join(S3, 'transcription_v4', 'work', fid, 'assets', '*.zip')):
            zf = zipfile.ZipFile(z)
            # largest file of that name: the zip holds a .gif thumbnail and the full .jpg (FT0712 T1/T3 got the thumbnail)
            for nm in sorted(zf.namelist(), key=lambda q: -zf.getinfo(q).file_size)[:]:
                if os.path.splitext(os.path.basename(nm))[0] == base and nm.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.tif')):
                    od = os.path.join(OUT, 'pages', fid); os.makedirs(od, exist_ok=True)
                    o = os.path.join(od, f'jats_{kind}{n}.png')
                    if not os.path.exists(o):
                        raw = os.path.join(od, 'jats_' + os.path.basename(nm)); open(raw, 'wb').write(zf.read(nm)); C.flatten_png(raw, o)
                    return o
    return None


def sup_files(fid):
    import input_audit as IA
    rows = [r for r in csv.DictReader(open(IA.CR.SUPS)) if r['paper_id'] == fid and r['status'] == 'obtained']
    out = []
    for r in rows:
        for rel in [f.strip() for f in r['files'].split('|') if f.strip()]:
            p = IA.path_of(r, rel)
            if p: out.append(p)
    return out


def as_pdfs(fid, path):
    """PDFs for one supplementary file (zip members included); office files converted in an empty directory."""
    n = path.lower(); od = os.path.join(OUT, 'conv', fid); os.makedirs(od, exist_ok=True)
    if n.endswith('.pdf'): return [path]
    if n.endswith('.zip'):
        res = []
        try: zf = zipfile.ZipFile(path)
        except Exception: return []
        for m in zf.namelist():
            if m.endswith('/') or '__MACOSX' in m or not m.lower().endswith(('.pdf',) + CONV): continue
            x = os.path.join(od, 'zip_' + re.sub(r'[^A-Za-z0-9._-]', '_', m))
            if not os.path.exists(x): open(x, 'wb').write(zf.read(m))
            res += as_pdfs(fid, x)
        return res
    if n.endswith(CONV):
        tgt = os.path.join(od, os.path.splitext(os.path.basename(path))[0] + '.pdf')
        if not os.path.exists(tgt):
            tmp = os.path.join(od, 'lo_' + C.sha_text(path)[:8]); os.makedirs(tmp, exist_ok=True)
            subprocess.run(['soffice', '--headless', '--norestore', f'-env:UserInstallation=file://{tmp}/profile', '--convert-to', 'pdf', '--outdir', tmp, path],
                           capture_output=True, timeout=600, cwd=tmp)
            got = [f for f in os.listdir(tmp) if f.endswith('.pdf')]
            if got: shutil.move(os.path.join(tmp, got[0]), tgt)
            shutil.rmtree(tmp, ignore_errors=True)
        return [tgt] if os.path.exists(tgt) else []
    return []


def resolve():
    ma = [x for x in csv.DictReader(open(os.path.join(HERE, 'runs', 'v2', 'main_audit.csv'))) if x['missing_after_fix']]
    ia = [x for x in csv.DictReader(open(os.path.join(HERE, 'runs', 'v2', 'input_audit.csv'))) if int(x['sup_fig_refs']) > 0 and int(x['sup_fig_objects']) == 0]
    man = []
    for x in ma:
        fid = x['paper_id']; pdf = article_pdf(fid)
        for k in x['missing_after_fix'].split():
            kind, n = k[0], int(k[1:]); e = dict(paper_id=fid, key=k, origin='main', label=('Table ' if kind == 'T' else 'Figure ') + str(n), kind=kind, n=n)
            im = jats_image(fid, kind, n)
            if im: e.update(images=[im], source='JATS image ' + os.path.basename(im), how='jats')
            elif pdf:
                a, b, txt, npg = pdf_pages(pdf, kind, n, False)
                pg = a or sorted({q for p in b for q in (p, p + 1) if q < npg})[:4] or (list(range(min(npg, 12))) if not txt else [])
                if pg: e.update(images=render_pages(pdf, pg, os.path.join(OUT, 'pages', fid), 'main'), source=f"article PDF {os.path.basename(pdf)} p. {', '.join(str(p + 1) for p in pg)}", how='caption' if a else ('mention' if b else 'scan'))
            if not e.get('images'): e.update(images=[], source='', how='no source found')
            man.append(e)
    for x in ia:
        fid = x['paper_id']; labs = sorted({int(re.sub(r'\D', '', l) or 0) for l in x['sup_fig_ref_labels'].split()} - {0})
        sf = sup_files(fid); pdfs = [q for p in sf for q in as_pdfs(fid, p)]
        for n in labs:
            e = dict(paper_id=fid, key=f'SF{n}', origin='sup', label=f'Supplementary Figure {n}', kind='F', n=n, images=[], source='', how='no source found')
            im = [p for p in sf if p.lower().endswith(IMG) and re.search(rf'fig\w*?s?0*{n}$', os.path.splitext(os.path.basename(p))[0], re.I)]
            if im:   # supplementary figure supplied as an image file named by its number (e.g. mmcfigs3.jpg)
                im = sorted(im, key=lambda p: -os.path.getsize(p))[0]; od = os.path.join(OUT, 'pages', fid); os.makedirs(od, exist_ok=True)
                o = os.path.join(od, f'supimg_SF{n}.png')
                if not os.path.exists(o): C.flatten_png(im, o)
                e.update(images=[o], source='supplementary image file ' + os.path.basename(im), how='image file'); man.append(e); continue
            for q in pdfs:
                try: a, b, txt, npg = pdf_pages(q, 'F', n, True)
                except Exception: continue
                pg = a or ([] if txt else list(range(min(npg, 12))))
                if pg:
                    e.update(images=render_pages(q, pg[:3], os.path.join(OUT, 'pages', fid), 'sup_' + C.sha_text(q)[:6]), source=f"supplementary {os.path.basename(q)} p. {', '.join(str(p + 1) for p in pg[:3])}", how='caption' if a else 'scan')
                    break
            man.append(e)
    json.dump(man, open(MAN, 'w'), ensure_ascii=False, indent=1)
    import collections
    print('objects', len(man), collections.Counter((e['origin'], e['how']) for e in man))


TR = """You are transcribing one object of a scientific article (report {fid}) for a systematic review, from page image(s).
Image file(s): {imgs}
Find the object labelled "{label}"{alt}. Its caption may read e.g. "{label}." or "{label}:"{roman}. If it is not in the
image(s), answer {{"found": false}} and nothing else.

Transcribe ONLY that object, exactly as printed: numbers, signs (− vs -), ±, ≤, %, decimal separators, abbreviations and
footnote markers as printed; no corrections, no computed values, nothing from the body text.
- table: every row in printed order as a list of cell strings, left to right; a cell spanning several columns is given at
  its first position and the covered positions are "" ; header_rows = number of leading column-header rows; notes = the
  footnotes / abbreviation lines below the table.
- figure: figure_type (one of: performance results | cohort flow | time windows or prediction timeline | processing or
  validation pipeline | model architecture | other) and lines = every printed text and number in reading order: panel
  letters and titles, axis titles and tick labels, legend entries, annotations and value labels, boxes of a flow chart
  with their numbers, arrows as "A -> B". A value that is only plotted (no printed number) is written as
  "~value (read from plot: what it is)". Do not describe colours or styling unless the legend needs them.
- If the object continues on another image, transcribe all of it.
{prior}
Answer with JSON only:
{{"found": true, "label": "...", "caption": "the printed caption", "kind": "table|figure", "figure_type": "", "header_rows": 0,
 "rows": [["..."]], "lines": ["..."], "notes": ["..."]}}"""

CK = """You are checking a transcription of "{label}" of a scientific article (report {fid}) against the page image(s).
Image file(s): {imgs}
TRANSCRIPTION
{tr}

Compare it with the printed object piece by piece. List every error: a cell / line whose text differs from print (give
the printed text), a printed row / cell / line / note left out, anything transcribed that is not printed, rows or columns
shifted. Plotted values marked '~... (read from plot)' are errors only if clearly wrong. If the transcription is of another
object, say so. Answer with JSON only: {{"verdict": "ok" | "errors", "errors": [{{"where": "row 3, col 2 | line 5 | note 1 | ...",
"printed": "...", "transcribed": "..."}}]}}"""


def one(e):
    p = os.path.join(OUT, e['paper_id'], e['key'] + '.json')
    if os.path.exists(p): return json.load(open(p))
    if not e['images']: return None
    wd = os.path.dirname(e['images'][0]); imgs = ', '.join(e['images'])
    alt = ' (it may be printed as "Figure S{0}", "Supplementary Figure {0}", "eFigure {0}" or "Fig. S{0}")'.format(e['n']) if e['origin'] == 'sup' else ''
    roman = f' (the number may be printed as the roman numeral {ROMAN.get(e["n"])})' if e['origin'] == 'main' and e['n'] in ROMAN else ''
    key = f"{e['paper_id']}_{e['key']}"
    tr = C.ask('recover_tr', key, 'A', TR.format(fid=e['paper_id'], imgs=imgs, label=e['label'], alt=alt, roman=roman, prior=''), e['images'], wd, C.first_json)
    if not tr: return dict(e, outcome='transcription failed')
    if not tr.get('found'): res = dict(e, outcome='not found on the pages', transcription=tr)
    else:
        hist = []
        for rnd in ('', '_rev'):
            ck = C.ask('recover_ck' + rnd, key, 'B', CK.format(label=e['label'], fid=e['paper_id'], imgs=imgs, tr=json.dumps(tr, ensure_ascii=False, indent=0)), e['images'], wd, C.first_json)
            if not ck: res = dict(e, outcome='check failed', transcription=tr, checks=hist); break
            hist.append(ck)
            if ck.get('verdict') == 'ok' or not ck.get('errors'): res = dict(e, outcome='checked', transcription=tr, checks=hist); break
            if rnd: res = dict(e, outcome='checked with disputed pieces', transcription=tr, checks=hist, disputed=ck['errors']); break
            prior = ('A checker compared an earlier transcription with the image and named these errors (fix those that are real; '
                     'the checker can be wrong, so keep what is printed):\n' + json.dumps(ck['errors'], ensure_ascii=False) + '\nEarlier transcription:\n' + json.dumps(tr, ensure_ascii=False))
            t2 = C.ask('recover_tr_rev', key, 'A', TR.format(fid=e['paper_id'], imgs=imgs, label=e['label'], alt=alt, roman=roman, prior=prior), e['images'], wd, C.first_json)
            if not t2 or not t2.get('found'): res = dict(e, outcome='checked with disputed pieces', transcription=tr, checks=hist, disputed=ck['errors']); break
            tr = t2
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(res, open(p, 'w'), ensure_ascii=False, indent=1)
    return res


def widen():
    """Objects not found on the first pages (a body sentence starting with the label was taken for the caption): the
    article PDF is searched on all pages (at most 16), a supplementary PDF on the caption page and its neighbours;
    the earlier answer stays in raw/."""
    man = json.load(open(MAN)); n = 0
    for e in man:
        p = os.path.join(OUT, e['paper_id'], e['key'] + '.json')
        if not os.path.exists(p) or json.load(open(p)).get('outcome') != 'not found on the pages' or e.get('widened'): continue
        src = None
        if e['origin'] == 'main': src = article_pdf(e['paper_id'])
        else:
            m = re.match(r'supplementary (.+?) p\. ', e['source'])
            if m: src = next((q for q in glob.glob(os.path.join(OUT, 'conv', e['paper_id'], '*.pdf')) + sup_files(e['paper_id']) if os.path.basename(q) == m.group(1)), None)
        if not src: continue
        npg = len(pymupdf.open(src))
        if e['origin'] == 'main': pg = list(range(min(npg, 16)))
        else:
            first = [int(x) - 1 for x in re.findall(r'\d+', e['source'].split(' p. ')[-1])]
            pg = sorted({q for f in first for q in (f - 1, f, f + 1, f + 2) if 0 <= q < npg})
        e.update(images=render_pages(src, pg, os.path.join(OUT, 'pages', e['paper_id']), 'w_' + C.sha_text(src)[:6]),
                 source=f"{'article PDF' if e['origin'] == 'main' else 'supplementary'} {os.path.basename(src)} p. {', '.join(str(q + 1) for q in pg)}", how=e['how'] + '+widened', widened=True)
        os.rename(p, p.replace('.json', '_notfound_first.json.bak')); n += 1
    json.dump(man, open(MAN, 'w'), ensure_ascii=False, indent=1); print('widened', n)


def run(ids, workers):
    man = [e for e in json.load(open(MAN)) if not ids or e['paper_id'] in ids]
    with ThreadPoolExecutor(workers) as ex: res = list(ex.map(one, man))
    import collections
    print('outcomes', collections.Counter((r or {}).get('outcome', 'no images') for r in res), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    w = int(a[a.index('--workers') + 1]) if '--workers' in a else 6
    ids = [x for x in a[1:] if x.startswith('FT')]
    resolve() if a[0] == 'resolve' else widen() if a[0] == 'widen' else run(ids, w)
