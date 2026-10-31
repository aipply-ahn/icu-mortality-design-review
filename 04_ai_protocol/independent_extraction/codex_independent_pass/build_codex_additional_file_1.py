"""Build an independent, source-linked first-pass Additional File 1.
Requires openpyxl. Run after codex_af1_harvest_sources.py,
codex_af1_collect_evidence.py, codex_af1_review_selected.py.
No previous extracted study/task values are imported. This is NOT a completed
183-study semantic re-extraction. The workbook makes that distinction explicit.
"""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
import json,re,hashlib,zipfile
import openpyxl
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table,TableStyleInfo
from openpyxl.comments import Comment
R=Path(__file__).resolve().parents[1];O=R/'results/derived/codex_independent_af1_20261023'
OUT=R/'paper_backup/2026-10_additional_file_1_codex_independent_check/Additional_File_1_Codex_independent_DRAFT.xlsx'
roster=json.loads((O/'roster.json').read_text());harvest=json.loads((O/'evidence.json').read_text());coverage=json.loads((O/'field_coverage.json').read_text());review=json.loads((O/'selected_review.json').read_text())
original=R/'paper/Additional_File_1_studies_and_tasks.xlsx';oldsha=hashlib.sha256(original.read_bytes()).hexdigest()
E=[e for s in harvest for e in s['evidence']]+review['evidence'];eid={e['evidence_id']:e for e in E};rr={s['study_id']:s for s in roster}
bycell={(c['study_id'],c['field']):c for c in coverage};byfinding={(f['study_id'],f['field']):f for f in review['findings']};fields=list(dict.fromkeys(c['field'] for c in coverage))
NOMINAL={
'Databases':[(r'\bMIMIC[ -]?(?:III|3)\b','MIMIC-III'),(r'\bMIMIC[ -]?(?:IV|4)\b','MIMIC-IV'),(r'\bMIMIC[ -]?(?:II|2)\b','MIMIC-II'),(r'\beICU\b','eICU'),(r'\bHiRID\b','HiRID'),(r'AmsterdamUMC','AmsterdamUMCdb'),(r'PhysioNet.{0,35}2012|2012.{0,35}challenge','PhysioNet 2012')],
'Algorithms':[(r'logistic regression','Logistic regression'),(r'random forest','Random forest'),(r'XGBoost|gradient boost','Gradient-boosted trees'),(r'support vector|\bSVM\b','SVM'),(r'\bLSTM\b','LSTM'),(r'\bGRU\b','GRU'),(r'\bCNN\b|convolutional neural','CNN'),(r'transformer','Transformer'),(r'\bCox\b','Cox model'),(r'neural network','Neural network')],
'Missing values':[(r'forward|carry.forward','Forward/carry-forward'),(r'backward','Backward filling'),(r'\bmean\b','Mean mentioned'),(r'\bmedian\b','Median mentioned'),(r'interpolat','Interpolation'),(r'\bzero\b','Zero mentioned'),(r'mask|indicator','Mask/indicator'),(r'normal values|normal ranges','Normal-value filling')],
'Scaling / coding':[(r'normaliz|normalis','Normalization'),(r'standardiz|standardis|z.score','Standardization'),(r'one.hot','One-hot coding'),(r'min.max','Min-max scaling')],
'Validation':[(r'external','External validation mentioned'),(r'cross.valid|\bfold','Cross-validation mentioned'),(r'temporal','Temporal validation mentioned'),(r'hold.out|independent test','Holdout mentioned')],
}
def preview(c):
 es=[eid[k] for k in c['evidence_ids']]
 if not es:return 'NOT_LOCATED — no conclusion about reporting'
 text=' '.join(re.sub(r'\s+',' ',e['quote']) for e in es)
 vals=[v for pat,v in NOMINAL.get(c['field'],[]) if re.search(pat,text,re.I)]
 if vals:return '; '.join(vals)+' [candidate mentions; context verification required]'
 # Preserve the passage instead of inventing a normalized numeric time, outcome or AUROC.
 return re.sub(r'\s+',' ',es[0]['quote'])[:850]
