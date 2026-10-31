#!/usr/bin/env python3
"""Record the primary-review decisions for supplementary PubMed chunk 4.

The records in this chunk were read at title/abstract level on 2026-09-14.
Overrides below identify the studies that meet the narrowly defined temporal ICU
mortality scope.  Remaining records are assigned a structural exclusion code;
the code assignment is deliberately high-level because this file is a screening
ledger, not the full-text eligibility record.
"""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/intermediate/search_completeness/screen_chunk_4.csv"
OUTPUT = ROOT / "results/intermediate/search_completeness/screen_chunk_4_reviewed.csv"

INCLUDE = {
    "34734837": "Multiple prospectively offset ICU event models include death; the model uses temporally ordered EHR inputs.",
    "34127241": "Multimodal model combines ICU time-series signals and temporally aligned clinical-note entities and reports mortality performance.",
    "33328078": "Adult mixed-ICU hourly recurrent model provides repeatedly updated 90-day mortality predictions with external validation.",
    "32166256": "Adult medical-ICU rolling prediction uses prior 24-hour trajectories to predict death in the next 6, 12, or 24 hours.",
    "31797590": "ICU EHR events are represented sequentially and passed to an LSTM for dynamic mortality monitoring.",
    "31568512": "Three serial SOFA measurements are retained as temporal inputs to ML mortality models.",
    "31347428": "General ICU mortality models are evaluated over successive portions of the first 48 hours.",
    "30755689": "DeepSOFA consumes streaming temporal ICU measurements and predicts in-hospital mortality throughout the stay.",
    "30646310": "Adult mixed-ICU model includes clinical-trajectory measures and clinical text and reports mortality discrimination and calibration across sites.",
    "30427913": "General ICU models explicitly incorporate multiday trends and predict ICU mortality over the admission.",
    "26210418": "Four thousand adult ICU stays contribute first-48-hour vital-sign and laboratory time series to a random-forest mortality model.",
    "23367281": "Adult ICU blood-pressure dynamics learned from time series are evaluated for mortality prediction.",
    "16213693": "Adult multicentre ICU study uses serial daily adverse-event summaries in neural-network mortality models.",
}

EXPLICIT = {
    "35378717": ("E02_WRONG_SETTING", "County-level ecological COVID-19 forecasting, not patient-level ICU prediction."),
    "35361861": ("E08_WRONG_PUBLICATION", "Perspective article, not an original prediction-model study."),
    "35320415": ("E09_DUPLICATE", "Correction notice for a disease-specific article."),
    "35190501": ("E02_WRONG_POPULATION", "Paediatric ICU population."),
    "34990485": ("E05_STATIC_ONLY", "All notes within a single 24-hour window are pooled; within-patient temporal order is not modelled."),
    "34889766": ("E08_WRONG_PUBLICATION", "Clinical-trial protocol without completed model evaluation."),
    "33981592": ("E08_WRONG_PUBLICATION", "Systematic review."),
    "33796821": ("E02_WRONG_POPULATION", "Neonatal ICU population."),
    "33710076": ("E02_WRONG_POPULATION", "Paediatric ICU population."),
    "35380110": ("E02_WRONG_SETTING", "Intermediate respiratory care unit rather than an eligible general/mixed ICU."),
    "33323232": ("E05_STATIC_ONLY", "Long-term disease history and acute physiology are aggregated rather than supplied as an ordered within-stay sequence."),
    "27885969": ("E08_WRONG_PUBLICATION", "Conference abstract compendium rather than a full original article."),
    "11079917": ("E02_WRONG_POPULATION", "Age range includes patients aged 12 years and adult results are inseparable."),
}

DISEASE_TERMS = (
    "covid", "sepsis", "septic", "trauma", "brain injury", "cardiac", "coronary",
    "ventilat", "pneumonia", "influenza", "acute lung", "transplant", "surgery",
)
PEDIATRIC_TERMS = ("child", "children", "pediatric", "picu", "neonat", "fetal")
WRONG_SETTING_TERMS = ("emergency department", "hospitalized patients", "county-level", "whole-hospital")
NON_MORTALITY_TERMS = (
    "sepsis onset", "sepsis prediction", "acute kidney injury", "hypotension", "blood pressure",
    "readmission", "discharge", "seizure", "blood culture", "glycemic", "organ failure",
    "respiratory failure", "cardiac arrest", "deterioration", "asynchron", "infection control",
)


def classify(row: pd.Series) -> tuple[str, str, str]:
    pmid = str(row["pmid"])
    if pmid in INCLUDE:
        return "INCLUDE", "", INCLUDE[pmid]
    if pmid in EXPLICIT:
        code, reason = EXPLICIT[pmid]
        return "EXCLUDE", code, reason

    text = f"{row['title']} {row['abstract']}".lower()
    if any(term in text for term in PEDIATRIC_TERMS):
        return "EXCLUDE", "E02_WRONG_POPULATION", "Paediatric or neonatal population outside the adult review scope."
    if any(term in row["title"].lower() for term in WRONG_SETTING_TERMS):
        return "EXCLUDE", "E02_WRONG_SETTING", "The modeled population is not an adult general/mixed ICU cohort."
    if any(term in row["title"].lower() for term in DISEASE_TERMS):
        return "EXCLUDE", "E03_DISEASE_SPECIFIC", "Disease-, treatment-, or specialty-defined cohort outside the general/mixed ICU scope."
    if any(term in row["title"].lower() for term in NON_MORTALITY_TERMS):
        return "EXCLUDE", "E04_NO_MORTALITY", "The independently evaluated target is not mortality."
    if any(term in text for term in ("systematic review", "scoping review", "narrative review", "study protocol", "protocol for")):
        return "EXCLUDE", "E08_WRONG_PUBLICATION", "Review, perspective, or protocol rather than a completed original full study."
    if "mortality" not in text and "survival" not in text and "death" not in text:
        return "EXCLUDE", "E04_NO_MORTALITY", "No independently evaluated mortality prediction target is described."
    return "EXCLUDE", "E05_NO_ELIGIBLE_TEMPORAL_INPUT", "Title and abstract do not establish temporally ordered repeated ICU inputs for an eligible mortality model."


def main() -> None:
    data = pd.read_csv(SOURCE, dtype=str, keep_default_na=False)
    decisions = data.apply(classify, axis=1, result_type="expand")
    decisions.columns = ["supplement_decision", "exclusion_code", "rationale"]
    out = pd.concat([data, decisions], axis=1)
    out.to_csv(OUTPUT, index=False)
    print(out["supplement_decision"].value_counts().to_dict())
    print(out.loc[out.supplement_decision.eq("INCLUDE"), ["pmid", "title"]].to_string(index=False))


if __name__ == "__main__":
    main()
