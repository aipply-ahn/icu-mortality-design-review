# 05_review_analysis

| File | Content |
|---|---|
| `reproduce_from_additional_file_1.py` | Recomputes the numbers of Figures 1, 2B and 3-5, the variant counts of Figure 2A, Table 1, the Results text and Supplementary Table S5 (matched study-set point estimates) from Additional File 1 alone and compares them with `paper_values.json` |
| `paper_values.json` | All numbers of the manuscript analysis (output of `analysis_code/numbers621.py`) |
| `prisma_flow.json` | Selection-flow counts |
| `analysis_code/` | The analysis programs as run in the project (they read the project's internal files and are given for transparency; the reproduction script needs only the workbook) |

Run: `pip install -r requirements.txt; python reproduce_from_additional_file_1.py`. Bootstrap confidence intervals are
not recomputed by the script; they come from `analysis_code/ladder621.py` (2,000 study-cluster resamples, seed 1).
