#!/usr/bin/env python3
"""Write title/abstract decisions for all supplementary PubMed chunk-2 rows.

Every title and abstract was read on 2026-09-14.  The scope requires an adult
general/mixed ICU cohort, within-patient temporally ordered inputs, an
independently evaluated mortality prediction target, and a completed original
full paper.  Sets below are an explicit exhaustive partition, not keyword
screening rules.
"""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/intermediate/search_completeness/screen_chunk_2.csv"
OUTPUT = ROOT / "results/intermediate/search_completeness/screen_chunk_2_reviewed.csv"

INCLUDE = {
    "41337019": (
        "Adult ICU time series are transformed into heatmaps that retain local and global temporal "
        "patterns, and the CNN is evaluated for mortality prediction."
    ),
    "40687991": (
        "The hierarchical Transformer preserves irregular within-patient ICU timestamps and is "
        "separately demonstrated on in-hospital mortality prediction."
    ),
    "40069422": (
        "This completed methodological study evaluates mortality models on adult ICU EHR time "
        "series, including response to dynamically deteriorating patient trajectories."
    ),
    "39997335": (
        "Transformer models consume MIMIC-III EHR time series and report discrimination for an "
        "independent in-hospital mortality target."
    ),
    "39860618": (
        "The ICU mortality algorithm explicitly accounts for repeated within-patient measurements "
        "and reports predictive performance against SAPS and random forest comparators."
    ),
}

UNCERTAIN = {
    "41205753": (
        "Adult mixed-ICU mortality modeling uses data from the first three ICU days, but the abstract "
        "does not establish whether measurements retain temporal order rather than being summarized."
    ),
    "41202856": (
        "A deployed medical-ICU mortality model is described as real-time, but the abstract does not "
        "state whether its inputs preserve ordered repeated measurements."
    ),
    "40080116": (
        "The CLIF proof-of-concept externally validates an ICU mortality model using a longitudinal "
        "data format, but the abstract does not specify whether that model consumes ordered inputs."
    ),
}

WRONG_PUBLICATION = {
    "41357433", "41293209", "41211108", "41180795", "41154232", "41093351",
    "41010666", "40998312", "40978923", "40941657", "40917940", "40862819",
    "40740956", "40621843", "40620479", "40412305", "40351461", "40322979",
    "40130106", "40115064", "40051776", "39835096", "39777278", "39767798",
    "39709212", "39596925", "41018348",
}

WRONG_POPULATION = {
    "41299255", "41252746", "41074021", "40606526", "40178620", "40131663",
    "39962177", "39903466",
}

WRONG_SETTING = {
    "41354797", "41158334", "40604255", "40499139", "40450820", "40175738",
    "40146993", "39941237", "39830274", "39753404", "39606323",
}

DISEASE_SPECIFIC = {
    "41537840", "41535484", "41508132", "41496730", "41491535", "41457045",
    "41405269", "41348679", "41331887", "41330798", "41253039", "41245629",
    "41242388", "41175845", "41126272", "41013598", "41013334", "40690422",
    "40663873", "40640797", "40631017", "40469838", "40377186", "40360704",
    "40329698", "40313554", "40309130", "40291141", "40255655", "40241829",
    "40234758", "40210965", "40088318", "40065711", "39850621", "39847720",
    "39748912", "39681038", "40596577",
}

NO_MORTALITY_TARGET = {
    "41509870", "41481916", "41383823", "41336453", "41027023", "41023926",
    "40755963", "40691575", "40675058", "40630620", "40582190", "40446292",
    "40420108", "40413882", "40232856", "40100563", "40039697", "39853470",
    "41110691",
}

NO_ELIGIBLE_TEMPORAL_INPUT = {
    "41272088",
}

STATIC_ONLY = {
    "41408558", "40466201",
}


def decision(row: pd.Series) -> tuple[str, str, str]:
    pmid = str(row["pmid"])
    if pmid in INCLUDE:
        return "INCLUDE", "", INCLUDE[pmid]
    if pmid in UNCERTAIN:
        return "UNCERTAIN", "", UNCERTAIN[pmid]
    if pmid in WRONG_PUBLICATION:
        return (
            "EXCLUDE", "E08_WRONG_PUBLICATION",
            "Review, perspective, protocol/design report, bibliometric analysis, or ongoing project rather than a completed original prediction-model full paper.",
        )
    if pmid in WRONG_POPULATION:
        detail = "animal" if pmid == "40131663" else "paediatric/neonatal"
        return "EXCLUDE", "E02_WRONG_POPULATION", f"The modeled population is {detail}, outside the adult review scope."
    if pmid in WRONG_SETTING:
        return (
            "EXCLUDE", "E02_WRONG_SETTING",
            "The modeled population is ward, emergency, perioperative, ecological, or otherwise not an adult general/mixed ICU cohort.",
        )
    if pmid in DISEASE_SPECIFIC:
        return (
            "EXCLUDE", "E03_DISEASE_SPECIFIC",
            "The cohort is defined by a disease, injury, procedure, treatment, or specialty ICU rather than an adult general/mixed ICU population.",
        )
    if pmid in NO_MORTALITY_TARGET:
        return (
            "EXCLUDE", "E04_NO_MORTALITY",
            "The independently evaluated prediction target is not mortality, or death appears only within an inseparable composite/secondary association.",
        )
    if pmid in STATIC_ONLY:
        return (
            "EXCLUDE", "E05_STATIC_ONLY",
            "The mortality model uses a static/single-window summary; 'temporal' refers to cohort splitting or dataset shift rather than ordered patient measurements.",
        )
    if pmid in NO_ELIGIBLE_TEMPORAL_INPUT:
        return (
            "EXCLUDE", "E05_NO_ELIGIBLE_TEMPORAL_INPUT",
            "The abstract does not describe a patient-level ICU mortality model that consumes temporally ordered repeated inputs.",
        )
    raise ValueError(f"No title/abstract decision recorded for PMID {pmid}: {row['title']}")


def main() -> None:
    data = pd.read_csv(SOURCE, dtype=str, keep_default_na=False)
    if data["pmid"].duplicated().any():
        raise SystemExit("Duplicate PMID in source chunk")
    decisions = data.apply(decision, axis=1, result_type="expand")
    decisions.columns = ["supplement_decision", "exclusion_code", "rationale"]
    reviewed = pd.concat([data, decisions], axis=1)
    if len(reviewed) != len(data) or reviewed["supplement_decision"].eq("").any():
        raise SystemExit("Incomplete chunk-2 adjudication")
    reviewed.to_csv(OUTPUT, index=False)
    print(reviewed["supplement_decision"].value_counts().to_dict())
    print(reviewed.loc[reviewed.supplement_decision.eq("INCLUDE"), ["pmid", "title"]].to_string(index=False))


if __name__ == "__main__":
    main()
