"""Download every record returned by the final search expression (query_v6) and check completeness.
Usage: python download_v5.py pubmed|europepmc|openalex
Pages are cached under raw_v6/<db>/ (an interrupted run resumes). Output: raw_v6/<db>_records.json with the
query, the database's own count, the number of unique records received and any IDs that could not be fetched."""
import json, os, sys, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
sys.path.insert(0, '/data2/project/ahnbi_c2/paper_EHR_survival_review/tools')
import common
from common import openalex_get, MAILTO, UA
import query_v6 as Q

DB = sys.argv[1]
OUT = f'raw_v6/{DB}'
os.makedirs(OUT, exist_ok=True)
LOG = open('raw_v6/download_log.txt', 'a')


def log(msg):
    line = f'{time.strftime("%Y-%m-%d %H:%M:%S %Z")} {DB} {msg}'
    print(line, flush=True)
    LOG.write(line + '\n'); LOG.flush()


def cached(name, fetch):
    path = f'{OUT}/{name}'
    if os.path.exists(path):
        return open(path, 'rb').read()
    data = fetch()
    open(path + '.tmp', 'wb').write(data)
    os.replace(path + '.tmp', path)
    return data


def http(url, data=None, headers=None, tries=8):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={'User-Agent': UA, **(headers or {})})
            return urllib.request.urlopen(req, timeout=120).read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(min(300, 15 * (i + 1)))


def pubmed():
    q = Q.pubmed()
    eu = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
    post = lambda p, d: json.loads(http(eu + p, data=urllib.parse.urlencode(d).encode()))
    total = int(post('esearch.fcgi', {'db': 'pubmed', 'retmode': 'json', 'retmax': 0, 'term': q})['esearchresult']['count'])
    log(f'query count {total}')
    pmids = []
    for y0, y1 in [(1800, 2014)] + [(y, y) for y in range(2015, 2028)]:   # esearch returns at most 9,999 ids
        r = post('esearch.fcgi', {'db': 'pubmed', 'retmode': 'json', 'retmax': 9999,
                                  'term': f'({q}) AND ("{y0}"[dp] : "{y1}"[dp])'})['esearchresult']
        assert int(r['count']) < 9999, (y0, y1, r['count'])
        pmids += r['idlist']
        time.sleep(0.4)
    pmids = sorted(set(pmids), key=int)
    log(f'pmids {len(pmids)} (query count {total})')
    recs = []
    for i in range(0, len(pmids), 200):
        chunk = pmids[i:i + 200]
        xml = cached(f'efetch_{i:06d}.xml', lambda: http(eu + 'efetch.fcgi', data=urllib.parse.urlencode(
            {'db': 'pubmed', 'retmode': 'xml', 'id': ','.join(chunk)}).encode()))
        for a in ET.fromstring(xml).findall('PubmedArticle'):
            mc = a.find('MedlineCitation'); art = mc.find('Article')
            ids = {x.get('IdType'): x.text for x in a.findall('PubmedData/ArticleIdList/ArticleId')}  # the article's own ids
            recs.append({
                'pmid': mc.findtext('PMID'), 'doi': (ids.get('doi') or '').lower(), 'pmcid': ids.get('pmc', ''),
                'title': ''.join(art.find('ArticleTitle').itertext()) if art.find('ArticleTitle') is not None else '',
                'abstract': ' '.join(''.join(t.itertext()) for t in art.findall('Abstract/AbstractText')),
                'journal': art.findtext('Journal/Title') or '',
                'year': art.findtext('Journal/JournalIssue/PubDate/Year') or (art.findtext('Journal/JournalIssue/PubDate/MedlineDate') or '')[:4],
                'pub_types': [p.text for p in art.findall('PublicationTypeList/PublicationType')],
                'keywords': [''.join(k.itertext()) for k in mc.findall('KeywordList/Keyword')],
                'mesh': [m.findtext('DescriptorName') for m in mc.findall('MeshHeadingList/MeshHeading')],
            })
        time.sleep(0.4)
    missing = sorted(set(pmids) - {r['pmid'] for r in recs}, key=int)
    return {'query': q, 'query_count': total, 'ids_listed': len(pmids), 'not_fetched': missing}, recs


