"""Deduplication and publication-type rule on the downloaded search results.
Order: PubMed, Europe PMC, OpenAlex. A record joins an existing one when its DOI, else its PMID, else its
normalised title (>25 characters) matches.
Labels that describe the version of a record (preprint, abstract only, thesis) exclude a merged record only when every
merged version carries one; labels that describe the content (review, editorial, letter, erratum, retraction) exclude
it when any source gives one. Usage: python screen_rules.py [raw_dir] (default raw). Output: <raw_dir>/records_after_rules.csv, <raw_dir>/stage_counts.json."""
import json, os, re, sys, collections
import pandas as pd
sys.path.insert(0, '/data2/project/ahnbi_c2/paper_EHR_survival_review/tools')
from common import norm_doi, norm_title

RAW = sys.argv[1] if len(sys.argv) > 1 else 'raw'

SOURCES = [s for s in ('pubmed', 'europepmc', 'openalex') if os.path.exists(f'{RAW}/{s}_records.json')]

# Publication types that are not peer-reviewed original reports (source metadata only)
PUBMED_EXCL = {'review', 'systematic review', 'meta-analysis', 'scoping review', 'editorial', 'letter', 'comment',
               'news', 'newspaper article', 'published erratum', 'retraction of publication', 'retracted publication',
               'preprint', 'guideline', 'practice guideline', 'consensus development conference', 'interview',
               'biography', 'historical article', 'congress'}
EPMC_EXCL = PUBMED_EXCL | {'review-article', 'systematic-review', 'editorial', 'correction', 'retraction',
                           'preprint', 'abstract', 'meeting abstract', 'conference abstract', 'book-review',
                           'letter', 'news', 'case-report-comment', 'reply'}
OA_EXCL = {'review', 'editorial', 'letter', 'erratum', 'retraction', 'preprint', 'dissertation', 'paratext',
           'dataset', 'peer-review', 'grant', 'libguides', 'reference-entry', 'supplementary-materials', 'standard',
           'conference-abstract', 'software'}
VERSION = {'preprint', 'preprint server', 'conference-abstract', 'abstract', 'meeting abstract',
           'conference abstract', 'dissertation'}
# data repositories and supplementary files are not research reports (Zenodo, figshare, Dryad, Mendeley Data,
# Harvard Dataverse, OSF), nor are records titled as an additional or supplementary file of an article
REPO_DOI = re.compile(r'^10\.(5281|6084|5061|17632|7910|17605)/')
# meeting abstracts printed with their abstract number before the title (e.g. '382: DEEP LEARNING MODELS ...',
# 'LIV-4: ...'); accepted only for items of at most two printed pages
NUM_ABSTRACT = re.compile(r'^\s*(?:[A-Z]{1,4}[- ]?)?\d{1,5}[A-Z]?\s*:\s*\S')
# trial registry records (ClinicalTrials.gov DOIs): a registration, not a report
REGISTRY_DOI = re.compile(r'^10\.31525/')
SUPP_TITLE = re.compile(r'^\s*(additional file|supplementary (file|material|data|information|table|figure)|supplemental (file|material|data))\b', re.I)
PREPRINT_DOI = re.compile(r'^10\.(21203|1101|48550|2139|20944|36227|31219|22541|31234|31224|26434|32942)/')

recs, by_doi, by_pmid, by_title = [], {}, {}, {}
identified = {}
for src in SOURCES:
    items = json.load(open(f'{RAW}/{src}_records.json'))['items']
    identified[src] = len(items)
    for it in items:
        doi = norm_doi(it.get('doi')); pmid = str(it.get('pmid') or ''); t = norm_title(it.get('title'))
        hit = (by_doi.get(doi) if doi else None) or (by_pmid.get(pmid) if pmid else None) or \
              (by_title.get(t) if len(t) > 25 else None)
        if hit is None:
            hit = {'uid': doi or (f'pmid:{pmid}' if pmid else it.get('oa_id') or it.get('epmc_id')),
                   'doi': doi, 'pmid': pmid, 'pmcid': it.get('pmcid', ''), 'title': it.get('title', ''),
                   'year': it.get('year', ''), 'journal': it.get('journal', ''), 'sources': [], 'labels': [],
                   'retracted': False, 'has_abstract': False, 'n_items': 0, 'n_version_items': 0, 'dois': []}
            recs.append(hit)
        hit['sources'].append(src)
        if doi and doi not in hit['dois']: hit['dois'].append(doi)
        before = len(hit['labels'])
        for k in ('doi', 'pmid', 'pmcid', 'title', 'year', 'journal'):
            if not hit.get(k) and it.get(k):
                hit[k] = norm_doi(it[k]) if k == 'doi' else it[k]
        hit['has_abstract'] |= bool((it.get('abstract') or '').strip())
        if src == 'pubmed':
            hit['labels'] += [f'PubMed:{p}' for p in it.get('pub_types', []) if p.lower() in PUBMED_EXCL]
        elif src == 'europepmc':
            hit['labels'] += [f'EuropePMC:{p}' for p in it.get('pub_types', []) if str(p).lower() in EPMC_EXCL]
            if it.get('source') == 'PPR':
                hit['labels'].append('EuropePMC:preprint server')
        else:
            if it.get('type') in OA_EXCL:
                hit['labels'].append(f"OpenAlex:{it['type']}")
            hit['retracted'] |= bool(it.get('is_retracted'))
        new = hit['labels'][before:]
        if PREPRINT_DOI.match(doi or ''):
            new.append('DOI prefix:preprint server'); hit['labels'].append('DOI prefix:preprint server')
        hit['n_items'] += 1
        hit['n_version_items'] += any(l.split(':', 1)[1].lower() in VERSION for l in new)
        for k, idx in ((hit['doi'], by_doi), (hit['pmid'], by_pmid)):
            if k: idx.setdefault(k, hit)
        tt = norm_title(hit['title'])
        if len(tt) > 25: by_title.setdefault(tt, hit)

