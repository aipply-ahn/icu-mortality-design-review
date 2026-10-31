"""A9 search re-run (prompt 85).

Re-executes the stored search strategies and deduplicates against the existing
registry. Writes ONLY under results/derived/prompt85_review/search_rerun/.

Phases (run in order):
  python3 tools/search_rerun_prompt85.py search   # API calls, raw responses, parsed records
  python3 tools/search_rerun_prompt85.py dedup    # dedup vs registry, new_records.csv
  python3 tools/search_rerun_prompt85.py report   # prescreen + summary + logs (reads
                                                  # search_rerun/prescreen_decisions.json)

Approach for update searches: FULL retrieval of the current result ID sets
(no date filter), identical query strings/fields to the 2026-09-12 run
(tools/census_epmc.py, census_pubmed.py, census_openalex.py, common.INDEX_TERMS).
"""
import csv, datetime, glob, gzip, json, os, re, sys, time, unicodedata
import urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# read-only reuse of the original constants (query terms, OpenAlex key loader)
from common import INDEX_TERMS, OPENALEX_API_KEYS  # noqa: E402
import census_epmc  # noqa: E402  (DATA_TA, DATA_ANY, OUT_ANY, ML_ANY)
import census_pubmed  # noqa: E402  (TERM)
import census_openalex  # noqa: E402  (SELECT)

OUT = os.path.join(PROJ, "results", "derived", "prompt85_review", "search_rerun")
RAWDIR = os.path.join(OUT, "raw")
WORK = os.path.join(OUT, "work")
LOG = os.path.join(OUT, "search_log.jsonl")
UA = "icu-ehr-survival-review/0.1 (A9 search re-run prompt85)"
KST = datetime.timezone(datetime.timedelta(hours=9))

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
OPENALEX = "https://api.openalex.org/works"

SUPP_QUERY_FILE = os.path.join(PROJ, "search", "supplementary_20260914", "pubmed_query.txt")
SUPP_XML = os.path.join(PROJ, "search", "supplementary_20260914", "pubmed_temporal_mortality.xml")
CORPUS = os.path.join(PROJ, "results", "derived", "corpus.json")
INCLUDED = os.path.join(PROJ, "results", "derived", "prompt84_review", "included_reports.json")
RECON = os.path.join(PROJ, "results", "derived", "prompt84_review", "search_reconciliation.json")
RECON_COUNTS = os.path.join(PROJ, "results", "derived", "prompt84_review", "search_reconciliation_counts.json")


def utcnow():
    return datetime.datetime.now(datetime.timezone.utc)


def iso(dt):
    return dt.isoformat(timespec="seconds")


_req_counter = [0]


def _next_idx():
    existing = glob.glob(os.path.join(RAWDIR, "*.gz"))
    _req_counter[0] = max(_req_counter[0], len(existing)) + 1
    return _req_counter[0]


def request(source, endpoint, params, label, parse="json", headers=None, delay=0.4,
            tries=6, count_fn=None, nrec_fn=None):
    """GET with retry/backoff; every attempt is logged; raw body saved gzip."""
    url = endpoint + "?" + urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
    h = {"User-Agent": UA}
    if headers:
        h.update(headers)
    last_err = None
    for attempt in range(1, tries + 1):
        ts = utcnow()
        entry = {"utc": iso(ts), "kst": iso(ts.astimezone(KST)), "source": source, "label": label,
                 "endpoint": endpoint, "params": params, "url": url, "attempt": attempt}
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=180) as resp:
                body = resp.read()
                status = resp.status
            idx = _next_idx()
            rawname = f"{idx:05d}_{re.sub(r'[^A-Za-z0-9]+', '_', label)[:60]}.{ 'json' if parse == 'json' else 'xml'}.gz"
            with gzip.open(os.path.join(RAWDIR, rawname), "wb") as fh:
                fh.write(body)
            data = json.loads(body) if parse == "json" else body
            entry.update({"http_status": status, "ok": True, "raw_file": f"raw/{rawname}",
                          "reported_hit_count": count_fn(data) if count_fn else None,
                          "records_retrieved": nrec_fn(data) if nrec_fn else None})
            with open(LOG, "a") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
            time.sleep(delay)
            return data
        except urllib.error.HTTPError as exc:
            try:
                txt = exc.read().decode("utf-8", "replace")[:2000]
            except Exception:
                txt = ""
            last_err = exc
            entry.update({"http_status": exc.code, "ok": False, "error": f"HTTPError {exc.code} {exc.reason}",
                          "error_body": txt})
            code = exc.code
        except Exception as exc:  # network / parse errors
            last_err = exc
            entry.update({"http_status": None, "ok": False, "error": f"{type(exc).__name__}: {exc}"})
            code = None
        with open(LOG, "a") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        wait = min(120, 5 * 2 ** (attempt - 1)) if code in (429, 500, 502, 503, 504) else 3 * attempt
        time.sleep(wait)
    raise RuntimeError(f"{label}: failed after {tries} attempts: {last_err}")


