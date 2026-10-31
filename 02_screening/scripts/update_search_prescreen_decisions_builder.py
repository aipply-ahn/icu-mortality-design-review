import json,re
m=json.load(open('work/dedup.json'))['merged']
K=re.compile(r'mortalit|death|surviv|died|dying|fatal|prognos|deceased|decease',re.I)
R={'S':'selected disease/procedure/specialty subcohort (not general/mixed ICU)',
   'P':'paediatric/neonatal population',
   'N':'non-original or non-peer-reviewed publication type (review, editorial, case report, protocol, proceedings, software/dataset deposit, dissertation)',
   'O':'non-mortality outcome',
   'A':'etiological/treatment-effect association study; no prognostic prediction model',
   'X':'off-topic (not ICU EHR mortality prediction)'}
codes={}
def put(s,c):
    for i in s.split(): codes['RR%04d'%int(i)]=c
put('2 3 4 7 10 11 15 16 18 19 20 23 24 25 28 31 32 38 39 44 45 48 50 54 56 57 58 59 62 63 64 65 67 69 72 75 76 79 81 84 90 94 114 116 117 138 139 190 219 229 232 234 237 239 240 241 243 246 249 250 253 261 263 266 271 272 275 281 283 290 297 299 302 304 317 324 327 329 330 331 340 343 345 353 354 355 358 360 362 363 367 368 369 370 371 372 374 376 378 382 388 390 392 393','S')
put('49 121 124 186','P')
put('21 89 92 95 96 102 108 122 126 128 134 135 140 142 143 149 154 160 161 172 189 225 251 259 264 265 268 270 276 278 282 284 296 298 318 319 349 364 377 380 395 130 132 153 170 173 176 177','N')
put('30 35 52 53 82 224 305 312 356 386 387 391 193 247 339 359','O')
put('9 12 341','A')
put('115 127 147 150 151 159 188 206 208 211 212 262 321 379 166 182 215 216 217 314 322 344 366','X')
put('245 291','S')
man={
 'RR0001':('provisional_exclude','EHR implementation description of a sepsis ML RCT (case report); no mortality prediction model development/validation'),
 'RR0006':('unclear','Adult MIMIC-IV first ICU stays, Cox 90-day mortality models with first-24h OASIS; primary aim is explanatory decomposition of fitted predictions rather than a prognostic model; check at full text'),
 'RR0008':('provisional_include_for_fulltext','Adult ICU stays (MIMIC-IV; external eICU/MIMIC-III/HiRID), six 4-h longitudinal intervals, retrospective mortality-risk estimation; peer-reviewed (IJMI)'),
 'RR0033':('unclear','In-hospital mortality classified from discharge summaries (not longitudinal measurements; possible outcome leakage); cohorts mix adult ICU and paediatric ICU'),
 'RR0043':('provisional_include_for_fulltext','MIMIC-IV multimodal mortality prediction (one of three tasks); check cohort (ICU, adult) and temporal inputs at full text; peer-reviewed (IEEE JBHI)'),
 'RR0055':('provisional_exclude',R['S']+'; echocardiography-report cohort, exposure-association analysis'),
 'RR0071':('provisional_exclude',R['S']+' (surgical ICU); also unpublished preprint (Research Square)'),
 'RR0074':('unclear','Otherwise plausible (MIMIC-IV ICU stays, first-24h structured data +/- notes, in-hospital mortality) but unpublished preprint (Research Square); review requires peer-reviewed publication'),
 'RR0078':('provisional_exclude',R['O']+' (SOFA increase within 6 h); also preprint'),
 'RR0087':('unclear','Otherwise plausible (MIMIC-IV ICU mortality, longitudinal trajectory features, 1-48 h windows) but unpublished preprint (medRxiv)'),
 'RR0112':('unclear','Peer-reviewed PMLR methods paper on a cost-aware metric; experiments predict mortality from vital-sign history on several datasets; cohort/ICU scope not stated in abstract'),
 'RR0178':('provisional_exclude','Administrative record (American Journal of Human Genetics 1985, type Admin) with no title/abstract; off-topic'),
 'RR0194':('provisional_exclude',R['O']+' (primary diagnosis category prediction); preprint'),
 'RR0201':('unclear','In-hospital mortality from clinical notes only (MIMIC-III/IV); no structured longitudinal measurements; unpublished preprint (arXiv)'),
 'RR0209':('provisional_exclude','Synthetic ICU time-series generation; mortality prediction only as downstream utility check (no primary prognostic model)'),
 'RR0242':('provisional_include_for_fulltext','Adult first ICU admissions (MIMIC-IV), first-24-h vital signs summarised (time-collapsed), in-hospital mortality, 24-h landmark; peer-reviewed (Diagnostics)'),
 'RR0277':('unclear','No abstract; multicentre landmark study of prognostic transition to persistent critical illness; SSRN preprint'),
 'RR0280':('unclear','No abstract; chest X-ray-based multimodal mortality prediction (likely imaging-led); conference paper'),
 'RR0289':('unclear','Survival-informed tensor decomposition on irregular longitudinal data with MIMIC-IV case study; cohort unclear; unpublished preprint (arXiv)'),
 'RR0313':('provisional_exclude','Composite outcome (ICU transfer, invasive ventilation or in-hospital death within 24 h) in ICU-linked hospital inpatients; not a mortality outcome in an ICU cohort'),
 'RR0333':('provisional_exclude','Dissertation (machine unlearning method); prediction outcome not specified as mortality'),
 'RR0342':('unclear','Otherwise plausible (ICU in-hospital mortality from first 24 h, MIMIC-IV, federated) but methods-focused unpublished preprint (arXiv)'),
 'RR0350':('provisional_include_for_fulltext','In-hospital mortality prediction from vital-sign configurations, MIMIC-IV development and eICU external validation; peer-reviewed (IEEE Access); check ICU cohort definition'),
 'RR0351':('unclear','No abstract; title (temporal adaptive transfer learning for clinical language models) does not indicate outcome or cohort'),
 'RR0394':('provisional_exclude','Dissertation; hemodynamic deterioration outcome'),
}
dec={}
for r in m:
    i=r['id']; t=(r.get('title') or '')+' '+(r.get('abstract') or '')
    if i in man:
        dec[i]={'step':'manual_title_abstract_read','label':man[i][0],'reason':man[i][1]}
    elif not K.search(t) and r.get('abstract'):
        dec[i]={'step':'keyword_rule','label':'provisional_exclude','reason':'keyword rule: no mortality/death/survival/prognosis term in title or abstract -> non-mortality outcome'}
    elif i in codes:
        dec[i]={'step':'manual_title_read','label':'provisional_exclude','reason':R[codes[i]]}
    else:
        raise SystemExit('undecided '+i+' '+r['title'])
rule=('Step 1 (automatic): records WITH an abstract whose title+abstract contain none of the regex '
      "'mortalit|death|surviv|died|dying|fatal|prognos|deceased|decease' (case-insensitive) -> provisional_exclude (non-mortality outcome). "
      'Step 2 (manual, by the AI): all remaining records (keyword-positive, or no abstract) were judged on title; '
      'records with a plausible adult general/mixed ICU mortality-prediction topic were judged on title+abstract. '
      'Otherwise-eligible unpublished preprints are labelled unclear (project policy excludes unpublished preprints; peer-review status to be verified).')
json.dump({'keyword_rule':rule,'decisions':dec},open('prescreen_decisions.json','w'),indent=1,ensure_ascii=False)
import collections;print(collections.Counter(v['label'] for v in dec.values()),collections.Counter(v['step'] for v in dec.values()))