wb=openpyxl.Workbook();wb.remove(wb.active);wb.properties.title='Additional File 1 — Codex independent source extraction (DRAFT)';wb.properties.creator='Codex';wb.properties.description='183-study source-linked evidence collection; 51 selected AI-reviewed findings; full semantic extraction incomplete.'
NAVY='16324F';BLUE='EAF2F8';ORANGE='FFF2CC';GREEN='E2F0D9';GRAY='EFEFEF'
def sheet(name,headers,rows,widths=None):
 ws=wb.create_sheet(name);ws.append(headers)
 for row in rows:
  clean=[]
  for v in row:
   if isinstance(v,str):
    v=re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F]',' ',v)
    if len(v)>32000:v=v[:32000]+' [TRUNCATED; see source]'
   clean.append(v)
  ws.append(clean)
 ws.freeze_panes='C2' if len(headers)>3 else 'A2';ws.auto_filter.ref=ws.dimensions
 for c in ws[1]:c.font=Font(name='Calibri',bold=True,color='FFFFFF',size=11);c.fill=PatternFill('solid',fgColor=NAVY);c.alignment=Alignment(wrap_text=True,vertical='center')
 ws.row_dimensions[1].height=34
 for j,h in enumerate(headers,1):ws.column_dimensions[get_column_letter(j)].width=(widths or {}).get(h,22 if j<4 else 42)
 for row in ws.iter_rows(min_row=2):
  for c in row:
   c.font=Font(name='Calibri',size=10);c.alignment=Alignment(vertical='top',wrap_text=True)
   # Explicit string typing prevents source text from becoming an Excel formula.
   if isinstance(c.value,str):c.data_type='s'
  ws.row_dimensions[row[0].row].height=60 if name not in ('Evidence','Reviewed_findings') else 95
  if row[0].row%2==0:
   for c in row:c.fill=PatternFill('solid',fgColor='F3F6F9')
 ws.sheet_view.showGridLines=False;ws.sheet_properties.pageSetUpPr.fitToPage=True
 ws.print_options.horizontalCentered=True;ws.page_setup.orientation='landscape';ws.page_setup.paperSize=ws.PAPERSIZE_A3;ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0;ws.print_title_rows='1:1'
 return ws
