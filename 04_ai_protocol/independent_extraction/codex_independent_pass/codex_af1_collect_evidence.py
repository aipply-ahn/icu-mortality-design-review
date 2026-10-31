from pathlib import Path
import json,re
R=Path(__file__).resolve().parents[1]
O=R/'results/derived/codex_independent_af1_20261023'
roster=json.loads((O/'roster.json').read_text())
FIELDS={
'Databases':r'\bMIMIC(?:[ -]?(?:II|III|IV|2|3|4))?\b|\beICU\b|\bHiRID\b|AmsterdamUMC|PhysioNet.{0,35}2012|2012.{0,35}challenge',
'Cohort size':r'\b[\d,]{3,}\s+(?:patients|ICU stays|admissions|subjects|encounters)|\b(?:cohort|dataset|data set).{0,65}\b[\d,]{3,}\b',
'Cohort restrictions':r'(?i)(?:exclud|includ|select|retain|at least|older|younger|age[d]?|first ICU|first admission|length of stay).{0,100}(?:patients|stay|hours|years|adult|admission)|(?:patients|stays).{0,70}(?:excluded|included|selected|retained)',
'Record construction':r'(?:mortality|death|decompensation|surviv|discharg).{0,100}(?:predict|hour|time|window)|(?:predict|window|hour|time).{0,100}(?:mortality|death|decompensation)',
'Prediction schedule':r'(?:predict(?:ion|ions|ed|ing)?|assess(?:ment)?|risk score).{0,100}(?:every|hourly|daily|once|each|repeated|time step|real.time)|(?:hourly|daily|every\s+\w+\s+hours).{0,100}(?:predict|risk|mortality|death)',
'First prediction':r'(?:first|initial|after|following|at)\s+(?:the\s+)?(?:\d+|twenty.four|forty.eight)\s*[-–]?\s*(?:h\b|hours?|days?).{0,90}(?:admission|admitted|ICU)|(?:admission|admitted).{0,90}(?:\d+)\s*[-–]?\s*(?:h\b|hours?|days?)',
'End-anchored sampling':r'(?:\d+|one|two|three|four|six|twelve|twenty.four|forty.eight)\s*[-–]?\s*(?:h\b|hours?|days?).{0,65}(?:before|prior to|preceding).{0,45}(?:death|discharg|end|deceas)|(?:before|prior to|preceding).{0,45}(?:death|discharg).{0,60}(?:hour|window|sample|record)|(?:last|final)\s+(?:\d+|one|two|three|four|six|twelve|twenty.four|forty.eight).{0,30}(?:hour|h\b)',
'History':r'(?:observ(?:ation|ed)|history|look.back|input|past|preceding|sliding|rolling|window|first|last).{0,70}(?:\d+|twenty.four|forty.eight)\s*[-–]?\s*(?:h\b|hours?|days?)|(?:all|entire|whole).{0,30}(?:stay|history)|since.{0,35}admission',
'Mortality label':r'in.hospital mortality|hospital mortality|ICU mortality|mortality.{0,60}(?:days|hours|discharge|admission)|(?:death|die|died|decompensation).{0,65}(?:next|within|following|during|after|before|hours|days)',
'Label reference':r'(?:next|within|following|after|before|from).{0,55}(?:death|mortality|admission|discharge|prediction time)|(?:death|mortality).{0,100}(?:next|within|following|after|before|admission|discharge)',
'Risk set / stop':r'(?:alive|surviv|remain|still|discharg|censor|exclude).{0,90}(?:hour|predict|time|risk|ICU|stay)|(?:length of stay|stayed).{0,90}(?:least|longer|exceed|greater|less|minimum)',
'Input representation':r'(?:time.series|time series|sequen|hourly|time step|time.step|aggregat|summar|statistic|event).{0,90}(?:input|feature|representation|bin|model|predict)|(?:input|feature|represent).{0,90}(?:time.series|sequen|hourly|summary|statistic|aggregat)',
'Bin width / reducer':r'(?:resampl|discreti[sz]|aggregat|binn|hourly|time bins?|time steps?|intervals?).{0,100}(?:hour|minute|mean|median|average|last|recent|\d+)|(?:mean|median|average|last|recent).{0,80}(?:hour|bin|interval)',
'Missing values':r'(?:missing|imput|carry.forward|forward.fill|backward.fill|interpolat).{0,100}(?:values?|data|mean|median|zero|normal|last|mask|indicator|interpolat|fill)|(?:imput|interpolat|forward.fill|carry.forward)',
'Scaling / coding':r'normaliz|normalis|standardiz|standardis|z.score|one.hot|min.max|categorical.{0,50}encod',
'Training-only fitting':r'(?:train(?:ing)?|development).{0,100}(?:mean|median|imput|normaliz|normalis|standardiz|standardis|scal|preprocess)|(?:mean|median|imput|normaliz|normalis|standardiz|standardis|scal|preprocess).{0,100}(?:train(?:ing)?|development)',
'Value availability':r'(?:availab|recorded|chart|timestamp|time stamp).{0,90}(?:predict|time|future|leak|delayed)|(?:leakage|look.ahead|future information)',
'Algorithms':r'logistic regression|random forest|gradient boost|XGBoost|support vector|\bSVM\b|\bLSTM\b|\bGRU\b|neural network|transformer|Cox|\bCNN\b',
'Validation':r'(?:train|validat|test).{0,90}(?:split|fold|cross.valid|hold.out|external|temporal|hospital|center|centre|independent)|(?:external|temporal|cross.valid|hold.out).{0,80}(?:validat|evaluat|test|cohort|data)',
'Evaluation records':r'(?:AUROC|AUC|ROC|evaluat|performance|test set).{0,100}(?:hour|record|time step|window|prediction|patient|stay)|(?:every|each|all).{0,60}(?:time step|hour|window|record).{0,90}(?:evaluat|test|AUROC|AUC|performance)',
'AUROC context':r'\bAUROC\b|\bAUC\b|area under.{0,60}(?:ROC|receiver|curve)|receiver operating',
'AUPRC context':r'\bAUPRC\b|\bAUC.?PR\b|precision.recall|average precision',
'Calibration':r'calibrat|Brier|Hosmer.Lemeshow',
'Uncertainty':r'confidence interval|\b95\s*%\s*CI|bootstrap|standard error|paired.{0,30}test|DeLong',
'Alert evaluation':r'(?:alarm|alert|warning).{0,100}(?:threshold|false|sensitivity|lead|burden|evaluation|precision|predict|time)|(?:false|lead).{0,50}(?:alarm|alert|warning)',
'Code / data access':r'github.com|gitlab.com|code.{0,40}(?:available|public|repository)|(?:data|dataset).{0,50}(?:available|access|public)',
}
RX={k:re.compile(v,re.I) for k,v in FIELDS.items()}
rows=[]; summary=[]
for m in roster:
 txt=(R/m['text_source']).read_text(errors='replace')
 if m['source_type']=='Markdown fallback':
  txt=txt.split('## Full text',1)[-1]
  marks=list(re.finditer(r'<!-- page (\d+) -->',txt))
  pages=[txt[x.end():(marks[i+1].start() if i+1<len(marks) else len(txt))] for i,x in enumerate(marks)] if marks else [txt]
 else: pages=txt.split('\f')
 seg=[]; evidence=[]
 for pi,page in enumerate(pages,1):
  # References are outside the extraction scope; stop at an explicit bibliography heading.
  cut=re.search(r'(?m)^\s*(?:(?:\d+[.\s]+)?References|BIBLIOGRAPHY|Bibliography)\s*$',page)
  stop=cut is not None
  if stop:page=page[:cut.start()]
  # Text blocks preserve the exact PDF-text line contents. Flattening only used for matching.
  for block in re.split(r'\n\s*\n',page):
   if len(block.strip())<55:continue
   # Split oversized two-column blocks into bounded line groups; preserve page location.
   lines=[piece for line in block.splitlines() for piece in ([line[i:i+1100] for i in range(0,len(line),1100)] if len(line)>1700 else [line])]; groups=[]; acc=[]; size=0
   for line in lines:
    acc.append(line);size+=len(line)+1
    if size>=1100:groups.append('\n'.join(acc));acc=[];size=0
   if acc:groups.append('\n'.join(acc))
   for g in groups:
    flat=re.sub(r'\s+',' ',g).strip()
    if len(flat)<55:continue
    off=page.find(g)
    lineno=page.count('\n',0,off)+1 if off>=0 else None
    seg.append({'page':pi,'line':lineno,'quote':g.strip(),'flat':flat,'position':len(seg)})
  if stop:break
 # Scores prioritize statements of performed work, not generic descriptions. Nothing is auto-confirmed.
 for field,rx in RX.items():
  found=[]
  for s in seg:
   hits=list(rx.finditer(s['flat']))
   if not hits:continue
   q=s['flat'];score=min(len(hits),4)
   if re.search(r'\b(?:we|our|this study|our study|were|was|used|included|excluded|extracted|selected|defined)\b',q,re.I):score+=3
   if re.search(r'data(?:set)?|preprocess|experimental|materials|methods|cohort|sample selection',q,re.I):score+=2
   if s['page']>1:score+=1
   if re.search(r'previous (?:stud|work)|related work|et al\.|has been|have been|recent stud|prior work|literature',q,re.I):score-=4
   if re.search(r'\b(?:doi|https?://)\b',q) and q.count('[')>3:score-=3
   found.append((score,s,hits))
  found.sort(key=lambda z:(-z[0],z[1]['position']))
  selected=[]
  for score,s,hits in found:
   if any(s['flat']==a['flat'] for a in selected):continue
   selected.append(s)
   eid=f"{m['study_id']}-E{len(evidence)+1:03d}"
   evidence.append({'evidence_id':eid,'study_id':m['study_id'],'bibkey':m['bibkey'],'field':field,'pdf_page':s['page'] if m['source_type']=='PDF' else None,'page_line':s['line'],'quote':s['quote'],'score':score,'status':'AUTOMATIC_CANDIDATE; not adjudicated','source':m['source'],'sha256':m['sha256']})
   if len(selected)>=3:break
  rows.append({'study_id':m['study_id'],'field':field,'status':'CANDIDATE_FOUND' if selected else 'NOT_LOCATED; not equivalent to not reported','evidence_ids':[e['evidence_id'] for e in evidence if e['field']==field]})
 summary.append({'study_id':m['study_id'],'bibkey':m['bibkey'],'study':m['study'],'n_pages':len(pages),'evidence':evidence})
(O/'evidence.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));(O/'field_coverage.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
print('studies',len(summary),'passages',sum(len(x['evidence']) for x in summary),'field_cells',len(rows))
