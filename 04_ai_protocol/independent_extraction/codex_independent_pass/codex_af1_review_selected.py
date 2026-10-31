"""Selected, independently read source statements. No old extracted answers are loaded.
All decisions are AI source readings, not independent human verification.
"""
from pathlib import Path
import json,re
R=Path(__file__).resolve().parents[1];O=R/'results/derived/codex_independent_af1_20261023'
roster=json.loads((O/'roster.json').read_text());bykey={s['bibkey']:s for s in roster}
findings=[];tasks=[];quotes=[]
def finding(key,field,value,needle,note='',occurrence=0):
 m=bykey[key]; text=(R/m['text_source']).read_text(errors='replace')
 hits=list(re.finditer(needle.replace(" ", r"\s+"),text,re.I|re.S));assert hits,(key,needle)
 h=hits[occurrence];a=max(0,h.start()-80);b=min(len(text),h.end()+430)
 q=text[a:b];qid=f"{m['study_id']}-M{sum(x['study_id']==m['study_id'] for x in quotes)+1:03d}"
 quotes.append({'evidence_id':qid,'study_id':m['study_id'],'bibkey':key,'field':field,'pdf_page':text[:h.start()].count('\f')+1 if m['source_type']=='PDF' else None,'page_line':None,'quote':q,'score':None,'status':'AI_CONTEXT_REVIEWED; selected statement only','source':m['source'],'sha256':m['sha256']})
 findings.append({'study_id':m['study_id'],'field':field,'value':value,'evidence_ids':qid,'review_status':'AI_CONTEXT_REVIEWED','note':note})
 return qid
