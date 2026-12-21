# 06_mimic_analysis

Code of the analysis of clock time as hidden outcome information in ICU records (Figure 6, Supplementary Figure S2 and the corresponding Supplementary Methods). No MIMIC data and no patient-level derived data are included.

## Data access

The analysis uses MIMIC-IV version 2.2 (and MIMIC-III for the discharge-time panel of Supplementary Figure S2). Access requires a credentialed PhysioNet account, completion of the required training and a signed data use agreement (https://physionet.org/content/mimiciv/2.2/). The scripts contain the local paths used in the project; change them to your copy:

| Script | Path in the script | Data |
|---|---|---|
| `time_of_day_leakage_mimic.py` (also read by the two scripts below) | `/data/MIMIC_IV_private/mimic-iv-2.2` | MIMIC-IV 2.2 |
| `check_time_of_day_mimic.py` | `/data2/MIMIC_IV/{icu,hosp}/*.csv.gz` and `/data/MIMIC_III/*.csv` | MIMIC-IV (version of this copy not recorded in the script) and MIMIC-III |

## Environment

Project environment `spec`: Python 3.12.15, scikit-learn 1.9.1, pandas 3.1.0, numpy 2.5.4, scipy 1.18.1. The figure scripts ran with matplotlib 3.11.2 (Python 3.11.17).

## Run order

The scripts expect to be run from a folder that contains them under `tools/` and write to `results/derived/time_of_day_check/` (as in the project):

```
mkdir -p work/tools && cp 06_mimic_analysis/scripts/*.py work/tools/ && cd work
python tools/time_of_day_leakage_mimic.py   # cohort, records, features; writes leakage.json (about 25 min; caches events in events_cache.pkl)
python tools/time_of_day_same_cohort.py     # same stays, held-out patients; writes same_cohort.json
python tools/time_of_day_clock_ci.py        # clock-hour AUROC with bootstrap CI; adds clock_hour_6h_all_stays to same_cohort.json
python tools/check_time_of_day_mimic.py     # hour of ICU discharge by outcome, lab draws by hour; writes hour_of_day.json
python tools/fig_time_bias_main.py          # Figure 6 (writes paper/src/figures/fig_time_bias.pdf/png; create that folder first)
python tools/fig_time_of_day.py             # Supplementary Figure S2 (supp_time_of_day.pdf/png)
```

`events_cache.pkl` written by the first script holds patient-level event data. Keep it within your licensed environment and do not share it.

## Expected aggregate outputs

`aggregate_outputs/` holds the outputs of the project run (October 28, 2026). They contain only aggregate values:

- `leakage.json`: cohort counts (66,828 adult ICU stays of at least 12 h; 4,302 deaths, defined as a hospital death recorded within 6 hours before or after the recorded ICU discharge time), share of stay ends by hour and outcome, AUROC of the clock hour for records placed at fixed gaps before the end of the stay and at midnight, accuracy of predicting the time of day from the recorded events, and AUROC of the inferred daytime for the outcome.
- `same_cohort.json`: the same comparison in one cohort of 4,717 stays (279 deaths) with held-out patients (clock-hour AUROC 0.651 for records 6 h before the end of the stay, 0.5 at midnight), and the clock-hour AUROC over all stays with a bootstrap 95% CI (0.667, 0.658-0.676).
- `hour_of_day.json`: share of ICU stay ends by hour and outcome in MIMIC-IV and MIMIC-III, and share of MIMIC-IV laboratory draws by hour.
