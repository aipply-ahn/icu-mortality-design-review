"""Reconcile the actually coded part of the independent draft with Claude's AF1.
Creates a source-quoted discrepancy ledger, exact Claude-cell patch proposals,
and a revised COPY of the Codex draft. Neither input workbook is overwritten.
"""
from pathlib import Path
from collections import Counter,defaultdict
from copy import deepcopy
import json,re,hashlib,zipfile
import openpyxl
from openpyxl.styles import Font,Alignment,PatternFill
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter
R=Path(__file__).resolve().parents[1];O=R/'results/derived/codex_af1_recheck_20261023';O.mkdir(exist_ok=True)
B=R/'results/derived/codex_independent_af1_20261023'
CFILE=R/'paper/Additional_File_1_studies_and_tasks.xlsx';XFILE=R/'paper_backup/2026-10_additional_file_1_codex_independent_check/Additional_File_1_Codex_independent_DRAFT.xlsx'
EOUT=R/'paper_backup/2026-10_additional_file_1_codex_independent_check/Additional_File_1_Codex_Claude_correction_evidence.xlsx';XOUT=R/'paper_backup/2026-10_additional_file_1_codex_independent_check/Additional_File_1_Codex_independent_RECHECKED.xlsx'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputhash={str(p.relative_to(R)):sha(p) for p in [CFILE,XFILE]}
roster=json.loads((B/'roster.json').read_text());rr={s['study_id']:s for s in roster};bk={s['bibkey']:s for s in roster}
old=json.loads((B/'selected_review.json').read_text());review=deepcopy(old)
claude=openpyxl.load_workbook(CFILE,read_only=False);codex=openpyxl.load_workbook(XFILE)
indexes={};headers={}
for ws in claude:
 h=[c.value for c in ws[1]];headers[ws.title]={v:i+1 for i,v in enumerate(h)}
 if 'Task ID' in h:key='Task ID'
 elif 'Study #' in h:key='Study #'
 else:continue
 d=defaultdict(list)
 for row in ws.iter_rows(min_row=2):d[row[h.index(key)].value].append(row[0].row)
 indexes[ws.title]=(key,d)
E=[];cases=[];patches=[];xpatches=[]
def q(sid,pat,after=570,before=100,occ=0,section=''):
 m=rr[sid];t=(R/m['text_source']).read_text(errors='replace')
 hits=list(re.finditer(pat.replace(' ',r'\s+'),t,re.I|re.S));assert hits,(sid,pat)
 hit=hits[occ];a=max(0,hit.start()-before);b=min(len(t),hit.end()+after)
 eid=f'RC-E{len(E)+1:03d}'
 E.append({'evidence_id':eid,'study_id':sid,'source':m['source'],'source_sha256':m['sha256'],'text_source':m['text_source'],'pdf_page':t[:hit.start()].count('\f')+1 if m['source_type']=='PDF' else None,'section':section,'quote':t[a:b],'anchor':hit.group(),'source_offset':hit.start()})
 return eid
def case(sid,topic,xold,cold,verdict,resolved,reason,ev,impact='',status='SOURCE_RECHECKED'):
 cid=f'RC-{len(cases)+1:03d}';cases.append(dict(case_id=cid,study_id=sid,study=rr[sid]['study'],topic=topic,codex_before=xold,claude_before=cold,decision=verdict,resolved_value=resolved,rationale=reason,evidence_ids=ev,impact=impact,status=status));return cid
def prop(cid,sheet,key,col,value,mode='SUPPORTED',note=''):
 ws=claude[sheet];hh=headers[sheet];ixkey,ix=indexes[sheet]
 targets=ix.get(key,[]);assert targets,(sheet,key,col)
 for row in targets:
  cell=ws.cell(row,hh[col]);before=cell.value
  if before==value:continue
  patches.append(dict(case_id=cid,sheet=sheet,key_type=ixkey,key=key,cell=cell.coordinate,column=col,old=before,new=value,status=mode,applied=False,note=note))
def alltaskprop(cid,sid,col,value,mode='SUPPORTED',note=''):
 ws=claude['Tasks'];h=headers['Tasks']
 for row in ws.iter_rows(min_row=2):
  if row[h['Study #']-1].value==sid:prop(cid,'Tasks',row[h['Task ID']-1].value,col,value,mode,note)
def allreportprop(cid,sid,col,value,mode='SUPPORTED',note=''):
 ws=claude['Reporting'];h=headers['Reporting']
 for row in ws.iter_rows(min_row=2):
  if row[h['Study #']-1].value==sid:prop(cid,'Reporting',row[h['Task ID']-1].value,col,value,mode,note)
def xt(cid,tid,field,value):
 t=next(t for t in review['tasks'] if t['task_id']==tid);before=t[field]
 if before!=value:xpatches.append(dict(case_id=cid,entity='Tasks',key=tid,field=field,old=before,new=value));t[field]=value
 return t
def xf(cid,sid,field,value,note=None):
 f=next(f for f in review['findings'] if f['study_id']==sid and f['field']==field)
 xpatches.append(dict(case_id=cid,entity='Reviewed_findings',key=f'{sid}|{field}',field='value',old=f['value'],new=value));f['value']=value
 if note is not None:f['note']=note

# Every substantive decision below was made after rereading the named source context.
o1=q('R56',r'4\.2\.1 Task 1: Mortality prediction',after=900,section='4.2.1 and 4.2.2')
o2=q('R56',r'Table 1: Performance in prediction task 1',after=1120,section='Table 1; 5.1; sensitivity Fig. 3')
o3=q('R56',r'Formally, we now use the complete time.series',after=1000,section='4.2.2 complete-stay evaluation')
o4=q('R56',r'Figure 4: Sensitivity of prediction performance',after=220,section='Figure 4 caption (ICU wording)')
o5=q('R56',r'The preprocessed dataset contains 31,895 ICU stays',after=530,section='4.1 label prevalence')
o6=q('R56',r'For each ICU\s+stay, we extracted features',after=350,section='4.1 preprocessing')
a=case('R56','주 분석과 민감도 분석','Task 1 = Repeated prediction, update 2 h','Task 1 = single time at 48 h','CORRECT_CODEX','Single-time-point prognosis; first=48 h; history=48 h; update=N/A','Table 1 is the 48 h primary analysis. Figure 3 separately varies the available prefix. Sensitivity time points do not by themselves redefine the primary task.',[o1,o2])
for field,val in [('design','Single-time-point prognosis'),('first_prediction_h',48),('update_h',None),('history_h',48),('history_geometry','First 48 h; separate prefix-length sensitivity analysis'),('evaluation_records','One record per eligible stay for Table 1; separate 12–48 h sensitivity display')]:xt(a,'CX-R56-T01',field,val)
xt(a,'CX-R56-T01','note','Primary task corrected to 48 h single-time-point prognosis. Figure 3 evaluates shorter prefixes separately.')
b=case('R56','Complete-stay task design','Repeated prediction','End-anchored prediction','CORRECT_CLAUDE','Repeated prediction; every 2 h; endpoint-relative display, all time steps','The source explicitly uses the complete time series in both training and evaluation and aggregates across all time steps. An endpoint-relative horizontal axis is not a single endpoint-only record.',[o3],impact='If accepted alone: 46 -> 47 repeated tasks; 37 -> 36 end-anchored tasks; total 324 unchanged. Figures 4/6/7A and End_anchored require rebuilding.')
prop(b,'Tasks','R56-T02','Design','Repeated prediction');prop(b,'Tasks','R56-T02','6B. When is the prediction made','Repeatedly, at a set repeat interval');prop(b,'Tasks','R56-T02','6B. Detail','every 2 h');prop(b,'Reporting','R56-T02','Design','Repeated prediction')
prop(b,'Studies','R56','Repeated prediction tasks',1);prop(b,'Studies','R56','End-anchored prediction tasks',0)
prop(b,'Tasks','R56-T02','6A. Detail','Minimum total stay 48 h; prediction-specific risk-set rule needs adjudication','REQUIRES_RISK_SET_ADJUDICATION','Do not replace endpoint sampling with an unsupported survivor-risk-set assumption.')
c=case('R56','Mortality event scope','In-hospital death without qualification','Sources disagree','CORRECT_CODEX_KEEP_CLAUDE_UNCERTAINTY','Source conflict: predominantly in-hospital wording; ICU wording in task 2 and Figure 4 caption','Sections 4.2.1/5.2 and the figure caption do not use the same ICU/hospital terminology. Do not resolve a source inconsistency by counting mentions.',[o1,o3,o4,o5])
for tid in ('CX-R56-T01','CX-R56-T02'):xt(c,tid,'mortality_label','Hospital/ICU wording conflict in source; outcome intended as in-hospital mortality');xt(c,tid,'label_reference','Encounter end; ICU versus hospital wording conflict')
d=case('R56','Main-model input and missingness','2 h sequential input; forward-backward linear imputation','Summary input; missingness not stated','CORRECT_CLAUDE_MAIN_INPUT','Proposed AttDMM uses sequential 2 h input; forward-backward linear imputation','The article distinguishes summary-statistic MLP/RF comparators from the proposed AttDMM. Proposed-model input must not inherit the first comparator input.',[o6,o2],impact='Main-input selection and Figure 5D/E must be updated together; imputation must not imply train-only fitting.')
for col,v in [('Form of the EHR data (first input)','Values on a time grid'),('Grid width','every 2 h or longer'),('Missing values filled by','Interpolation')]:prop(d,'Studies','R56',col,v,'SUPPORTED_IF_PROPOSED_MODEL_IS_MAIN')
for col,v in [('D. Form of the EHR data','Values on a time grid'),('D. Grid width','every 2 h or longer'),('E. Missing values','Filled in'),('E. Filled by','Interpolation')]:alltaskprop(d,'R56',col,v,'SUPPORTED_IF_PROPOSED_MODEL_IS_MAIN')
allreportprop(d,'R56','F. Missing-value handling','Stated')
e=case('R56','AUPRC accompanied by death rate','Not separately coded in Codex','AUPRC with death rate = no','CORRECT_CLAUDE','yes / Stated','The same report gives 3,311/31,895 deaths (10.38%) and both task AUROC/AUPRC tables. This is reporting presence, not proof that ICU/hospital label ambiguity is resolved.',[o5,o2])
prop(e,'Studies','R56','AUPRC with the death rate','yes');allreportprop(e,'R56','G. AUPRC with the death rate (study)','Stated');alltaskprop(e,'R56','J. Results reported','AUROC for the task; AUPRC with the death rate')
# Ma: distinguish 24h time-series trajectory from the 48h laboratory lookback.
m1=q('R26',r'For infrequently performed laboratory tests',after=510,section='Laboratory Work')
m2=q('R26',r'For 12.hour windows, predictions are made every 12 hours',after=270,section='Statistical analysis / sensitivity')
m3=q('R26',r'We ended up with 3,763 unique patients',after=400,section='Patient cohort')
m4=q('R26',r'we encoded a missing value with this number',before=330,after=650,section='Missing Values')
f=case('R26','History scope','History = 24 h only for each context','Combined histories, 24;48 h','CORRECT_CODEX','24 h trajectory history plus 48 h laboratory lookback','The prediction trajectory uses 24 h, but supplied laboratory variables can come from the trailing 48 h. Both must be retained when describing the whole input.',[m1,m2])
for tid in ('CX-R26-T01','CX-R26-T02','CX-R26-T03'):
 xt(f,tid,'history_h','24; 48');xt(f,tid,'history_geometry','24 h time-series trajectory + trailing 48 h laboratory lookup')
