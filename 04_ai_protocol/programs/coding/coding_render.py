"""Coding input of one included report (2026-11-19; process from the KNHANES review, coding_render.py): the whole report
as text in which every citable piece carries its ID, so that coders cite IDs. Built mechanically, nothing reworded:
- body: fulltext_structured/json/<slug>.json (schema icu-review-document/1.0): title, abstract, keywords, sections with
  headings  ## [S03.01] heading, paragraphs and list items  [P0012] text, equations  [E03] text, back matter
  (funding, data availability, declarations ...); references are left out;
- tables and figures: transcription_v4/reports/<FT>/objects/*.json (the transcription after all decisions): tables
  cell by cell  [T02-R05C02] text   (column: header > header; row: row label), notes [T02-N1]; freeform tables line by
  line; figures as an outline of printed nodes  [F03-AX1] axis: text  (approximate readings marked ~). Whole views
  only (panel zooms repeat the same printed text); continued parts of a table are all included;
- tables and figures missing from transcription_v4 (added 2026-11-21, author's choice '구조화 전문의 표 셀로 대체'):
  v4 did not locate tables labelled with roman numerals ('TABLE IV'; v4_locate.label_key reads arabic numbers only) and
  tables printed as images in publisher XML; such tables (and unlabelled figures) are taken from the structured full
  text (fulltext_structured, model-extracted, verified): [XT04] caption, cells [XT04-R01C02] text (column / row
  labels as context), notes [XT04-N1]; figures [XF03] caption and printed text in the image [XF03-TXT]. Added only
  where no transcribed object has the same label, so the input of the other reports is unchanged;
- tables and figures recovered from page images (added 2026-11-21, external review of 의견요청25 v3: input gaps are
  recovered, not reported as the report's non-reporting): coding_v1/recovered/<FT>/<key>.json (object_recover.py;
  transcribed by Claude from the article / supplementary page image, checked by Codex): main-text tables [RT01] with
  cells [RT01-R02C03], figures [RF01] with printed lines [RF01-L04]; supplementary figures [RS01] with [RS01-L04];
  pieces the checker still disputed are listed [RT01-D1];
- supplementary text: coding_v1/supp_text/<FT>.json  [SUP2.P14] text; files that were not read as text are listed.
  When the text exceeds the old limit (150,000 characters; 6 reports), the limit is 250,000, macOS '._' resource files
  are left out and files are taken in this order: supplementary documents, then data sheets (xlsx/xls/csv), then peer
  review history and draft revisions (so that a long data sheet or review file no longer pushes out the supplement).
- scope line: supplement status from supplements_status_incl_20261115.csv, so that not_reported can be judged.
Usage: coding_render.py FT [--out FILE]"""
import csv, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); S3 = os.path.dirname(HERE)
FS = os.path.join(S3, 'fulltext_structured'); TV4 = os.path.join(S3, 'transcription_v4', 'reports')
SUPT = os.path.join(HERE, 'supp_text'); SUPS = os.path.join(S3, 'supplements', 'supplements_status_incl_20261115.csv')
SUPP_CAP = 150000   # characters of supplementary text per report (longer supplements are cut, and the cut is stated)
SUPP_CAP2 = 250000  # for supplements over SUPP_CAP (2026-11-21; see module doc)
REC = os.path.join(HERE, 'recovered')
_IDS = {r['paper_id']: r for r in csv.DictReader(open(os.path.join(FS, 'paper_ids.csv')))}
_SUP = {}
for r in csv.DictReader(open(SUPS)): _SUP.setdefault(r['paper_id'], r)


def flat(t): return re.sub(r'\s*\n\s*', ' ', t if isinstance(t, str) else ('' if t is None else str(t))).strip()