readme=[
('문서 상태 / Status','독립 원문 추출 초안. 183편 전수 의미 판독 완료본이나 제출 확정본이 아님. / Independent source-extraction DRAFT; not a completed 183-study semantic re-extraction.'),
('비교의 독립성','기존 Additional File 1에서 연구 ID와 서지정보만 읽음. 기존 코딩값·과제 수·AUROC·Reporting 값은 새 파일로 가져오지 않음. 포함 범위와 서지 목록은 기존 리뷰를 따르므로 새로운 체계적 문헌검색·적격성 재심사는 아님.'),
('범위',f'{len(roster)} included-study roster entries; 26 fields per study; {len(E)} evidence rows. 171 PDFs re-extracted, 4 local HTML sources parsed, 8 full-text Markdown fallbacks.'),
('실제 직접 검토 범위',f'{len(review["findings"])} selected source findings in 10 studies; {len(review["tasks"])} selected task/context rows in 9 studies. AI reading only. No independent human review.'),
('183편 전수 검토 여부','원문 연결과 근거 후보 검색은 183편 모두 수행. 173편은 자동 근거 후보 단계이며, 직접 검토 10편도 일부 항목만 확인함. 전체 연구의 추출이 완료되었다고 해석하지 말 것.'),
('Studies','One row per included study. Candidate columns are mentions/passages, NOT adjudicated study answers. Each cell links to evidence IDs through Field_extraction.'),
('Field_extraction','All 183 x 26 study-field cells. Separate candidate preview and selected AI-reviewed answer. NOT_LOCATED means retrieval did not locate a passage; it never means not reported or absent.'),
('Tasks','Only independently read, selected contexts. CX IDs are newly assigned. Some contexts have provisional boundaries. These 23 rows are not the full task inventory and must not be compared as a denominator with 324 tasks.'),
('Evidence','Verbatim extracted-text passages, with source path and SHA-256. Physical PDF page is 1-based; HTML/Markdown PDF page is blank. Extracted text may contain line breaks or encoding artifacts.'),
('Reviewed_findings','Source statements read in context by Codex. AI_CONTEXT_REVIEWED is not a human sign-off or whole-study completion. Read the uncertainty/boundary notes.'),
('End_anchor_candidates','Search hits for endpoint-related sampling. Includes potential false positives from figure displays, background and trailing histories; these hits are not end-anchored classifications.'),
('AUROC_candidates','Source passages mentioning ROC/AUC. May contain AUPRC, development/validation results or unrelated tasks. No automatically guessed AUROC, maximum, family cell or pair is promoted to an analysis result.'),
('Comparison','Blind comparison worksheet. Existing/Claude values deliberately blank. Study ID + Field are join keys. A difference is interpretable only after matching the same cohort/task/input/evaluation and review status.'),
('미작성된 분석','AUROC_records/AUROC_pairs/Reporting의 확정 코딩 및 전체 과제 경계가 미완료이므로 원고 도판 수치와 동일하다고 주장하지 않음. 비교용 새 근거 추출본이며 분석 재현 패키지가 아님.'),
('시간 구분','Input grid width, history length, prediction update interval, endpoint offset and death horizon are separate. No numeric horizon is assigned to eventual encounter mortality. One calendar year is not silently converted to 365 days.'),
('출처 우선순위','PDF -> article HTML -> stored full-text Markdown. Supplementary files were not exhaustively inventoried/reviewed. No passage-search miss is coded as absent.'),
('재생성','Python 3 + openpyxl, bibtexparser >=2, beautifulsoup4; pdftotext. Run tools/codex_af1_harvest_sources.py, tools/codex_af1_collect_evidence.py, tools/codex_af1_review_selected.py, tools/build_codex_additional_file_1.py in that order.'),
('생성 시각',datetime.now(timezone.utc).isoformat()),
]
sheet('README',['Item','Explanation'],readme,{'Item':32,'Explanation':125})
cols=[('Studies','Study #','Roster join key; reused only for matching studies, not for importing answers.'),('Studies','Candidate: *','Automatically retrieved source mentions, with potential false positives. Not adjudicated.'),('Field_extraction','Candidate value / passage','Candidate normalized mentions or first source passage; evidence IDs retain all candidates.'),('Field_extraction','Selected reviewed value','Only present for selected statements actually read in context.'),('Tasks','Task ID','New CX study/context ID. No correspondence to old task IDs is assumed.'),('Tasks','First prediction / Update / History / Death horizon (h)','Hours only when the selected source supports the value. Blank means unresolved or not applicable; consult label reference and notes.'),('Tasks','Boundary status','Selected context or provisional context; incomplete task enumeration.'),('Evidence','PDF page','Physical PDF page, starting at 1. Blank for HTML/Markdown.'),('Evidence','Quote','Extracted source text, not paraphrase. Underlying file is identified by SHA-256.'),('Source_manifest','SHA256','Digest of original local source bytes, including symlink target bytes.'),('Comparison','Claude value','Blank for user comparison; never imported from the pre-existing workbook.')]
for f in fields:cols.append(('Field_extraction',f,'Study-field extraction topic. Some fields have several task/input contexts; passages must be disambiguated before final coding.'))
sheet('Columns',['Sheet','Column / topic','Definition'],cols,{'Definition':100})
srows=[]
for m in roster:
 sid=m['study_id']; reviewed=sum(f['study_id']==sid for f in review['findings'])
 srows.append([sid,m['study'],m['title'],m['venue'],m['year'],m['identifier'],m['bibkey'],'SELECTED_FIELDS_AI_REVIEWED' if reviewed else 'AUTOMATIC_CANDIDATES_ONLY',reviewed,m['source_type'],m['source']]+[preview(bycell[sid,f]) for f in fields])