# document types stated by the publisher (collected while abstracts were completed; publisher_doc_types.py)
PUB = json.load(open(f'{RAW}/publisher_doc_types.json')) if os.path.exists(f'{RAW}/publisher_doc_types.json') else {}
# meeting-abstract pagination in Crossref: pages numbered with an 'A' (e.g. 913A, A360) mark abstracts printed in
# journal supplements (CHEST, AJRCCM and others); crossref_pages.py
CRP = json.load(open(f'{RAW}/crossref_pages.json')) if os.path.exists(f'{RAW}/crossref_pages.json') else {}
APAGE = re.compile(r'^(A\d+|\d+A)(\s*-\s*(A\d+|\d+A))?$', re.I)


def page_span(p):
    # number of printed pages from a Crossref page field such as '913A', 'A19-A21' or '81S-92S'; None if unknown
    p = (p or '').strip()
    m = re.match(r'^[A-Za-z]*(\d+)[A-Za-z]*\s*[-\u2013]\s*[A-Za-z]*(\d+)[A-Za-z]*$', p)
    if m:
        a, b = m.group(1), m.group(2)
        if int(b) < int(a) and len(b) < len(a):
            b = a[:len(a) - len(b)] + b
        return int(b) - int(a) + 1 if int(b) >= int(a) else None
    return 1 if re.match(r'^[A-Za-z]*\d+[A-Za-z]*$', p) else None


# an abstract-only label is accepted only for items of at most two printed pages (a meeting abstract); longer items
# go to screening
for r in recs:
    span = page_span(CRP.get(r['doi'])) if r['doi'] else None
    short = span is None or span <= 2
    if r['doi'] and short and APAGE.match((CRP.get(r['doi']) or '').strip()):
        r['labels'].append('Crossref:abstract pagination')
    if short and NUM_ABSTRACT.match(r['title'] or ''):
        r['labels'].append('Title:numbered meeting abstract')
    v = PUB.get(r['uid'])
    if v and v.get('label') and (v['label'] != 'abstract only' or short):
        r['labels'].append(f"Publisher:{v['label']}")
# records whose existence as a published report could not be verified: OpenAlex-only, no DOI or PMID, and the
# title found in no bibliographic source or web search (manual_sources/unverifiable_records.json)
UNVER = json.load(open('manual_sources/unverifiable_records.json')) if os.path.exists('manual_sources/unverifiable_records.json') else {}
for r in recs:
    if r['uid'] in UNVER:
        r['labels'].append('Verification:record not found')
for r in recs:
    if REGISTRY_DOI.match(r['doi'] or ''):
        r['labels'].append('Registry:trial registration')
for r in recs:
    if REPO_DOI.match(r['doi'] or '') or SUPP_TITLE.match(r['title'] or ''):
        r['labels'].append('Repository:data or supplementary file')
for r in recs:
    # a peer-reviewed version was merged in: drop version labels of the databases (a type stated by the publisher or
    # seen on the document itself is kept)
    if r['n_version_items'] < r['n_items']:
        r['labels'] = [l for l in r['labels'] if l.startswith('Publisher:') or l.split(':', 1)[1].lower() not in VERSION]
    if r['retracted']:
        r['labels'].append('OpenAlex:retracted')
    final = [d for d in r['dois'] if not PREPRINT_DOI.match(d)]   # identify a merged record by its published DOI
    if final and PREPRINT_DOI.match(r['doi'] or ''):
        r['doi'] = final[0]
        r['uid'] = final[0]
    r['other_dois'] = ';'.join(d for d in r['dois'] if d != r['doi'])
    r['labels'] = sorted(set(r['labels']))
    r['pubtype_excluded'] = bool(r['labels'])

# a merged record re-identified by its published DOI can coincide with a record that already carried that DOI;
# such pairs are the same work and are merged here
seen = {}
for r in recs:
    if r['uid'] in seen:
        t = seen[r['uid']]
        t['sources'] += r['sources']; t['labels'] = sorted(set(t['labels']) | set(r['labels']))
        t['pubtype_excluded'] = bool(t['labels']); t['has_abstract'] |= r['has_abstract']
        r['_drop'] = True
    else:
        seen[r['uid']] = r
recs = [r for r in recs if not r.get('_drop')]
df = pd.DataFrame(recs)
df['sources'] = df.sources.apply(lambda s: ';'.join(sorted(set(s))))
df['labels'] = df.labels.apply(';'.join)
df.drop(columns=['retracted', 'dois']).to_csv(f'{RAW}/records_after_rules.csv', index=False)
kept = df[~df.pubtype_excluded]
lab = collections.Counter(l.split(':', 1)[1].lower() for ls in df[df.pubtype_excluded].labels for l in ls.split(';'))
counts = {'identified': identified, 'identified_total': sum(identified.values()),
          'after_dedup': len(df), 'duplicates_removed': sum(identified.values()) - len(df),
          'excluded_publication_type': int(df.pubtype_excluded.sum()), 'label_counts': dict(lab.most_common()),
          'remaining_for_title_abstract': len(kept), 'remaining_without_abstract': int((~kept.has_abstract).sum())}
json.dump(counts, open(f'{RAW}/stage_counts.json', 'w'), indent=1)
print(json.dumps(counts, indent=1))
