# 05_review_analysis

`reproduce_from_additional_file_1.py` reads only `03_extraction/Additional_File_1_studies_and_tasks.xlsx`, recomputes 118 numbers reported in the manuscript (PRISMA counts, task and study counts by design, the counts behind Figures 3-5 and Supplementary Figures S2-S3, AUROC medians and their study-cluster bootstrap intervals, the Supplementary Table S4 sensitivity analyses, trend tests) and compares each with the printed value. `paper_values.json` holds the printed values; it overrides the literals in the script.

```
pip install -r 05_review_analysis/requirements.txt
python 05_review_analysis/reproduce_from_additional_file_1.py     # run from the repository root
```

Expected result: `118/118 reported values reproduced from Additional File 1`, and `05_review_analysis/output/reproduction.json` (included as run on 31 October 2026). Point values must match exactly; bootstrap intervals agree approximately because the workbook orders studies by Study # rather than by the internal IDs that fixed the original resampling order.

The script labels results with the numbering of the working manuscript. Mapping to the submitted JAMIA manuscript:

| Label in the script | JAMIA manuscript |
|---|---|
| Figure 3 | Figure 2 (PRISMA) |
| Figure 4 | Supplementary Figure S2 |
| Figure 5 | Supplementary Figure S3 |
| Figure 6 | Figure 3 |
| Figure 7 | Figure 4 |
| Figure 8 | Figure 5 |
| Section 3.1-3.6 | Results subsections (Included studies; Prediction settings; Characteristics shared by all tasks; Differences between designs; Variation in reported AUROC; Reporting) |

## Figure and table builders not included

The figure files of the manuscript were drawn in the project by scripts that read intermediate ledgers (JSON files with source quotations and internal IDs) rather than the workbook: `tools/build_prompt94_figures.py` (with `build_prompt86b_figures.py`, `build_prompt88_figures.py`, `build_prompt93_figures.py`) for Figures 1-5 and Supplementary Figures S1-S3, `tools/make_handbuilt_fig12_v3.py` for the schematic figures, `tools/table1_observed.py` and `tools/jamia_build.py` for Table 1, and the `analyse_prompt*.py` scripts run in the order of `tools/af1_loop/rebuild.sh`. They are not included because they depend on about 40 intermediate files that are not part of the published data. The numbers they plot are the ones checked above against the workbook. The MIMIC-IV figures are drawn by the scripts in `06_mimic_analysis/`.
