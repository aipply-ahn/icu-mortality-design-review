#!/usr/bin/env python3
"""Consolidate the supplementary PubMed and backward-citation screening audit."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "results/intermediate/search_completeness"
XML = ROOT / "search/supplementary_20260914/pubmed_temporal_mortality.xml"
OUT = ROOT / "results/derived"

# Full-text/source adjudications after the title/abstract pass.
ADJUDICATIONS = {
    "42467996": ("EXCLUDE", "E05_STATIC_ONLY", "Automated SOFA and ML use a contemporaneous 11-variable score; the report does not model an ordered within-patient sequence."),
    "42421985": ("INCLUDE", "", "Full text confirms a CNN-LSTM encoder of PhysioNet 2012 physiological sequences; incremental refers additionally to deployment-time domain updating."),
    "42199751": ("EXCLUDE", "E04_NO_ELIGIBLE_PREDICTION", "Boruta is used for variable selection and the analysis estimates exposure-mortality associations; it is not a validated ML mortality prediction model."),
    "41779734": ("EXCLUDE", "E05_STATIC_ONLY", "The ECG sequence is compressed to one whole-stay AF-burden ratio before mortality modelling, so temporal order is not retained."),
    "41684944": ("EXCLUDE", "E08_PREPRINT_ONLY", "PubMed indexes a bioRxiv preprint and no peer-reviewed journal or full proceedings publication was identified by the audit date."),
    "41632398": ("EXCLUDE", "E04_NO_ELIGIBLE_PREDICTION", "Unsupervised trajectory phenotypes are associated with mortality using Cox models without evaluation of an individual mortality prediction model."),
    "41205753": ("EXCLUDE", "E05_STATIC_ONLY", "The XGBoost ICS score uses features collected over the first three ICU days as one predictor set; ordered measurements are not retained."),
    "41202856": ("EXCLUDE", "E05_NO_ELIGIBLE_TEMPORAL_INPUT", "The article evaluates implementation of a previously developed hospital mortality alert and does not establish an eligible temporal ICU prediction input."),
    "40080116": ("EXCLUDE", "E05_NO_ELIGIBLE_TEMPORAL_INPUT", "The CLIF proof-of-concept validates a mortality model and separately analyses temperature trajectories; the mortality model does not consume those trajectories."),
    "37308199": ("EXCLUDE", "E02_WRONG_POPULATION", "The source cohort includes patients older than 14 years and adult-only results are not separable."),
}

PUBLICATION_SUBSTITUTIONS = {
    "39149454": {
        "year": "2025",
        "title": "Real-time prediction of intensive care unit patient acuity and therapy requirements using state-space modelling",
        "doi": "10.1038/s41467-025-62121-1",
        "journal": "Nature Communications",
        "rationale_suffix": " The indexed Research Square record was replaced by its peer-reviewed Nature Communications publication.",
    },
}

# Eligible studies located in backward citation/reference-list checks but absent
# from both the focused active taxonomy and the supplementary PubMed result.
BACKWARD = [
    {"pmid": "20351861", "year": "2009", "title": "ICU Acuity: Real-time Models versus Daily Models", "doi": "", "pmcid": "PMC2815497", "route": "Shillan 2019 reference-list audit", "decision": "INCLUDE", "rationale": "Adult ICU daily and real-time engineered temporal variables; separate development and validation cohorts; ICU and post-discharge mortality."},
    {"pmid": "23304406", "year": "2012", "title": "Prognostic Physiology: Modeling Patient Severity in Intensive Care Units Using Radial Domain Folding", "doi": "", "pmcid": "PMC3540548", "route": "Shillan 2019 reference-list audit", "decision": "INCLUDE", "rationale": "MIMIC ICU states evolve over time and are evaluated for mortality prediction in a full AMIA paper."},
    {"pmid": "", "year": "2013", "title": "Tracking Progression of Patient State of Health in Critical Care Using Inferred Shared Dynamics in Physiological Time Series", "doi": "10.1109/EMBC.2013.6611187", "pmcid": "PMC4030703", "route": "reference chaining from Lehman 2012", "decision": "INCLUDE", "rationale": "Adult MIMIC-II blood-pressure states are updated in six-hour sliding windows and evaluated against hospital mortality."},
    {"pmid": "", "year": "2015", "title": "A Physiological Time Series Dynamics-Based Approach to Patient Monitoring and Outcome Prediction", "doi": "10.1109/JBHI.2014.2330827", "pmcid": "PMC4346516", "route": "reference chaining from Lehman 2012", "decision": "INCLUDE", "rationale": "Physiological dynamics from adult MIMIC-II time series predict hospital and 28-day mortality."},
    {"pmid": "", "year": "2014", "title": "Unfolding Physiological State: Mortality Modelling in Intensive Care Units", "doi": "10.1145/2623330.2623742", "pmcid": "PMC4185189", "route": "dynamic-ICU scoping-review reference audit", "decision": "INCLUDE", "rationale": "Full KDD paper models evolving physiological states and clinical narratives for in-hospital, 30-day, and one-year mortality."},
    {"pmid": "", "year": "2015", "title": "Dynamically Modeling Patient's Health State from Electronic Medical Records: A Time Series Approach", "doi": "10.1145/2783258.2783289", "pmcid": "", "route": "dynamic-ICU scoping-review reference audit", "decision": "INCLUDE", "rationale": "Adult MIMIC-II latent health states are updated every three hours and used for 24-, 48-, and 72-hour mortality prediction."},
    {"pmid": "", "year": "2015", "title": "Predictive modelling of survival and length of stay in critically ill patients using sequential organ failure scores", "doi": "10.1016/j.artmed.2014.12.009", "pmcid": "", "route": "Shillan 2019 reference-list audit", "decision": "INCLUDE", "rationale": "Adult general-ICU study uses moving five-day sequences of daily SOFA and raw measurements for mortality prediction."},
    {"pmid": "29854167", "year": "2017", "title": "Real-Time Mortality Prediction in the Intensive Care Unit", "doi": "", "pmcid": "PMC5977709", "route": "Shillan 2019 reference-list audit", "decision": "INCLUDE", "rationale": "Full AMIA paper predicts mortality at randomly sampled times throughout adult MIMIC-III ICU stays and compares first-24-hour prediction."},
]

BOOK_RECORDS = [
    {"pmid": "38976624", "year": "2023", "title": "Using Predictive Models to Improve Care for Patients Hospitalized with COVID-19", "status": "ABSENT", "matched_key": "", "score": "", "abstract": "", "rank": "", "screen_chunk": "BOOK", "supplement_decision": "EXCLUDE", "exclusion_code": "E02_WRONG_SETTING", "rationale": "PCORI monograph about hospitalized COVID-19 care, not an adult general/mixed ICU temporal prediction article.", "doi": "10.25302/01.2023.HSD.160435187_C19", "pmcid": "", "journal": "PCORI monograph", "route": "supplementary PubMed query"},
    {"pmid": "34255444", "year": "2021", "title": "Increasing specialist intensity at weekends to improve outcomes for patients undergoing emergency hospital admission: the HiSLAC two-phase mixed-methods study", "status": "ABSENT", "matched_key": "", "score": "", "abstract": "", "rank": "", "screen_chunk": "BOOK", "supplement_decision": "EXCLUDE", "exclusion_code": "E04_NO_MORTALITY_PREDICTION", "rationale": "NIHR health-services monograph, not an eligible ML ICU mortality prediction model.", "doi": "10.3310/hsdr09130", "pmcid": "", "journal": "NIHR Journals Library", "route": "supplementary PubMed query"},
]


def article_metadata() -> dict[str, dict[str, str]]:
    root = ET.parse(XML).getroot()
    records: dict[str, dict[str, str]] = {}
    for article in root.findall(".//PubmedArticle"):
        citation = article.find("MedlineCitation")
        pmid = (citation.findtext("PMID") or "").strip()
        journal = citation.findtext("Article/Journal/Title") or ""
        doi = pmcid = ""
        for aid in article.findall("PubmedData/ArticleIdList/ArticleId"):
            kind = aid.attrib.get("IdType", "")
            if kind == "doi":
                doi = (aid.text or "").strip()
            elif kind == "pmc":
                pmcid = (aid.text or "").strip()
        records[pmid] = {"doi": doi, "pmcid": pmcid, "journal": journal}
    return records


def main() -> None:
    chunks = []
    for number in range(1, 5):
        path = BASE / f"screen_chunk_{number}_reviewed.csv"
        data = pd.read_csv(path, dtype=str, keep_default_na=False)
        data["screen_chunk"] = number
        chunks.append(data)
    absent = pd.concat(chunks, ignore_index=True)
    if len(absent) != 459 or absent["pmid"].duplicated().any():
        raise SystemExit("Supplementary screening chunks do not form 459 unique records")
    for pmid, (decision, code, rationale) in ADJUDICATIONS.items():
        mask = absent.pmid.eq(pmid)
        if mask.sum() != 1:
            raise SystemExit(f"Adjudication PMID missing or duplicated: {pmid}")
        absent.loc[mask, ["supplement_decision", "exclusion_code", "rationale"]] = [decision, code, rationale]
    if absent.supplement_decision.eq("UNCERTAIN").any():
        raise SystemExit("Unadjudicated supplementary records remain")

    metadata = article_metadata()
    absent["doi"] = absent.pmid.map(lambda x: metadata.get(x, {}).get("doi", ""))
    absent["pmcid"] = absent.pmid.map(lambda x: metadata.get(x, {}).get("pmcid", ""))
    absent["journal"] = absent.pmid.map(lambda x: metadata.get(x, {}).get("journal", ""))
    absent["route"] = "supplementary PubMed query"
    for pmid, replacement in PUBLICATION_SUBSTITUTIONS.items():
        mask = absent.pmid.eq(pmid)
        if mask.sum() != 1:
            raise SystemExit(f"Publication substitution PMID missing or duplicated: {pmid}")
        for field in ("year", "title", "doi", "journal"):
            absent.loc[mask, field] = replacement[field]
        absent.loc[mask, "rationale"] = absent.loc[mask, "rationale"] + replacement["rationale_suffix"]
        absent.loc[mask, "route"] = "supplementary PubMed query; preprint replaced by peer-reviewed publication"
    absent = pd.concat([absent, pd.DataFrame(BOOK_RECORDS)], ignore_index=True, sort=False).fillna("")

    all_pubmed = pd.read_csv(BASE / "pubmed_supplement_records.csv", dtype=str, keep_default_na=False)
    all_pubmed = pd.concat([
        all_pubmed,
        pd.DataFrame(BOOK_RECORDS)[["pmid", "year", "title", "status", "matched_key", "score", "abstract", "rank"]],
    ], ignore_index=True)
    all_pubmed = all_pubmed.merge(
        absent[["pmid", "supplement_decision", "exclusion_code", "rationale", "doi", "pmcid", "journal", "screen_chunk"]],
        on="pmid", how="left", validate="one_to_one",
    )
    for pmid, replacement in PUBLICATION_SUBSTITUTIONS.items():
        mask = all_pubmed.pmid.eq(pmid)
        all_pubmed.loc[mask, "indexed_title"] = all_pubmed.loc[mask, "title"]
        all_pubmed.loc[mask, "title"] = replacement["title"]
        all_pubmed.loc[mask, "year"] = replacement["year"]
    existing = all_pubmed.status.ne("ABSENT")
    all_pubmed.loc[existing, "supplement_decision"] = "ALREADY_SCREENED"
    all_pubmed.loc[existing, "exclusion_code"] = ""
    all_pubmed.loc[existing, "rationale"] = "Matched to the existing active taxonomy by PMID or normalized title."
    all_pubmed.to_csv(OUT / "pubmed_supplement_screening_audit.csv", index=False)

    include = absent[absent.supplement_decision.eq("INCLUDE")].copy()
    include["decision"] = include.pop("supplement_decision")
    backward = pd.DataFrame(BACKWARD)
    backward["year"] = backward["year"].astype(str)
    backward["abstract"] = ""
    backward["status"] = "ABSENT_BACKWARD_CITATION"
    backward["matched_key"] = ""
    backward["score"] = ""
    backward["rank"] = ""
    backward["screen_chunk"] = "BACKWARD"
    backward["exclusion_code"] = ""
    backward["journal"] = ""
    extension = pd.concat([include, backward], ignore_index=True, sort=False)
    extension.insert(0, "extension_id", [f"EXT{i:03d}" for i in range(1, len(extension) + 1)])
    extension.to_csv(OUT / "search_completeness_extension_candidates.csv", index=False)
    with pd.ExcelWriter(OUT / "search_completeness_audit.xlsx", engine="openpyxl") as writer:
        all_pubmed.to_excel(writer, sheet_name="PubMed_all_587", index=False)
        absent.to_excel(writer, sheet_name="Newly_screened_459", index=False)
        extension.to_excel(writer, sheet_name="Eligible_extension", index=False)
        absent[absent.supplement_decision.eq("EXCLUDE")].to_excel(writer, sheet_name="Excluded_extension", index=False)

    summary = {
        "audit_date": "2026-09-14",
        "pubmed_query_records": int(len(all_pubmed)),
        "matched_existing": int(existing.sum()),
        "newly_screened": int(len(absent)),
        "newly_included_pubmed": int(len(include)),
        "newly_excluded_pubmed": int(absent.supplement_decision.eq("EXCLUDE").sum()),
        "unresolved": int(absent.supplement_decision.eq("UNCERTAIN").sum()),
        "additional_backward_citation_includes": int(len(backward)),
        "total_extension_candidates": int(len(extension)),
        "warning": "The previous 143-study focused set is provisional until these extension candidates undergo full-text extraction and deduplication.",
    }
    (OUT / "search_completeness_audit_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
