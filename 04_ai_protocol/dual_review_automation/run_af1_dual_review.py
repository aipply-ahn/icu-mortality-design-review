#!/usr/bin/env python3
"""Durable KST hourly independent Claude/Codex review and half-hour integration."""
import argparse, concurrent.futures, datetime as dt, fcntl, hashlib, json, os, re
from pathlib import Path
import shutil, signal, subprocess, time, traceback
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'additional_file_review'; STATE=BASE/'automation'
TZ=dt.timezone(dt.timedelta(hours=9)); STOP=STATE/'STOP'
def now(): return dt.datetime.now(TZ)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):
    t=p.with_suffix(p.suffix+'.tmp'); t.write_text(json.dumps(v,ensure_ascii=False,indent=2)); t.replace(p)
def status(phase,**kw):
    last=STATE/'last_successful_integration.json'
    v=dict(time=now().isoformat(),pid=os.getpid(),phase=phase,**kw)
    if last.exists(): v['last_successful_integration']=json.loads(last.read_text())
    dump(STATE/'status.json',v); print(json.dumps(v,ensure_ascii=False),flush=True)
def wait_until(target):
    while now()<target:
        if STOP.exists(): raise KeyboardInterrupt
        time.sleep(min(10,(target-now()).total_seconds()))
def next_slot(minute):
    n=now(); t=n.replace(minute=minute,second=0,microsecond=0)
    return t if t>n else t+dt.timedelta(hours=1)
def run_ai(name,prompt,out):
    out.mkdir(exist_ok=True); (out/'prompt.txt').write_text(prompt)
    cmd=(['claude','-p','--permission-mode','acceptEdits','--allowedTools','Read,Write,Edit,Bash,Glob,Grep','--',prompt] if name=='claude' else
         ['codex','exec','--skip-git-repo-check','--sandbox','danger-full-access','-o',str(out/'answer.txt'),prompt])
    env=os.environ.copy(); env['PYTHONPATH']='/tmp/codex_ehr_xlsx_deps'+os.pathsep+env.get('PYTHONPATH','')
    env.pop('CLAUDECODE',None)
    with (out/'process.log').open('w') as log:
        p=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        dump(out/'process.json',dict(pid=p.pid,started=now().isoformat(),ai=name))
        start=time.monotonic()
        while p.poll() is None:
            if STOP.exists() or time.monotonic()-start>3300:
                os.killpg(p.pid,signal.SIGTERM)
                try: p.wait(timeout=15)
                except subprocess.TimeoutExpired: os.killpg(p.pid,signal.SIGKILL); p.wait()
                break
            time.sleep(5)
        effective_code=p.returncode
        if effective_code==0:
            try:
                from validate_af1_review_artifacts import validate
                validate(out.parent/'input.xlsx',out,integration=out.name=='integration')
            except Exception:
                effective_code=4
                (out/'artifact_validation_error.txt').write_text(traceback.format_exc())
        dump(out/'exit.json',dict(code=effective_code,process_exit_code=p.returncode,finished=now().isoformat()))
        return effective_code
