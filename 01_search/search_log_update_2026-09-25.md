# A9 search re-run (prompt 85) - search log

Execution (search phase): 2026-09-25T11:35:01+00:00 to 2026-09-25T11:50:16+00:00 UTC (2026-09-25T20:35:01+09:00 to 2026-09-25T20:50:16+09:00 KST).

Update approach: FULL retrieval of current result sets (no date filter) with the exact stored query strings and fields: PubMed esearch (all PMIDs), Europe PMC cursor paging resultType=core pageSize=1000 (layers A and B), OpenAlex 16 phrase filters title_and_abstract.search with cursor paging. Dedup by PMID, normalised DOI, normalised title (lowercase alphanumerics only, exact) against corpus.json (20,652), supplementary XML (587) and included_reports.json (183). OpenAlex select adds created_date; mailto parameter omitted (API key header used as in common.py).

## Exact queries

- PubMed supplementary, stored (with limit): `((intensive care[Title/Abstract] OR ICU[Title/Abstract] OR critical care[Title/Abstract]) AND (mortality[Title/Abstract] OR survival[Title/Abstract]) AND ("time series"[Title/Abstract] OR longitudinal[Title/Abstract] OR dynamic[Title/Abstract] OR temporal[Title/Abstract] OR "real-time"[Title/Abstract] OR trajectory[Title/Abstract]) AND ("machine learning"[Title/Abstract] OR "deep learning"[Title/Abstract] OR neural network*[Title/Abstract] OR random forest*[Title/Abstract] OR support vector*[Title/Abstract] OR Bayesian[Title/Abstract])) AND (1900:2019[dp])` -> count 50
- PubMed supplementary, date clause stripped: `((intensive care[Title/Abstract] OR ICU[Title/Abstract] OR critical care[Title/Abstract]) AND (mortality[Title/Abstract] OR survival[Title/Abstract]) AND ("time series"[Title/Abstract] OR longitudinal[Title/Abstract] OR dynamic[Title/Abstract] OR temporal[Title/Abstract] OR "real-time"[Title/Abstract] OR trajectory[Title/Abstract]) AND ("machine learning"[Title/Abstract] OR "deep learning"[Title/Abstract] OR neural network*[Title/Abstract] OR random forest*[Title/Abstract] OR support vector*[Title/Abstract] OR Bayesian[Title/Abstract]))` -> count 582
- PubMed: `((intensive care[Title/Abstract] OR ICU[Title/Abstract] OR critical care[Title/Abstract]) AND (mortality[Title/Abstract] OR survival[Title/Abstract]) AND ("time series"[Title/Abstract] OR longitudinal[Title/Abstract] OR dynamic[Title/Abstract] OR temporal[Title/Abstract] OR "real-time"[Title/Abstract] OR trajectory[Title/Abstract]) AND ("machine learning"[Title/Abstract] OR "deep learning"[Title/Abstract] OR neural network*[Title/Abstract] OR random forest*[Title/Abstract] OR support vector*[Title/Abstract] OR Bayesian[Title/Abstract])) AND (1900:2019[dp])`
- PubMed: `((intensive care[Title/Abstract] OR ICU[Title/Abstract] OR critical care[Title/Abstract]) AND (mortality[Title/Abstract] OR survival[Title/Abstract]) AND ("time series"[Title/Abstract] OR longitudinal[Title/Abstract] OR dynamic[Title/Abstract] OR temporal[Title/Abstract] OR "real-time"[Title/Abstract] OR trajectory[Title/Abstract]) AND ("machine learning"[Title/Abstract] OR "deep learning"[Title/Abstract] OR neural network*[Title/Abstract] OR random forest*[Title/Abstract] OR support vector*[Title/Abstract] OR Bayesian[Title/Abstract]))`
- PubMed: `(MIMIC[tiab] AND ("intensive care"[tiab] OR "critical care"[tiab] OR "electronic health record"[tiab] OR "clinical database"[tiab])) OR "MIMIC-II"[tiab] OR "MIMIC-III"[tiab] OR "MIMIC-IV"[tiab] OR "MIMIC-IV-ED"[tiab] OR "MIMIC database"[tiab] OR "MIMIC dataset"[tiab] OR "Medical Information Mart for Intensive Care"[tiab] OR "eICU Collaborative Research Database"[tiab] OR "eICU-CRD"[tiab] OR "AmsterdamUMCdb"[tiab] OR "Amsterdam University Medical Centers Database"[tiab] OR "HiRID"[tiab] OR "High time-resolution ICU dataset"[tiab] OR "SICdb"[tiab] OR "Salzburg Intensive Care database"[tiab] OR "Pediatric Intensive Care database"[tiab]`
- Europe PMC: `((TITLE_ABS:"MIMIC" AND (TITLE_ABS:"intensive care" OR TITLE_ABS:"critical care" OR TITLE_ABS:"electronic health record" OR TITLE_ABS:"clinical database")) OR TITLE_ABS:"MIMIC-II" OR TITLE_ABS:"MIMIC-III" OR TITLE_ABS:"MIMIC-IV" OR TITLE_ABS:"MIMIC-IV-ED" OR TITLE_ABS:"MIMIC database" OR TITLE_ABS:"MIMIC dataset" OR TITLE_ABS:"Medical Information Mart for Intensive Care" OR TITLE_ABS:"eICU Collaborative Research Database" OR TITLE_ABS:"eICU-CRD" OR TITLE_ABS:"AmsterdamUMCdb" OR TITLE_ABS:"Amsterdam University Medical Centers Database" OR TITLE_ABS:"HiRID" OR TITLE_ABS:"High time-resolution ICU dataset" OR TITLE_ABS:"SICdb" OR TITLE_ABS:"Salzburg Intensive Care database" OR TITLE_ABS:"Pediatric Intensive Care database")`
- Europe PMC: `(("MIMIC" AND ("intensive care" OR "critical care" OR "electronic health record" OR "clinical database")) OR "MIMIC-II" OR "MIMIC-III" OR "MIMIC-IV" OR "MIMIC-IV-ED" OR "MIMIC database" OR "MIMIC dataset" OR "Medical Information Mart for Intensive Care" OR "eICU Collaborative Research Database" OR "eICU-CRD" OR "AmsterdamUMCdb" OR "Amsterdam University Medical Centers Database" OR "HiRID" OR "High time-resolution ICU dataset" OR "SICdb" OR "Salzburg Intensive Care database" OR "Pediatric Intensive Care database") AND ("mortality" OR "death" OR "survival" OR "time-to-event" OR "in-hospital mortality" OR "ICU mortality" OR "30-day mortality" OR "90-day mortality") AND ("machine learning" OR "deep learning" OR "artificial intelligence" OR "neural network" OR "random forest" OR "gradient boosting" OR "XGBoost" OR "support vector machine" OR "decision tree" OR "transformer" OR "LSTM" OR "survival model" OR "risk prediction")`
- OpenAlex: `title_and_abstract.search:"MIMIC-II"`
- OpenAlex: `title_and_abstract.search:"MIMIC-III"`
- OpenAlex: `title_and_abstract.search:"MIMIC-IV"`
- OpenAlex: `title_and_abstract.search:"MIMIC-IV-ED"`
- OpenAlex: `title_and_abstract.search:"MIMIC database"`
- OpenAlex: `title_and_abstract.search:"MIMIC dataset"`
- OpenAlex: `title_and_abstract.search:"Medical Information Mart for Intensive Care"`
- OpenAlex: `title_and_abstract.search:"eICU Collaborative Research Database"`
- OpenAlex: `title_and_abstract.search:"eICU-CRD"`
- OpenAlex: `title_and_abstract.search:"AmsterdamUMCdb"`
- OpenAlex: `title_and_abstract.search:"Amsterdam University Medical Centers Database"`
- OpenAlex: `title_and_abstract.search:"HiRID"`
- OpenAlex: `title_and_abstract.search:"High time-resolution ICU dataset"`
- OpenAlex: `title_and_abstract.search:"SICdb"`
- OpenAlex: `title_and_abstract.search:"Salzburg Intensive Care database"`
- OpenAlex: `title_and_abstract.search:"Pediatric Intensive Care database"`