# ---------------------------------------------------------------- normalisers
def norm_doi(v):
    if not v:
        return None
    v = v.strip().lower()
    v = re.sub(r"^(https?://)?(dx\.)?doi\.org/", "", v)
    v = re.sub(r"^doi:\s*", "", v)
    return v or None


def norm_title(v):
    v = re.sub(r"<[^>]+>", " ", v or "")
    v = unicodedata.normalize("NFKD", v).encode("ascii", "ignore").decode().lower()
    v = re.sub(r"[^a-z0-9]", "", v)
    return v or None


def strip_html(v):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", v or "")).strip()


# ---------------------------------------------------------------- PubMed
def pubmed_esearch_all(term, label, extra=None):
    """esearch with retmax 9999 via history paging (retstart) to get all PMIDs."""
    params = {"db": "pubmed", "term": term, "retmode": "json", "retmax": "0", "usehistory": "y"}
    if extra:
        params.update(extra)
    r = request("PubMed", EUTILS + "/esearch.fcgi", params, label + "_count",
                count_fn=lambda d: int(d["esearchresult"]["count"]), nrec_fn=lambda d: 0)
    er = r["esearchresult"]
    count = int(er["count"])
    ids = []
    if count <= 9999:
        p2 = dict(params, retmax="9999")
        p2.pop("usehistory")
        r2 = request("PubMed", EUTILS + "/esearch.fcgi", p2, label + "_ids",
                     count_fn=lambda d: int(d["esearchresult"]["count"]),
                     nrec_fn=lambda d: len(d["esearchresult"]["idlist"]))
        ids = r2["esearchresult"]["idlist"]
    else:
        # esearch caps at 9999 retrievable UIDs; slice by publication-date years (full coverage)
        for y0, y1 in [("1800", "2015"), ("2016", "2019"), ("2020", "2021"), ("2022", "2022"),
                       ("2023", "2023"), ("2024", "2024"), ("2025", "2025"), ("2026", "3000")]:
            p3 = dict(params, retmax="9999", datetype="pdat", mindate=y0, maxdate=y1)
            p3.pop("usehistory")
            r3 = request("PubMed", EUTILS + "/esearch.fcgi", p3, f"{label}_ids_{y0}_{y1}",
                         count_fn=lambda d: int(d["esearchresult"]["count"]),
                         nrec_fn=lambda d: len(d["esearchresult"]["idlist"]))
            ids.extend(r3["esearchresult"]["idlist"])
        ids = list(dict.fromkeys(ids))
    return count, ids, er.get("querytranslation")


def pubmed_efetch(pmids, label):
    out = []
    for start in range(0, len(pmids), 200):
        chunk = pmids[start:start + 200]
        body = request("PubMed", EUTILS + "/efetch.fcgi",
                       {"db": "pubmed", "id": ",".join(chunk), "retmode": "xml"},
                       f"{label}_efetch_{start}", parse="xml",
                       nrec_fn=lambda b: b.count(b"<PubmedArticle>") + b.count(b"<PubmedBookArticle>"))
        out.extend(parse_pubmed_xml(body))
    return out