COMMON='''This is authorized overnight Additional File 1 review. Work only on this project and your assigned output directory. Do not publish/send messages, edit manuscript, canonical paper files, shared ledger, controller, other reviewers' files, or start schedulers/agents. Read additional_file_review/README.md, current codebook and local source papers. Use source quotes with physical PDF page or text lines. Never invent evidence. Do not equate not checked with no problems. Preserve source numbers and distinguish cohort units and time anchors. Existing 283-cell audit is on OLD integrated SHA: rebase, never blindly apply. R5 shared task keys can duplicate maxima; AUROC_records Task IDs may be semicolon lists; rounding residual <=0.00015 alone is not error. Larger task maximum than classified-family maximum can be legitimate. Repeated/end-anchored R56 needs explicit definition. Review open_items and previous cycle findings first, then advance corpus coverage. Use PYTHONPATH=/tmp/codex_ehr_xlsx_deps for openpyxl. Incremental source review is allowed but coverage must be honest; no clean verdict until full relevant coverage verified including unchanged items supported by prior evidence. Do not run full manuscript/figure rebuilds. Preserve all existing worksheets/formulas/styles. All reports Korean.'''
def review_prompt(cycle,name,digest):
    out=cycle/name
    return COMMON+f'''\nYou are independent {name} reviewer. Input immutable workbook: {cycle/'input.xlsx'} SHA256 {digest}. Snapshot ledger {cycle/'open_items_input.json'}. Your ONLY writable output directory: {out}. Do not read other current reviewer's directory. Read earlier automation cycles for your own coverage continuity and integrated decisions. Produce corrected.xlsx (copy input if no confirmed change), ambiguous_values.md with unresolved cells, evidence.md, and report.json. report.json schema: {{"input_sha256":"{digest}","review_complete":false,"full_scope_verified":false,"no_problems":false,"changes":[{{"sheet":"Tasks","cell":"AC7","old":0.813,"new":0.692,"reason":"...","evidence":"source path, page/lines and quote"}}],"unresolved":[{{"id":"...","sheet":"...","cell":"...","issue":"...","next_step":"..."}}],"coverage":{{"studies_checked":["R5"],"remaining":["..."]}}}}. Boolean true only with explicit evidence. Even unresolved prior items must be accounted for; do not discard them. Include resolved_items: a list of objects with id and source evidence for every snapshot open ledger item you independently resolved or verified previously resolved. Include coverage.studies_checked for all 183 studies before full_scope_verified; coverage.remaining must then be empty. Corrected.xlsx changes must exactly match changes list. Prioritize substantive scientific errors over cosmetic changes. Complete and save artifacts before ending. Read the most recent integrated decisions before reusing old proposals: do not re-propose rejected/deferred edits as confirmed without NEW source evidence addressing the objection. Do not nest or concatenate old cycle prefixes in reasons. After handling critical open items, advance to the next unverified study/field from your own coverage; do not repeat the same keyword-only scan every cycle. Report field-level verified cells and full_studies_verified separately from studies partially touched.'''
def build_proposal_index(cycle):
    if (cycle/'proposal_index.json').exists() and (cycle/'proposal_evidence.json').exists(): return
    evidence={}; rows=[]
    for name in ('claude','codex'):
        path=cycle/name/'report.json'
        if not path.exists(): continue
        report=json.loads(path.read_text())
        for c in report.get('changes',[]):
            ev=c.get('evidence',''); gid=hashlib.sha256(ev.encode()).hexdigest()[:16]
            evidence[gid]=ev; reason=c.get('reason','')
            while reason.startswith('[cycle_'):
                updated=re.sub(r'^\[cycle_[^\]]*\]\s*','',reason,count=1)
                if updated==reason: break
                reason=updated
            rows.append(dict(reviewer=name,sheet=c['sheet'],cell=c['cell'],old=c['old'],new=c['new'],reason=reason,evidence_id=gid,key=c.get('key')))
    dump(cycle/'proposal_index.json',{'note':'Values preserved; redundant cycle prefixes removed. Original reports are authoritative.','proposals':rows})
    dump(cycle/'proposal_evidence.json',evidence)

