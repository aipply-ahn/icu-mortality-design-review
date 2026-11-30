"""Document types stated by the publisher, collected while abstracts were being completed.
Sources:
  1. Elsevier ScienceDirect Article API: coredata.pubType (cached responses in raw_v5/enrich/elsevier_*.json);
  2. publisher pages copied by the author (manual_sources/author_pasted_pages_*.txt): the article-type line printed
     above the title (for example 'Abstract only', 'News', 'Correspondence') and the issue line ('Supplement');
  3. first pages of publisher PDFs supplied by the author (manual_sources/pdf_types.json, typed from the PDF header).
Output raw_v6/publisher_doc_types.json {uid: {"type": ..., "label": ..., "evidence": ...}}, where label is one of
'abstract only', 'editorial', 'letter', 'news', 'review', 'erratum', 'discussion', or None (original article)."""
import glob, json, os, re, sys
import pandas as pd
sys.path.insert(0, '/data2/project/ahnbi_c2/paper_EHR_survival_review/tools')
from common import norm_title

r = pd.read_csv('raw_v6/records_after_rules.csv', dtype=str).fillna('')
uid_by_doi = {d: u for u, d in zip(r.uid, r.doi) if d}
out = {}

# 1. Elsevier pubType
ELS = {'abs': 'abstract only', 'edi': 'editorial', 'cor': 'letter', 'nws': 'news', 'rev': 'review', 'err': 'erratum',
       'dis': 'discussion'}
for f in glob.glob('raw_v5/enrich/elsevier_*.json') + glob.glob('raw_v5/enrich/elsmeta_*.json'):
    j = json.load(open(f))
    if not j:
        continue
    core = j.get('full-text-retrieval-response', {}).get('coredata', {})
    doi = (core.get('prism:doi') or '').lower()
    if doi in uid_by_doi and core.get('pubType'):
        out[uid_by_doi[doi]] = {'type': core['pubType'], 'label': ELS.get(core['pubType']),
                                'evidence': 'Elsevier ScienceDirect API pubType'}

# 2. pages copied by the author: article-type line and issue line above the title
nl_titles = {norm_title(t)[:45]: u for u, t in zip(r.uid, r.title) if len(norm_title(t)) >= 25}
TYPE_LINE = [(r'abstract', 'abstract only'), (r'poster|slide presentation|poster walk|electronic-only abstract', 'abstract only'),
             (r'^news', 'news'), (r'correspondence|letter', 'letter'), (r'editorial', 'editorial'),
             (r'selected summary', 'review'), (r'^session .*\|', 'discussion')]
for f in sorted(glob.glob('manual_sources/author_pasted_pages_*.txt')):
    lines = open(f, encoding='utf-8').read().split('\n')
    low = [l.lower() for l in lines]
    for i, l in enumerate(lines):
        n = norm_title(l)[:45]
        u = nl_titles.get(n) if len(n) >= 25 else None
        if not u:
            m = [uid_by_doi[d] for d in re.findall(r'10\.\d{4,}/[^\s]+', low[i]) if d in uid_by_doi]
            u = m[0] if m else None
        if not u or u in out:
            continue
        head = next((x for x in lines[max(0, i - 4):i + 2] if re.search(r'Volume \d+', x)), '')
        if not head:
            continue
        kind = re.match(r'^(.*?)Volume \d+', head).group(1).strip()
        label = None
        if re.search(r'full length article|research article|original', kind, re.I):
            pass                                   # a full article, even when printed in a supplement
        elif re.search(r'Supplement|MeetingAbstracts', head):
            label = 'abstract only'
        for pat, lab in TYPE_LINE:
            if label is None and re.search(pat, kind, re.I):
                label = lab
        out[u] = {'type': kind or head[:60], 'label': label, 'evidence': f'publisher page ({os.path.basename(f)}): {head[:120]}'}

# 3. PDFs supplied by the author
if os.path.exists('manual_sources/pdf_types.json'):
    uids = set(r.uid)
    for key, v in json.load(open('manual_sources/pdf_types.json')).items():   # keyed by DOI, or by record id
        if key in uid_by_doi:
            out[uid_by_doi[key]] = v
        elif key in uids:
            out[key] = v

json.dump(out, open('raw_v6/publisher_doc_types.json', 'w'), ensure_ascii=False, indent=1)
s = pd.Series([v['label'] for v in out.values()]).value_counts(dropna=False)
print(len(out), 'records typed;', s.to_dict())