H='harutyunyan2019multitask';M='ma2019shapes';S='shickel2019deepsofa';D='deasy2020dynamic';F='feng2019dcmn';Y='yu2020monitoring';OZ='ozyurt2021attdmm';G='ghassemi2014unfolding';HO='houthooft2015predictive';X='xie2025evidence'
h1=finding(H,'Record construction','Two explicitly described mortality-related tasks: in-hospital mortality and hourly decompensation',r'1\.\s*In.hospital mortality prediction.{0,450}2\.\s*Decompensation prediction')
h2=finding(H,'First prediction','In-hospital mortality: 48 h; decompensation: first at 4 h',r'starting at four hours after admission')
h3=finding(H,'Prediction schedule','Decompensation: every hour until death or discharge',r'We then assign these labels to each hour')
h4=finding(H,'History','In-hospital mortality: first 48 h; decompensation: prefix through prediction time',r'An instance of decompensation and length of stay prediction tasks is a pair')
h5=finding(H,'Mortality label','In-hospital mortality is death during hospital admission; decompensation is death in next 24 h',r'We determined in.hospital mortality')
h6=finding(H,'Cohort size','Mortality 21,139 ICU stays (17,903 training / 3,236 test); decompensation 2,908,414 training + 523,208 test time points',r'2,908,414 and 523,208 instances')
h7=finding(H,'End-anchored sampling','The plot of the last 100 h is a visualization, not proof of endpoint-only task construction',r'Every row shows the predictions for the last 100 hours',note='Do not assign an end-anchored task from this figure alone.')
m1=finding(M,'Record construction','Overlapping 24 h histories; predictions at 6 h intervals; sensitivity analyses at 12 h and 24 h intervals',r'For each ICU visit, we generated')
m2=finding(M,'Prediction schedule','6, 12 and 24 h schedules are explicitly described',r'For 12.hour windows, predictions are made every 12 hours')
m3=finding(M,'First prediction','The main 6 h schedule starts at hour 24',r'initial prediction at hour 24')
m4=finding(M,'History','Trailing 24 h window',r'where a unit is defined as a 24.hour window')
m5=finding(M,'Mortality label','Death in the next 6 h; additional 12 h and 24 h forecasting analyses',r'outcome of interest is death within 6 hours')
m6=finding(M,'Cohort size','4,945 ICU visits across 4,472 hospitalizations; 74,067 main-analysis observational units',r'4,945 times')
m7=finding(M,'Validation','20 Monte Carlo splits of unique patients: 70% training / 30% validation',r'20 random splits of our set of unique patients')
s1=finding(S,'Prediction schedule','Every hour, first at 1 h, ending at ICU discharge or death',r'we made predictions every hour starting')
s2=finding(S,'History','All selected-variable data available by prediction time',r'For every prediction we used all information')
s3=finding(S,'Mortality label','In-hospital death, including follow-up after ICU transfer',r'For patients transferred out of the ICU')
s4=finding(S,'Bin width / reducer','Hourly bins; within-bin mean',r'resampled to an hourly frequency')
s5=finding(S,'Missing values','Carry forward; zero for vasopressors / ventilation; remaining missing values imputed with normal ranges',r'gaps in the resulting time series were filled')
s6=finding(S,'Validation','Cross-database external validation between UFHealth and MIMIC',r'DeepSOFA model validated in UFHealth')
s7=finding(S,'End-anchored sampling','Endpoint-relative AUC curves do not imply that the only evaluated record was the last record',r'Model accuracy for prediction windows of increasing time from hospital discharge or death',note='Source also explicitly describes hourly predictions.')
d1=finding(D,'Prediction schedule','Dynamic in-hospital mortality prediction updated hourly',r'updated dynamic prediction of in.hospital mortality probability each hour')
d2=finding(D,'History','Inputs accumulated over the first 48 h after ICU admission',r'Laboratory values, physiological readings, and admission information was from the first 48')
d3=finding(D,'Validation','90% development / 10% independent test; 10-fold cross-validation in development',r'A ten.fold cross.validation scheme')
d4=finding(D,'Cohort size','21,143 ICU stays; 2,797 in-hospital deaths',r'2797/21,143')
f1=finding(F,'Record construction','First 24 h of data predict death in the following 24 h',r'first 24 hours after admitted to ICU, to predict whether the patient would die in the future 24 hours')
f2=finding(F,'Cohort restrictions','Age >=15 y; first ICU admission; both clinical and waveform data required',r'15 years old or older')
f3=finding(F,'Cohort size','6,177 ICU stays',r'6177 ICU stays')
f4=finding(F,'Bin width / reducer','2 h bins; last observation in a bin',r'each time.variant feature is re.sampled every 2 hours')
f5=finding(F,'Missing values','Forward imputation plus missingness mask',r'We fillin missing value with forwarding imputation')
f6=finding(F,'Scaling / coding','Min-max normalization; categorical one-hot encoding',r'Min.max scalar normalization')
y1=finding(Y,'Record construction','Multiple moving history windows per admission; test results use all generated instances',r'we divide each admission record into multiple history windows')
y2=finding(Y,'History','Chosen history: 48 h in eight 6 h blocks; 24 h also examined',r'We set the length of history window to 48 hours')
y3=finding(Y,'Mortality label','Death within a 12 h prediction window',r'We set the length of the prediction window to 12 hours')
y4=finding(Y,'Evaluation records','Training negatives downsampled; test set includes all generated instances',r'However, the results on the test set are always based on all instances')
y5=finding(Y,'Prediction schedule','Moving-window repetition established; update interval not established by the read passage',r'Since multiple instances can be sampled by moving the history window',note='A 6 h input block is not enough to establish a 6 h prediction-update interval.')
o1=finding(OZ,'Record construction','Two named analysis contexts: first 48 h and complete post-ICU-admission hospital stay',r'5\.2\s+Task 2: Mortality prediction')
o2=finding(OZ,'Evaluation records','Complete time series evaluated in 2 h intervals; overall score is micro-weighted across time points',r'Formally, we now use the complete time.series of the ICU data during both training and evaluation')
o3=finding(OZ,'Bin width / reducer','2 h input sampling',r'For each ICU stay, we extracted features that were sampled regularly')
o4=finding(OZ,'Missing values','Forward-backward linear imputation',r'forward.backward linear imputation')
o5=finding(OZ,'Cohort restrictions','Hospital stays shorter than 48 h removed',r'hospital stays with less than 48 hours were removed')
g1=finding(G,'Record construction','Baseline, time-varying, and retrospective prediction regimes',r'evaluated mortality prediction under three prediction regimes')
g2=finding(G,'Mortality label','Hospital mortality; 30 day and 1 year post-discharge mortality',r'three outcomes: in.hospital mortality, 30 day post.discharge mortality, and 1 year post.discharge mortality')
g3=finding(G,'Prediction schedule','Dynamic regime advances by 12 h with accumulating notes',r'dynamic outcome prediction in intervals of 12 hours')
g4=finding(G,'Risk set / stop','Patients removed from each prediction time if already dead or discharged',r'patients are removed from a prediction time if they are discharged or die prior')
g5=finding(G,'History','Retrospective regime uses all notes from the stay and is acknowledged as retrospective',r'all notes written during the stay as a static entity')
hh1=finding(HO,'Record construction','First-five-day model plus a daily moving-five-day-window analysis',r'A secondary dataset was created by artificially extending')
hh2=finding(HO,'Prediction schedule','Daily moving-window predictions',r'enabling daily predictions by observing a patient during his stay')
hh3=finding(HO,'History','Initial first five days or subsequent previous five days (120 h)',r'from the previous five to make moving window predictions')
x1=finding(X,'Record construction','Mortality appears in a comparative results row; task timing and cohort need further source review',r'Mortality Prediction',note='This finding does not assert that no task is reported anywhere in the article.')
x2=finding(X,'AUROC context','Mortality row: MIMIC-IV; TabPF baseline 0.867, ED-KEMR 0.912',r'0\.867\s*\(TabPF\).{0,220}0\.912',note='Only the table context is extracted; eligibility and task comparability remain unresolved.')