sheet('Studies',['Study #','Study','Title','Journal / proceedings','Year','DOI / PMID','Bib key','Review status','Selected reviewed findings','Source format','Source path']+['Candidate: '+f for f in fields],srows,{'Title':65,'Study':28,'Review status':32,'Source path':60})
fr=[]
for c in coverage:
 f=byfinding.get((c['study_id'],c['field']));fr.append([c['study_id'],rr[c['study_id']]['study'],c['field'],preview(c),c['status'],'; '.join(c['evidence_ids']),f['value'] if f else '',f['review_status'] if f else 'NOT_CONTEXT_REVIEWED',f['evidence_ids'] if f else '',f['note'] if f else 'Candidates may refer to other tasks, comparators or background.'])
sheet('Field_extraction',['Study #','Study','Field','Candidate value / passage','Candidate status','Candidate evidence IDs','Selected reviewed value','Reviewed status','Reviewed evidence ID','Notes'],fr,{'Candidate value / passage':75,'Selected reviewed value':75,'Candidate evidence IDs':35})
tkeys=['task_id','study_id','bibkey','task_context','design','first_prediction_h','update_h','history_h','history_geometry','mortality_label','label_reference','death_horizon_h','evaluation_records','evidence_ids','boundary_status','review_status','note']
sheet('Tasks',['Task ID','Study #','Bib key','Selected task / context','Design','First prediction (h)','Update (h)','History (h)','History geometry','Mortality label','Label reference','Death horizon (h)','Evaluation records','Evidence IDs','Boundary status','Review status','Notes'],[[t[k] for k in tkeys] for t in review['tasks']],{'Selected task / context':65,'Notes':90,'Boundary status':65})
sheet('Reviewed_findings',['Study #','Field','Reviewed value','Evidence IDs','Review status','Notes'],[[f['study_id'],f['field'],f['value'],f['evidence_ids'],f['review_status'],f['note']] for f in review['findings']],{'Reviewed value':100,'Notes':85})
exkeys=['evidence_id','study_id','bibkey','field','pdf_page','page_line','quote','status','source','sha256']
es=sheet('Evidence',['Evidence ID','Study #','Bib key','Field','PDF page','Text page line','Quote','Review status','Source path','SHA256'],[[e[k] for k in exkeys] for e in E],{'Quote':120,'Source path':70,'SHA256':68,'Review status':55})
e_row={e['evidence_id']:i+2 for i,e in enumerate(E)}
for row in es.iter_rows(min_row=2):
 row[8].hyperlink='../'+row[8].value;row[8].font=Font(color='0563C1',underline='single',size=10)
for sn,colname in [('Tasks','Evidence IDs'),('Reviewed_findings','Evidence IDs'),('Field_extraction','Candidate evidence IDs')]:
 ws=wb[sn];col=next(c.column for c in ws[1] if c.value==colname)
 for row in ws.iter_rows(min_row=2):
  c=row[col-1]
  if c.value:
   first=c.value.split(';')[0].strip()
   if first in e_row:c.hyperlink=f"#'Evidence'!A{e_row[first]}";c.font=Font(color='0563C1',underline='single',size=10)
sheet('End_anchor_candidates',['Study #','Study','Evidence ID','PDF page','Source passage','Status'],[[e['study_id'],rr[e['study_id']]['study'],e['evidence_id'],e['pdf_page'],e['quote'],'SEARCH HIT ONLY; not a design classification'] for e in E if e['field']=='End-anchored sampling'],{'Source passage':120})
sheet('AUROC_candidates',['Study #','Study','Evidence ID','PDF page','Source passage','Status'],[[e['study_id'],rr[e['study_id']]['study'],e['evidence_id'],e['pdf_page'],e['quote'],'CONTEXT CANDIDATE; no validated numeric/model/metric linkage'] for e in E if e['field']=='AUROC context'],{'Source passage':120})
manifest=[]
for m in roster:
 assert hashlib.sha256((R/m['source']).read_bytes()).hexdigest()==m['sha256']
 manifest.append([m['study_id'],m['bibkey'],m['source_type'],m['source'],m['sha256'],m['text_source'],len((R/m['text_source']).read_text(errors='replace')),'pdftotext reading-order' if m['source_type']=='PDF' else ('HTML article blocks' if m['source_type']=='HTML' else 'Previously stored full text; source-format limitation')])