def parse_pubmed_xml(body):
    root = ET.fromstring(body)
    recs = []
    for art in list(root):
        if art.tag == "PubmedArticle":
            mc = art.find("MedlineCitation")
            node = mc.find("Article")
            pmid = mc.findtext("PMID")
            tnode = node.find("ArticleTitle")
            title = "".join(tnode.itertext()) if tnode is not None else None
            abstract = " ".join("".join(x.itertext()) for x in node.findall(".//Abstract/AbstractText")) or None
            year = node.findtext(".//Journal/JournalIssue/PubDate/Year") or node.findtext(".//ArticleDate/Year")
            if not year:
                md = node.findtext(".//Journal/JournalIssue/PubDate/MedlineDate") or ""
                m = re.search(r"(\d{4})", md)
                year = m.group(1) if m else None
            journal = node.findtext(".//Journal/Title")
            ptypes = [x.text for x in node.findall(".//PublicationType") if x.text]
            doi = None
            for x in art.findall("PubmedData/ArticleIdList/ArticleId"):
                if x.get("IdType") == "doi":
                    doi = x.text
            if not doi:
                for x in node.findall("ELocationID"):
                    if x.get("EIdType") == "doi":
                        doi = x.text
            edat = None
            for d in art.findall("PubmedData/History/PubMedPubDate"):
                if d.get("PubStatus") == "entrez":
                    edat = f"{d.findtext('Year')}-{int(d.findtext('Month')):02d}-{int(d.findtext('Day')):02d}"
        elif art.tag == "PubmedBookArticle":
            bd = art.find("BookDocument")
            pmid = bd.findtext("PMID")
            tnode = bd.find("ArticleTitle") if bd.find("ArticleTitle") is not None else bd.find(".//BookTitle")
            title = "".join(tnode.itertext()) if tnode is not None else None
            abstract = " ".join("".join(x.itertext()) for x in bd.findall(".//Abstract/AbstractText")) or None
            year = bd.findtext(".//Book/PubDate/Year")
            journal = bd.findtext(".//Book/BookTitle")
            ptypes = [x.text for x in bd.findall(".//PublicationType") if x.text] or ["Book"]
            doi, edat = None, None
            for x in bd.findall(".//ArticleIdList/ArticleId"):
                if x.get("IdType") == "doi":
                    doi = x.text
        else:
            continue
        recs.append({"pmid": pmid, "doi": norm_doi(doi), "title": strip_html(title), "abstract": strip_html(abstract),
                     "year": int(year) if year and str(year).isdigit() else None, "journal": journal,
                     "pub_type": ptypes, "entry_date": edat, "native_id": f"PMID:{pmid}"})
    return recs


# ---------------------------------------------------------------- Europe PMC
def epmc_all(query, label):
    rows, cursor, total, page = [], "*", None, 0
    while True:
        params = {"query": query, "format": "json", "pageSize": "1000", "resultType": "core", "cursorMark": cursor}
        r = request("Europe PMC", EPMC, params, f"{label}_p{page}", delay=0.5,
                    count_fn=lambda d: d.get("hitCount"),
                    nrec_fn=lambda d: len(d.get("resultList", {}).get("result", [])))
        total = r["hitCount"] if total is None else total
        batch = r.get("resultList", {}).get("result", [])
        if not batch:
            break
        rows.extend(epmc_slim(v) for v in batch)
        print(f"  {label} {len(rows)}/{total}", flush=True)
        nxt = r.get("nextCursorMark")
        if not nxt or nxt == cursor:
            break
        cursor, page = nxt, page + 1
    return total, rows


def epmc_slim(v):
    yr = v.get("pubYear")
    return {"native_id": f"EPMC:{v.get('source')}:{v.get('id')}", "epmc_id": v.get("id"), "epmc_source": v.get("source"),
            "pmid": v.get("pmid"), "doi": norm_doi(v.get("doi")), "title": strip_html(v.get("title")),
            "abstract": strip_html(v.get("abstractText")), "year": int(yr) if str(yr or "").isdigit() else None,
            "journal": (v.get("journalInfo") or {}).get("journal", {}).get("title") or v.get("bookOrReportDetails", {}).get("publisher"),
            "pub_type": list((v.get("pubTypeList") or {}).get("pubType", [])),
            "entry_date": v.get("firstIndexDate"), "first_pub_date": v.get("firstPublicationDate")}


# ---------------------------------------------------------------- OpenAlex
def invtext(inv):
    pos = {}
    for w, idxs in (inv or {}).items():
        for i in idxs:
            pos[i] = w
    return " ".join(pos[x] for x in sorted(pos)) or None


def openalex_term(term):
    items, cursor, total, page = [], "*", None, 0
    headers = {"Authorization": f"Bearer {OPENALEX_API_KEYS[0]}"} if OPENALEX_API_KEYS else None
    select = census_openalex.SELECT + ",created_date"
    while True:
        params = {"filter": 'title_and_abstract.search:"' + term + '"', "per-page": "200",
                  "cursor": cursor, "select": select}
        r = request("OpenAlex", OPENALEX, params, f"OA_{term}_p{page}", headers=headers, delay=0.3,
                    count_fn=lambda d: d["meta"]["count"], nrec_fn=lambda d: len(d.get("results", [])))
        total = r["meta"]["count"] if total is None else total
        batch = r.get("results", [])
        if not batch:
            break
        items.extend(oa_slim(v) for v in batch)
        cursor, page = r["meta"].get("next_cursor"), page + 1
        if not cursor:
            break
    print(f"  OA {term}: {len(items)}/{total}", flush=True)
    return total, items