xf(f,'R26','History','24 h trajectory window plus a separate 48 h laboratory lookback','Distinguish the trajectory duration from the maximum lookback of all supplied predictors.')
g=case('R26','First prediction for 12/24 h schedules','Blank for sensitivity schedules','First prediction 24 h','KEEP_UNRESOLVED_NO_FORCED_CHANGE','24 h is explicit for the main 6 h schedule; first time for other schedules not separately specified in the read passages','The text gives repeat intervals for sensitivity analyses; inheritance of their first time is a coding assumption. Preserve the distinction.',[m2],status='ASSUMPTION_REQUIRES_ADJUDICATION')
h=case('R26','Cohort size','4,945 ICU visits (4,472 hospitalizations); unique-patient count omitted','Largest cohort blank','CORRECT_CLAUDE_AND_ENRICH_CODEX','3,763 unique patients; 4,945 ICU visits; 4,472 hospitalizations','The workbook allows patients or ICU stays. Store 4,945 ICU stays with an explicit unit note; do not call 4,945 unique patients.',[m3])
prop(h,'Studies','R26','Largest cohort',4945,note='Unit: ICU visits; 3,763 unique patients / 4,472 hospitalizations.');alltaskprop(h,'R26','C. Largest cohort',4945,note='ICU visits, not unique patients.')
xf(h,'R26','Cohort size','3,763 unique patients; 4,945 ICU visits across 4,472 hospitalizations; 74,067 observational units')
i=case('R26','Missing-value handling','Not adjudicated previously','Not stated','CORRECT_CLAUDE_REPORTING','Missingness explicitly handled with a -1000 sentinel; sparse time-series functions also coded missing','This is sentinel encoding for tree models, not physiological-value imputation. Reporting presence is certain; coding it as Filled in versus missingness encoding depends on the codebook.',[m4],impact='Figure 8 missing-value reporting changes. Figure 5E category needs codebook adjudication.')
allreportprop(i,'R26','F. Missing-value handling','Stated')
prop(i,'Studies','R26','Missing values filled by','A fixed value (-1000 missingness sentinel)','CATEGORY_DECISION_REQUIRED','Do not label as physiological imputation without preserving sentinel semantics.')
# Shickel: compare the same primary outcome and report-level restrictions.
s1=q('R28',r'There were 33,953 distinct',after=1200,section='Methods: Cohort selection') if False else q('R28',r'there were 33,953 distinct',after=1200,section='Methods: cohort selection')
s2=q('R28',r'To predict in.hospital mortality, we made predictions every hour',after=950,section='Methods: task / follow-up')
s3=q('R28',r'In addition to using all 14 variables in our primary DeepSOFA model',after=330,section='Results: main model')
s4=q('R28',r'learning models \(logistic regression, random forest\)',before=210,after=450,section='Methods: comparison algorithms')
s5=q('R28',r'had a mean AUC for the entire ICU stay of 0\.90',after=420,section='Abstract: AUROC result')
j=case('R28','Task identity across validation datasets','Two contexts named UFHealth and MIMIC','One hourlyIHM task','ALIGN_UNIT_NOT_VALUE_ERROR','Two evaluation contexts map to the same canonical R28-T01; not two proven distinct tasks','The independent draft retained evaluation contexts rather than enumerating finalized tasks. Do not infer a task-count disagreement from its two rows.',[s2,s3])
k=case('R28','Death label / reference','In-hospital death; hospital encounter end','Several starting points / several settings combined','CORRECT_CLAUDE','Death before the end of the hospital stay; hospital death','The methods explicitly follow hospital outcomes after ICU transfer. ICU discharge is a stopping rule for predictions; it is not a second mortality label.',[s2])
prop(k,'Tasks','R28-T01','6D. What counts as death','Death before the end of the stay');prop(k,'Tasks','R28-T01','6D. Detail','hospital stay');prop(k,'Tasks','R28-T01','Place of death counted','Hospital death')
l=case('R28','Cohort restrictions','Not previously encoded in selected Codex findings','No cohort rule stated','CORRECT_CLAUDE','Age >=18; ICU stay 4 h–30 d; MAP and PaO2 or SpO2 required','Both cohorts have explicit selection criteria. A 4 h minimum also explains why predictions before hour 4 can be conditioned on future total stay.',[s1])
prop(l,'Studies','R28','Cohort rules','A minimum ICU stay; A lower age limit; Required measurements');prop(l,'Studies','R28','Cohort restrictions as reported','Age >=18; ICU stay 4 h–30 d; MAP and either PaO2 or SpO2 measured; identical criteria in both cohorts')
alltaskprop(l,'R28','A. Cohort rules','A minimum ICU stay; A lower age limit; Required measurements')
mm=case('R28','Largest cohort','Not previously coded','Blank','CORRECT_CLAUDE','48,948 MIMIC ICU stays; UFHealth 36,216 ICU stays','Use ICU stays as the unit, not 35,993 or 27,660 unique-patient counts.',[s1])
prop(mm,'Studies','R28','Largest cohort',48948,note='ICU stays; two cohorts reported separately in source.');alltaskprop(mm,'R28','C. Largest cohort',48948,note='ICU stays.')
n=case('R28','Model comparison / families','Not previously coded','No comparison; Deep learning only','CORRECT_CLAUDE','Models compared: yes; Deep learning, Regression, Tree ensemble, Clinical-score comparator','Source compares DeepSOFA with SOFA and additionally logistic-regression/random-forest models. Per-model confidence intervals are not a confidence interval of a paired difference.',[s3,s4,s5],impact='Reassess Figure 8 comparison-item applicability; no assumption that a paired-difference CI was reported.')
prop(n,'Studies','R28','Two or more models compared','yes');alltaskprop(n,'R28','H. Models compared','yes')
alg='Deep learning; Regression; Tree ensemble; Clinical score, as a comparator';prop(n,'Studies','R28','Algorithm families',alg);alltaskprop(n,'R28','G. Algorithm families',alg)
o=case('R28','AUROC reporting versus largest numeric AUROC','No numeric AUROC adjudicated','AUROC not stated / no results','CORRECT_CLAUDE_REPORTING_KEEP_MAXIMUM_UNRESOLVED','AUROC reported; exact largest eligible task-model-evaluation AUROC needs separate adjudication','The article reports a mean AUC 0.90 and time-specific AUCs. They must not be silently conflated as one largest number. Reporting presence is nevertheless unambiguous.',[s5],impact='Update Figure 8 AUROC-reporting flag; do not manufacture AUROC_records/AUROC_pairs from the mean.')
allreportprop(o,'R28','G. AUROC reported (study)','Stated');prop(o,'Tasks','R28-T01','J. Results reported','AUROC for the task')
# Harutyunyan: main benchmarks versus the 24 h score comparator, and actual reporting.
h1=q('R24',r'we compare our baselines with the traditional scores like SAPS',after=520,section='Results: 24 h clinical-score comparison')
h2=q('R24',r'we informally visualize calibration for mortality and decompensation',before=250,after=520,section='Calibration and reliability plots')
h3=q('R24',r'The decompensation rate is 2\.06%',after=600,section='Decompensation label prevalence and AUC-PR')
h4=q('R24',r'The resulting mortality rate is 13\.23%',after=280,section='In-hospital mortality prevalence')
h5=q('R24',r'For our logistic regression baselines, we use',after=1450,section='Logistic-regression input')
h6=q('R24',r'first 48 hours of an ICU stay',before=110,after=700,section='Named mortality benchmarks')
p=case('R24','Missing 24 h clinical-score context','Only IHM48 and DEC24 contexts listed','Additional IHM24score context present','ENRICH_CODEX_KEEP_CLAUDE_CONTEXT','Retain IHM24score separately under the existing history-sensitive task convention','The source explicitly evaluates clinical scores computed from first-24-hour inputs. Whether an input-only change is a task boundary is a codebook convention; the 24 h history is real.',[h1,h6],impact='Add an independently documented selected context; do not claim a new study or new final corpus task count.')
new=deepcopy(review['tasks'][0]);new.update(task_id='CX-R24-T03',task_context='24 h SAPS clinical-score comparator',design='Single-time-point prognosis',first_prediction_h=24,update_h=None,history_h=24,history_geometry='First 24 h (clinical-score comparator)',mortality_label='In-hospital death',label_reference='Hospital encounter end',death_horizon_h=None,evaluation_records='One score per stay; cohort derived for mortality benchmark',evidence_ids=h1,boundary_status='SOURCE_CONTEXT; map to R24-T02 under existing codebook',note='Added on reconciliation: distinct 24 h clinical-score input, not a third named benchmark in the source.');review['tasks'].append(new)
xpatches.append(dict(case_id=p,entity='Tasks',key=new['task_id'],field='ADD_CONTEXT',old=None,new=new))
qc=case('R24','Calibration reported','Not previously coded','no','CORRECT_CLAUDE','yes; calibration reliability plots (no formal scalar calibration metric)','The source explicitly reports informal reliability plots. No formal calibration measure does not mean no calibration assessment.',[h2])
prop(qc,'Studies','R24','Calibration reported','yes');allreportprop(qc,'R24','G. Calibration reported (study)','Stated')
for tid in ['R24-T01','R24-T02','R24-T03']:
 ws=claude['Tasks'];row=indexes['Tasks'][1][tid][0];before=ws.cell(row,headers['Tasks']['J. Results reported']).value or '';prop(qc,'Tasks',tid,'J. Results reported',before+'; Calibration' if before else 'Calibration')