sheet('Source_manifest',['Study #','Bib key','Source type','Source path','SHA256','Extracted text path','Text characters','Extraction method'],manifest,{'Source path':80,'Extracted text path':90,'SHA256':68})
cr=[]
for row in fr:
 own=row[6] if row[6] else row[3];state=row[7] if row[6] else 'AUTOMATIC_CANDIDATE'
 cr.append([row[0],row[1],row[2],own,state,row[8] if row[6] else row[5],'','','',''])
cs=sheet('Comparison',['Study #','Study','Field','Codex value / passage','Codex status','Codex evidence IDs','Claude value','Claude evidence / locator','Adjudicated value','Reason for difference'],cr,{'Codex value / passage':85,'Claude value':65,'Reason for difference':65})
for row in cs.iter_rows(min_row=2):
 for c in row[6:]:c.fill=PatternFill('solid',fgColor=ORANGE)
counts=Counter(c['status'] for c in coverage);reviewedstudies=len({f['study_id'] for f in review['findings']})
qa=[('Roster studies',len(roster),'183 bibliographic rows; shared scope only'),('PDF sources',sum(m['source_type']=='PDF' for m in roster),'New reading-order text extraction'),('HTML sources',sum(m['source_type']=='HTML' for m in roster),'Article blocks parsed'),('Markdown source fallbacks',sum(m['source_type']=='Markdown fallback' for m in roster),'No physical PDF locator asserted'),('Study-field cells',len(coverage),'183 x 26'),('Candidate evidence rows',len(E)-len(review['evidence']),'Automatically located; not all context-reviewed'),('Selected reviewed evidence rows',len(review['evidence']),'AI source statements only'),('Studies with at least one selected review',reviewedstudies,'Only some fields per study'),('Studies remaining at candidate stage',len(roster)-reviewedstudies,'Not semantically re-extracted'),('Selected task/context rows',len(review['tasks']),'NOT full corpus task count'),('Final complete study extractions',0,'No whole-study completion claimed'),('Human approvals',0,'No human review claimed'),('All evidence references valid','PASS','Checked before save'),('Source hashes','PASS','Every original source rehashed'),('Original workbook preserved','PASS',oldsha)]
sheet('QA',['Check','Result','Meaning / detail'],qa,{'Meaning / detail':110,'Check':50})
# Structural and provenance verification.
assert len(roster)==183 and len(set(rr))==183
assert len(coverage)==183*26 and len(eid)==len(E)
assert len(set(t['task_id'] for t in review['tasks']))==len(review['tasks'])
for c in coverage:
 assert all(x in eid for x in c['evidence_ids'])
for t in review['tasks']:
 assert t['study_id'] in rr
 assert all(x.strip() in eid for x in t['evidence_ids'].split(';'))
 assert t['death_horizon_h'] is None or t['label_reference']!='Hospital encounter end'
for q in review['evidence']:
 source=(R/rr[q['study_id']]['text_source']).read_text(errors='replace');assert q['quote'] in source
wb.save(OUT)
with zipfile.ZipFile(OUT) as z:assert z.testzip() is None
check=openpyxl.load_workbook(OUT,read_only=True)
assert check['Studies'].max_row==184 and check['Tasks'].max_row==24 and check['Evidence'].max_row==len(E)+1
assert hashlib.sha256(original.read_bytes()).hexdigest()==oldsha
report={'output':str(OUT.relative_to(R)),'sha256':hashlib.sha256(OUT.read_bytes()).hexdigest(),'size_bytes':OUT.stat().st_size,'sheet_rows':{s.title:s.max_row-1 for s in check},'studies':183,'semantic_study_extractions_complete':0,'studies_with_selected_AI_review':reviewedstudies,'selected_reviewed_findings':len(review['findings']),'task_contexts_not_full_task_count':len(review['tasks']),'source_types':dict(Counter(m['source_type'] for m in roster)),'original_workbook_unchanged_sha256':oldsha,'validation':'PASS','limitations':['Automatic evidence candidates are not final coded answers.','Only selected fields in 10 studies context-reviewed.','All task boundaries, model/metric records and exclusions are not re-extracted.','No exhaustive supplement review or independent human review.']}
(O/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False,indent=2))