def table_lines(o):
    out = [f"[{o['object_id']}] {o.get('label') or ''} — {flat((o.get('caption') or {}).get('printed'))}"]
    whole = {v['view'] for v in o.get('views', []) if v.get('role') != 'panel_zoom'}
    for part in o.get('children') or []:
        if part.get('view') not in whole: continue
        if part.get('layout') == 'freeform':
            X = part.get(part.get('primary') or 'A') or {}
            for k, line in enumerate(X.get('freeform_lines') or [], 1): out.append(f"  [{part['id']}-L{k}] {flat(line)}")
            for k, nt in enumerate(X.get('notes') or [], 1): out.append(f"  [{part['id']}-N{k}] note: {flat(nt.get('printed'))}")
            continue
        cells = [c for c in part.get('children') or [] if c.get('kind') == 'cell']
        notes = [c for c in part.get('children') or [] if c.get('kind') == 'note']
        heads = [c for c in cells if c.get('role') == 'header' and flat(c.get('printed'))]
        if heads: out.append('  header cells: ' + ' | '.join(f"[{c['id']}] {flat(c['printed'])}" for c in heads))
        labs = [c for c in cells if c.get('role') in ('row_header', 'section') and flat(c.get('printed'))]
        cov_c = lambda h, c: h['col'] < c['col'] + (c.get('col_span') or 1) and c['col'] < h['col'] + (h.get('col_span') or 1)
        cov_r = lambda h, c: h['row'] < c['row'] + (c.get('row_span') or 1) and c['row'] < h['row'] + (h.get('row_span') or 1)
        for c in cells:
            t = flat(c.get('printed'))
            if c.get('role') == 'header' or not t: continue
            mk = ''.join(f'^{m}' for m in c.get('markers') or [])
            hp = ' > '.join(flat(h['printed']) for h in sorted(heads, key=lambda h: h['row']) if h['row'] < c['row'] and cov_c(h, c))
            rl = ' > '.join(flat(h['printed']) for h in sorted(labs, key=lambda h: h['col']) if h is not c and h['col'] < c['col'] and cov_r(h, c))
            ctx = '; '.join(x for x in (f'column: {hp}' if hp else '', f'row: {rl}' if rl else '') if x)
            out.append(f"  [{c['id']}] {t}{mk}" + (f'   ({ctx})' if ctx else ''))
        for nt in notes: out.append(f"  [{nt['id']}] note{(' ' + nt['marker']) if nt.get('marker') else ''}: {flat(nt.get('printed'))}")
    return out


def figure_lines(o):
    out = [f"[{o['object_id']}] {o.get('label') or ''} — {flat((o.get('caption') or {}).get('printed'))}"]
    whole = {v['view'] for v in o.get('views', []) if v.get('role') != 'panel_zoom'}
    def walk(x, d):
        for c in x.get('children') or []:
            t = flat(c.get('printed')) if isinstance(c.get('printed'), str) else ''
            if c.get('kind') == 'approx_reading':
                t = '~' + json.dumps({k: c[k] for k in c if k in ('form', 'value', 'low', 'high', 'x', 'y', 'unit', 'refers_to')}, ensure_ascii=False)
            if c.get('kind') == 'embedded_cell' or c.get('cells'):
                for e in c.get('cells') or []:
                    if flat(e.get('printed')): out.append('  ' * (d + 1) + f"[{c['id']}#r{e.get('r')}c{e.get('c')}] {flat(e['printed'])}")
            if t: out.append('  ' * (d + 1) + f"[{c['id']}] {c.get('kind')}: {t}")
            elif c.get('kind') in ('panel', 'subplot') and c.get('children'): out.append('  ' * (d + 1) + f"[{c['id']}] {c.get('kind')}")
            walk(c, d + 1)
    for part in o.get('children') or []:
        if part.get('view') in whole: walk(part, 0)
    return out


REFL = re.compile(r'\b(Table|Fig(?:ure)?\.?)\s*((?:\d+|[IVX]+)\b)', re.I)
ROM = dict(I=1, V=5, X=10)


def label_num(label):
    m = REFL.match((label or '').strip())
    if not m: return None
    n = m.group(2).upper()
    if not n.isdigit():
        v = [ROM[c] for c in n]; n = sum(-a if a < b else a for a, b in zip(v, v[1:] + [0]))
    return ('T' if m.group(1).lower().startswith('tab') else 'F') + str(int(n))


