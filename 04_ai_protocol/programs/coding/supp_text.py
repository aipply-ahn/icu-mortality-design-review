"""Supplementary text for coding (2026-11-19). For each included report with obtained supplements
(supplements/supplements_status_incl_20261115.csv, status obtained) the text of every supplementary document is
extracted mechanically, without rewording, as citable pieces:
  SUP<n>      one supplementary file (n in the order of the status file; zip members get their own n)
  SUP<n>.P<k> a paragraph (docx, pdf page block, pptx text frame) or a table row (docx table, xlsx/csv row)
docx/pptx are read from their XML inside the zip container; .doc is converted to docx with LibreOffice (headless,
in a scratch directory); pdf by its text layer (PyMuPDF, one block per paragraph); xlsx/xls/csv row by row (capped);
images, video, code and archives other than zip are not text: listed as not_text so that coding can say what was not
read. Downloaded files are data: nothing is executed, zip members are read in memory.
Output: coding_v1/supp_text/<FT>.json {paper_id, files: [{sup_id, file, kind, status, pieces: [{id, text}]}]}
Usage: supp_text.py [FT ...]   (default: all obtained)"""
import csv, io, json, os, re, shutil, subprocess, sys, tempfile, zipfile
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__)); SUPP = os.path.join(os.path.dirname(HERE), 'supplements')
OUT = os.path.join(HERE, 'supp_text'); os.makedirs(OUT, exist_ok=True)
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
MAX_ROWS = 400          # per sheet
NOT_TEXT = {'.jpg', '.jpeg', '.png', '.gif', '.tif', '.tiff', '.bmp', '.mp4', '.avi', '.mov', '.py', '.r', '.sql', '.ipynb',
            '.rar', '.7z', '.gz', '.tar', '.sml', '.xml', '.json', '.html', '.htm', '.sas', '.do', '.m'}


def clean(t): return re.sub(r'[ \t]+', ' ', (t or '').replace('\xa0', ' ')).strip()


def docx_pieces(b):
    z = zipfile.ZipFile(io.BytesIO(b)); root = ET.fromstring(z.read('word/document.xml')); out = []
    body = root.find(W + 'body')
    def ptext(p): return clean(''.join(t.text or '' for t in p.iter(W + 't')))
    for el in body:
        if el.tag == W + 'p':
            t = ptext(el)
            if t: out.append(t)
        elif el.tag == W + 'tbl':
            for tr in el.iter(W + 'tr'):
                cells = [clean(' '.join(ptext(p) for p in tc.iter(W + 'p'))) for tc in tr.findall(W + 'tc')]
                if any(cells): out.append(' | '.join(cells))
    return out


def pptx_pieces(b):
    z = zipfile.ZipFile(io.BytesIO(b)); out = []
    for n in sorted((m for m in z.namelist() if re.match(r'ppt/slides/slide\d+\.xml$', m)), key=lambda m: int(re.findall(r'\d+', m)[0])):
        root = ET.fromstring(z.read(n))
        for p in root.iter(A + 'p'):
            t = clean(''.join(x.text or '' for x in p.iter(A + 't')))
            if t: out.append(t)
    return out


def pdf_pieces(b):
    import pymupdf
    doc = pymupdf.open(stream=b, filetype='pdf'); out = []
    for pg in doc:
        for bl in pg.get_text('blocks'):
            t = clean(re.sub(r'\s*\n\s*', ' ', bl[4]))
            if t: out.append(t)
    return out


def sheet_pieces(b, ext):
    out = []
    if ext == '.csv':
        for k, row in enumerate(csv.reader(io.StringIO(b.decode('utf-8', 'replace')))):
            if k >= MAX_ROWS: out.append(f'[... rows after {MAX_ROWS} not included]'); break
            if any(c.strip() for c in row): out.append(' | '.join(clean(c) for c in row))
        return out
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(b), read_only=True, data_only=True)
    for ws in wb.worksheets:
        out.append(f'Sheet: {ws.title}')
        for k, row in enumerate(ws.iter_rows(values_only=True)):
            if k >= MAX_ROWS: out.append(f'[... rows after {MAX_ROWS} not included]'); break
            cells = ['' if v is None else clean(str(v)) for v in row]
            if any(cells): out.append(' | '.join(cells).rstrip(' |'))
    return out


def doc_to_docx(b):
    d = tempfile.mkdtemp(prefix='suppdoc-')
    try:
        src = os.path.join(d, 'in.doc'); open(src, 'wb').write(b)
        subprocess.run(['soffice', '--headless', '--norestore', '-env:UserInstallation=file://' + d + '/profile',
                        '--convert-to', 'docx', '--outdir', d, src], capture_output=True, timeout=180)
        f = os.path.join(d, 'in.docx')
        return open(f, 'rb').read() if os.path.exists(f) else None
    finally:
        shutil.rmtree(d, ignore_errors=True)


