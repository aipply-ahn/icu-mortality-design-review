"""Europe PMC, PubMed, OpenAlex 레코드를 DOI→PMID→정규화 제목 순으로 병합."""
import glob, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *

def latest(pattern):
    files = sorted(glob.glob(os.path.join(RAW, pattern)))
    return load(files[-1]) if files else None

def main():
    records, doi_index, pmid_index, title_index, stats = [], {}, {}, {}, {}
    def locate(raw):
        doi, pmid, title = norm_doi(raw.get("doi")), str(raw.get("pmid") or ""), norm_title(raw.get("title"))
        return doi_index.get(doi) if doi else (pmid_index.get(pmid) if pmid else (title_index.get(title) if len(title) > 25 else None))
    def register(row):
        if row.get("doi"): doi_index[row["doi"]] = row
        if row.get("pmid"): pmid_index[str(row["pmid"])] = row
        title = norm_title(row.get("title"))
        if len(title) > 25: title_index[title] = row
    def add(raw, source):
        row = locate(raw)
        if row is None:
            row = {"doi": norm_doi(raw.get("doi")), "pmid": raw.get("pmid"), "pmcid": raw.get("pmcid"),
                   "oa_id": raw.get("oa_id"), "title": raw.get("title"), "year": raw.get("year"),
                   "journal": raw.get("journal"), "authors": raw.get("authors"),
                   "author_list": raw.get("author_list") or [], "abstract": raw.get("abstract"),
                   "keywords": raw.get("keywords") or [], "mesh": raw.get("mesh") or [],
                   "pub_type": raw.get("pub_type") or [], "cited": raw.get("cited"), "is_oa": raw.get("is_oa"),
                   "pdf_url": raw.get("pdf_url"), "landing": raw.get("landing"),
                   "fulltext_urls": raw.get("fulltext_urls") or [], "epmc_layer": raw.get("epmc_layer"),
                   "oa_type": raw.get("type"), "lang": raw.get("lang"), "sources": [source]}
            records.append(row)
        else:
            if source not in row["sources"]: row["sources"].append(source)
            for key in ("doi", "pmid", "pmcid", "oa_id", "title", "year", "journal", "authors", "abstract",
                        "cited", "is_oa", "pdf_url", "landing", "epmc_layer", "oa_type", "lang"):
                if not row.get(key) and raw.get(key): row[key] = raw[key]
            if not row["author_list"] and raw.get("author_list"): row["author_list"] = raw["author_list"]
            for key in ("keywords", "mesh", "fulltext_urls"):
                for value in raw.get(key) or []:
                    if value and value not in row[key]: row[key].append(value)
        register(row)
    for source, doc in (("EPMC", latest("epmc_*.json")), ("PubMed", latest("pubmed_*.json")),
                        ("OpenAlex", latest("openalex_*.json"))):
        if not doc: continue
        before = len(records)
        for raw in doc["records"]: add(raw, source)
        stats[source] = {"input": len(doc["records"]), "new": len(records) - before}
    for idx, row in enumerate(records):
        row["uid"] = row.get("doi") or (f"pmid:{row['pmid']}" if row.get("pmid") else row.get("oa_id") or f"rec:{idx}")
    dump({"merged_on": time.strftime("%Y-%m-%d"), "inputs": stats, "n": len(records),
          "n_with_abstract": sum(bool(x.get("abstract")) for x in records), "records": records},
         os.path.join(DER, "corpus.json"))
    print(f"  병합 {len(records)}", flush=True)

if __name__ == "__main__":
    main()