r=case('R24','AUPRC with death rate','Not previously coded','no','CORRECT_CLAUDE','yes; 2.06% decompensation event rate plus AUC-PR; 13.23% hospital mortality','Both metrics and task-specific prevalence are in the report. The workbook propagates study reporting properties to all its tasks.',[h3,h4])
prop(r,'Studies','R24','AUPRC with the death rate','yes');allreportprop(r,'R24','G. AUPRC with the death rate (study)','Stated')
for tid in ['R24-T01','R24-T02','R24-T03']:
 ws=claude['Tasks'];row=indexes['Tasks'][1][tid][0];before=ws.cell(row,headers['Tasks']['J. Results reported']).value or '';prop(r,'Tasks',tid,'J. Results reported',before+'; Calibration; AUPRC with the death rate')
s=case('R24','Input context for summary values / mean imputation','Automatic candidates also mention hourly LSTM input','Summary input; mean imputation; standardized','DIFFERENT_INPUT_CONTEXT_NOT_AUTOMATIC_ERROR','Keep LR summary-input coding when LR is the selected input; main-input choice must be documented','The source explicitly specifies summary statistics, training-set mean imputation and standardization for LR, and separately sequential inputs for LSTMs. A raw keyword difference is not evidence that the LR coding is wrong.',[h5],status='MAIN_INPUT_SELECTION_REQUIRED')
# Feng: proposed model input versus baseline, metric precision.
f1=q('R22',r'For deep learning models, we represent time.variant features as a sequence',after=1500,section='Clinical-information preprocessing')
f2=q('R22',r'all the categorical clinical features are one.hot encoded',before=250,after=260,section='Categorical coding')
f3=q('R22',r'TABLE II',after=850,section='Mortality Table II; Gated-DCMN AUROC 0.9195')
f4=q('R22',r'around 1\.6% of ICU stays',after=170,section='Cohort short-window death prevalence')
t=case('R22','Proposed DCMN input / preprocessing','2 h sequence; last-value reducer; forward fill; mask; min-max / one-hot','Summary; imputation/scaling not stated','CORRECT_CLAUDE_MAIN_INPUT','For DCMN main input: 2 h grid; forward fill and mask; normalized / one-hot coded','The cited preprocessing is explicitly attached to DCMN memory encoders. The summary representation belongs to conventional baselines. Confirm which main input the review selects.',[f1,f2],impact='Requires main-input selection to be retained with the correction, and Figure 5D–F / Figure 8 reporting to be synchronized.')
for col,v in [('Form of the EHR data (first input)','Values on a time grid'),('Grid width','every 2 h or longer'),('Missing values filled by','Carry the last value forward'),('Also 0/1 missingness flag','yes'),('Scaling or coding','Normalised or standardised; One-hot coded')]:prop(t,'Studies','R22',col,v,'SUPPORTED_IF_PROPOSED_MODEL_IS_MAIN')
for col,v in [('D. Form of the EHR data','Values on a time grid'),('D. Grid width','every 2 h or longer'),('E. Missing values','Filled in'),('E. Filled by','Carry the last value forward'),('E. 0/1 missingness flag','yes'),('F. Scaling or coding','Normalised or standardised; One-hot coded')]:alltaskprop(t,'R22',col,v,'SUPPORTED_IF_PROPOSED_MODEL_IS_MAIN')
allreportprop(t,'R22','F. Missing-value handling','Stated');allreportprop(t,'R22','F. Value transformation','Stated')
u=case('R22','Largest AUROC precision','Not previously adjudicated','Studies/Tasks 0.919; AUROC_records already 0.9195','CORRECT_CLAUDE_DISPLAY_PRECISION','Store 0.9195; display 0.920 if three decimal half-up rounding is required','Table II and AUROC_records agree on 0.9195. Truncating/rounding that as 0.919 loses the source precision. No AUROC_records value or pair difference is changed.',[f3],impact='This corrects summary precision; no new pair effects are inferred.')
prop(u,'Studies','R22','Largest AUROC',0.9195);prop(u,'Tasks','R22-T01','Largest AUROC of the task',0.9195)
v=case('R22','AUPRC with death rate','Not previously adjudicated','no','CORRECT_CLAUDE','yes; short-window death prevalence about 1.6%, AU-PRC Table II','Mortality prevalence and AU-PRC are reported for the same short-term mortality experiment.',[f3,f4])
prop(v,'Studies','R22','AUPRC with the death rate','yes');allreportprop(v,'R22','G. AUPRC with the death rate (study)','Stated')
ws=claude['Tasks'];row=indexes['Tasks'][1]['R22-T01'][0];before=ws.cell(row,headers['Tasks']['J. Results reported']).value;prop(v,'Tasks','R22-T01','J. Results reported',before+'; AUPRC with the death rate')
# Yu: record eligibility versus unstated prediction schedule; final classifier versus encoder.
y1=q('R32',r'we do not generate any instance for the patient whose admission record is shorter than the history window',after=470,section='5.1 Sampling Strategy')
y2=q('R32',r'We set the length of history window to 48 hours',after=520,section='5.3 Experimental Settings')
y3=q('R32',r'we keep all positive instances and down.sample an equal number of negative instances',after=450,section='Training versus test sampling')
y4=q('R32',r'we propose to learn word representations',after=300,section='Representation') if False else q('R32',r'framework looks back in time for a fixed time span',after=500,section='History construction')
y5=q('R32',r'final logistic regression models',before=500,after=220,section='Encoder versus final classifier')
w=case('R32','Prediction schedule / input block','Repeated; update interval unresolved; 48 h history','Repeated; repeat interval blank; 48 h history','SEMANTIC_AGREEMENT','Both agree that repetition exists and the exact repeat interval is unresolved','Eight blocks in 48 h gives a 6 h input block, not a proven 6 h prediction-update interval.',[y2,y3])
z=case('R32','Minimum record-length restriction','Moving 48 h windows; shorter records excluded','No cohort rule stated','CORRECT_CLAUDE','Admission record at least 48 h for chosen history configuration','The source explicitly excludes admission records shorter than the history. Hospital-admission record duration is not automatically ICU length of stay; use an explicit other record restriction. Prediction-specific risk-set semantics remain unresolved.',[y1,y2])
prop(z,'Studies','R32','Cohort rules','Another rule only',note='Admission-record length is not proven to equal ICU length of stay.');prop(z,'Studies','R32','Cohort restrictions as reported','No instances for records shorter than chosen history window; chosen history 48 h');alltaskprop(z,'R32','A. Cohort rules','Another rule only',note='Explicit record-length restriction; do not silently call it minimum ICU stay.')
aa=case('R32','Algorithm taxonomy','LSTM representation + logistic classifier','Regression','TAXONOMY_SCOPE_NOT_RESOLVED','LSTM encoder and logistic final classifier both explicitly reported','An encoder-family field and final-classifier-family field can legitimately differ. Do not change the review classification without specifying which axis it counts.',[y5],status='TAXONOMY_RULE_REQUIRED')
# Houthooft: uncertainty resolved, but patient/sample totals conflict.
a1=q('R7',r'For training the different machine learning models, repeated',after=1450,section='4.1: validation, final cohort, raw scaling')
a2=q('R7',r'Before evaluating the models \(SVM, ANN, RF, k.NN and',after=900,section='4.2 Patient mortality prediction')
a3=q('R7',r'only a small fraction of the patients do not\s+survive their ICU stay',before=100,after=260,section='4.2 ICU mortality label')
a4=q('R7',r'A secondary dataset was created',after=820,section='3.4 Moving window')
a5=q('R7',r'first five to make moving window predictions',before=250,after=100,section='Moving-window history') if False else q('R7',r'from the previous five to make moving window predictions',before=200,after=120,section='Moving-window history')
ab=case('R7','Mortality scope and first moving-window prediction','ICU scope unresolved; moving first time blank','ICU death; first moving prediction120 h','CORRECT_CODEX','ICU death; windows first cover days 1–5, then advance daily; first prediction120 h','The source explicitly discusses failure to survive the ICU stay and defines windows beginning with days 1–5.',[a3,a4,a5])
for tid in ('CX-R7-T01','CX-R7-T02'):xt(ab,tid,'mortality_label','ICU death');xt(ab,tid,'label_reference','ICU encounter end')
xt(ab,'CX-R7-T02','first_prediction_h',120)
ac=case('R7','Model comparison / algorithm families','Not previously adjudicated','no comparison; Deep learning + SVM','CORRECT_CLAUDE','Compared SVM, ANN, RF, k-NN and AdaBoost','These models are explicitly evaluated for patient mortality, not merely for LOS regression.',[a2])
prop(ac,'Studies','R7','Two or more models compared','yes');alltaskprop(ac,'R7','H. Models compared','yes')
alg='Deep learning; Tree ensemble; Support vector machine; Other';prop(ac,'Studies','R7','Algorithm families',alg);alltaskprop(ac,'R7','G. Algorithm families',alg)
ad=case('R7','Cohort-size and input-scaling ambiguity','Not previously adjudicated','Cohort size blank; scaling Binned into categories','KEEP_UNRESOLVED_UNIT_AND_INPUT_CONTEXT','14,480 adults before task restrictions; final 3,287 observations in 4.1 versus 3,288 in moving-window section; raw inputs normalized [0,1], SOFA retains [0,4]','Do not replace the blank by an unqualified cohort number. Nor replace SOFA-input coding with raw-input normalization without choosing the same input.',[a1,a4],status='SOURCE_COUNT_CONFLICT_AND_INPUT_RULE_REQUIRED')
# Ghassemi: normalize taxonomy while retaining retrospective interpretation.
g1=q('R5',r'We then ran dynamic outcome prediction in intervals of 12 hours',after=1000,section='3.4 Prediction regimes')
g2=q('R5',r'Admission Baseline Model : A baseline model',after=520,section='Baseline at admission')
g3=q('R5',r'patients are removed from a prediction time if they are discharged or die prior',after=300,section='Appendix A cohort at each prediction time')
ae=case('R5','Retrospective classification taxonomy','Retrospective whole-stay classification (outside the four-category vocabulary)','Single-time-point prognosis with future/whole-stay selection','ALIGN_CODEX_TAXONOMY_KEEP_RETROSPECTIVE_NOTE','Single-time-point prognosis; whole-stay retrospective input, not prospective at-admission prognosis','One full-stay record has one prediction. Retrospective is a subtype and availability warning, not an additional mutually exclusive design category.',[g1])
for ti in ('CX-R5-T07','CX-R5-T08','CX-R5-T09'):xt(ae,ti,'design','Single-time-point prognosis');xt(ae,ti,'note','Retrospective whole-stay record. Single-time-point taxonomy does not imply prospective availability; all-stay notes are required.')
af=case('R5','Admission baseline / first dynamic time','Baseline/dynamic first time blank','Baseline0 h; dynamic12 h','ENRICH_CODEX','Baseline at admission; first dynamic prefix12 h, then every12 h','The baseline is explicitly admission-based and the dynamic model begins with 0–12 h notes. Numeric baseline history0 is a convention for no longitudinal window, not proof that all baseline variables were measured instantaneously.',[g1,g2])
for ti in ('CX-R5-T01','CX-R5-T02','CX-R5-T03'):xt(af,ti,'first_prediction_h',0)
for ti in ('CX-R5-T04','CX-R5-T05','CX-R5-T06'):xt(af,ti,'first_prediction_h',12)
ag=case('R5','Risk set and outcome references','Patients removed after death/discharge; separate 30 d /1 y post-discharge targets','Dynamic predictions; post-discharge label references','SEMANTIC_AGREEMENT','Retain dynamic12 h schedule, whole-stay retrospective sampling, and separate post-discharge labels','Narrative detail and categorical coding describe the same source experiment. Do not turn missing numeric discharge-relative horizons into prediction-relative horizons.',[g1,g3])
# Xie: distinguish a source table hit from an eligible reconstructable task.
x1=q('R142',r'Mortality Prediction',before=180,after=650,section='Table I: mortality row')
ah=case('R142','AUROC table values versus reconstructable task','MIMIC-IV mortality row, 0.867 and0.912; cohort/timing unresolved','No codable task; no linked largest task AUROC','NOT_COMPARABLE_TABLE_CONTEXT_ONLY','Keep table values as unlinked evidence; no new task or comparable AUROC is inferred','A results-table mortality label is insufficient to identify cohort, prediction time, observation history and death window.',[x1],status='TASK_LINKAGE_UNRESOLVED')
h7=q('R24',r'The resulting root cohort has 33,798 unique patients',after=260,section='Root cohort versus task-specific cohorts')
ai=case('R24','Cohort counts use different units','IHM21,139 stays; decompensation3,431,622 prediction instances','Largest cohort blank','KEEP_UNRESOLVED_COHORT_UNIT','IHM21,139 ICU stays; root42,276 ICU stays /33,798 patients; decompensation3,431,622 prediction instances','A root cohort, task-specific unique stays and repeated prediction instances are different units. Do not fill Largest cohort with the number of prediction instances or treat the IHM cohort as necessarily the largest eligible mortality cohort.',[h3,h4,h7],status='MORTALITY_TASK_COHORT_UNIT_ADJUDICATION_REQUIRED')
# Review the separate Claude discrepancy report against the full outcome definitions.
s_hosp=q('R28',r'Discharges to hospice in which death occurred within 7 days',before=100,after=310,section='Methods p.8: hospice outcome extension')
kcase=next(z0 for z0 in cases if z0['case_id']==k)
kcase.update(decision='WITHDRAW_CODEX_PROPOSAL_KEEP_CLAUDE_COMPOSITE',resolved_value='Composite: in-hospital death OR hospice-discharge death within7 days; multiple label references',rationale='The prior Codex review missed the explicit hospice extension on physical PDF p.8. Hospital follow-up on p.7 does not supersede this outcome definition. Withdraw the proposal to simplify the outcome to hospital death only.',evidence_ids=[s2,s_hosp],impact='No change to Claude outcome category; correct Codex label and retain discharge-relative7-day component.')
patches=[pp for pp in patches if pp['case_id']!=k]
for tid0 in ('CX-R28-T01','CX-R28-T02'):
 xt(k,tid0,'mortality_label','In-hospital death OR death within7 days after hospice discharge')
 xt(k,tid0,'label_reference','Composite: hospital encounter end and hospice-discharge-relative7 days')
 xt(k,tid0,'note','Outcome includes hospice deaths within7 days after discharge (PDF p.8). Two evaluation cohorts map to one canonical task; this does not create a separate168 h prediction horizon.')