def task(key,name,design,first=None,update=None,history=None,geometry='',label='',reference='',horizon=None,eval_records='UNRESOLVED',ev=(),note='',boundary='SELECTED_CONTEXT; corpus enumeration incomplete'):
 m=bykey[key];num=sum(t['study_id']==m['study_id'] for t in tasks)+1
 tasks.append({'task_id':f"CX-{m['study_id']}-T{num:02d}",'study_id':m['study_id'],'bibkey':key,'task_context':name,'design':design,'first_prediction_h':first,'update_h':update,'history_h':history,'history_geometry':geometry,'mortality_label':label,'label_reference':reference,'death_horizon_h':horizon,'evaluation_records':eval_records,'evidence_ids':'; '.join(ev),'boundary_status':boundary,'review_status':'AI_CONTEXT_REVIEWED; not human-verified','note':note})
task(H,'In-hospital mortality','Single-time-point prognosis',48,None,48,'Fixed first window','In-hospital death','Hospital encounter end',None,'One record per eligible ICU stay',(h1,h4,h5,h6))
task(H,'Physiologic decompensation (mortality in next 24 h)','Repeated prediction',4,1,None,'All history since ICU admission','Death in next 24 h','Prediction time',24,'Hourly labeled prediction instances',(h1,h2,h3,h4,h6))
for u in (6,12,24):task(M,f'{u} h mortality forecasting','Repeated prediction',24 if u==6 else None,u,24,'Trailing fixed-length window',f'Death within {u} h','Prediction time',u,'Generated windows in held-out patients',(m1,m2,m3,m4,m5,m7),note='First prediction at 24 h is directly stated for the main 6 h analysis only.')
for db in ('UFHealth','MIMIC'):
 task(S,f'DeepSOFA: {db} evaluation cohort','Repeated prediction',1,1,None,'All history since ICU admission','In-hospital death','Hospital encounter end',None,'Hourly predictions; separate admission- and endpoint-relative curves',(s1,s2,s3,s6,s7),note='Cross-cohort contexts retained separately; this is not a correspondence to the old task IDs.')
task(D,'Hourly dynamic in-hospital mortality','Repeated prediction',None,1,None,'Accumulated data during first 48 h','In-hospital death','Hospital encounter end',None,'Performance at multiple post-admission hours',(d1,d2,d3,d4))
task(F,'24 h multimodal data -> next 24 h death','Single-time-point prognosis',24,None,24,'First 24 h','Death in following 24 h','Prediction time',24,'One first-window record per eligible stay',(f1,f2,f3,f4,f5),note='The 2 h sampling grid does not establish repeated prediction.')
task(Y,'Moving-window mortality forecasting','Repeated prediction',None,None,48,'Trailing fixed-length window','Death within 12 h','Prediction time',12,'All instances generated for test admissions',(y1,y2,y3,y4,y5),note='Update interval deliberately unresolved; block width is 6 h.')
task(HO,'Initial first-five-days mortality analysis','Single-time-point prognosis',120,None,120,'First five days','Patient mortality; scope requires review','UNRESOLVED',None,'UNRESOLVED',(hh1,hh3))
task(HO,'Daily moving-five-days mortality analysis','Repeated prediction',None,24,120,'Trailing five days','Patient mortality; scope requires review','UNRESOLVED',None,'UNRESOLVED',(hh1,hh2,hh3))
task(OZ,'Task 1: first 48 h analysis','Repeated prediction',None,2,None,'Accumulating first-48-h history','In-hospital mortality','Hospital encounter end',None,'Reported at post-admission times from 12 to 48 h',(o1,o3),note='The 12 h display start is not assigned as first eligible prediction time.',boundary='PROVISIONAL_CONTEXT; relation to complete-stay task needs boundary adjudication')
task(OZ,'Task 2: complete hospital stay analysis','Repeated prediction',None,2,None,'Complete prefix available at each time point','In-hospital mortality','Hospital encounter end',None,'All time steps; micro-weighted aggregate',(o1,o2,o3,o5),boundary='PROVISIONAL_CONTEXT; relation to first-48-h task needs boundary adjudication')
for regime in ('Baseline','Dynamic','Retrospective'):
 for label,ref,h in [('In-hospital mortality','Hospital encounter end',None),('30 day post-discharge mortality','Hospital discharge',720),('1 year post-discharge mortality','Hospital discharge',None)]:
  task(G,f'{regime}: {label}','Repeated prediction' if regime=='Dynamic' else ('Retrospective whole-stay classification' if regime=='Retrospective' else 'Single-time-point prognosis'),None,12 if regime=='Dynamic' else None,None,'Accumulated notes' if regime=='Dynamic' else ('All stay notes' if regime=='Retrospective' else 'Admission baseline variables'),label,ref,h,'UNRESOLVED',(g1,g2,g3,g4,g5),note='One year retained in source units; not automatically converted to 365 days. Baseline/dynamic/retrospective contexts require cohort/input boundary verification.',boundary='PROVISIONAL_CONTEXT; source regime x outcome; not final independent-task count')
(O/'selected_review.json').write_text(json.dumps({'findings':findings,'tasks':tasks,'evidence':quotes},ensure_ascii=False,indent=2))
print('selected findings',len(findings),'context records',len(tasks),'studies',len(set(x['study_id'] for x in findings)))
