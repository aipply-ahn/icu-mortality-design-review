"""OpenAlex phrase 검색: 학회·공학·preprint와 OA 위치 보완."""
import os, re, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *

API = "https://api.openalex.org/works"
SELECT = ("id,doi,display_name,publication_year,cited_by_count,type,language,primary_location,"
          "best_oa_location,open_access,ids,authorships,abstract_inverted_index,keywords")
CACHE = os.path.join(RAW, "_oacache")

def invtext(inv):
    pos = {}
    for word, indexes in (inv or {}).items():
        for idx in indexes:
            pos[idx] = word
    return " ".join(pos[x] for x in sorted(pos)) or None

def search(term):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, re.sub(r"[^a-z0-9]+", "_", term.lower()).strip("_") + ".json")
    state = load(path) if os.path.exists(path) else {"cursor": "*", "items": [], "total": None, "done": False}
    if state["done"]:
        return state["total"], state["items"]
    while True:
        url = (f"{API}?filter=title_and_abstract.search:{q(chr(34)+term+chr(34))}&per-page=200&"
               f"cursor={q(state['cursor'])}&select={SELECT}&mailto={MAILTO}")
        result = openalex_get(url)
        state["total"] = result["meta"]["count"] if state["total"] is None else state["total"]
        batch = result.get("results", [])
        if not batch:
            break
        state["items"].extend(batch)
        state["cursor"] = result["meta"].get("next_cursor")
        print(f"  {term[:24]:24s} {len(state['items'])}/{state['total']}", flush=True)
        dump(state, path)
        if not state["cursor"]:
            break
        time.sleep(0.3)
    state["done"] = True
    dump(state, path)
    return state["total"], state["items"]

def slim(v, terms):
    primary, best, ids = v.get("primary_location") or {}, v.get("best_oa_location") or {}, v.get("ids") or {}
    authors = [(x.get("author") or {}).get("display_name") for x in v.get("authorships") or []]
    return {"oa_id": v.get("id"), "doi": norm_doi(v.get("doi")), "title": v.get("display_name"),
            "year": v.get("publication_year"), "cited": v.get("cited_by_count"), "type": v.get("type"),
            "lang": v.get("language"), "journal": (primary.get("source") or {}).get("display_name"),
            "landing": primary.get("landing_page_url"), "pdf_url": best.get("pdf_url") or primary.get("pdf_url"),
            "is_oa": (v.get("open_access") or {}).get("is_oa"),
            "pmid": (ids.get("pmid") or "").rsplit("/", 1)[-1] or None,
            "pmcid": (ids.get("pmcid") or "").rsplit("/", 1)[-1] or None,
            "author_list": authors, "authors": ", ".join(x for x in authors if x),
            "abstract": invtext(v.get("abstract_inverted_index")),
            "keywords": [x.get("display_name") for x in v.get("keywords") or []], "hit_terms": terms}

def main():
    pool, log = {}, []
    for term in INDEX_TERMS:
        cache_path = os.path.join(CACHE, re.sub(r"[^a-z0-9]+", "_", term.lower()).strip("_") + ".json")
        if "--partial" in sys.argv:
            if not os.path.exists(cache_path):
                continue
            state = load(cache_path); total, items = state.get("total"), state.get("items", [])
        else:
            total, items = search(term)
        new = 0
        for item in items:
            if item["id"] in pool:
                pool[item["id"]]["hit_terms"].append(term)
            else:
                pool[item["id"]] = slim(item, [term]); new += 1
        log.append({"term": term, "hits": total, "retrieved": len(items), "new_unique": new})
    out = {"source": "OpenAlex", "api": API, "searched_on": time.strftime("%Y-%m-%d"),
           "partial": "--partial" in sys.argv,
           "queries": log, "n_unique": len(pool), "records": list(pool.values())}
    dump(out, os.path.join(RAW, f"openalex_{TODAY}.json"))

if __name__ == "__main__":
    main()