xf(k,'R28','Mortality label','In-hospital death plus hospice-discharge death within7 days; composite event scope and label reference','Prior hospital-only correction withdrawn after reading complete outcome definition on physical PDF p.8.')
bcase=next(z0 for z0 in cases if z0['case_id']==b)
bcase.update(decision='DESIGN_PRIORITY_RULE_UNRESOLVED',resolved_value='Two-hour repeated predictions; end-relative performance curves restricted to−120..0 h. Overall aggregate uses all time steps per source; exact support beyond displayed offsets needs clarification.',rationale='The Claude report correctly points out the−120..0 h lead-time restriction; the prior Codex decision underweighted it. Conversely, the source evaluates multiple time steps, so a literal one-record-per-stay description is not supported. End-relative selection/display and prediction multiplicity are different axes. Neither label alone resolves the codebook conflict.',status='CODEBOOK_ADJUDICATION_REQUIRED',impact='Do not apply design recoding automatically. Keep current counts until a documented category-priority rule is applied consistently; update the one-record description or the category membership accordingly.')
for pp in patches:
 if pp['case_id']==b and pp['status']=='SUPPORTED':
  pp['status']='REQUIRES_DESIGN_PRIORITY_DECISION';pp['note']='Conditional alternative only. Current source supports repeated time points and end-relative analysis. No automatic design/count change.'