def missing_objects(fid, d, objs):
    """Tables / figures of the structured full text with no transcribed object of the same label (see module doc)."""
    have = {label_num(o.get('label')) for o in objs if not o['object_id'].startswith('SUP')} - {None}
    inv = os.path.join(S3, 'transcription_v4', 'work', fid, 'inventory.json')
    unl = set(json.load(open(inv)).get('unlabelled_existing') or []) if os.path.exists(inv) else set()
    out = []
    for t in d.get('tables') or []:
        k = label_num(t.get('label'))
        if not t.get('cells') or (k in have if k else t['id'] not in unl): continue
        x = 'X' + t['id']; L = [f"[{x}] {flat(t.get('label'))} — {flat(t.get('caption'))}   (from the structured full text; not in the transcription)"]
        cells = t['cells']; hdr = [c for c in cells if c.get('header')]
        for c in cells:
            tx = flat(c.get('text'))
            if not tx or c.get('header'): continue
            hp = ' > '.join(flat(h['text']) for h in hdr if h['row'] < c['row'] and h['col'] <= c['col'] < h['col'] + (h.get('col_span') or 1) and flat(h.get('text')))
            rl = next((flat(e['text']) for e in cells if e['row'] == c['row'] and e['col'] == 0 and e is not c and flat(e.get('text'))), '')
            ctx = '; '.join(z for z in (f'column: {hp}' if hp else '', f'row: {rl}' if rl and c['col'] > 0 else '') if z)
            L.append(f"  [{x}-R{c['row']:02d}C{c['col']:02d}] {tx}" + (f'   ({ctx})' if ctx else ''))
        if hdr: L.insert(1, '  header cells: ' + ' | '.join(f"[{x}-R{h['row']:02d}C{h['col']:02d}] {flat(h['text'])}" for h in hdr if flat(h.get('text'))))
        for n, nt in enumerate(t.get('notes') or [], 1): L.append(f"  [{x}-N{n}] note: {flat(nt if isinstance(nt, str) else nt.get('text'))}")
        out += L
    for f in d.get('figures') or []:
        k = label_num(f.get('label'))
        if (k in have if k else f['id'] not in unl) or not (f.get('caption') or f.get('text_in_image')): continue
        x = 'X' + f['id']; out.append(f"[{x}] {flat(f.get('label'))} — {flat(f.get('caption'))}   (from the structured full text; not in the transcription)")
        if flat(f.get('text_in_image')): out.append(f"  [{x}-TXT] printed in the image: {flat(f['text_in_image'])}")
    return out


def recovered_lines(fid):
    """Objects recovered from page images by object_recover.py (see module doc)."""
    rd = os.path.join(REC, fid)
    if not os.path.isdir(rd): return []
    objs = [json.load(open(os.path.join(rd, f))) for f in sorted(os.listdir(rd)) if f.endswith('.json')]
    objs = [o for o in objs if o.get('outcome', '').startswith('checked')]
    objs.sort(key=lambda o: (o['origin'] != 'main', o['kind'], o['n']))
    out, cnt = [], {}
    for o in objs:
        t = o['transcription']; pre = 'RS' if o['origin'] == 'sup' else ('RT' if (t.get('kind') or '') == 'table' or o['kind'] == 'T' else 'RF')
        cnt[pre] = cnt.get(pre, 0) + 1; x = f'{pre}{cnt[pre]:02d}'
        chk = 'checked' if o['outcome'] == 'checked' else 'checked; disputed pieces listed'
        out.append(f"[{x}] {flat(t.get('label') or o['label'])} — {flat(t.get('caption'))}   (transcribed from {o['source']}; {chk}; not in the earlier transcription)")
        rows = t.get('rows') or []
        if rows and (t.get('kind') == 'table' or not t.get('lines')):
            hn = int(t.get('header_rows') or 0); hdr = rows[:hn]
            if hdr: out.append('  header cells: ' + ' | '.join(f"[{x}-R{r:02d}C{c:02d}] {flat(v)}" for r, row in enumerate(hdr) for c, v in enumerate(row) if flat(v)))
            for r, row in enumerate(rows[hn:], hn):
                for c, v in enumerate(row):
                    if not flat(v): continue
                    hp = ' > '.join(dict.fromkeys(flat(h[c]) for h in hdr if c < len(h) and flat(h[c])))
                    rl = flat(row[0]) if c > 0 and row else ''
                    ctx = '; '.join(z for z in (f'column: {hp}' if hp else '', f'row: {rl}' if rl else '') if z)
                    out.append(f"  [{x}-R{r:02d}C{c:02d}] {flat(v)}" + (f'   ({ctx})' if ctx else ''))
        if t.get('figure_type'): out.append(f"  [{x}-TYPE] figure type: {flat(t['figure_type'])}")
        for k, ln in enumerate(t.get('lines') or [], 1):
            if flat(ln if isinstance(ln, str) else json.dumps(ln, ensure_ascii=False)): out.append(f"  [{x}-L{k:02d}] {flat(ln if isinstance(ln, str) else json.dumps(ln, ensure_ascii=False))}")
        for k, nt in enumerate(t.get('notes') or [], 1):
            if flat(nt if isinstance(nt, str) else json.dumps(nt, ensure_ascii=False)): out.append(f"  [{x}-N{k}] note: {flat(nt if isinstance(nt, str) else json.dumps(nt, ensure_ascii=False))}")
        for k, e in enumerate(o.get('disputed') or [], 1):
            out.append(f"  [{x}-D{k}] disputed by the checker ({flat(str(e.get('where')))}): printed per checker '{flat(str(e.get('printed')))}', transcribed '{flat(str(e.get('transcribed')))}'")
    return out