## Per-source results

| Source | Reported hits | Retrieved | Unique | Already in existing records | New (not in existing) |
|---|---|---|---|---|---|
| PubMed_supplementary_no_limit | 582 | 582 | 582 | 579 | 3 |
| PubMed_initial | 6944 | 6944 | 6944 | 6884 | 60 |
| EPMC_A | 8094 | 8094 | 8094 | 8024 | 70 |
| EPMC_B | 9185 | 9181 | 9181 | 9073 | 108 |
| OpenAlex | 19907 | 19897 | 14132 | 13783 | 349 |

Overall new unique after cross-source dedup: **397**

Provisional AI pre-screen tallies: {'provisional_exclude': 382, 'unclear': 11, 'provisional_include_for_fulltext': 4} (PROVISIONAL_AI_PRESCREEN; requires human screening; does not change the included set)

## Failures (verbatim)

None (no failed HTTP attempt).

## Request log

| # | UTC | Source | Label | Endpoint | Status | Reported hits | Records retrieved | Raw file |
|---|---|---|---|---|---|---|---|---|
| 1 | 2026-09-25T11:35:01+00:00 | PubMed | PM_supp_WITH_stored_limit_count | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi | 200 | 50 | 0 | raw/00001_PM_supp_WITH_stored_limit_count.json.gz |
| 2 | 2026-09-25T11:35:02+00:00 | PubMed | PM_supp_WITH_stored_limit_ids | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi | 200 | 50 | 50 | raw/00002_PM_supp_WITH_stored_limit_ids.json.gz |
| 3 | 2026-09-25T11:35:03+00:00 | PubMed | PM_supp_NO_limit_count | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi | 200 | 582 | 0 | raw/00003_PM_supp_NO_limit_count.json.gz |
| 4 | 2026-09-25T11:35:04+00:00 | PubMed | PM_supp_NO_limit_ids | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi | 200 | 582 | 582 | raw/00004_PM_supp_NO_limit_ids.json.gz |
| 5 | 2026-09-25T11:35:05+00:00 | PubMed | PM_initial_count | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi | 200 | 6944 | 0 | raw/00005_PM_initial_count.json.gz |
| 6 | 2026-09-25T11:35:06+00:00 | PubMed | PM_initial_ids | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi | 200 | 6944 | 6944 | raw/00006_PM_initial_ids.json.gz |
| 7 | 2026-09-25T11:35:07+00:00 | Europe PMC | EPMC_A_p0 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 8094 | 1000 | raw/00007_EPMC_A_p0.json.gz |
| 8 | 2026-09-25T11:35:20+00:00 | Europe PMC | EPMC_A_p1 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 8094 | 1000 | raw/00008_EPMC_A_p1.json.gz |
| 9 | 2026-09-25T11:35:32+00:00 | Europe PMC | EPMC_A_p2 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 8094 | 1000 | raw/00009_EPMC_A_p2.json.gz |
| 10 | 2026-09-25T11:35:43+00:00 | Europe PMC | EPMC_A_p3 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 8094 | 1000 | raw/00010_EPMC_A_p3.json.gz |
| 11 | 2026-09-25T11:35:54+00:00 | Europe PMC | EPMC_A_p4 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 8094 | 1000 | raw/00011_EPMC_A_p4.json.gz |
| 12 | 2026-09-25T11:36:09+00:00 | Europe PMC | EPMC_A_p5 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 8094 | 1000 | raw/00012_EPMC_A_p5.json.gz |
| 13 | 2026-09-25T11:36:21+00:00 | Europe PMC | EPMC_A_p6 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 8094 | 1000 | raw/00013_EPMC_A_p6.json.gz |
| 14 | 2026-09-25T11:36:35+00:00 | Europe PMC | EPMC_A_p7 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 8094 | 1000 | raw/00014_EPMC_A_p7.json.gz |
| 15 | 2026-09-25T11:38:00+00:00 | Europe PMC | EPMC_A_p8 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 8094 | 94 | raw/00015_EPMC_A_p8.json.gz |
| 16 | 2026-09-25T11:38:11+00:00 | Europe PMC | EPMC_A_p9 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 8094 | 0 | raw/00016_EPMC_A_p9.json.gz |
| 17 | 2026-09-25T11:38:13+00:00 | Europe PMC | EPMC_B_p0 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 9185 | 998 | raw/00017_EPMC_B_p0.json.gz |
| 18 | 2026-09-25T11:38:31+00:00 | Europe PMC | EPMC_B_p1 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 9185 | 1000 | raw/00018_EPMC_B_p1.json.gz |
| 19 | 2026-09-25T11:40:37+00:00 | Europe PMC | EPMC_B_p2 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 9185 | 999 | raw/00019_EPMC_B_p2.json.gz |
| 20 | 2026-09-25T11:40:49+00:00 | Europe PMC | EPMC_B_p3 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 9185 | 999 | raw/00020_EPMC_B_p3.json.gz |
| 21 | 2026-09-25T11:41:09+00:00 | Europe PMC | EPMC_B_p4 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 9185 | 1000 | raw/00021_EPMC_B_p4.json.gz |
| 22 | 2026-09-25T11:41:20+00:00 | Europe PMC | EPMC_B_p5 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 9185 | 1000 | raw/00022_EPMC_B_p5.json.gz |
| 23 | 2026-09-25T11:41:31+00:00 | Europe PMC | EPMC_B_p6 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 9185 | 1000 | raw/00023_EPMC_B_p6.json.gz |
| 24 | 2026-09-25T11:41:44+00:00 | Europe PMC | EPMC_B_p7 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 9185 | 1000 | raw/00024_EPMC_B_p7.json.gz |
| 25 | 2026-09-25T11:42:00+00:00 | Europe PMC | EPMC_B_p8 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 9185 | 1000 | raw/00025_EPMC_B_p8.json.gz |
| 26 | 2026-09-25T11:42:13+00:00 | Europe PMC | EPMC_B_p9 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 9185 | 185 | raw/00026_EPMC_B_p9.json.gz |
| 27 | 2026-09-25T11:43:15+00:00 | Europe PMC | EPMC_B_p10 | https://www.ebi.ac.uk/europepmc/webservices/rest/search | 200 | 9185 | 0 | raw/00027_EPMC_B_p10.json.gz |
| 28 | 2026-09-25T11:43:17+00:00 | OpenAlex | OA_MIMIC-II_p0 | https://api.openalex.org/works | 200 | 524 | 200 | raw/00028_OA_MIMIC_II_p0.json.gz |
| 29 | 2026-09-25T11:43:23+00:00 | OpenAlex | OA_MIMIC-II_p1 | https://api.openalex.org/works | 200 | 524 | 200 | raw/00029_OA_MIMIC_II_p1.json.gz |
| 30 | 2026-09-25T11:43:28+00:00 | OpenAlex | OA_MIMIC-II_p2 | https://api.openalex.org/works | 200 | 524 | 124 | raw/00030_OA_MIMIC_II_p2.json.gz |
| 31 | 2026-09-25T11:43:36+00:00 | OpenAlex | OA_MIMIC-III_p0 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00031_OA_MIMIC_III_p0.json.gz |
| 32 | 2026-09-25T11:43:41+00:00 | OpenAlex | OA_MIMIC-III_p1 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00032_OA_MIMIC_III_p1.json.gz |
| 33 | 2026-09-25T11:43:45+00:00 | OpenAlex | OA_MIMIC-III_p2 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00033_OA_MIMIC_III_p2.json.gz |
| 34 | 2026-09-25T11:43:50+00:00 | OpenAlex | OA_MIMIC-III_p3 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00034_OA_MIMIC_III_p3.json.gz |
| 35 | 2026-09-25T11:43:52+00:00 | OpenAlex | OA_MIMIC-III_p4 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00035_OA_MIMIC_III_p4.json.gz |
| 36 | 2026-09-25T11:43:56+00:00 | OpenAlex | OA_MIMIC-III_p5 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00036_OA_MIMIC_III_p5.json.gz |
| 37 | 2026-09-25T11:44:00+00:00 | OpenAlex | OA_MIMIC-III_p6 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00037_OA_MIMIC_III_p6.json.gz |
| 38 | 2026-09-25T11:44:06+00:00 | OpenAlex | OA_MIMIC-III_p7 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00038_OA_MIMIC_III_p7.json.gz |
| 39 | 2026-09-25T11:44:12+00:00 | OpenAlex | OA_MIMIC-III_p8 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00039_OA_MIMIC_III_p8.json.gz |
| 40 | 2026-09-25T11:44:16+00:00 | OpenAlex | OA_MIMIC-III_p9 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00040_OA_MIMIC_III_p9.json.gz |
| 41 | 2026-09-25T11:44:20+00:00 | OpenAlex | OA_MIMIC-III_p10 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00041_OA_MIMIC_III_p10.json.gz |
| 42 | 2026-09-25T11:44:24+00:00 | OpenAlex | OA_MIMIC-III_p11 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00042_OA_MIMIC_III_p11.json.gz |
| 43 | 2026-09-25T11:44:28+00:00 | OpenAlex | OA_MIMIC-III_p12 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00043_OA_MIMIC_III_p12.json.gz |
| 44 | 2026-09-25T11:44:34+00:00 | OpenAlex | OA_MIMIC-III_p13 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00044_OA_MIMIC_III_p13.json.gz |
| 45 | 2026-09-25T11:44:40+00:00 | OpenAlex | OA_MIMIC-III_p14 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00045_OA_MIMIC_III_p14.json.gz |
| 46 | 2026-09-25T11:44:45+00:00 | OpenAlex | OA_MIMIC-III_p15 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00046_OA_MIMIC_III_p15.json.gz |
| 47 | 2026-09-25T11:44:50+00:00 | OpenAlex | OA_MIMIC-III_p16 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00047_OA_MIMIC_III_p16.json.gz |
| 48 | 2026-09-25T11:44:54+00:00 | OpenAlex | OA_MIMIC-III_p17 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00048_OA_MIMIC_III_p17.json.gz |
| 49 | 2026-09-25T11:44:58+00:00 | OpenAlex | OA_MIMIC-III_p18 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00049_OA_MIMIC_III_p18.json.gz |
| 50 | 2026-09-25T11:45:01+00:00 | OpenAlex | OA_MIMIC-III_p19 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00050_OA_MIMIC_III_p19.json.gz |
| 51 | 2026-09-25T11:45:06+00:00 | OpenAlex | OA_MIMIC-III_p20 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00051_OA_MIMIC_III_p20.json.gz |
| 52 | 2026-09-25T11:45:11+00:00 | OpenAlex | OA_MIMIC-III_p21 | https://api.openalex.org/works | 200 | 4443 | 200 | raw/00052_OA_MIMIC_III_p21.json.gz |
| 53 | 2026-09-25T11:45:17+00:00 | OpenAlex | OA_MIMIC-III_p22 | https://api.openalex.org/works | 200 | 4443 | 38 | raw/00053_OA_MIMIC_III_p22.json.gz |
| 54 | 2026-09-25T11:45:20+00:00 | OpenAlex | OA_MIMIC-IV_p0 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00054_OA_MIMIC_IV_p0.json.gz |
| 55 | 2026-09-25T11:45:25+00:00 | OpenAlex | OA_MIMIC-IV_p1 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00055_OA_MIMIC_IV_p1.json.gz |
| 56 | 2026-09-25T11:45:30+00:00 | OpenAlex | OA_MIMIC-IV_p2 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00056_OA_MIMIC_IV_p2.json.gz |
| 57 | 2026-09-25T11:45:36+00:00 | OpenAlex | OA_MIMIC-IV_p3 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00057_OA_MIMIC_IV_p3.json.gz |
| 58 | 2026-09-25T11:45:40+00:00 | OpenAlex | OA_MIMIC-IV_p4 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00058_OA_MIMIC_IV_p4.json.gz |
| 59 | 2026-09-25T11:45:44+00:00 | OpenAlex | OA_MIMIC-IV_p5 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00059_OA_MIMIC_IV_p5.json.gz |
| 60 | 2026-09-25T11:45:46+00:00 | OpenAlex | OA_MIMIC-IV_p6 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00060_OA_MIMIC_IV_p6.json.gz |
| 61 | 2026-09-25T11:45:51+00:00 | OpenAlex | OA_MIMIC-IV_p7 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00061_OA_MIMIC_IV_p7.json.gz |
| 62 | 2026-09-25T11:45:57+00:00 | OpenAlex | OA_MIMIC-IV_p8 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00062_OA_MIMIC_IV_p8.json.gz |
| 63 | 2026-09-25T11:46:01+00:00 | OpenAlex | OA_MIMIC-IV_p9 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00063_OA_MIMIC_IV_p9.json.gz |
| 64 | 2026-09-25T11:46:05+00:00 | OpenAlex | OA_MIMIC-IV_p10 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00064_OA_MIMIC_IV_p10.json.gz |
| 65 | 2026-09-25T11:46:11+00:00 | OpenAlex | OA_MIMIC-IV_p11 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00065_OA_MIMIC_IV_p11.json.gz |
| 66 | 2026-09-25T11:46:15+00:00 | OpenAlex | OA_MIMIC-IV_p12 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00066_OA_MIMIC_IV_p12.json.gz |
| 67 | 2026-09-25T11:46:22+00:00 | OpenAlex | OA_MIMIC-IV_p13 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00067_OA_MIMIC_IV_p13.json.gz |
| 68 | 2026-09-25T11:46:29+00:00 | OpenAlex | OA_MIMIC-IV_p14 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00068_OA_MIMIC_IV_p14.json.gz |
| 69 | 2026-09-25T11:46:36+00:00 | OpenAlex | OA_MIMIC-IV_p15 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00069_OA_MIMIC_IV_p15.json.gz |
| 70 | 2026-09-25T11:46:42+00:00 | OpenAlex | OA_MIMIC-IV_p16 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00070_OA_MIMIC_IV_p16.json.gz |
| 71 | 2026-09-25T11:46:46+00:00 | OpenAlex | OA_MIMIC-IV_p17 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00071_OA_MIMIC_IV_p17.json.gz |
| 72 | 2026-09-25T11:46:50+00:00 | OpenAlex | OA_MIMIC-IV_p18 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00072_OA_MIMIC_IV_p18.json.gz |
| 73 | 2026-09-25T11:46:57+00:00 | OpenAlex | OA_MIMIC-IV_p19 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00073_OA_MIMIC_IV_p19.json.gz |
| 74 | 2026-09-25T11:47:05+00:00 | OpenAlex | OA_MIMIC-IV_p20 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00074_OA_MIMIC_IV_p20.json.gz |
| 75 | 2026-09-25T11:47:11+00:00 | OpenAlex | OA_MIMIC-IV_p21 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00075_OA_MIMIC_IV_p21.json.gz |
| 76 | 2026-09-25T11:47:16+00:00 | OpenAlex | OA_MIMIC-IV_p22 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00076_OA_MIMIC_IV_p22.json.gz |
| 77 | 2026-09-25T11:47:19+00:00 | OpenAlex | OA_MIMIC-IV_p23 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00077_OA_MIMIC_IV_p23.json.gz |
| 78 | 2026-09-25T11:47:22+00:00 | OpenAlex | OA_MIMIC-IV_p24 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00078_OA_MIMIC_IV_p24.json.gz |
| 79 | 2026-09-25T11:47:26+00:00 | OpenAlex | OA_MIMIC-IV_p25 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00079_OA_MIMIC_IV_p25.json.gz |
| 80 | 2026-09-25T11:47:29+00:00 | OpenAlex | OA_MIMIC-IV_p26 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00080_OA_MIMIC_IV_p26.json.gz |
| 81 | 2026-09-25T11:47:32+00:00 | OpenAlex | OA_MIMIC-IV_p27 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00081_OA_MIMIC_IV_p27.json.gz |
| 82 | 2026-09-25T11:47:34+00:00 | OpenAlex | OA_MIMIC-IV_p28 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00082_OA_MIMIC_IV_p28.json.gz |
| 83 | 2026-09-25T11:47:38+00:00 | OpenAlex | OA_MIMIC-IV_p29 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00083_OA_MIMIC_IV_p29.json.gz |
| 84 | 2026-09-25T11:47:41+00:00 | OpenAlex | OA_MIMIC-IV_p30 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00084_OA_MIMIC_IV_p30.json.gz |
| 85 | 2026-09-25T11:47:44+00:00 | OpenAlex | OA_MIMIC-IV_p31 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00085_OA_MIMIC_IV_p31.json.gz |
| 86 | 2026-09-25T11:47:47+00:00 | OpenAlex | OA_MIMIC-IV_p32 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00086_OA_MIMIC_IV_p32.json.gz |
| 87 | 2026-09-25T11:47:51+00:00 | OpenAlex | OA_MIMIC-IV_p33 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00087_OA_MIMIC_IV_p33.json.gz |
| 88 | 2026-09-25T11:47:53+00:00 | OpenAlex | OA_MIMIC-IV_p34 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00088_OA_MIMIC_IV_p34.json.gz |
| 89 | 2026-09-25T11:47:56+00:00 | OpenAlex | OA_MIMIC-IV_p35 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00089_OA_MIMIC_IV_p35.json.gz |
| 90 | 2026-09-25T11:47:59+00:00 | OpenAlex | OA_MIMIC-IV_p36 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00090_OA_MIMIC_IV_p36.json.gz |
| 91 | 2026-09-25T11:48:02+00:00 | OpenAlex | OA_MIMIC-IV_p37 | https://api.openalex.org/works | 200 | 7776 | 200 | raw/00091_OA_MIMIC_IV_p37.json.gz |
| 92 | 2026-09-25T11:48:05+00:00 | OpenAlex | OA_MIMIC-IV_p38 | https://api.openalex.org/works | 200 | 7776 | 177 | raw/00092_OA_MIMIC_IV_p38.json.gz |
| 93 | 2026-09-25T11:48:09+00:00 | OpenAlex | OA_MIMIC-IV-ED_p0 | https://api.openalex.org/works | 200 | 160 | 160 | raw/00093_OA_MIMIC_IV_ED_p0.json.gz |
| 94 | 2026-09-25T11:48:11+00:00 | OpenAlex | OA_MIMIC database_p0 | https://api.openalex.org/works | 200 | 412 | 200 | raw/00094_OA_MIMIC_database_p0.json.gz |
| 95 | 2026-09-25T11:48:14+00:00 | OpenAlex | OA_MIMIC database_p1 | https://api.openalex.org/works | 200 | 412 | 200 | raw/00095_OA_MIMIC_database_p1.json.gz |
| 96 | 2026-09-25T11:48:17+00:00 | OpenAlex | OA_MIMIC database_p2 | https://api.openalex.org/works | 200 | 412 | 12 | raw/00096_OA_MIMIC_database_p2.json.gz |
| 97 | 2026-09-25T11:48:19+00:00 | OpenAlex | OA_MIMIC dataset_p0 | https://api.openalex.org/works | 200 | 180 | 180 | raw/00097_OA_MIMIC_dataset_p0.json.gz |
| 98 | 2026-09-25T11:48:22+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p0 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00098_OA_Medical_Information_Mart_for_Intensive_Care_p0.json.gz |
| 99 | 2026-09-25T11:48:26+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p1 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00099_OA_Medical_Information_Mart_for_Intensive_Care_p1.json.gz |
| 100 | 2026-09-25T11:48:29+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p2 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00100_OA_Medical_Information_Mart_for_Intensive_Care_p2.json.gz |
| 101 | 2026-09-25T11:48:32+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p3 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00101_OA_Medical_Information_Mart_for_Intensive_Care_p3.json.gz |
| 102 | 2026-09-25T11:48:35+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p4 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00102_OA_Medical_Information_Mart_for_Intensive_Care_p4.json.gz |
| 103 | 2026-09-25T11:48:38+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p5 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00103_OA_Medical_Information_Mart_for_Intensive_Care_p5.json.gz |
| 104 | 2026-09-25T11:48:42+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p6 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00104_OA_Medical_Information_Mart_for_Intensive_Care_p6.json.gz |
| 105 | 2026-09-25T11:48:46+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p7 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00105_OA_Medical_Information_Mart_for_Intensive_Care_p7.json.gz |
| 106 | 2026-09-25T11:48:48+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p8 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00106_OA_Medical_Information_Mart_for_Intensive_Care_p8.json.gz |
| 107 | 2026-09-25T11:48:52+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p9 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00107_OA_Medical_Information_Mart_for_Intensive_Care_p9.json.gz |
| 108 | 2026-09-25T11:48:55+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p10 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00108_OA_Medical_Information_Mart_for_Intensive_Care_p10.json.gz |
| 109 | 2026-09-25T11:48:59+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p11 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00109_OA_Medical_Information_Mart_for_Intensive_Care_p11.json.gz |
| 110 | 2026-09-25T11:49:03+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p12 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00110_OA_Medical_Information_Mart_for_Intensive_Care_p12.json.gz |
| 111 | 2026-09-25T11:49:06+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p13 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00111_OA_Medical_Information_Mart_for_Intensive_Care_p13.json.gz |
| 112 | 2026-09-25T11:49:09+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p14 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00112_OA_Medical_Information_Mart_for_Intensive_Care_p14.json.gz |
| 113 | 2026-09-25T11:49:12+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p15 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00113_OA_Medical_Information_Mart_for_Intensive_Care_p15.json.gz |
| 114 | 2026-09-25T11:49:15+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p16 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00114_OA_Medical_Information_Mart_for_Intensive_Care_p16.json.gz |
| 115 | 2026-09-25T11:49:18+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p17 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00115_OA_Medical_Information_Mart_for_Intensive_Care_p17.json.gz |
| 116 | 2026-09-25T11:49:21+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p18 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00116_OA_Medical_Information_Mart_for_Intensive_Care_p18.json.gz |
| 117 | 2026-09-25T11:49:24+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p19 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00117_OA_Medical_Information_Mart_for_Intensive_Care_p19.json.gz |
| 118 | 2026-09-25T11:49:27+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p20 | https://api.openalex.org/works | 200 | 4328 | 200 | raw/00118_OA_Medical_Information_Mart_for_Intensive_Care_p20.json.gz |
| 119 | 2026-09-25T11:49:30+00:00 | OpenAlex | OA_Medical Information Mart for Intensive Care_p21 | https://api.openalex.org/works | 200 | 4328 | 122 | raw/00119_OA_Medical_Information_Mart_for_Intensive_Care_p21.json.gz |
| 120 | 2026-09-25T11:49:33+00:00 | OpenAlex | OA_eICU Collaborative Research Database_p0 | https://api.openalex.org/works | 200 | 840 | 200 | raw/00120_OA_eICU_Collaborative_Research_Database_p0.json.gz |
| 121 | 2026-09-25T11:49:38+00:00 | OpenAlex | OA_eICU Collaborative Research Database_p1 | https://api.openalex.org/works | 200 | 840 | 200 | raw/00121_OA_eICU_Collaborative_Research_Database_p1.json.gz |
| 122 | 2026-09-25T11:49:41+00:00 | OpenAlex | OA_eICU Collaborative Research Database_p2 | https://api.openalex.org/works | 200 | 840 | 200 | raw/00122_OA_eICU_Collaborative_Research_Database_p2.json.gz |
| 123 | 2026-09-25T11:49:44+00:00 | OpenAlex | OA_eICU Collaborative Research Database_p3 | https://api.openalex.org/works | 200 | 840 | 200 | raw/00123_OA_eICU_Collaborative_Research_Database_p3.json.gz |
| 124 | 2026-09-25T11:49:47+00:00 | OpenAlex | OA_eICU Collaborative Research Database_p4 | https://api.openalex.org/works | 200 | 840 | 40 | raw/00124_OA_eICU_Collaborative_Research_Database_p4.json.gz |
| 125 | 2026-09-25T11:49:49+00:00 | OpenAlex | OA_eICU-CRD_p0 | https://api.openalex.org/works | 200 | 935 | 200 | raw/00125_OA_eICU_CRD_p0.json.gz |
| 126 | 2026-09-25T11:49:52+00:00 | OpenAlex | OA_eICU-CRD_p1 | https://api.openalex.org/works | 200 | 935 | 200 | raw/00126_OA_eICU_CRD_p1.json.gz |
| 127 | 2026-09-25T11:49:55+00:00 | OpenAlex | OA_eICU-CRD_p2 | https://api.openalex.org/works | 200 | 935 | 200 | raw/00127_OA_eICU_CRD_p2.json.gz |
| 128 | 2026-09-25T11:49:57+00:00 | OpenAlex | OA_eICU-CRD_p3 | https://api.openalex.org/works | 200 | 935 | 200 | raw/00128_OA_eICU_CRD_p3.json.gz |
| 129 | 2026-09-25T11:49:59+00:00 | OpenAlex | OA_eICU-CRD_p4 | https://api.openalex.org/works | 200 | 935 | 135 | raw/00129_OA_eICU_CRD_p4.json.gz |
| 130 | 2026-09-25T11:50:02+00:00 | OpenAlex | OA_AmsterdamUMCdb_p0 | https://api.openalex.org/works | 200 | 75 | 75 | raw/00130_OA_AmsterdamUMCdb_p0.json.gz |
| 131 | 2026-09-25T11:50:04+00:00 | OpenAlex | OA_Amsterdam University Medical Centers Database_p0 | https://api.openalex.org/works | 200 | 26 | 26 | raw/00131_OA_Amsterdam_University_Medical_Centers_Database_p0.json.gz |
| 132 | 2026-09-25T11:50:06+00:00 | OpenAlex | OA_HiRID_p0 | https://api.openalex.org/works | 200 | 77 | 77 | raw/00132_OA_HiRID_p0.json.gz |
| 133 | 2026-09-25T11:50:08+00:00 | OpenAlex | OA_High time-resolution ICU dataset_p0 | https://api.openalex.org/works | 200 | 11 | 11 | raw/00133_OA_High_time_resolution_ICU_dataset_p0.json.gz |
| 134 | 2026-09-25T11:50:09+00:00 | OpenAlex | OA_SICdb_p0 | https://api.openalex.org/works | 200 | 61 | 61 | raw/00134_OA_SICdb_p0.json.gz |
| 135 | 2026-09-25T11:50:12+00:00 | OpenAlex | OA_Salzburg Intensive Care database_p0 | https://api.openalex.org/works | 200 | 18 | 18 | raw/00135_OA_Salzburg_Intensive_Care_database_p0.json.gz |
| 136 | 2026-09-25T11:50:14+00:00 | OpenAlex | OA_Pediatric Intensive Care database_p0 | https://api.openalex.org/works | 200 | 41 | 41 | raw/00136_OA_Pediatric_Intensive_Care_database_p0.json.gz |
| 137 | 2026-09-25T11:50:29+00:00 | PubMed | PubMed_supplementary_no_limit_efetch_0 | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi | 200 | None | 4 | raw/00137_PubMed_supplementary_no_limit_efetch_0.xml.gz |
| 138 | 2026-09-25T11:50:31+00:00 | PubMed | PubMed_initial_efetch_0 | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi | 200 | None | 92 | raw/00138_PubMed_initial_efetch_0.xml.gz |

Full parameters for every request (including exact query strings and cursors) are in search_log.jsonl.