xt(b,'CX-R56-T02','design','Unresolved grouping: repeated predictions with end-relative evaluation')
xt(b,'CX-R56-T02','boundary_status','CODEBOOK_ADJUDICATION_REQUIRED: multiplicity versus end-relative analysis priority')
xt(b,'CX-R56-T02','evaluation_records','Performance reported every2 h; lead-time curves−120..0 h; overall score aggregates all time steps per source. Scope of earlier offsets in aggregate not separately resolved.')
xt(b,'CX-R56-T02','note','Both reports have part of the evidence. Repetition is explicit, as is endpoint-relative lead-time truncation. Do not classify solely from the horizontal axis or claim one record per stay. No corpus count change applied.')
xf(b,'R56','Evaluation records','Task2 reports2 h time points and lead-time curves limited to−120..0 h; an overall weighted aggregate is described over all time steps. Exact aggregate support outside the displayed region remains unresolved.')
m_scope=q('R26',r'death within the next 6 hours in the ICU',after=250,section='Model Construction: ICU event scope')
aj=case('R26','Mortality event scope after report review','Scope not explicit in Codex task labels','ICU death','ENRICH_CODEX_KEEP_CLAUDE','ICU death in the respective6/12/24 h prediction window','The model-construction section explicitly specifies death in the ICU. Preserve this scope instead of leaving the event setting implicit.',[m_scope])
for tid0,hh0 in [('CX-R26-T01',6),('CX-R26-T02',12),('CX-R26-T03',24)]:xt(aj,tid0,'mortality_label',f'ICU death within{hh0} h')
xf(aj,'R26','Mortality label','ICU death within6 h in main analysis, with12 h and24 h prediction-window analyses')
y_scope=q('R32',r'only present if the patient died in hospital',before=210,after=200,section='3.2: ADMISSIONS.DEATHTIME label')
ak=case('R32','Mortality event scope after report review','12 h death window, location implicit','Hospital death','ENRICH_CODEX_KEEP_CLAUDE','In-hospital death within12 h of prediction','ADMISSIONS.DEATHTIME is explicitly present only for in-hospital deaths; the12 h future window does not establish post-discharge mortality capture.',[y_scope])
xt(ak,'CX-R32-T01','mortality_label','In-hospital death within12 h')
xf(ak,'R32','Mortality label','In-hospital death within a12 h future prediction window')
d_window=q('R34',r'After truncation of patient stays to 48',after=370,section='Methods p.3: input truncation to48 h')
al=case('R34','Observed input and evaluation extent','Accumulating first48 h','Everything since ICU admission','COMPATIBLE_GEOMETRY_ADD_EVALUATION_EXTENT','Admission-to-prediction prefix, evaluated within the first48 h; extension beyond48 h is not demonstrated','History geometry and the observed prediction/evaluation range are separate. The source truncates inputs to48 h; this is not a48 h death horizon nor proof of a general clinical stopping policy.',[d_window,q('R34',r'updated dynamic prediction of in.hospital mortality probability each hour',after=300,section='Figure2 hourly prefix predictions')])
xt(al,'CX-R34-T01','note','History accumulates from admission. Source truncates input to first48 h and reports evaluation in that range; no post48 h performance is established. The48 h is not a death horizon.')
review['tasks'][next(ii for ii,tt in enumerate(review['tasks']) if tt['task_id']=='CX-R34-T01')]['last_evaluated_prediction_h']=48
r17=q('R17',r'Characteristics of the Cohort',after=600,section='Table1: N=101196 patients')
am=case('R17','Cohort-size omission reported by Claude','Automatic candidate only; no prior semantic extraction','Largest cohort blank','SOURCE_CONFIRMED_OMISSION_COHORT_UNIT_REQUIRED','Table1 combined analytical cohort:101196 patients across sites','This is an actual analytical patient total, not a generic MIMIC database size. Store the pooled analytical total with its unit and aggregation level. If Largest cohort means largest single-site dataset, retain the total separately until site sizes are reconciled.',[r17],status='COUNT_CONFIRMED_AGGREGATION_RULE_REQUIRED')
prop(am,'Studies','R17','Largest cohort',101196,'REQUIRES_COHORT_AGGREGATION_RULE','Pooled analytical patients across sites; not automatically the largest individual site.')
alltaskprop(am,'R17','C. Largest cohort',101196,'REQUIRES_COHORT_AGGREGATION_RULE','Pooled analytical patient total; confirm common denominator policy first.')
review['findings'].append(dict(study_id='R17',field='Cohort size',value='Table1 pooled analytical cohort:101196 patients across sites; aggregation rule for Largest cohort pending',evidence_ids=r17,review_status='AI_CONTEXT_REVIEWED; aggregation rule pending',note='Additional source fact checked during discrepancy-report review; not whole-study extraction.'))
# Enrich selected findings so the revised draft does not repeat the same mistakes.
xf(p,'R24','Record construction','Two named mortality benchmarks (IHM48 and DEC24), plus a documented first-24-hour clinical-score comparator context under the review task convention')
xf(c,'R56','Record construction','Primary task 1 is single-time prognosis at 48 h with separate prefix-length sensitivity; task 2 uses complete-stay repeated predictions')

# Merge proposals addressing the same cell; retain all case IDs and intermediate values.
merged={}
for p0 in patches:
 k0=(p0['sheet'],p0['cell'])
 if k0 not in merged:merged[k0]={**p0,'case_ids':[p0['case_id']],'intermediate_proposals':[]}
 else:
  z0=merged[k0];z0['case_ids'].append(p0['case_id']);z0['intermediate_proposals'].append(z0['new']);z0['new']=p0['new']