def europepmc():
    q = Q.epmc()
    base = 'https://www.ebi.ac.uk/europepmc/webservices/rest/searchPOST'
    cursor, page, recs, total = '*', 0, [], None
    while True:
        raw = cached(f'page_{page:05d}.json', lambda: http(base, data=urllib.parse.urlencode(
            {'query': q, 'format': 'json', 'resultType': 'core', 'pageSize': 1000, 'cursorMark': cursor}).encode(),
            headers={'Content-Type': 'application/x-www-form-urlencoded'}))
        j = json.loads(raw)
        total = total or int(j['hitCount'])
        for r in j['resultList']['result']:
            recs.append({
                'epmc_id': f"{r.get('source')}:{r.get('id')}", 'pmid': r.get('pmid', ''), 'pmcid': r.get('pmcid', ''),
                'doi': (r.get('doi') or '').lower(), 'title': r.get('title', ''), 'abstract': r.get('abstractText', '') or '',
                'journal': ((r.get('journalInfo') or {}).get('journal') or {}).get('title', ''),
                'year': r.get('pubYear', ''), 'source': r.get('source'),
                'pub_types': (r.get('pubTypeList') or {}).get('pubType', []),
                'keywords': (r.get('keywordList') or {}).get('keyword', []),
                'mesh': [m.get('descriptorName') for m in (r.get('meshHeadingList') or {}).get('meshHeading', [])],
            })
        nxt = j.get('nextCursorMark'); page += 1
        if page % 5 == 0:
            log(f'page {page} records {len(recs)} / {total}')
        if not j['resultList']['result'] or not nxt or nxt == cursor:
            break
        cursor = nxt
    uniq = {r['epmc_id']: r for r in recs}
    return {'query': q, 'query_count': total, 'received': len(recs)}, list(uniq.values())


def oa_get(url, tries=6):
    # network errors (e.g. IncompleteRead) are retried; quota errors are handled by openalex_get
    for i in range(tries):
        try:
            return openalex_get(url)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(20 * (i + 1))


def openalex():
    sel = 'id,doi,ids,title,publication_year,type,primary_location,abstract_inverted_index,is_retracted'
    flt = lambda fs: ','.join(k + ':' + urllib.parse.quote('(' + ' OR '.join(t) + ')') for k, t in fs)
    count = lambda f: oa_get(f'https://api.openalex.org/works?per-page=1&filter={f}&mailto={MAILTO}')['meta']['count']
    works, meta = {}, {}
    for name, fs in Q.openalex_queries().items():
        f = flt(fs)
        meta[name] = {'filter': f, 'count': count(f), 'by_year': {}}
        log(f'search {name} count {meta[name]["count"]}')
        for y in ['<1990'] + [str(x) for x in range(1990, 2028)]:
            fy = f + ',publication_year:' + urllib.parse.quote(y)
            for attempt in range(3):
                n = count(fy); got = {}
                if n == 0:
                    break
                cursor, page = '*', 0
                while cursor:
                    url = f'https://api.openalex.org/works?filter={fy}&per-page=200&select={sel}&cursor={urllib.parse.quote(cursor)}&mailto={MAILTO}'
                    key = f'{name}_{y.replace("<", "lt")}_try{attempt}_p{page:04d}.json'
                    j = json.loads(cached(key, lambda: json.dumps(oa_get(url)).encode()))
                    for w in j['results']:
                        got[w['id']] = w
                    cursor = j['meta'].get('next_cursor') if j['results'] else None
                    page += 1
                if len(got) == n:
                    break
                log(f'search {name} year {y}: received {len(got)} of {n}, retry {attempt + 1}')
            meta[name]['by_year'][y] = {'count': n, 'received': len(got)}
            works.update(got)
        rec = sum(v['received'] for v in meta[name]['by_year'].values())
        log(f'search {name}: received {rec} of {meta[name]["count"]}')
    recs = []
    for w in works.values():
        inv = w.get('abstract_inverted_index') or {}
        src = ((w.get('primary_location') or {}).get('source') or {})
        recs.append({
            'oa_id': w['id'].split('/')[-1], 'doi': (w.get('doi') or '').replace('https://doi.org/', '').lower(),
            'pmid': ((w.get('ids') or {}).get('pmid') or '').split('/')[-1],
            'pmcid': ((w.get('ids') or {}).get('pmcid') or '').split('/')[-1],
            'title': w.get('title') or '', 'year': w.get('publication_year'),
            'abstract': ' '.join(x for _, x in sorted((p, x) for x, ps in inv.items() for p in ps)),
            'journal': src.get('display_name') or '', 'source_type': src.get('type') or '',
            'type': w.get('type'), 'is_retracted': w.get('is_retracted'),
        })
    return {'searches': meta, 'query_count_union': len(recs)}, recs


start = time.strftime('%Y-%m-%d %H:%M:%S %Z')
info, recs = {'pubmed': pubmed, 'europepmc': europepmc, 'openalex': openalex}[DB]()
json.dump({'database': DB, **info, 'records': len(recs), 'started': start,
           'finished': time.strftime('%Y-%m-%d %H:%M:%S %Z'), 'items': recs},
          open(f'raw_v6/{DB}_records.json', 'w'), ensure_ascii=False)
log(f'done: {len(recs)} unique records; ' + json.dumps({k: v for k, v in info.items() if k in ('query_count', 'ids_listed', 'received')}) +
    (f"; not fetched {len(info['not_fetched'])}" if 'not_fetched' in info else ''))
