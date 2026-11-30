"""Manual page assignment for supplementary figures the caption search placed on the wrong pages (2026-11-22):
FT0053 SF4-6 (the legend list in MOESM1 was taken; the figures are in MOESM2 p. 24-27), FT0953 SF1 (contents page),
FT0947 SF1-8 (appendix labels 'Figure N' without 'Supplementary'; figures on p. 20-25). Earlier answers -> *_before_manual.json.bak"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import object_recover as O
C = O.C
FIX = {('FT0053', 'SF4'): ('43856_2025_1192_MOESM2_ESM.pdf', [24, 26]), ('FT0053', 'SF5'): ('43856_2025_1192_MOESM2_ESM.pdf', [25, 27]),
       ('FT0053', 'SF6'): ('43856_2025_1192_MOESM2_ESM.pdf', [27]), ('FT0953', 'SF1'): ('40001_2026_5109_MOESM1_ESM.pdf', [13]),
       **{('FT0947', f'SF{k}'): ('phar70185-sup-0001-appendix.pdf', p) for k, p in
          {1: [20], 2: [21], 3: [22], 4: [23], 5: [24], 6: [24], 7: [25], 8: [25]}.items()}}
man = json.load(open(O.MAN))
for e in man:
    k = (e['paper_id'], e['key'])
    if k not in FIX or e.get("how") == "manual pages": continue
    fn, pages = FIX[k]
    src = next(q for q in glob.glob(os.path.join(O.OUT, 'conv', e['paper_id'], '*.pdf')) + O.sup_files(e['paper_id']) if os.path.basename(q) == fn)
    e.update(images=O.render_pages(src, [p - 1 for p in pages], os.path.join(O.OUT, 'pages', e['paper_id']), 'm_' + C.sha_text(src)[:6]),
             source=f"supplementary {fn} p. {', '.join(map(str, pages))}", how='manual pages', widened=True)
    p = os.path.join(O.OUT, e['paper_id'], e['key'] + '.json')
    if os.path.exists(p): os.rename(p, p.replace('.json', '_before_manual.json.bak'))
    print(k, e['source'])
json.dump(man, open(O.MAN, 'w'), ensure_ascii=False, indent=1)

# second pass (2026-11-22): objects with no source found -- supplementary figures given as unnumbered image files or as
# PDF / docx pages whose label the caption search did not read ('Reference Figure 1'; 'Supplemental Figure :' without
# its number in the text layer). Assignment by file order / page order; the transcriber still reads label and content.
FIX2 = {('FT0035', 'SF1'): ('44231_2024_64_MOESM3_ESM.jpg', None), ('FT0471', 'SF1'): ('Image_1.jpg', None),
        ('FT0200', 'SF1'): ('mmc3_lrg.jpg', None), ('FT0200', 'SF2'): ('mmc4_lrg.jpg', None), ('FT0200', 'SF3'): ('mmc5_lrg.jpg', None),
        ('FT0182', 'SF1'): ('bmjhci-33-1-s002.pdf', [1]), ('FT0182', 'SF2'): ('bmjhci-33-1-s003.pdf', [1]),
        ('FT0406', 'SF1'): ('ooy011_supplemental_materials.pdf', [20]),
        **{('FT0892', f'SF{k}'): ('mmc1.pdf', p) for k, p in {2: [2], 3: [3], 4: [4], 5: [5, 6], 6: [7, 8], 7: [9]}.items()}}
man = json.load(open(O.MAN))
for e in man:
    k = (e['paper_id'], e['key'])
    if k not in FIX2 or e.get('how') == 'manual pages': continue
    fn, pages = FIX2[k]
    src = next(q for q in glob.glob(os.path.join(O.OUT, 'conv', e['paper_id'], '*.pdf')) + O.sup_files(e['paper_id']) if os.path.basename(q) == fn)
    if pages is None:
        od = os.path.join(O.OUT, 'pages', e['paper_id']); os.makedirs(od, exist_ok=True); o = os.path.join(od, f"supimg_{e['key']}.png")
        if not os.path.exists(o): C.flatten_png(src, o)
        e.update(images=[o], source='supplementary image file ' + fn, how='manual pages')
    else:
        e.update(images=O.render_pages(src, [p - 1 for p in pages], os.path.join(O.OUT, 'pages', e['paper_id']), 'm_' + C.sha_text(src)[:6]),
                 source=f"supplementary {fn} p. {', '.join(map(str, pages))}", how='manual pages')
    print(k, e['source'])
json.dump(man, open(O.MAN, 'w'), ensure_ascii=False, indent=1)

# third (2026-11-22): FT0947 Figure 2 of the article ('FIGURE 2 | Summary association ...', p. 5) was not located
man = json.load(open(O.MAN))
for e in man:
    if (e['paper_id'], e['key']) == ('FT0947', 'F2') and e.get('how') != 'manual pages':
        src = O.article_pdf('FT0947')
        e.update(images=O.render_pages(src, [4], os.path.join(O.OUT, 'pages', 'FT0947'), 'm_' + C.sha_text(src)[:6]),
                 source=f'article PDF {os.path.basename(src)} p. 5', how='manual pages'); print(('FT0947', 'F2'), e['source'])
json.dump(man, open(O.MAN, 'w'), ensure_ascii=False, indent=1)