def body_lines(d):
    L = []
    eq = {e['id']: e for e in d.get('equations') or []}
    def blocks(x, depth):
        for e in x:
            t = e.get('type')
            if t == 'section':
                if (e.get('title') or '').strip().lower() in ('references', 'bibliography'): continue
                L.append(f"{'#' * min(depth + 2, 4)} [{e['id']}] {flat(e.get('title'))}")
                blocks(e.get('content') or [], depth + 1)
            elif t in ('paragraph', 'list_item', 'note'):
                if flat(e.get('text')): L.append(f"[{e['id']}] {flat(e['text'])}")
            elif t == 'equation_anchor':
                q = eq.get(e.get('ref') or e.get('id'))
                if q and flat(q.get('text')): L.append(f"[{q['id']}] {flat(q['text'])}")
    fr = d.get('front') or {}
    if fr.get('title'): L.append(f"[TITLE] {flat(fr['title'] if isinstance(fr['title'], str) else fr['title'].get('text'))}")
    if fr.get('abstract'):
        L.append('## Abstract')
        for p in fr['abstract']: L.append(f"[{p['id']}] {flat(p.get('text'))}")
    if fr.get('keywords'): L.append('Keywords: ' + '; '.join(k if isinstance(k, str) else flat(k.get('text')) for k in fr['keywords']))
    blocks(d.get('body') or [], 0)
    blocks(d.get('back') or [], 0)
    return L


def render(fid):
    row = _IDS[fid]; d = json.load(open(os.path.join(FS, row['json_file'])))
    L = [f"REPORT {fid} ({row['record_id']})"]
    s = _SUP.get(fid)
    L.append('Supplementary material: ' + {'obtained': 'obtained (text below; non-text files listed)', 'none_mentioned': 'none mentioned in the report',
                                            'no_separate_supplement': 'no separate supplement', 'in_fulltext': 'included in the full text',
                                            'mentioned_not_provided': 'mentioned in the report but not obtainable (not in this input)'}.get((s or {}).get('status'), 'status unknown'))
    L += body_lines(d)
    od = os.path.join(TV4, fid, 'objects')
    objs = [json.load(open(os.path.join(od, f))) for f in sorted(os.listdir(od))] if os.path.isdir(od) else []
    if objs: L.append('\n# TABLES AND FIGURES (IDs of cells, notes and figure elements are citable)')
    for o in sorted(objs, key=lambda o: (o['object_id'].startswith('SUP'), o['kind'] != 'table', o['object_id'])):
        L += table_lines(o) if o['kind'] == 'table' else figure_lines(o)
    extra = missing_objects(fid, d, objs) + recovered_lines(fid)
    if extra:
        if not objs: L.append('\n# TABLES AND FIGURES (IDs of cells, notes and figure elements are citable)')
        L += extra
    sf = os.path.join(SUPT, f'{fid}.json')
    if os.path.exists(sf):
        sp = json.load(open(sf))
        L.append('\n# SUPPLEMENTARY MATERIAL (text as stored; tables row by row with cells separated by |)')
        skipped = {}
        budget = SUPP_CAP; files = sp['files']
        if sum(len(p['text']) for f in files if f['status'] == 'text' for p in f['pieces']) > SUPP_CAP:
            budget = SUPP_CAP2
            rank = lambda f: (2 if re.search(r'review|draft|revision', os.path.basename(f['file']), re.I) else 1 if f['file'].lower().endswith(('.xlsx', '.xls', '.csv')) else 0)
            files = sorted([f for f in files if not os.path.basename(f['file']).startswith('._')], key=rank)
        for f in files:
            if f['status'] != 'text':
                skipped[f['kind']] = skipped.get(f['kind'], 0) + 1; continue
            L.append(f"## [{f['sup_id']}] {os.path.basename(f['file'])}")
            for k, p in enumerate(f['pieces']):
                if budget <= 0:
                    L.append(f"[... {len(f['pieces']) - k} further pieces of {f['sup_id']} not included (input length limit)]"); break
                L.append(f"[{p['id']}] {p['text']}"); budget -= len(p['text'])
        if skipped:
            L.append('Supplementary files not read as text (code, images, data or unreadable files): '
                     + ', '.join(f'{k or "unknown"} {n}' for k, n in sorted(skipped.items(), key=lambda x: -x[1])))
    return '\n'.join(L)


if __name__ == '__main__':
    t = render(sys.argv[1])
    if '--out' in sys.argv: open(sys.argv[sys.argv.index('--out') + 1], 'w').write(t)
    else: print(t)
