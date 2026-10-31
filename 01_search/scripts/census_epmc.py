"""Europe PMC: 데이터셋 전체 말뭉치(A)와 전문 교차 보완층(B)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *

API = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
ML_TERMS = ["machine learning", "deep learning", "artificial intelligence", "neural network",
            "random forest", "gradient boosting", "XGBoost", "support vector machine",
            "decision tree", "transformer", "LSTM", "survival model", "risk prediction"]
OUTCOME_TERMS = ["mortality", "death", "survival", "time-to-event", "in-hospital mortality",
                 "ICU mortality", "30-day mortality", "90-day mortality"]
MIMIC_CONTEXT_TA = ('(TITLE_ABS:"MIMIC" AND (TITLE_ABS:"intensive care" OR TITLE_ABS:"critical care" '
                    'OR TITLE_ABS:"electronic health record" OR TITLE_ABS:"clinical database"))')
MIMIC_CONTEXT_ANY = '("MIMIC" AND ("intensive care" OR "critical care" OR "electronic health record" OR "clinical database"))'
DATA_TA = "(" + " OR ".join([MIMIC_CONTEXT_TA] + [f'TITLE_ABS:\"{x}\"' for x in INDEX_TERMS]) + ")"
DATA_ANY = "(" + " OR ".join([MIMIC_CONTEXT_ANY] + [f'\"{x}\"' for x in INDEX_TERMS]) + ")"
ML_ANY = "(" + " OR ".join(f'\"{x}\"' for x in ML_TERMS) + ")"
OUT_ANY = "(" + " OR ".join(f'\"{x}\"' for x in OUTCOME_TERMS) + ")"

def all_results(query, label):
    rows, cursor, total = [], "*", None
    while True:
        url = f"{API}?query={q(query)}&format=json&pageSize=1000&resultType=core&cursorMark={q(cursor)}"
        result = get(url)
        total = result["hitCount"] if total is None else total
        batch = result.get("resultList", {}).get("result", [])
        if not batch:
            break
        rows.extend(batch)
        print(f"  {label} {len(rows)}/{total}", flush=True)
        nxt = result.get("nextCursorMark")
        if not nxt or nxt == cursor:
            break
        cursor = nxt
        time.sleep(0.25)
    return total, rows

def slim(v, layer):
    urls = [x.get("url") for x in (v.get("fullTextUrlList") or {}).get("fullTextUrl", []) if x.get("url")]
    return {"epmc_id": v.get("id"), "source": v.get("source"), "pmid": v.get("pmid"),
            "pmcid": v.get("pmcid"), "doi": norm_doi(v.get("doi")), "title": v.get("title"),
            "authors": v.get("authorString"),
            "author_list": [x.get("fullName") for x in (v.get("authorList") or {}).get("author", [])],
            "journal": (v.get("journalInfo") or {}).get("journal", {}).get("title") or v.get("journalTitle"),
            "year": int(v["pubYear"]) if str(v.get("pubYear", "")).isdigit() else None,
            "pub_type": list((v.get("pubTypeList") or {}).get("pubType", [])),
            "abstract": v.get("abstractText") or None,
            "keywords": list((v.get("keywordList") or {}).get("keyword", [])),
            "mesh": [x.get("descriptorName") for x in (v.get("meshHeadingList") or {}).get("meshHeading", [])],
            "cited": v.get("citedByCount"), "is_oa": v.get("isOpenAccess") == "Y",
            "in_pmc": v.get("inPMC") == "Y", "has_pdf": v.get("hasPDF") == "Y",
            "fulltext_urls": urls, "epmc_layer": layer, "lang": v.get("language")}

def main():
    total_a, rows_a = all_results(DATA_TA, "A")
    query_b = f"{DATA_ANY} AND {OUT_ANY} AND {ML_ANY}"
    total_b, rows_b = all_results(query_b, "B")
    pool = {}
    for layer, rows in (("A", rows_a), ("B", rows_b)):
        for raw in rows:
            key = raw.get("id") or raw.get("doi") or raw.get("title")
            if key in pool:
                pool[key]["epmc_layer"] = "AB"
            else:
                pool[key] = slim(raw, layer)
    out = {"source": "Europe PMC", "api": API, "searched_on": time.strftime("%Y-%m-%d"),
           "dataset_terms": INDEX_TERMS, "ml_terms": ML_TERMS, "outcome_terms": OUTCOME_TERMS,
           "layers": {"A": {"query": DATA_TA, "hits": total_a, "retrieved": len(rows_a)},
                      "B": {"query": query_b, "hits": total_b, "retrieved": len(rows_b)}},
           "n_unique": len(pool), "records": list(pool.values())}
    dump(out, os.path.join(RAW, f"epmc_{TODAY}.json"))

if __name__ == "__main__":
    main()