def export_revision(cycle, result):
    dest=BASE/'revisions'/('auto_'+cycle.name)
    dest.mkdir(exist_ok=True)
    filename='Additional_File_1_'+cycle.name+'.xlsx'
    src=cycle/'integration'/'integrated.xlsx'; target=dest/filename
    if target.exists(): assert sha(target)==sha(src), 'Immutable exported revision mismatch'
    else: shutil.copy2(src,target)
    for name in ('ambiguous_values.md','decisions.md','proposal_decisions.json','independent_artifact_validation.json'):
        source=cycle/'integration'/name
        if source.exists() and not (dest/name).exists(): shutil.copy2(source,dest/name)
    manifest={'cycle':str(cycle.relative_to(ROOT)),'file':filename,'input_sha256':sha(cycle/'input.xlsx'),'sha256':sha(src),'changed_cells':len(result['changes']),'open_items':len(result['open_items']),'artifact_validation_passed':True,'both_reviewers_final_signoff':False,'note':'Intermediate review revision; unresolved proposals are preserved, not accepted.'}
    if not (dest/'manifest.json').exists(): dump(dest/'manifest.json',manifest)
    return str(target.relative_to(ROOT))

def clean(cycle,digest):
    for name in ('claude','codex'):
        d=cycle/name
        try:
            r=json.loads((d/'report.json').read_text()); e=json.loads((d/'exit.json').read_text())
            if e['code']!=0 or r['input_sha256']!=digest or not all(r.get(k) is True for k in ('review_complete','full_scope_verified','no_problems')) or r.get('changes')!=[] or r.get('unresolved')!=[]: return False
            if not all((d/f).exists() for f in ('corrected.xlsx','ambiguous_values.md','evidence.md')): return False
            if sha(d/'corrected.xlsx')!=digest: return False
            ledger=json.loads((cycle/'open_items_input.json').read_text())
            required={i['id'] for i in ledger['items'] if i.get('status')=='open'}
            resolved={i['id'] for i in r.get('resolved_items',[]) if i.get('evidence')}
            if not required <= resolved: return False
            cov=r.get('coverage',{})
            if len(set(cov.get('studies_checked',[])))<183 or cov.get('remaining')!=[]: return False
        except Exception: return False
    return True

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--resume-cycle', type=Path, help='Resume completed independent reviews without overwriting their artifacts')
    parser.add_argument('--adopt-existing-integration', action='store_true', help='Revalidate an already completed integration without rerunning or overwriting it')
    parser.add_argument('--integrate-now', action='store_true', help='Recovery run: integrate immediately once review artifacts exist')
    parser.add_argument('--wait-next-hour', action='store_true', help='Do not start an off-schedule initial review')
    args=parser.parse_args()
    if args.adopt_existing_integration and not args.resume_cycle: parser.error('--adopt-existing-integration requires --resume-cycle')
    STATE.mkdir(exist_ok=True); lock=(STATE/'controller.lock').open('w')
    try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError: raise SystemExit('Already running')
    current=STATE/'current.xlsx'
    ledger_current=STATE/'current_open_items.json'
    if not ledger_current.exists(): shutil.copy2(BASE/'open_items.json',ledger_current)
    if not current.exists(): shutil.copy2(BASE/'revisions/rev02_v5.75/Additional_File_1_rev02.xlsx',current)
    first=not args.wait_next_hour
    while not STOP.exists():
        if not first:
            target=next_slot(0); status('waiting_review',scheduled=target.isoformat()); wait_until(target)
        first=False
        if args.resume_cycle:
            cycle=args.resume_cycle.resolve(); args.resume_cycle=None
            assert cycle.parent==STATE.resolve()
            digest=sha(cycle/'input.xlsx'); assert sha(current)==digest, 'Resume input differs from current workbook'
            codes=[json.loads((cycle/n/'exit.json').read_text())['code'] for n in ('claude','codex')]
        else:
            cycle=STATE/('cycle_'+now().strftime('%Y%m%d_%H%M%S')); cycle.mkdir()
            shutil.copy2(current,cycle/'input.xlsx'); shutil.copy2(ledger_current,cycle/'open_items_input.json'); digest=sha(cycle/'input.xlsx')
            status('independent_review',cycle=str(cycle.relative_to(ROOT)),input_sha256=digest)
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                fs=[pool.submit(run_ai,n,review_prompt(cycle,n,digest),cycle/n) for n in ('claude','codex')]
                codes=[f.result() for f in fs]
        build_proposal_index(cycle)
        integration_time=now() if args.integrate_now else next_slot(30)
        args.integrate_now=False
        status('waiting_integration',cycle=str(cycle.relative_to(ROOT)),review_exit_codes=codes,scheduled=integration_time.isoformat())
        wait_until(integration_time)
        if clean(cycle,digest):
            shutil.copy2(current,cycle/'final_verified.xlsx'); status('complete_both_verified',cycle=str(cycle.relative_to(ROOT)),sha256=digest); return
        out=cycle/'integration'
        prompt=COMMON+f'''\nYou are integrator, not an independent reviewer. Review cycle {cycle}. Read both reports/logs/corrected workbooks and snapshot ledger. If proposal_index.json and proposal_evidence.json exist at cycle root, use them to avoid reading repeated reason prefixes; original full reports remain authoritative. You may conservatively integrate a justified subset and defer all other proposals with explicit per-proposal reasons; do not spend the whole run without saving artifacts. Save first valid candidate and open-item artifacts early, then improve only if supported. Provide proposal_decisions.json with one entry per reviewer proposal (reviewer, sheet, cell, decision=applied/rejected/deferred, reason, evidence). Input SHA {digest}. Your ONLY writable output directory {out}. Produce integrated.xlsx, ambiguous_values.md, decisions.md and integration.json. Compare exact cells and source evidence. Re-read sources to adjudicate disagreements; preserve uncertain values and carry forward ALL unresolved ledger items. Do not mark an item resolved merely because a reviewer omitted it. Retain missing/incomplete reviewer results as open blockers. Compare explicit unresolved objections against EVERY proposed edit, including changes proposed by only one reviewer. In particular, R19 discharge-vs-INTIME is disputed in Appendix A.2; do not adopt discharge just because the main text says it. R56 overall weighted-average scope and ICU-vs-hospital endpoint need separate decisions. If a proposal has not been independently adjudicated against sources, defer it to open_items rather than silently accept it. Every reviewer proposal must be recorded as applied, rejected, or deferred, in decisions.md or a companion proposal_decisions.json. All prior open items and both reviewers unresolved IDs must appear either in open_items or in resolved_items with explicit source evidence. Give each open_item id, sheet, key, column, status=open, issue, next_step, evidence; give each resolved_item id, evidence and decision. Do not omit items because they are broad or outside your current scope. Large one-reviewer proposal counts do not imply consensus. Apply only justified source-backed edits, preserving canonical task IDs and source units. integration.json schema {{"input_sha256":"{digest}","changes":[{{"sheet":"...","cell":"...","old":null,"new":null,"reason":"...","evidence":"..."}}],"open_items":[{{"id":"...","issue":"...","status":"open"}}],"resolved_items":[{{"id":"...","evidence":"...","decision":"..."}}],"validation_passed":true}}. Validate actual workbook changes exactly match declared changes, row counts, unique canonical IDs, references, numeric ranges, formulas and unchanged worksheets. validation_passed is SCIENTIFIC overall sign-off and stays false while any scope is unverified. Separately report artifact_validation_passed for workbook integrity, declared changes, stable IDs and references; this can be true for a valid intermediate revision with unresolved scientific questions. A valid intermediate revision is adopted for the next review; only both independent reviewers can trigger final completion. Produce artifacts even if reviewers failed: input copy and blockers. Never declare both AIs agree; the controller checks this on next same-version reviews.'''
        status('integration',cycle=str(cycle.relative_to(ROOT)))
        if args.adopt_existing_integration:
            args.adopt_existing_integration=False
            exit_data=json.loads((out/'exit.json').read_text())
            assert exit_data.get('process_exit_code',exit_data['code'])==0, 'Existing integration AI did not exit normally'
            from validate_af1_review_artifacts import validate
            validate(cycle/'input.xlsx',out,integration=True)
            dump(out/'revalidated_for_adoption.json',dict(time=now().isoformat(),reason='Independent artifact checks separated from scientific final sign-off',previous_effective_exit_code=exit_data['code']))
            code=0
        else:
            code=run_ai('codex',prompt,out)
        try:
            r=json.loads((out/'integration.json').read_text())
            assert code==0 and r['input_sha256']==digest
            from validate_af1_review_artifacts import validate
            artifact_result=validate(cycle/'input.xlsx',out,integration=True)
            assert artifact_result['artifact_validation_passed'] is True
            assert sha(cycle/'input.xlsx')==digest
            assert all((out/f).exists() for f in ('integrated.xlsx','ambiguous_values.md','decisions.md'))
            # Independently verify every changed scalar cell and retain topology.
            import openpyxl
            a=openpyxl.load_workbook(cycle/'input.xlsx'); b=openpyxl.load_workbook(out/'integrated.xlsx')
            assert a.sheetnames==b.sheetnames
            actual={}
            for s in a.sheetnames:
                x,y=a[s],b[s]; assert (x.max_row,x.max_column)==(y.max_row,y.max_column)
                for row in x:
                    for c in row:
                        v=y[c.coordinate].value
                        if c.value!=v: actual[(s,c.coordinate)]=(c.value,v)
            declared={}
            for c in r['changes']:
                assert c.get('reason') and c.get('evidence')
                k=(c['sheet'],c['cell']); assert k not in declared; declared[k]=(c['old'],c['new'])
            assert actual==declared, 'Actual changes differ from integration manifest'
            # Persist unresolved issues across cycles, never lose an omitted reviewer finding.
            prior=json.loads((cycle/'open_items_input.json').read_text())
            ledger={i['id']:dict(i) for i in prior['items']}
            required={i['id'] for i in prior['items'] if i.get('status')=='open'}
            for name in ('claude','codex'):
                rp=cycle/name/'report.json'
                if rp.exists():
                    rr=json.loads(rp.read_text())
                    for i in rr.get('unresolved',[]):
                        required.add(i['id'])
                        ledger.setdefault(i['id'],dict(i,status='open'))
            open_ids={i['id'] for i in r['open_items']}
            resolutions={i['id']:i for i in r.get('resolved_items',[]) if i.get('evidence') and i.get('decision')}
            assert required <= open_ids|resolutions.keys(), 'Integrator omitted pending issue IDs'
            for i in r['open_items']:
                old=ledger.get(i['id'],{})
                ledger[i['id']]={**old,**i,'status':'open'}
            for k,i in resolutions.items():
                ledger[k]={**ledger.get(k,{}),**i,'status':'resolved','resolved_in':cycle.name}
            temp_current=STATE/'current.tmp.xlsx'; shutil.copy2(out/'integrated.xlsx',temp_current); temp_current.replace(current)
            dump(ledger_current,{'note':'Independent review automation ledger; original ledger preserved.', 'items':list(ledger.values())})
            exported_revision=export_revision(cycle,r)
            dump(STATE/'last_successful_integration.json',dict(time=now().isoformat(),cycle=str(cycle.relative_to(ROOT)),sha256=sha(current),changed_cells=len(actual),open_items=len(r['open_items']),exported_revision=exported_revision))
            status('cycle_integrated',cycle=str(cycle.relative_to(ROOT)),sha256=sha(current),changed_cells=len(actual),open_items=len(r['open_items']))
        except Exception as ex:
            status('integration_rejected_retry_next_hour',cycle=str(cycle.relative_to(ROOT)),error=str(ex)); (cycle/'validation_error.txt').write_text(traceback.format_exc())
    status('stopped_by_STOP_file')
if __name__=='__main__':
    try: main()
    except KeyboardInterrupt: status('stopped_by_STOP_file')
    except Exception:
        status('controller_error'); traceback.print_exc(); raise
