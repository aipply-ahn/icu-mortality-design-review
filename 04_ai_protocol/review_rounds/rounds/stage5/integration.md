# Folder restructure, JAMIA style revision, Korean translation, cover letter (rev35, 2026-10-24)
- paper/ = files to check before submission (JAMIA_Manuscript.pdf, JAMIA_Manuscript_KO.pdf, JAMIA_Supplement.pdf, JAMIA_Cover_Letter.pdf,
  Additional_File_1_studies_and_tasks.xlsx); working files in paper/src/ (README.md); earlier work in paper_backup/<date_task>/.
  tools/*.py and *.sh paths rewritten (paper/X -> paper/src/X, except the Excel file); tools before the change in paper_backup/2026-10-24_restructure_before/.
  tools/publish_paper.py copies the PDFs at the end of tools/af1_loop/rebuild.sh.
- JAMIA text rewritten in a plainer style; figure legends and Table 1 title shortened to JAMIA practice (title + short note).
- Abstract value corrected: level-2 median 0.052 -> 0.051 (computed 0.051; Results already 0.051) in main, main_ko, JAMIA EN/KO and cover letter;
  text_check now checks the abstract values.
- main_jamia_ko.tex (Korean translation, Table 1 synced from main_ko.tex); cover_letter_jamia.tex (draft; earlier-submission statement to confirm).