patches=list(merged.values())
# Explicit task/context crosswalk. Two Codex rows describe one Claude task in R28.
cross={
'CX-R24-T01':'R24-T03','CX-R24-T02':'R24-T01','CX-R24-T03':'R24-T02',
'CX-R26-T01':'R26-T03','CX-R26-T02':'R26-T01','CX-R26-T03':'R26-T02',
'CX-R28-T01':'R28-T01','CX-R28-T02':'R28-T01',
'CX-R5-T01':'R5-T07','CX-R5-T02':'R5-T04','CX-R5-T03':'R5-T01',
'CX-R5-T04':'R5-T08','CX-R5-T05':'R5-T05','CX-R5-T06':'R5-T02',
'CX-R5-T07':'R5-T09','CX-R5-T08':'R5-T06','CX-R5-T09':'R5-T03',
}
for t0 in review['tasks']:
 tid=t0['task_id'];cross.setdefault(tid,tid.removeprefix('CX-'));t0['canonical_claude_task_id']=cross[tid]
 assert cross[tid] in indexes['Tasks'][1],cross[tid]
# A complete inventory of the 51 already reviewed findings; no candidate is promoted.
fieldmap={
'Record construction':['Tasks:Design','Tasks:Task'],
'First prediction':['Tasks:First prediction (h after ICU admission)'],
'Prediction schedule':['Tasks:Design','Tasks:Repeat interval (h)','Tasks:First prediction (h after ICU admission)'],
'History':['Tasks:6C. Hours of history per record','Tasks:History (h)'],
'Mortality label':['Tasks:6D. What counts as death','Tasks:6D. Detail','Tasks:Death window (h)','Tasks:Place of death counted'],
'Cohort size':['Studies:Largest cohort','Tasks:C. Largest cohort'],
'End-anchored sampling':['Tasks:Design','Tasks:6E. Records used to compute the AUROC'],
'Validation':['Studies:Validation (strongest route)','Studies:Validation details'],
'Bin width / reducer':['Studies:Grid width','Tasks:D. Form of the EHR data','Tasks:D. Grid width'],
'Missing values':['Studies:Missing values filled by','Tasks:E. Missing values','Tasks:E. Filled by'],
'Cohort restrictions':['Studies:Cohort rules','Studies:Cohort restrictions as reported'],
'Scaling / coding':['Studies:Scaling or coding'],
'Evaluation records':['Tasks:6E. Records used to compute the AUROC'],
'Risk set / stop':['Tasks:6A. Who is included at the prediction time','Tasks:6A. Detail'],
'AUROC context':['Studies:Largest AUROC'],
}
fm={('R56','Record construction'):a,('R56','Evaluation records'):b,('R56','Missing values'):d,('R56','Bin width / reducer'):d,
('R26','History'):f,('R26','First prediction'):g,('R26','Cohort size'):h,('R26','Mortality label'):aj,
('R28','Mortality label'):k,('R28','End-anchored sampling'):j,
('R24','Record construction'):p,('R24','History'):p,('R24','Cohort size'):ai,
('R22','Bin width / reducer'):t,('R22','Missing values'):t,('R22','Scaling / coding'):t,
('R32','Prediction schedule'):w,('R32','Mortality label'):ak,('R32','Record construction'):z,
('R7','Record construction'):ab,('R7','History'):ab,('R7','Prediction schedule'):ab,
('R5','Record construction'):ae,('R5','History'):ae,('R5','Prediction schedule'):af,('R5','Mortality label'):ag,('R5','Risk set / stop'):ag,
('R34','History'):al,('R142','AUROC context'):ah,('R142','Record construction'):ah}
cm={c0['case_id']:c0 for c0 in cases}
# Keep newly corrected values linked to their new source evidence, not only the old anchors.
for ff0 in review['findings']:
 ccid=fm.get((ff0['study_id'],ff0['field']))
 if ccid:
  ids0=[v.strip() for v in ff0['evidence_ids'].split(';') if v.strip()]
  ff0['evidence_ids']='; '.join(dict.fromkeys(ids0+cm[ccid]['evidence_ids']))
for tt0 in review['tasks']:
 ids0=[v.strip() for v in tt0['evidence_ids'].split(';') if v.strip()]
 for xp0 in xpatches:
  if xp0['entity']=='Tasks' and xp0['key']==tt0['task_id']:ids0.extend(cm[xp0['case_id']]['evidence_ids'])
 tt0['evidence_ids']='; '.join(dict.fromkeys(ids0))
def values_for(sid,field):
 vals={}
 for tag in fieldmap.get(field,[]):
  sn,col=tag.split(':',1);ws=claude[sn];hh=headers[sn]
  if sn=='Studies':rows=indexes[sn][1].get(sid,[])
  else:rows=[row[0].row for row in ws.iter_rows(min_row=2) if row[hh['Study #']-1].value==sid]
  for row in rows:
   key=ws.cell(row,hh[indexes[sn][0]]).value;cell=ws.cell(row,hh[col]);vals[f'{sn}!{cell.coordinate} [{key}] {col}']=cell.value
 return vals
finding_comp=[]
for f0 in old['findings']:
 key=(f0['study_id'],f0['field']);cid=fm.get(key)
 if cid:disposition=cm[cid]['decision'];reason=cm[cid]['rationale']
 else:disposition='NO_SUBSTANTIVE_CONFLICT_IN_REVIEWED_STATEMENT';reason='The reviewed source statement and corresponding Claude fields are compatible at the same stated scope; this is not a whole-study approval.'
 changed=next(fx for fx in review['findings'] if (fx['study_id'],fx['field'])==key)
 finding_comp.append(dict(study_id=key[0],field=key[1],codex_before=f0['value'],claude_values=values_for(*key),disposition=disposition,codex_after=changed['value'],case_id=cid or '',old_evidence_ids=f0['evidence_ids']))
# Render evidence and action sheets with inspectable, exact addresses.
NAVY='16324F';GRAY='F3F6F9';ORANGE='FFF2CC'
def clean(v):
 if isinstance(v,(dict,list)):v=json.dumps(v,ensure_ascii=False)
 if isinstance(v,str):return re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F]',' ',v)[:32000]
 return v
def addsheet(wb,name,heads,rows,widths=None):
 if name in wb:del wb[name]
 ws=wb.create_sheet(name);ws.append(heads)
 for row in rows:ws.append([clean(v) for v in row])
 ws.freeze_panes='D2';ws.auto_filter.ref=ws.dimensions;ws.sheet_view.showGridLines=False
 for c0 in ws[1]:c0.fill=PatternFill('solid',fgColor=NAVY);c0.font=Font(bold=True,color='FFFFFF',name='Calibri');c0.alignment=Alignment(wrap_text=True)
 ws.row_dimensions[1].height=34
 for j0,head in enumerate(heads,1):ws.column_dimensions[get_column_letter(j0)].width=(widths or {}).get(head,28 if j0<4 else 65)
 for row in ws.iter_rows(min_row=2):
  ws.row_dimensions[row[0].row].height=85
  for c0 in row:
   c0.alignment=Alignment(vertical='top',wrap_text=True);c0.font=Font(name='Calibri',size=10)
   if isinstance(c0.value,str):c0.data_type='s'
   if c0.row%2==0:c0.fill=PatternFill('solid',fgColor=GRAY)
 return ws