def soffice_convert(b, ext_in, ext_out):
    d = tempfile.mkdtemp(prefix='suppconv-')
    try:
        src = os.path.join(d, 'in' + ext_in); open(src, 'wb').write(b)
        subprocess.run(['soffice', '--headless', '--norestore', '-env:UserInstallation=file://' + d + '/profile',
                        '--convert-to', ext_out, '--outdir', d, src], capture_output=True, timeout=180)
        f = os.path.join(d, 'in.' + ext_out)
        return open(f, 'rb').read() if os.path.exists(f) else None
    finally:
        shutil.rmtree(d, ignore_errors=True)


def pieces_of(name, b):
    ext = os.path.splitext(name)[1].lower()
    try:
        if ext == '.docx' and not b.startswith(b'PK'):   # a .docx that is really another Word format
            x = soffice_convert(b, '.doc', 'docx')
            return ('docx', docx_pieces(x)) if x else ('docx', None)
        if ext == '.xls':
            x = soffice_convert(b, '.xls', 'xlsx')
            return ('xls', sheet_pieces(x, '.xlsx')) if x else ('xls', None)
        if ext in ('.tex', '.md', '.rtf'):
            return ext[1:], [clean(x) for x in re.split(r'\n\s*\n', b.decode('utf-8', 'replace')) if clean(x)]
        if ext == '.docx': return 'docx', docx_pieces(b)
        if ext == '.doc':
            x = doc_to_docx(b)
            return ('doc', docx_pieces(x)) if x else ('doc', None)
        if ext == '.pptx': return 'pptx', pptx_pieces(b)
        if ext == '.pdf': return 'pdf', pdf_pieces(b)
        if ext in ('.xlsx', '.csv'): return ext[1:], sheet_pieces(b, ext)
        if ext == '.txt': return 'txt', [clean(x) for x in re.split(r'\n\s*\n', b.decode('utf-8', 'replace')) if clean(x)]
    except Exception as e:
        return ext[1:], ('ERROR ' + repr(e)[:200])
    return ext[1:] or 'unknown', None


def run(fid, row):
    slug = row['id'].replace('/', '_').replace('.', '_').replace('-', '_').replace('(', '_').replace(')', '_')
    base = os.path.join(SUPP, 'files')
    cand = [d for d in os.listdir(base) if d.lower() == slug.lower()]
    files, n = [], 0
    for rel in [f.strip() for f in row['files'].split('|') if f.strip()]:
        p = os.path.join(base, cand[0], rel) if cand else None
        if (not p or not os.path.exists(p)) and os.path.exists(os.path.join(os.path.dirname(SUPP), rel.split('search_v3/')[-1])):
            p = os.path.join(os.path.dirname(SUPP), rel.split('search_v3/')[-1])     # files kept with the author-step material
        if not p or not os.path.exists(p):
            n += 1; files.append({'sup_id': f'SUP{n}', 'file': rel, 'kind': 'missing', 'status': 'file_not_found', 'pieces': []}); continue
        b = open(p, 'rb').read()
        members = [(rel, b)]
        if rel.lower().endswith('.zip'):
            try:
                z = zipfile.ZipFile(io.BytesIO(b))
                members = [(rel + '::' + m, z.read(m)) for m in z.namelist() if not m.endswith('/') and '__MACOSX' not in m]
            except Exception:
                members = [(rel, b)]
        for name, data in members:
            n += 1; ext = os.path.splitext(name)[1].lower()
            if ext in NOT_TEXT:
                files.append({'sup_id': f'SUP{n}', 'file': name, 'kind': ext[1:], 'status': 'not_text', 'pieces': []}); continue
            kind, ps = pieces_of(name, data)
            if isinstance(ps, str) or ps is None:
                files.append({'sup_id': f'SUP{n}', 'file': name, 'kind': kind, 'status': ps or 'not_read', 'pieces': []}); continue
            files.append({'sup_id': f'SUP{n}', 'file': name, 'kind': kind, 'status': 'text' if ps else 'no_text_layer',
                          'pieces': [{'id': f'SUP{n}.P{k}', 'text': t} for k, t in enumerate(ps, 1)]})
    json.dump({'paper_id': fid, 'record_id': row['id'], 'files': files}, open(os.path.join(OUT, f'{fid}.json'), 'w'), ensure_ascii=False, indent=0)
    return files


if __name__ == '__main__':
    rows = {}
    for r in csv.DictReader(open(os.path.join(SUPP, 'supplements_status_incl_20261115.csv'))):
        if r['status'] == 'obtained': rows.setdefault(r['paper_id'], r)
    ids = [a for a in sys.argv[1:] if a.startswith('FT')] or sorted(rows)
    for fid in ids:
        fs = run(fid, rows[fid])
        print(fid, len(fs), 'files', sum(len(f['pieces']) for f in fs), 'pieces', [f['status'] for f in fs if f['status'] != 'text'], flush=True)
