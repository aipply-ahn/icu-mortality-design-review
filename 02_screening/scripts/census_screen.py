"""ICU 데이터셋 × mortality/survival × ML/prediction 로컬 규칙선별."""
import csv, os, re, sys, time
from collections import Counter
sys.path.insert(0, os.path.dirname(__file__))
from common import *

DATASETS = {
 "MIMIC": (r"\bMIMIC-(?:II|III|IV)(?:-ED)?\b|Medical Information Mart for Intensive Care|"
           r"\bMIMIC\s+(?:critical care\s+)?(?:database|dataset|cohort|EHR)\b|"
           r"\bMIMIC\b.{0,100}\b(?:intensive care|critical care|clinical database|electronic health record)\b|"
           r"\b(?:intensive care|critical care|clinical database|electronic health record)\b.{0,100}\bMIMIC\b"),
 "eICU": r"\beICU(?:-CRD)?\b|eICU Collaborative Research Database",
 "AmsterdamUMCdb": r"AmsterdamUMCdb|Amsterdam University Medical Centers Database",
 "HiRID": r"\bHiRID\b|High time-resolution ICU dataset",
 "SICdb": r"\bSICdb\b|Salzburg Intensive Care database",
 "PIC": r"Pediatric Intensive Care database|PIC database",
}
OUTCOMES = {
 "mortality": r"mortalit|\bdeath\b|died|non-surviv|fatalit",
 "survival": r"\bsurviv(al|or|ing)\b|time[- ]to[- ]event|hazard|censoring|competing risk",
}
ML = {
 "ML/AI": r"machine[- ]learning|deep[- ]learning|artificial intelligence",
 "neural network": r"neural network|(?-i:\b(DNN|ANN|MLP)\b)|perceptron",
 "temporal NN": r"(?-i:\b(LSTM|GRU|RNN|TCN)\b)|recurrent neural|temporal convolution|transformer|attention",
 "tree/ensemble": r"random forest|gradient boost|XGBoost|LightGBM|CatBoost|AdaBoost|decision tree|ExtraTrees|ensemble|stacking",
 "SVM/kNN/NB": r"support vector|(?-i:\bSVM\b)|k-nearest|na[ïi]ve Bayes",
 "survival ML": r"random survival forest|survival machine|DeepSurv|DeepHit|Cox-Time|neural.*survival|survival.*neural",
 "representation": r"autoencoder|representation learning|embedding|contrastive learning",
}
PREDICTION = {
 "prediction": r"predict(ion|ive|or)|prognos|risk model|early warning|classification|discrimination|(?-i:\bAUROC?\b)|area under the.*curve",
 "survival model": r"survival model|time[- ]to[- ]event model|C-index|concordance index|hazard model",
}
TEMPORAL = {
 "sequence architecture": ML["temporal NN"],
 "longitudinal input": r"time series|time-series|temporal data|longitudinal|trajectory|sequential|multivariate time",
 "dynamic prediction": r"dynamic (risk|prediction)|real-time|hourly|early prediction|continuous prediction",
}

def matches(text, dictionary):
    return [name for name, pattern in dictionary.items() if re.search(pattern, text, re.I)]

def main():
    corpus = load(os.path.join(DER, "corpus.json"))
    rows = []
    for row in corpus["records"]:
        text = " ".join([row.get("title") or "", row.get("abstract") or "",
                         " ".join(str(x) for x in (row.get("keywords") or []) if x),
                         " ".join(str(x) for x in (row.get("mesh") or []) if x)])
        datasets, outcomes, ml, prediction, temporal = (matches(text, x) for x in (DATASETS, OUTCOMES, ML, PREDICTION, TEMPORAL))
        if datasets and outcomes and ml:
            tier = "T1"
        elif datasets and outcomes and prediction:
            tier = "T2"
        elif datasets and (outcomes or ml or prediction):
            tier = "T3"
        elif row.get("epmc_layer") == "B":
            tier = "T3"
        else:
            tier = "--"
        rows.append({"uid": row["uid"], "tier": tier, "datasets": datasets, "outcomes": outcomes,
                     "ml": ml, "prediction": prediction, "temporal": temporal, "year": row.get("year"),
                     "title": row.get("title"), "journal": row.get("journal"), "doi": row.get("doi"),
                     "pmid": row.get("pmid"), "pmcid": row.get("pmcid"), "cited": row.get("cited"),
                     "sources": row.get("sources"), "has_abstract": bool(row.get("abstract")),
                     "pdf_url": row.get("pdf_url")})
    counts = Counter(x["tier"] for x in rows)
    dump({"screened_on": time.strftime("%Y-%m-%d"), "n": len(rows), "tiers": dict(counts),
          "dictionaries": {"datasets": DATASETS, "outcomes": OUTCOMES, "ml": ML,
                           "prediction": PREDICTION, "temporal": TEMPORAL}, "rows": rows},
         os.path.join(DER, "screen.json"))
    with open(os.path.join(DER, "screen.tsv"), "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(["uid", "tier", "datasets", "outcomes", "ml", "prediction", "temporal", "year", "cited", "title", "doi", "pmid", "sources", "has_abstract"])
        for x in sorted(rows, key=lambda y: (y["tier"], -(y.get("cited") or 0))):
            writer.writerow([x["uid"], x["tier"], ";".join(x["datasets"]), ";".join(x["outcomes"]),
                             ";".join(x["ml"]), ";".join(x["prediction"]), ";".join(x["temporal"]),
                             x["year"], x["cited"], x["title"], x["doi"], x["pmid"],
                             ",".join(x["sources"] or []), x["has_abstract"]])
    print("  " + " · ".join(f"{k} {v}" for k, v in sorted(counts.items())), flush=True)

if __name__ == "__main__":
    main()