EW=openpyxl.Workbook();EW.remove(EW.active)
summary=[
('파일 목적','Codex 독립 초안과 Claude Additional File 1 사이에서 비교 가능한 값의 차이를 원문으로 재확인한 수정 근거. 전수 독립 추출 완료를 의미하지 않음.'),
('비교 범위','기존 Codex 직접 판독 10편·51항목을 모두 대조. 기존 23개 맥락행을 연결했고, 누락된 R24의 24 h 임상점수 맥락 1개를 추가하여 24개 맥락행이 Claude 23개 과제에 연결됨.'),
('자동 후보','183편×26항목의 자동 근거 후보는 확정 코딩값이 아니므로 문자 차이를 오류로 판정하지 않음. 원래 직접 판독10편 외에 이번 리포트 검수에서R17의 분석 코호트 총수만 추가 확인. 나머지172편은 자동 후보 단계.'),
('산출물','Cases: 판정·수정근거. Claude_patches: 정확한 원본 셀과 제안값. Codex_changes: 수정본에 실제 반영한 변경. Evidence: 새 원문 인용. Finding_comparison: 기존 51항목 전수 대조. Task_crosswalk: 조사단위 연결.'),
('Claude 수정 적용 여부','Claude_patches는 제안 목록이며 원본에는 적용하지 않음. 주 입력 선택/분류규칙/불일치 판정이 필요한 제안은 별도 상태로 표시. 원고·분석 수치와 연결 원장이 함께 바뀌어야 하므로 일부 셀만 바꾼 Claude 제출본을 만들지 않음.'),
('Codex 수정 적용 여부','Additional_File_1_Codex_independent_RECHECKED.xlsx에 Codex 오류·누락 수정과 재검토 근거를 반영함. 원래 DRAFT 파일도 보존.'),
('우선 확인','리포트 검수 반영: R28 호스피스7일 사망 누락을 수정하고 병원사망만으로 단순화하는 제안을 철회. R56 Task2는 반복시점과 end-relative 제한을 별도 축으로 기록하고 분류 우선순위 판정 대기로 변경.'),
('자료 범위','로컬 원문을 다시 읽어 판단. 자동 검색 결과 수만으로 판정하지 않음. PDF 페이지는 물리적 페이지 1부터이며 HTML/Markdown은 절(section)과 원문 문장으로 표시. 보충자료 전수 재심사 및 독립 인간 판독은 아님.'),
('판정 수준','SUPPORTED: 원문으로 확인한 수정 제안. SUPPORTED_IF_PROPOSED_MODEL_IS_MAIN: 제안모형을 주 입력으로 선택하는 경우. CATEGORY_DECISION_REQUIRED: missingness sentinel 등의 분류 규칙 필요. REQUIRES_RISK_SET_ADJUDICATION: 위험집합 판정 미해결.'),
('도판 영향','원고의 기존 분모·백분율·추정치가 이 파일 작성으로 갱신된 것은 아님. Dependencies에 재계산 대상 기록. 기존 원고의 결론을 그대로 보증하지 않음.'),
('원본 SHA256',inputhash),
]
addsheet(EW,'README',['항목','설명'],summary,{'항목':36,'설명':135})
ckeys=['case_id','study_id','study','topic','codex_before','claude_before','decision','resolved_value','rationale','evidence_ids','impact','status']
addsheet(EW,'Cases',ckeys,[[c0[k0] for k0 in ckeys] for c0 in cases],{'rationale':105,'topic':55,'resolved_value':90})
pkeys=['case_ids','sheet','key_type','key','cell','column','old','new','status','applied','note']
addsheet(EW,'Claude_patches',pkeys,[[p0[k0] for k0 in pkeys] for p0 in patches],{'column':60,'old':65,'new':80,'note':90})
addsheet(EW,'Row_actions',['Case ID','Sheet','Task ID','Original row','Proposed action','Applied','Reason'],[[b,'End_anchored','R56-T02',indexes['End_anchored'][1]['R56-T02'][0],'Conditional: reclassify only after the design-priority rule is decided',False,'Repeated time points and end-relative lead-time restriction coexist. Current category membership is not automatically rejected.']],{'Proposed action':105,'Reason':115})
xkeys=['case_id','entity','key','field','old','new']
addsheet(EW,'Codex_changes',xkeys,[[p0[k0] for k0 in xkeys] for p0 in xpatches],{'old':85,'new':100})
ek=['evidence_id','study_id','source','source_sha256','pdf_page','section','quote','anchor','text_source','source_offset']
evws=addsheet(EW,'Evidence',ek,[[e0[k0] for k0 in ek] for e0 in E],{'quote':135,'source':85,'source_sha256':68,'anchor':90})
for row in evws.iter_rows(min_row=2):row[2].hyperlink='../'+row[2].value;row[2].font=Font(color='0563C1',underline='single')
fkeys=['study_id','field','codex_before','claude_values','disposition','codex_after','case_id','old_evidence_ids']
addsheet(EW,'Finding_comparison',fkeys,[[f0[k0] for k0 in fkeys] for f0 in finding_comp],{'claude_values':130,'codex_before':80,'codex_after':80})
oldEv={e0['evidence_id']:e0 for e0 in old['evidence']}
addsheet(EW,'Prior_evidence',['evidence_id','study_id','field','pdf_page','source','sha256','quote'],[[e0.get(k0) for k0 in ['evidence_id','study_id','field','pdf_page','source','sha256','quote']] for e0 in old['evidence']],{'quote':135,'source':85,'sha256':68})
crossrows=[]
for t0 in review['tasks']:
 ci=cross[t0['task_id']];row=indexes['Tasks'][1][ci][0]
 crossrows.append([t0['study_id'],t0['task_id'],ci,t0['task_context'],t0['design'],claude['Tasks'].cell(row,headers['Tasks']['Design']).value,'MANY_TO_ONE: evaluation-context split' if t0['study_id']=='R28' else ('ADDED comparator context' if t0['task_id']=='CX-R24-T03' else 'matched source context')])
addsheet(EW,'Task_crosswalk',['Study #','Codex context ID','Claude Task ID','Context','Codex rechecked design','Claude original design','Mapping note'],crossrows,{'Context':85,'Mapping note':65})
reviewed_sids={f0['study_id'] for f0 in old['findings']}
addsheet(EW,'Coverage',['Study #','Study','Compared reviewed findings','Recheck status','Candidate comparisons'],[[m['study_id'],m['study'],sum(f0['study_id']==m['study_id'] for f0 in old['findings']),'SOURCE_CONFIRMED_POOLED_COHORT_ONLY' if m['study_id']=='R17' else ('SELECTED_FIELDS_RECHECKED' if m['study_id'] in reviewed_sids else 'NO_ADJUDICATED_CODEX_VALUE_TO_COMPARE'),'Automatic mentions are not adjudicated codes; no true discrepancy asserted'] for m in roster],{'Recheck status':55,'Candidate comparisons':100})
deps=[
(b,'Design counts','PENDING. If repeated-prediction priority is adopted:46→47 and37→36, total324 unchanged. If endpoint-relative priority is retained, clarify that this category may include multiple evaluated records. No count change is applied here.'),
(b,'Entry/risk set','Do not infer that every prediction has an outcome-conditioned sampling rule merely from endpoint-relative plotting. R56 time-specific eligibility remains to be adjudicated.'),
(d,'Main input','AttDMM proposed model versus summary-statistic comparators must be selected consistently in Studies/Tasks/Reporting and source ledger.'),
(t,'Main input','DCMN proposed model versus summary-statistic baselines must be selected consistently; missingness/normalization reporting changes do not prove training-only fit.'),
(qc,'Calibration counts','Study-level propagation means R24 adds3 task reporting flags if accepted; baseline32→35 from this correction alone. Requires source ledger and Figure5J/Figure8 updates.'),
(r,'AUPRC counts','R24(+3), R56(+2), R22(+1): baseline16→22 tasks /8→11 studies if these reporting corrections are accepted. Conditional to current per-study propagation convention; not an independent corpus re-estimate.'),
(o,'AUROC records and pairs','DeepSOFA AUROC reporting presence can be corrected now; largest compatible AUROC / new family records / pair statistics require separate metric-context adjudication. Do not insert the mean AUC0.90 as a maximum.'),
(u,'Precision','R22 summary precision0.919→0.9195; AUROC_records already0.9195. Do not reround pair inputs or alter raw record precision.'),
(n,'Comparison applicability','R28 and R7 comparison flags require reassessing applicability of paired-difference-CI reporting. A per-model CI is not a paired-difference CI.'),
(i,'Missingness semantics','R26 sentinel -1000 establishes explicit handling, but filled-in versus missingness-code categorization needs a codebook decision.'),
]
addsheet(EW,'Dependencies',['Case ID','Affected output','Required synchronization'],deps,{'Required synchronization':140})
# Patch a COPY of the Codex workbook, preserving selected-context IDs and all candidates.
tws=codex['Tasks'];th={c0.value:c0.column for c0 in tws[1]};tr={tws.cell(i0,1).value:i0 for i0 in range(2,tws.max_row+1)}
tcol={'task_id':'Task ID','study_id':'Study #','bibkey':'Bib key','task_context':'Selected task / context','design':'Design','first_prediction_h':'First prediction (h)','update_h':'Update (h)','history_h':'History (h)','history_geometry':'History geometry','mortality_label':'Mortality label','label_reference':'Label reference','death_horizon_h':'Death horizon (h)','evaluation_records':'Evaluation records','evidence_ids':'Evidence IDs','boundary_status':'Boundary status','review_status':'Review status','note':'Notes'}
if 'Canonical Claude Task ID' not in th:th['Canonical Claude Task ID']=tws.max_column+1;tws.cell(1,th['Canonical Claude Task ID'],'Canonical Claude Task ID')
for t0 in review['tasks']:
 tid=t0['task_id'];row=tr.get(tid)
 if row is None:row=tws.max_row+1;tr[tid]=row
 for key0,col0 in tcol.items():
  c0=tws.cell(row,th[col0]);val=t0[key0]
  if c0.value!=val:c0.comment=Comment('Source recheck including report review: see Recheck_Cases and correction-evidence workbook.','Codex')
  c0.value=clean(val)
  if isinstance(c0.value,str):c0.data_type='s'
  c0.alignment=Alignment(vertical='top',wrap_text=True)
 tws.cell(row,th['Canonical Claude Task ID'],cross[tid])
