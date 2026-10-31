"""PubMed 완전성 교차; EPMC에 없는 PMID의 서지와 초록을 efetch한다."""
import os, sys, time, glob, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(__file__))
from common import *

API = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
MIMIC_CONTEXT = '(MIMIC[tiab] AND ("intensive care"[tiab] OR "critical care"[tiab] OR "electronic health record"[tiab] OR "clinical database"[tiab]))'
TERM = " OR ".join([MIMIC_CONTEXT] + [f'\"{x}\"[tiab]' for x in INDEX_TERMS])

def efetch(ids):
    out = []
    for start in range(0, len(ids), 200):
        chunk = ids[start:start + 200]
        root = ET.fromstring(get(f"{API}/efetch.fcgi?db=pubmed&id={','.join(chunk)}&retmode=xml", raw=True))
        for art in root.findall(".//PubmedArticle"):
            mc, node = art.find(".//MedlineCitation"), art.find(".//MedlineCitation/Article")
            title_node = node.find("ArticleTitle")
            title = "".join(title_node.itertext()) if title_node is not None else None
            abstract = " ".join("".join(x.itertext()) for x in node.findall(".//AbstractText")) or None
            year = node.findtext(".//Journal/JournalIssue/PubDate/Year") or node.findtext(".//ArticleDate/Year")
            ids2 = {x.get("IdType"): x.text for x in art.findall(".//ArticleId")}
            authors = [f"{x.findtext('LastName') or ''} {x.findtext('Initials') or ''}".strip() for x in node.findall(".//Author")]
            out.append({"pmid": mc.findtext("PMID"), "doi": norm_doi(ids2.get("doi")), "pmcid": ids2.get("pmc"),
                        "title": title, "abstract": abstract, "year": int(year) if year and year.isdigit() else None,
                        "journal": node.findtext(".//Journal/Title"), "authors": ", ".join(authors),
                        "author_list": authors, "mesh": [x.findtext("DescriptorName") for x in mc.findall(".//MeshHeading")],
                        "keywords": [x.text for x in mc.findall(".//Keyword") if x.text],
                        "pub_type": [x.text for x in node.findall(".//PublicationType") if x.text]})
        time.sleep(0.35)
    return out

def main():
    search = get(f"{API}/esearch.fcgi?db=pubmed&term={q(TERM)}&retmode=json&retmax=100000")
    ids = search["esearchresult"]["idlist"]
    epmc = sorted(glob.glob(os.path.join(RAW, "epmc_*.json")))
    have = {str(x.get("pmid")) for x in load(epmc[-1])["records"] if x.get("pmid")} if epmc else set()
    missing = [x for x in ids if x not in have]
    print(f"  PubMed {len(ids)}; EPMC 누락 {len(missing)}", flush=True)
    out = {"source": "PubMed", "api": API, "searched_on": time.strftime("%Y-%m-%d"), "term": TERM,
           "hits": int(search["esearchresult"]["count"]), "pmids": ids,
           "n_missing_from_epmc": len(missing), "records": efetch(missing)}
    dump(out, os.path.join(RAW, f"pubmed_{TODAY}.json"))

if __name__ == "__main__":
    main()
