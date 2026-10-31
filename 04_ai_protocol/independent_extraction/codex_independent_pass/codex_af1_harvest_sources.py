from pathlib import Path
import sys,re,json,hashlib,subprocess,concurrent.futures
import bibtexparser
from openpyxl import load_workbook
R=Path(__file__).resolve().parents[1]; O=R/'results/derived/codex_independent_af1_20261023'
B={e.key:{k:v.value for k,v in e.fields_dict.items()} for e in bibtexparser.parse_file(R/'paper/src/references/included_reports.bib').entries}
norm=lambda s:re.sub('[^a-z0-9]','',s.lower())
s=load_workbook(R/'paper/Additional_File_1_studies_and_tasks.xlsx',read_only=True)['Studies']; it=s.iter_rows(values_only=True); h=next(it)
roster=[]
for row in it:
 m=dict(zip(h,row)); key=next(k for k,v in B.items() if norm(v.get('title',''))==norm(m['Title']))
 # Only roster/bibliographic cells are accessed, never existing extracted study/task answers.
 roster.append({'study_id':m['Study #'],'study':m['Study'],'title':m['Title'],'year':m['Year'],'venue':m['Journal or proceedings'],'identifier':m['DOI or PMID'],'bibkey':key,'doi':B[key].get('doi','')})
def run(m):
 k=m['bibkey']; candidates=[R/'references'/d/(k+'.pdf') for d in ('pdf','pdf_retry','pdf_gap')]; extra={'karim2026interpretable':'RR0242.pdf','myroshnyk2026sensors':'RR0350.pdf','ratigan2026partial':'RR0112_PMLR_v300_ratigan26a.pdf'}
 if k in extra:candidates.append(R/'results/derived/prompt86b_review/screening/fulltext'/extra[k])
 candidates.extend((R/'results/derived/prompt86b_review/pairs/fulltext').glob('*_'+k+'.pdf'))
 pdf=next((p for p in candidates if p.exists()),None)
 if pdf:
  p=O/'source_text'/(k+'.txt'); subprocess.run(['pdftotext',str(pdf),str(p)],check=True,stderr=subprocess.PIPE)
  m.update(source=str(pdf.relative_to(R)),sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(),text_source=str(p.relative_to(R)),source_type='PDF')
 else:
  html=R/'references/fulltext_html'/(k+'.html')
  if html.exists():
   from bs4 import BeautifulSoup
   soup=BeautifulSoup(html.read_text(errors='replace'),'html.parser')
   article=soup.find('article') or soup.find('main') or soup
   blocks=article.find_all(['h1','h2','h3','h4','p','table'])
   content='\n\n'.join(x.get_text(' ',strip=True) for x in blocks)
   p=O/'source_text'/(k+'.txt');p.write_text(content)
   m.update(source=str(html.relative_to(R)),sha256=hashlib.sha256(html.read_bytes()).hexdigest(),text_source=str(p.relative_to(R)),source_type='HTML')
   return m
  p=R/'references/md'/(k+'.md');m.update(source=str(p.relative_to(R)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),text_source=str(p.relative_to(R)),source_type='Markdown fallback')
 return m
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: roster=list(ex.map(run,roster))
(O/'roster.json').write_text(json.dumps(roster,ensure_ascii=False,indent=2))
print('roster',len(roster),'pdf',sum(m['source_type']=='PDF' for m in roster))