def oa_slim(v):
    ids, prim = v.get("ids") or {}, v.get("primary_location") or {}
    return {"native_id": v.get("id"), "oa_id": v.get("id"), "doi": norm_doi(v.get("doi")),
            "pmid": (ids.get("pmid") or "").rsplit("/", 1)[-1] or None, "title": strip_html(v.get("display_name")),
            "abstract": strip_html(invtext(v.get("abstract_inverted_index"))), "year": v.get("publication_year"),
            "journal": (prim.get("source") or {}).get("display_name"), "pub_type": [v.get("type")] if v.get("type") else [],
            "entry_date": v.get("created_date")}


# ================================================================= phase: search
def phase_search():
    os.makedirs(RAWDIR, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    meta = {"search_start_utc": iso(utcnow())}
    meta["search_start_kst"] = iso(utcnow().astimezone(KST))
    res = {}

    # (a) supplementary PubMed query
    stored = open(SUPP_QUERY_FILE).read().strip()
    suffix = " AND (1900:2019[dp])"
    assert stored.endswith(suffix), "stored query does not end with expected date clause"
    no_limit = stored[: -len(suffix)]
    c_lim, _, qt_lim = pubmed_esearch_all(stored, "PM_supp_WITH_stored_limit")
    res["supp_with_limit"] = {"query": stored, "count": c_lim, "querytranslation": qt_lim}
    c, ids, qt = pubmed_esearch_all(no_limit, "PM_supp_NO_limit")
    res["supp_no_limit"] = {"query": no_limit, "count": c, "pmids": ids, "querytranslation": qt}

    # (b) PubMed initial query (exact TERM of census_pubmed.py)
    c, ids, qt = pubmed_esearch_all(census_pubmed.TERM, "PM_initial")
    res["pubmed_initial"] = {"query": census_pubmed.TERM, "count": c, "pmids": ids, "querytranslation": qt}
    json.dump(res, open(os.path.join(WORK, "pubmed_ids.json"), "w"))

    # Europe PMC A and B (exact strings of census_epmc.py)
    qa = census_epmc.DATA_TA
    qb = f"{census_epmc.DATA_ANY} AND {census_epmc.OUT_ANY} AND {census_epmc.ML_ANY}"
    recon = json.load(open(RECON))["per_database"]["Europe PMC"]["queries"]
    assert qa == recon["A"] and qb == recon["B"], "EPMC query differs from stored strategy"
    assert census_pubmed.TERM == json.load(open(RECON))["per_database"]["PubMed initial"]["query"]
    for lab, qq in (("EPMC_A", qa), ("EPMC_B", qb)):
        tot, rows = epmc_all(qq, lab)
        json.dump({"query": qq, "hits": tot, "rows": rows}, open(os.path.join(WORK, f"{lab}.json"), "w"))

    # OpenAlex 16 phrase searches
    oa = {"terms": []}
    allrows = {}
    for term in INDEX_TERMS:
        tot, items = openalex_term(term)
        new = 0
        for it in items:
            if it["oa_id"] in allrows:
                allrows[it["oa_id"]]["hit_terms"].append(term)
            else:
                it["hit_terms"] = [term]
                allrows[it["oa_id"]] = it
                new += 1
        oa["terms"].append({"term": term, "filter": 'title_and_abstract.search:"' + term + '"',
                            "hits": tot, "retrieved": len(items), "new_unique": new})
    oa["rows"] = list(allrows.values())
    json.dump(oa, open(os.path.join(WORK, "OpenAlex.json"), "w"))
    meta["search_end_utc"] = iso(utcnow())
    meta["search_end_kst"] = iso(utcnow().astimezone(KST))
    json.dump(meta, open(os.path.join(WORK, "search_meta.json"), "w"), indent=1)


# ================================================================= phase: dedup
def load_existing():
    corpus = json.load(open(CORPUS))["records"]
    keys = {"pmid": {}, "doi": {}, "title": {}}

    def add(kind, val, tag):
        if val:
            keys[kind].setdefault(val, set()).add(tag)

    for r in corpus:
        add("pmid", str(r["pmid"]) if r.get("pmid") else None, "registry")
        add("doi", norm_doi(r.get("doi")), "registry")
        add("title", norm_title(r.get("title")), "registry")
    supp = parse_pubmed_xml(open(SUPP_XML, "rb").read())
    for r in supp:
        add("pmid", r["pmid"], "supplement_xml")
        add("doi", r["doi"], "supplement_xml")
        add("title", norm_title(r["title"]), "supplement_xml")
    inc = json.load(open(INCLUDED))["reports"]
    for r in inc:
        add("pmid", str(r["pmid"]) if r.get("pmid") else None, "included")
        add("doi", norm_doi(r.get("doi")), "included")
        add("title", norm_title(r.get("title")), "included")
    # native IDs from the 2026-09-12 raw result sets (secondary provenance keys only)
    native = set()
    e = json.load(open(os.path.join(PROJ, "results", "raw", "epmc_20260912.json")))
    native |= {f"EPMC:{x.get('source')}:{x.get('epmc_id')}" for x in e["records"]}
    o = json.load(open(os.path.join(PROJ, "results", "raw", "openalex_20260912.json")))
    native |= {x["oa_id"] for x in o["records"]}
    p = json.load(open(os.path.join(PROJ, "results", "raw", "pubmed_20260912.json")))
    native |= {f"PMID:{x}" for x in p["pmids"]}
    return keys, native, {"registry": len(corpus), "supplement_xml": len(supp), "included": len(inc)}


def match(rec, keys):
    hits = []
    for kind, val in (("pmid", str(rec["pmid"]) if rec.get("pmid") else None),
                      ("doi", norm_doi(rec.get("doi"))), ("title", norm_title(rec.get("title")))):
        if val and val in keys[kind]:
            hits.append((kind, sorted(keys[kind][val])))
    return hits


def phase_dedup():
    keys, native, sizes = load_existing()
    pm = json.load(open(os.path.join(WORK, "pubmed_ids.json")))
    per_source, newrecs = {}, {}

    def pubmed_source(name, ids):
        in_pmid = [x for x in ids if x in keys["pmid"]]
        rest = [x for x in ids if x not in keys["pmid"]]
        cache = os.path.join(WORK, f"{name}_efetch.json")
        if os.path.exists(cache):
            fetched = json.load(open(cache))
        else:
            fetched = pubmed_efetch(rest, name) if rest else []
            json.dump(fetched, open(cache, "w"))
        return in_pmid, rest, fetched

    sources = []
    for name, key in (("PubMed_supplementary_no_limit", "supp_no_limit"), ("PubMed_initial", "pubmed_initial")):
        ids = pm[key]["pmids"]
        in_pmid, rest, fetched = pubmed_source(name, ids)
        sources.append((name, pm[key]["count"], len(ids), [{"pmid": x, "native_id": f"PMID:{x}"} for x in in_pmid] + fetched,
                        {"efetch_requested": len(rest), "efetch_returned": len(fetched)}))
    for lab in ("EPMC_A", "EPMC_B"):
        d = json.load(open(os.path.join(WORK, f"{lab}.json")))
        uniq = {r["native_id"]: r for r in d["rows"]}
        sources.append((lab, d["hits"], len(d["rows"]), list(uniq.values()), {"unique_native_ids": len(uniq)}))
    oa = json.load(open(os.path.join(WORK, "OpenAlex.json")))
    sources.append(("OpenAlex", sum(t["hits"] for t in oa["terms"]), sum(t["retrieved"] for t in oa["terms"]),
                    oa["rows"], {"per_term": oa["terms"], "unique_native_ids": len(oa["rows"])}))

    for name, hits, retrieved, recs, extra in sources:
        n_in, n_new, by_kind, native_old_new = 0, 0, {"pmid": 0, "doi": 0, "title": 0}, 0
        for r in recs:
            m = match(r, keys)
            if m:
                n_in += 1
                by_kind[m[0][0]] += 1
                continue
            n_new += 1
            if r.get("native_id") in native:
                native_old_new += 1
            k = r["native_id"]
            r2 = dict(r)
            r2["sources"] = [name]
            r2["in_original_native_set"] = r.get("native_id") in native
            newrecs.setdefault(name, []).append(r2)
        per_source[name] = {"reported_hits": hits, "records_retrieved": retrieved, "unique_records": len(recs),
                            "already_in_existing_records": n_in, "matched_first_by": by_kind,
                            "new_not_in_existing": n_new,
                            "new_but_native_id_in_2026_09_12_raw_set": native_old_new, **extra}
    # cross-source dedup of new records
    merged, idx = [], {"pmid": {}, "doi": {}, "title": {}}
    for name in [s[0] for s in sources]:
        for r in newrecs.get(name, []):
            tgt = None
            for kind, val in (("pmid", r.get("pmid")), ("doi", norm_doi(r.get("doi"))), ("title", norm_title(r.get("title")))):
                if val and val in idx[kind]:
                    tgt = idx[kind][val]
                    break
            if tgt is None:
                tgt = {"ids": [], "sources": [], **{k: r.get(k) for k in ("pmid", "doi", "title", "abstract", "year", "journal", "pub_type", "entry_date")}}
                merged.append(tgt)
            tgt["ids"].append(r["native_id"])
            if name not in tgt["sources"]:
                tgt["sources"].append(name)
            for k in ("pmid", "doi", "title", "abstract", "year", "journal"):
                if not tgt.get(k) and r.get(k):
                    tgt[k] = r[k]
            tgt.setdefault("in_original_native_set", False)
            tgt["in_original_native_set"] = tgt["in_original_native_set"] or r.get("in_original_native_set", False)
            for kind, val in (("pmid", tgt.get("pmid")), ("doi", norm_doi(tgt.get("doi"))), ("title", norm_title(tgt.get("title")))):
                if val:
                    idx[kind][val] = tgt
    for i, r in enumerate(merged, 1):
        r["id"] = f"RR{i:04d}"
    json.dump({"per_source": per_source, "existing_sizes": sizes, "merged": merged},
              open(os.path.join(WORK, "dedup.json"), "w"), ensure_ascii=False)
    with open(os.path.join(OUT, "new_records.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "sources", "native_ids", "pmid", "doi", "title", "year", "journal", "pub_type",
                    "entry_or_created_date", "native_id_in_2026_09_12_raw_set", "abstract_600"])
        for r in merged:
            w.writerow([r["id"], ";".join(r["sources"]), ";".join(r["ids"]), r.get("pmid") or "", r.get("doi") or "",
                        r.get("title") or "", r.get("year") or "", r.get("journal") or "", ";".join(x for x in (r.get("pub_type") or []) if x),
                        r.get("entry_date") or "", r["in_original_native_set"], (r.get("abstract") or "")[:600]])
    print(json.dumps(per_source, indent=1, default=str)[:4000])
    print("overall new unique:", len(merged))


# ================================================================= phase: report
STATUS = "PROVISIONAL_AI_PRESCREEN; requires human screening; does not change the included set"


def phase_report():
    d = json.load(open(os.path.join(WORK, "dedup.json")))
    meta = json.load(open(os.path.join(WORK, "search_meta.json")))
    pm = json.load(open(os.path.join(WORK, "pubmed_ids.json")))
    dec = json.load(open(os.path.join(OUT, "prescreen_decisions.json")))
    merged = d["merged"]
    rule = dec["keyword_rule"]
    rows = []
    for r in merged:
        dd = dec["decisions"].get(r["id"])
        if dd is None:
            raise SystemExit(f"missing decision for {r['id']}")
        rows.append({"id": r["id"], "sources": ";".join(r["sources"]), "pmid": r.get("pmid") or "", "doi": r.get("doi") or "",
                     "title": r.get("title") or "", "year": r.get("year") or "", "journal": r.get("journal") or "",
                     "prescreen_step": dd["step"], "label": dd["label"], "reason": dd.get("reason", ""), "status": STATUS})
    with open(os.path.join(OUT, "ai_prescreen_provisional.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ["id"])
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(OUT, "screening_sheet_for_human.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "sources", "pmid", "doi", "title", "year", "journal", "abstract_600", "ai_provisional_label",
                    "ai_provisional_reason", "status", "reviewer1_decision", "reviewer1_reason",
                    "reviewer2_decision", "reviewer2_reason", "consensus"])
        byid = {r["id"]: r for r in merged}
        for row in rows:
            r = byid[row["id"]]
            w.writerow([row["id"], row["sources"], row["pmid"], row["doi"], row["title"], row["year"], row["journal"],
                        (r.get("abstract") or "")[:600], row["label"], row["reason"], STATUS, "", "", "", "", ""])
    tallies = {}
    for row in rows:
        tallies[row["label"]] = tallies.get(row["label"], 0) + 1

    # log parsing
    log = [json.loads(x) for x in open(LOG)]
    failures = [x for x in log if not x["ok"]]

    # prisma check
    recon = json.load(open(RECON))
    rc = json.load(open(RECON_COUNTS))
    alt = recon["deduplication"]["update_126"]
    prisma = {
        "as_executed": {"database_records_identified": rc["database_total"], "citation_records": rc["citation"],
                        "duplicates_removed": rc["duplicates"], "records_screened": rc["screened"],
                        "arithmetic": recon["deduplication"]["reported"] + "; " + recon["deduplication"]["screened"]},
        "full_deduplication": {"duplicates_removed": rc["full_registry_dedup_alternative"]["duplicates"],
                               "records_screened": rc["full_registry_dedup_alternative"]["screened"],
                               "further_overlap_recorded": rc["full_registry_dedup_alternative"]["further_overlap"],
                               "arithmetic_recorded": alt["registry_based_alternative"]},
        "verified_14610_20959": rc["full_registry_dedup_alternative"]["duplicates"] == 14610
                                  and rc["full_registry_dedup_alternative"]["screened"] == 20959
                                  and "14610" in alt["registry_based_alternative"] and "20959" in alt["registry_based_alternative"],
        "157_vs_158": ("Recorded registry overlap of the 587 supplement records = 283 (125 of the 126 'already screened' "
                       "+ 158 of the 461 'ABSENT'). 283 - 126 = 157 is the increment used in the recorded counts "
                       "(14322 + 283 + 5 = 14610; 35569 - 14610 = 20959). 158 = ABSENT records found in the registry; "
                       "the 1-record difference is PMID 18480235 (one of the 126 MATCH_TITLE records, not in corpus.json). "
                       "Recorded counts use 157 (i.e., total overlap 283)."),
        "arith_check": {"14322+283+5": 14322 + 283 + 5, "35569-14610": 35569 - 14610, "14453+157": 14453 + 157,
                        "21116-157": 21116 - 157},
        "sources": ["results/derived/prompt84_review/search_reconciliation.json:deduplication",
                    "results/derived/prompt84_review/search_reconciliation_counts.json:full_registry_dedup_alternative"],
    }
    xml_pmids = {r["pmid"] for r in parse_pubmed_xml(open(SUPP_XML, "rb").read())}
    rerun_pmids = set(pm["supp_no_limit"]["pmids"])
    supp_drift = {"xml_pmids": len(xml_pmids), "rerun_pmids": len(rerun_pmids),
                  "in_both": len(xml_pmids & rerun_pmids),
                  "in_xml_not_in_rerun": sorted(xml_pmids - rerun_pmids),
                  "in_rerun_not_in_xml": sorted(rerun_pmids - xml_pmids)}
    native_flag = [{"id": r["id"], "native_ids": r["ids"], "pmid": r.get("pmid"), "title": r.get("title")}
                   for r in merged if r["in_original_native_set"]]
    endt = utcnow()
    summary = {
        "task": "A9 search re-run (prompt 85)",
        "status_note": STATUS,
        "execution": {**meta, "report_generated_utc": iso(endt), "report_generated_kst": iso(endt.astimezone(KST)),
                      "n_http_requests_logged": len(log), "n_failed_attempts": len(failures)},
        "update_approach": ("FULL retrieval of current result sets (no date filter) with the exact stored query strings "
                            "and fields: PubMed esearch (all PMIDs), Europe PMC cursor paging resultType=core pageSize=1000 "
                            "(layers A and B), OpenAlex 16 phrase filters title_and_abstract.search with cursor paging. "
                            "Dedup by PMID, normalised DOI, normalised title (lowercase alphanumerics only, exact) against "
                            "corpus.json (20,652), supplementary XML (587) and included_reports.json (183). "
                            "OpenAlex select adds created_date; mailto parameter omitted (API key header used as in common.py)."),
        "supplementary_pubmed": {
            "stored_query_with_limit": pm["supp_with_limit"]["query"],
            "count_with_stored_limit": pm["supp_with_limit"]["count"],
            "query_without_limit": pm["supp_no_limit"]["query"],
            "count_without_limit": pm["supp_no_limit"]["count"],
            "pmids_retrieved_without_limit": len(pm["supp_no_limit"]["pmids"]),
            "original_xml_records": d["existing_sizes"]["supplement_xml"],
        },
        "existing_record_sets": d["existing_sizes"],
        "per_source": d["per_source"],
        "overall_new_unique_after_cross_source_dedup": len(merged),
        "new_unique_by_source_combination": _combos(merged),
        "new_unique_whose_native_id_was_in_2026_09_12_raw_result_sets": {
            "n": len(native_flag),
            "note": ("Counted in the new-unique total because no PMID/DOI/normalised-title match exists in corpus.json, "
                     "the supplementary XML or included_reports.json, but their native IDs (PMID / EPMC id / OpenAlex W id) "
                     "appear in results/raw/{pubmed,epmc,openalex}_20260912.json, i.e. they were retrieved by the original "
                     "searches and are not newly published records."),
            "records": native_flag},
        "overall_new_unique_excluding_original_native_ids": len(merged) - len(native_flag),
        "supplementary_xml_vs_rerun_pmids": supp_drift,
        "provisional_prescreen": {"keyword_rule": rule, "tallies": tallies},
        "failures_verbatim": failures,
        "prisma_check": prisma,
    }
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1, ensure_ascii=False)
    write_md(log, summary)
    print(json.dumps({k: summary[k] for k in ("overall_new_unique_after_cross_source_dedup", "provisional_prescreen")}, indent=1))


def _combos(merged):
    c = {}
    for r in merged:
        k = "+".join(r["sources"])
        c[k] = c.get(k, 0) + 1
    return c


def write_md(log, s):
    L = ["# A9 search re-run (prompt 85) - search log", "",
         f"Execution (search phase): {s['execution']['search_start_utc']} to {s['execution']['search_end_utc']} UTC "
         f"({s['execution']['search_start_kst']} to {s['execution']['search_end_kst']} KST).", "",
         f"Update approach: {s['update_approach']}", "",
         "## Exact queries", ""]
    sp = s["supplementary_pubmed"]
    L += [f"- PubMed supplementary, stored (with limit): `{sp['stored_query_with_limit']}` -> count {sp['count_with_stored_limit']}",
          f"- PubMed supplementary, date clause stripped: `{sp['query_without_limit']}` -> count {sp['count_without_limit']}"]
    qs = {}
    for e in log:
        if e["ok"]:
            p = e["params"]
            qq = p.get("term") or p.get("query") or p.get("filter")
            if qq and e["source"] + qq not in qs:
                qs[e["source"] + qq] = (e["source"], qq)
    for src, qq in qs.values():
        L.append(f"- {src}: `{qq}`")
    L += ["", "## Per-source results", "",
          "| Source | Reported hits | Retrieved | Unique | Already in existing records | New (not in existing) |",
          "|---|---|---|---|---|---|"]
    for k, v in s["per_source"].items():
        L.append(f"| {k} | {v['reported_hits']} | {v['records_retrieved']} | {v['unique_records']} | "
                 f"{v['already_in_existing_records']} | {v['new_not_in_existing']} |")
    L += ["", f"Overall new unique after cross-source dedup: **{s['overall_new_unique_after_cross_source_dedup']}**", "",
          f"Provisional AI pre-screen tallies: {s['provisional_prescreen']['tallies']} ({STATUS})", "",
          "## Failures (verbatim)", ""]
    if s["failures_verbatim"]:
        for f in s["failures_verbatim"]:
            L.append(f"- {f['utc']} {f['source']} {f['label']} attempt {f['attempt']}: status {f['http_status']}; "
                     f"{f.get('error')}; body: `{(f.get('error_body') or '')[:300]}`")
    else:
        L.append("None (no failed HTTP attempt).")
    L += ["", "## Request log", "", "| # | UTC | Source | Label | Endpoint | Status | Reported hits | Records retrieved | Raw file |",
          "|---|---|---|---|---|---|---|---|---|"]
    for i, e in enumerate(log, 1):
        L.append(f"| {i} | {e['utc']} | {e['source']} | {e['label']} | {e['endpoint']} | {e['http_status']} | "
                 f"{e.get('reported_hit_count', '')} | {e.get('records_retrieved', '')} | {e.get('raw_file', e.get('error', ''))} |")
    L += ["", "Full parameters for every request (including exact query strings and cursors) are in search_log.jsonl.", ""]
    open(os.path.join(OUT, "search_log.md"), "w").write("\n".join(L))


if __name__ == "__main__":
    {"search": phase_search, "dedup": phase_dedup, "report": phase_report}[sys.argv[1]]()