if 'Last evaluated prediction (h)' not in th:th['Last evaluated prediction (h)']=tws.max_column+1;tws.cell(1,th['Last evaluated prediction (h)'],'Last evaluated prediction (h)')
for tt0 in review['tasks']:
 if 'last_evaluated_prediction_h' in tt0:tws.cell(tr[tt0['task_id']],th['Last evaluated prediction (h)'],tt0['last_evaluated_prediction_h'])
tws.auto_filter.ref=tws.dimensions
for wsname in ['Reviewed_findings','Field_extraction']:
 ws=codex[wsname];hh={c0.value:c0.column for c0 in ws[1]}
 vc='Reviewed value' if wsname=='Reviewed_findings' else 'Selected reviewed value'
 for row in ws.iter_rows(min_row=2):
  sid=row[hh['Study #']-1].value;field=row[hh['Field']-1].value
  ff=next((ff for ff in review['findings'] if ff['study_id']==sid and ff['field']==field),None)
  if ff:
   ws.cell(row[0].row,hh[vc],clean(ff['value']))
   if 'Notes' in hh:ws.cell(row[0].row,hh['Notes'],clean(ff['note']))
   evidence_col='Evidence IDs' if wsname=='Reviewed_findings' else 'Reviewed evidence ID'
   if evidence_col in hh:ws.cell(row[0].row,hh[evidence_col],ff['evidence_ids'])
   if 'Reviewed status' in hh:ws.cell(row[0].row,hh['Reviewed status'],ff['review_status'])
 if wsname=='Reviewed_findings':
  seen0={(ws.cell(i0,hh['Study #']).value,ws.cell(i0,hh['Field']).value) for i0 in range(2,ws.max_row+1)}
  for ff in review['findings']:
   if (ff['study_id'],ff['field']) not in seen0:ws.append([ff['study_id'],ff['field'],ff['value'],ff['evidence_ids'],ff['review_status'],ff['note']])
  ws.auto_filter.ref=ws.dimensions
# R17 has one newly verified source fact, not a complete study extraction.
sws=codex['Studies'];sh={cc.value:cc.column for cc in sws[1]}
for i0 in range(2,sws.max_row+1):
 if sws.cell(i0,sh['Study #']).value=='R17':
  sws.cell(i0,sh['Review status'],'SOURCE_CONFIRMED_COHORT_ONLY')
  sws.cell(i0,sh['Selected reviewed findings'],1)
addsheet(codex,'Recheck_Cases',ckeys,[[c0[k0] for k0 in ckeys] for c0 in cases])
addsheet(codex,'Recheck_Evidence',ek,[[e0[k0] for k0 in ek] for e0 in E],{'quote':135})
addsheet(codex,'Task_crosswalk',['Study #','Codex context ID','Claude Task ID','Context','Codex rechecked design','Claude original design','Mapping note'],crossrows)
# The old Comparison sheet now holds concrete paired values for the 51 reviewed fields only.
cws=codex['Comparison'];ch={c0.value:c0.column for c0 in cws[1]}
fcidx={(f0['study_id'],f0['field']):f0 for f0 in finding_comp}
for row in cws.iter_rows(min_row=2):
 sid=row[ch['Study #']-1].value;field=row[ch['Field']-1].value;fc=fcidx.get((sid,field))
 if fc:
  for col0,val in [('Codex value / passage',fc['codex_after']),('Claude value',fc['claude_values']),('Adjudicated value',cm[fc['case_id']]['resolved_value'] if fc['case_id'] else fc['codex_after']),('Reason for difference',fc['disposition']+'; '+fc['case_id'])]:cws.cell(row[0].row,ch[col0],clean(val))
# Prepend accurate current-scope information; preserve original provenance note history.
rws=codex['README'];rws.insert_rows(2,3)
rws.cell(2,1,'2026-10-23 원문 재확인');rws.cell(2,2,f'{len(cases)} adjudication cases; 51 prior selected findings compared; 24 contexts map to 23 Claude tasks in 9 studies. Report review also verifies R17 pooled cohort and withdraws the R28 hospital-only label proposal. Still no full183-study semantic extraction.')
rws.cell(3,1,'수정 근거 파일');rws.cell(3,2,EOUT.name)
rws.cell(4,1,'현재 과제행 범위');rws.cell(4,2,'Tasks has24 selected contexts, including two evaluation contexts for one R28 task. These are not24 independent final corpus tasks. Original23-context snapshot is retained only as historical text below.')
# Update stale snapshot statements where they are otherwise misleading in the revised copy.
for row in rws.iter_rows(min_row=5):
 if row[0].value=='실제 직접 검토 범위':row[1].value='51 original selected findings in10 studies rechecked plus1 pooled-cohort fact inR17;24 selected contexts in9 studies linked to23 Claude tasks. No independent human verification.'
 if row[0].value=='183편 전수 검토 여부':row[1].value='Original10-study selected review plus one R17 cohort fact. Remaining172 studies are candidate-only. No complete183-study semantic re-extraction.'
 if row[0].value=='Tasks':row[1].value='24 selected source contexts, mapped by Task_crosswalk to23 Claude tasks. Many-to-one evaluation mapping in R28; newly documented24 h score context in R24. Not the complete corpus.'
 if row[0].value=='생성 시각':row[0].value='초안 생성 시각 (보존)'
rws.auto_filter.ref=rws.dimensions
# Synchronize data summary without asserting completion of any whole study.
qws=codex['QA']
for row in qws.iter_rows(min_row=2):
 if row[0].value=='Selected task/context rows':row[1].value=24;row[2].value='24 selected contexts ->23 Claude tasks; not a full corpus count.'
 if row[0].value=='Studies with at least one selected review':row[1].value=11;row[2].value='Original10-study selected review plus R17 pooled-cohort fact only.'
 if row[0].value=='Studies remaining at candidate stage':row[1].value=172;row[2].value='No adjudicated field in these studies; not semantically re-extracted.'
# Validate every quote against the exact re-extracted source; headers/cell values against input.
for ev in E:
 assert sha(R/ev['source'])==ev['source_sha256']
 assert ev['quote'] in (R/ev['text_source']).read_text(errors='replace')
for pp in patches:
 assert claude[pp['sheet']][pp['cell']].value==pp['old']
 assert pp['case_id'] in cm
assert len(finding_comp)==51 and len(review['tasks'])==24 and len(set(cross.values()))==23
for sheet0 in EW:
 for row in sheet0.iter_rows():
  for cc in row:
   if isinstance(cc.value,str):cc.data_type='s'
EW.save(EOUT);codex.save(XOUT)
for pth in [EOUT,XOUT]:
 with zipfile.ZipFile(pth) as zz:assert zz.testzip() is None
for pth,hh in inputhash.items():assert sha(R/pth)==hh
# No actual changes to either original workbook; exact patch recommendations remain reviewable.
validation={'cases':len(cases),'case_decisions':dict(Counter(c0['decision'] for c0 in cases)),'claude_cell_proposals':len(patches),'claude_proposal_status':dict(Counter(pp['status'] for pp in patches)),'claude_proposals_applied':0,'codex_change_events':len(xpatches),'original_selected_findings_compared':len(finding_comp),'selected_contexts_rechecked':24,'mapped_claude_tasks':23,'source_evidence_rows':len(E),'studies_with_selected_recheck':11,'other_studies_not_adjudicated':172,'additional_report_review_study':'R17 pooled cohort only','original_inputs_unchanged':True,'inputs_sha256':inputhash,'outputs':{str(pth.relative_to(R)):{'sha256':sha(pth),'size_bytes':pth.stat().st_size} for pth in [EOUT,XOUT]},'validation':'PASS'}
(O/'cases.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2));(O/'claude_patch_proposals.json').write_text(json.dumps(patches,ensure_ascii=False,indent=2));(O/'source_evidence.json').write_text(json.dumps(E,ensure_ascii=False,indent=2));review['recheck_evidence']=E
(O/'codex_selected_review_rechecked.json').write_text(json.dumps(review,ensure_ascii=False,indent=2));(O/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2))
print(json.dumps(validation,ensure_ascii=False,indent=2))
