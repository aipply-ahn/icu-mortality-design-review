"""Full-text assessment, protocol v3.3 (final run; changes from v3.2 at the end of this docstring). Same evidence-challenge-response steps as v3.1 (screening_ft_final.py,
round 4) with the v3.2 end-of-round closing check:
  after the challenge step and after each consensus round k = 1..3:
   a. a source problem reported with could_change_decision = yes  -> stop; SOURCE_PROBLEM_REPORTED (program check of the
      original file, then restart from the independent assessment if the text is repaired)
   b. challenges with impact "evidence" never hold a report open
   c. same decision (and, for EXCLUDE, same code), no open decision/criterion-impact challenge -> RESOLVED[_WITH_CORRECTION]
   d. same decision with open decision/criterion-impact challenges, or EXCLUDE with different codes -> ft_relevance by
      both systems independently. The program does not trust the summary field: it recomputes the overall answer from
      every separate answer and the combined answer, rejects an answer whose summary disagrees (one retry with the
      problems), and closes only when both systems' recomputed answers are "yes" (RESOLVED_NOT_DECISIVE). Different
      codes close only when both name the same code under the combined effect. Otherwise the next consensus round.
   e. both UNCERTAIN with no open decision-impact challenge -> ADDITIONAL_EVIDENCE_NEEDED
   f. after round 3 -> UNRESOLVED (decisions differ, or relevance not shown) or CODE_UNRESOLVED (codes only) -> author
Closing states after a decision (fx_closure helpers): SOURCE_CHECK_NEEDED when a decision-carrying claim rests only on
blocks whose transcription is not confirmed, now including CHECKED_NUMBERS_ONLY tables and figures (fx_struct_v5),
except a figure quote found in the caption.

Routes for round 5 (round4/reclassify_v32.json):
  RESTART_SOURCE_REPAIRED  new independent assessment on the repaired text (round-4 answers not given, kept for audit)
  RERUN_FORMAT             round-4 steps before the failed step are kept; the failed answer(s) are asked again with the
                           v3.2 prompt and the run continues under v3.2
  RELEVANCE_REVIEW, CODE_ONLY   ft_relevance on the round-4 final assessments (all three rounds used); closes, or -> author
  FT_PD=<prompt folder> FT_OUT=round5 python screening_ft_v32.py run <ids.txt>
v3.3 (2026-11-13, external opinion 20; round-5 closing errors FT0424, FT0801, FT0848, FT1180, FT1221, FT1238 and empty
author questions FT0735, FT0851):
  - every report starts from the independent assessment (no round-4/5 answers are given or reused; no routes)
  - ft_relevance: code_changes is about the system's own code; code_after is required for EXCLUDE when the combined
    decision holds, must equal the own code when code_changes is "no", differ when "yes", and be empty when
    "cannot_tell" (checked; one retry)
  - different codes close only when both systems keep the decision in every separate and combined answer, no answer is
    cannot_tell, both give combined code_changes yes/no and the same code_after (one of the two codes): state
    RESOLVED_CODE_CORRECTED (not RESOLVED_NOT_DECISIVE). Otherwise the next consensus round; after round 3
    CODE_UNRESOLVED
  - RESOLVED_NOT_DECISIVE only when both systems' recomputed overall answers are "yes" (same decision and same code)
  - UNCERTAIN: every UNCLEAR criterion of an experiment without a FAILED criterion must be covered by missing_evidence
    or open_in_report (checked). Both UNCERTAIN -> ADDITIONAL_EVIDENCE_NEEDED when either system names material outside
    the report, otherwise UNCERTAIN_IN_REPORT (author judgement on what the report leaves open)
  FT_PD=<prompt folder> FT_OUT=<folder> python screening_ft_v33.py run <ids.txt>"""
import collections, glob, hashlib, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
os.environ.setdefault('FT_ELIG', 'eligibility_definition_v2.1.md')
os.environ.setdefault('FT_OUT', 'final_run')
import screening_ft as B
import fx_closure
fx_closure.UNCHECKED = set(fx_closure.UNCHECKED) | {'CHECKED_NUMBERS_ONLY'}     # v3.2: numbers agree, placement not confirmed
# v3.3: the last assessment is the last independent/consensus step. fx_closure.last_assessment skipped only the
# challenge step, so after a relevance review it returned the relevance answers (no decision, no evidence): the
# code-only state and the transcription check of decisive evidence were not applied to reports ending in a relevance
# review (v3.2, round 5)
fx_closure.last_assessment = lambda steps: next(st for st in reversed(steps) if st['step'] != 'challenge' and not st['step'].startswith('relevance'))

PD = os.path.join(B.SEL, os.environ.get('FT_PD', 'prompts/final_v3.3'))
FS = os.path.join(B.S3, 'fulltext_structured')
body = lambda n: open(f'{PD}/{n}.txt').read().split('-' * 108 + '\n', 1)[1]
ASSESS = body('ft_assess_common')
NAMES = ('ft_assess_common', 'ft_round1', 'ft_challenge', 'ft_consensus', 'ft_reconsensus', 'ft_relevance')
PR = {n: body(n).replace('{ELIGIBILITY}', B.ELIG).replace('{ASSESS}', ASSESS) for n in NAMES[1:]}
HASH = {n: hashlib.sha256(body(n).encode()).hexdigest() for n in NAMES}
HASH['eligibility'] = hashlib.sha256(B.ELIG.encode()).hexdigest()
CRIT = ['population', 'setting_time', 'input', 'outcome', 'model', 'results']
CODE_OF = {'study_type': {'NOT_ORIGINAL', 'NOT_PEER_REVIEWED'}, 'population': {'PAEDIATRIC', 'SINGLE_CONDITION'},
           'setting_time': {'NOT_ICU'}, 'input': {'NOT_PATIENT_EHR'}, 'outcome': {'NO_DEATH_OUTCOME'},
           'model': {'NOT_ML'}, 'results': {'NOT_PREDICTION'}}
ST = {'MET', 'FAILED', 'UNCLEAR'}
TYPES = {'FACT_ERROR', 'IRRELEVANT', 'INSUFFICIENT', 'RULE_MISAPPLIED', 'OMITTED_COUNTEREVIDENCE', 'EVIDENCE_UNAVAILABLE', 'INVALID_CONCLUSION'}
IMPACT = {'decision', 'criterion', 'evidence'}
DECISIVE_IMPACT = ('decision', 'criterion')
RESP = {'ACCEPT', 'REJECT', 'PARTIAL', 'UNRESOLVED'}
YN = {'yes', 'no'}; YNC = {'yes', 'no', 'cannot_tell'}; YNCN = YNC | {'not_applicable'}
OUT = B.OUTDIR; WORK = B.WORK
os.makedirs(WORK, exist_ok=True)
R4 = os.path.join(B.HERE, 'round4')

sys.path.insert(0, FS)
import fx_json_view
import csv as _csv
PIDS = {r['record_id']: r['paper_id'] for r in _csv.DictReader(open(f'{FS}/paper_ids.csv'))}


def _parse(text, uid):
    d = json.JSONDecoder(strict=False).raw_decode(text[text.index('{'):])[0]
    if d.get('id') not in (uid, PIDS.get(uid)): raise ValueError('id mismatch')
    d['id'] = uid
    return d


B.parse = _parse


def structured(rec):
    """(report JSON given to the models, citable-ID index {id: (text, status)}, figure captions {id: caption})."""
    doc = json.load(open(f'{FS}/json/{B.safe(rec["id"])}.json'))
    caps = {}
    for f in doc.get('figures') or []:
        caps[f['id']] = f.get('caption') or ''
        for p in f.get('panels') or []: caps[p['id']] = (f.get('caption') or '') + ' ' + (p.get('caption') or '')
    return fx_json_view.view(doc), fx_json_view.index(doc), caps


# ------------------------------------------------------------------ automatic checks
def claims(d):
    return {'report-study_type'} | {f"{x.get('id')}-{c}" for x in d.get('experiments') or [] for c in CRIT} | {'decision'}


def derive(d):
    if d['study_type']['status'] == 'FAILED':
        return 'EXCLUDE', CODE_OF['study_type']
    xs = d['experiments']; st = [[x['criteria'][c]['status'] for c in CRIT] for x in xs]
    if d['study_type']['status'] == 'MET' and any(all(s == 'MET' for s in r) for r in st):
        return 'INCLUDE', set()
    if xs and all('FAILED' in r for r in st):
        m = min(r.count('FAILED') for r in st)
        firsts = [CRIT[r.index('FAILED')] for r in st if r.count('FAILED') == m]
        return 'EXCLUDE', CODE_OF[min(firsts, key=CRIT.index)]
    return 'UNCERTAIN', set()


def qmatch(q, t):
    """Quote check: exact (after B.norm), or ignoring whitespace (source text split inside a word, 'log-r ank'), or also
    ignoring standalone 3-4 digit line numbers of the source (preprint line numbering interleaved with the text)."""
    if q in t: return True
    nq = re.sub(r'\s', '', q)
    if nq in re.sub(r'\s', '', t): return True
    return nq in re.sub(r'\s', '', re.sub(r'(?<!\S)\d{3,4}(?!\S)', ' ', t))


def quotes(ev, idx, p, extra=''):
    for e in ev:
        blk = (e.get('block') or '').strip(); ok = True
        if blk.lower().startswith('additional'):
            q = B.norm(e.get('quote')).strip('"\' .…'); ok = bool(extra) and bool(q) and qmatch(q, B.norm(extra))
            if not ok: p.append(f'evidence {e.get("id")}: additional material must be cited with an exact quote found in it')
        elif blk not in idx:
            ok = False; p.append(f'evidence {e.get("id")}: element id {blk!r} does not exist in the report JSON')
        else:
            e['block_status'] = idx[blk][1]
            q = B.norm(e.get('quote')).strip('"\' .…')
            if q and not qmatch(q, B.norm(idx[blk][0])):
                ok = False; p.append(f'evidence {e.get("id")}: the quoted phrase is not in element {blk}')
        if not (e.get('statement') or '').strip():
            ok = False; p.append(f'evidence {e.get("id")}: statement is required')
        e['quote_found'] = ok


def check_source_problems(d, p):
    sp = d.get('source_problems', [])
    if not isinstance(sp, list): p.append('source_problems must be a list (empty if none)'); return
    for x in sp:
        if not isinstance(x, dict) or x.get('could_change_decision') not in YN:
            p.append('each source_problems item needs where, kind, expected and could_change_decision yes or no')


def validate(d, text, uid, against=None, other=None, mine_answered=None):
    p = []
    if d.get('id') != uid: p.append('id does not match the report id')
    if d.get('decision') not in ('INCLUDE', 'EXCLUDE', 'UNCERTAIN'): p.append('decision must be INCLUDE, EXCLUDE or UNCERTAIN')
    ev = d.get('evidence') or []; ids = [e.get('id') for e in ev]
    if len(ids) != len(set(ids)): p.append('evidence IDs are not unique')
    quotes(ev, text, p)
    good = {e.get('id') for e in ev if e.get('quote_found')}
    xs = d.get('experiments')
    st_failed = isinstance(d.get('study_type'), dict) and d['study_type'].get('status') == 'FAILED'
    if not isinstance(d.get('study_type'), dict) or not isinstance(xs, list) or (not xs and not st_failed):
        return p + ['study_type is required, and at least one experiment unless the study type is FAILED (then "experiments": [] is allowed)']
    xids = [x.get('id') for x in xs]
    def crit(name, c, where):
        if not isinstance(c, dict) or c.get('status') not in ST:
            p.append(f'{where}-{name}: status must be MET, FAILED or UNCLEAR'); return
        for i in c.get('evidence_ids') or []:
            if i not in ids: p.append(f'{where}-{name}: evidence ID {i} does not exist')
        if c['status'] in ('MET', 'FAILED') and not (set(c.get('evidence_ids') or []) & good):
            p.append(f'{where}-{name} is {c["status"]} but cites no valid evidence item')
    crit('study_type', d['study_type'], 'report')
    for x in xs:
        for c in CRIT: crit(c, (x.get('criteria') or {}).get(c), x.get('id', '?'))
    for e in ev:
        ex = e.get('experiment_ids')
        if not isinstance(ex, list) or not ex or any(i not in xids + ['report'] for i in ex):
            p.append(f'evidence {e.get("id")}: experiment_ids must be a list of existing experiment IDs or ["report"]')
    check_source_problems(d, p)
    check_uncertain(d, p, xids, ids)
    if not p:
        dec, codes = derive(d)
        if d['decision'] != dec: p.append(f'decision {d["decision"]} contradicts the criterion statuses, which give {dec}')
        elif dec == 'EXCLUDE' and d.get('code') not in codes: p.append(f'code {d.get("code")} does not match the failing criterion (allowed: {sorted(codes)})')
        elif dec != 'EXCLUDE' and d.get('code'): p.append('code must be empty unless EXCLUDE')
    if against is not None:
        got = {r.get('challenge_id') for r in d.get('responses_to_challenges') or []}
        for c in against:
            if c['challenge_id'] not in got: p.append(f'challenge {c["challenge_id"]} against you is not answered')
        for r in d.get('responses_to_challenges') or []:
            if r.get('response') not in RESP: p.append(f'response to {r.get("challenge_id")} must be ACCEPT, REJECT, PARTIAL or UNRESOLVED')
            if r.get('response') == 'REJECT' and not (set(r.get('evidence_ids') or []) & good):
                p.append(f'REJECT of {r.get("challenge_id")} must cite your valid evidence')
    if other is not None:
        p += check_challenges(d.get('challenges') or [], other, good, 'challenges')
    if mine_answered is not None:
        got = {x.get('challenge_id'): x.get('status') for x in d.get('my_challenges_status') or []}
        for cid in mine_answered:
            if got.get(cid) not in ('WITHDRAW', 'MAINTAIN'): p.append(f'my_challenges_status: give WITHDRAW or MAINTAIN for your challenge {cid}')
    return p


def check_uncertain(d, p, xids, ids):
    """missing_evidence / open_in_report items are complete; for UNCERTAIN every UNCLEAR criterion of an experiment
    without a FAILED criterion (and an UNCLEAR study type) is covered by one of them."""
    me, oi = d.get('missing_evidence') or [], d.get('open_in_report') or []
    if not isinstance(me, list) or not isinstance(oi, list): p.append('missing_evidence and open_in_report must be lists'); return
    for name, lst, need in (('missing_evidence', me, ('material', 'question')), ('open_in_report', oi, ('issue', 'question'))):
        for k, x in enumerate(lst):
            if not isinstance(x, dict): p.append(f'{name}[{k}] must be an object'); continue
            for fld in need:
                if not str(x.get(fld) or '').strip(): p.append(f'{name}[{k}]: {fld} is empty')
            if x.get('criterion') not in ['study_type'] + CRIT: p.append(f'{name}[{k}]: criterion must be one of {["study_type"] + CRIT}')
            if x.get('experiment_id') not in xids + ['report']: p.append(f'{name}[{k}]: experiment_id must be an experiment ID or "report"')
            for i in x.get('evidence_ids') or []:
                if i not in ids: p.append(f'{name}[{k}]: evidence ID {i} does not exist')
    if d.get('decision') != 'UNCERTAIN': return
    cov = {(x.get('experiment_id'), x.get('criterion')) for x in me + oi if isinstance(x, dict)}
    need = []
    if (d.get('study_type') or {}).get('status') == 'UNCLEAR': need.append(('report', 'study_type'))
    for x in d.get('experiments') or []:
        cr = x.get('criteria') or {}
        if any((cr.get(c) or {}).get('status') == 'FAILED' for c in CRIT): continue
        need += [(x.get('id'), c) for c in CRIT if (cr.get(c) or {}).get('status') == 'UNCLEAR']
    for e, c in need:
        if (e, c) not in cov and not (c == 'study_type' and any(k[1] == 'study_type' for k in cov)):
            p.append(f'UNCERTAIN: {e}-{c} is UNCLEAR but has no missing_evidence or open_in_report item (give one, with the question)')


def check_challenges(chs, other, good, where):
    p = []; oc = claims(other); oe = {e.get('id') for e in other.get('evidence') or []}
    for c in chs:
        cid = c.get('challenge_id')
        if c.get('claim_id') not in oc: p.append(f'{where} {cid}: claim_id {c.get("claim_id")} is not a claim of the other assessment')
        for i in c.get('target_evidence_ids') or []:
            if i not in oe: p.append(f'{where} {cid}: target evidence {i} is not in the other assessment')
        if c.get('type') not in TYPES: p.append(f'{where} {cid}: type must be exactly one of {sorted(TYPES)}')
        if c.get('impact') not in IMPACT: p.append(f'{where} {cid}: impact must be decision, criterion or evidence')
        for i in c.get('support_evidence_ids') or []:
            if i not in good: p.append(f'{where} {cid}: support evidence {i} does not exist or is not valid')
    return p


def validate_challenge(d, text, uid, other):
    p = []
    if d.get('id') != uid: p.append('id does not match the report id')
    ev = d.get('evidence') or []; quotes(ev, text, p)
    good = {e.get('id') for e in ev if e.get('quote_found')}
    if not isinstance(d.get('claims_checked'), list): p.append('claims_checked is required')
    check_source_problems(d, p)
    return p + check_challenges(d.get('challenges') or [], other, good, 'challenge')


def holds(d):
    """Overall answer recomputed from the separate and combined answers."""
    ans = [(x.get('decision_changes'), x.get('code_changes')) for x in d.get('items') or []]
    c = d.get('combined') or {}; ans.append((c.get('decision_changes'), c.get('code_changes')))
    if any(a == 'yes' or b == 'yes' for a, b in ans): return 'no'
    if all(a == 'no' and b in ('no', 'not_applicable') for a, b in ans): return 'yes'
    return 'cannot_tell'


def validate_relevance(d, uid, open_uids, cur, text, own_code=''):
    p = []
    if d.get('id') != uid: p.append('id does not match the report id')
    dec = cur['A']['decision']
    items = d.get('items')
    if not isinstance(items, list): return p + ['items must be a list']
    got = [x.get('challenge_uid') for x in items]
    for u in open_uids:
        if u not in got: p.append(f'open challenge {u} is not answered in items')
    for u in got:
        if u not in open_uids: p.append(f'items: {u} is not an open challenge')
    known = {e.get('id') for r in 'AB' for e in cur[r].get('evidence') or []} | set(text)
    xids = {x.get('id') for r in 'AB' for x in cur[r].get('experiments') or []}
    def one(x, where):
        if x.get('decision_changes') not in YNC: p.append(f'{where}: decision_changes must be yes, no or cannot_tell')
        if x.get('code_changes') not in YNCN: p.append(f'{where}: code_changes must be yes, no, cannot_tell or not_applicable')
        if dec == 'INCLUDE' and x.get('code_changes') != 'not_applicable': p.append(f'{where}: code_changes is not_applicable for INCLUDE')
        if dec == 'EXCLUDE' and x.get('code_changes') == 'not_applicable': p.append(f'{where}: code_changes must be yes, no or cannot_tell for EXCLUDE')
        ids = x.get('evidence_ids') or []
        if x.get('decision_changes') == 'no' and not ids: p.append(f'{where}: a "no" must name the evidence on which the decision rests')
        for i in ids:
            if i not in known: p.append(f'{where}: evidence {i} is not an evidence ID of either assessment or an element ID of the report')
    for x in items: one(x, f'item {x.get("challenge_uid")}')
    c = d.get('combined')
    if not isinstance(c, dict): p.append('combined is required')
    else:
        one(c, 'combined')
        if dec == 'INCLUDE' and c.get('decision_changes') == 'no' and c.get('remaining_experiment') not in xids:
            p.append('combined: remaining_experiment must name an experiment of either assessment')
        if dec == 'EXCLUDE' and c.get('decision_changes') == 'no':
            cc, after = c.get('code_changes'), (c.get('code_after') or '').strip()
            if cc == 'cannot_tell' and after: p.append('combined: code_changes is cannot_tell, so code_after must be empty')
            if cc in ('yes', 'no') and after not in B.CODES: p.append(f'combined: code_after must be one of {B.CODES}')
            elif cc == 'no' and after != own_code: p.append(f'combined: code_changes is no, so code_after must be your current code {own_code}')
            elif cc == 'yes' and after == own_code: p.append(f'combined: code_changes is yes, but code_after is your current code {own_code}')
    check_source_problems(d, p)
    if d.get('selection_conclusion_holds') not in YNC: p.append('selection_conclusion_holds must be yes, no or cannot_tell')
    elif not p and d['selection_conclusion_holds'] != holds(d):
        p.append(f'selection_conclusion_holds is {d["selection_conclusion_holds"]} but the separate and combined answers give {holds(d)}')
    return p


# ------------------------------------------------------------------ calls
def call(step, rv, name, prompt, uid, check):
    path = f'{WORK}/{name}_{rv}.json'; sha = hashlib.sha256(prompt.encode()).hexdigest()
    if os.path.exists(path):
        j = json.load(open(path))
        if j.get('prompt_sha256') == sha:
            if j['decision'].get('validation') != 'failed': return j['decision']
            try:      # a cached failed answer is checked again (the checker may have been corrected); no new model call
                d = B.parse(j['calls'][-1]['raw'], uid); probs = check(d)
            except Exception:
                probs = ['unparsable']
            if not probs:
                j['calls'][-1]['revalidated'] = time.strftime('%Y-%m-%dT%H:%M:%S%z'); j['decision'] = d
                json.dump(j, open(path, 'w'), ensure_ascii=False); return d
            return j['decision']
    log, q, d = [], prompt, None
    for attempt in range(2):
        for k in range(30):
            t0 = time.strftime('%Y-%m-%dT%H:%M:%S%z')
            raw, meta = B.call_claude(q) if rv == 'A' else B.call_codex(q, f'{name}_{rv}')
            if re.search(r'Not logged in|Please run /login|authentication|invalid api key|401', (raw or '')[:300], re.I) and '{' not in (raw or '')[:50]:
                with open(f'{OUT}/errors.log', 'a') as fe: fe.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')}\tSTOP: login/authentication failure ({rv}): {(raw or '')[:120]}\n")
                os._exit(3)
            if re.search(r"Failed to authenticate|API Error: \d{3}|Cloudflare|overloaded|Internal server error|ECONNRESET|socket hang up", (raw or '')[:400], re.I) and '{' not in (raw or '')[:50]:
                with open(f'{OUT}/errors.log', 'a') as fe: fe.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')}\tAPI error ({rv}, {name}), retry in 120 s: {(raw or '')[:120]}\n")
                time.sleep(120); continue      # service error: not an answer, asked again (v3.3 test run, 2026-11-13)
            if not re.search(r"hit your [\w -]*limit|weekly limit|usage limit|rate limit|quota|limit · resets", raw, re.I) or '{' in raw[:50]: break
            time.sleep(900)
        try:
            d = B.parse(raw, uid); probs = check(d)
        except Exception as e:
            d, probs = None, [f'the answer is not one valid JSON object ({type(e).__name__})']
        log.append({'attempt': attempt + 1, 'start': t0, 'meta': meta, 'problems': probs, 'raw': raw})
        if d is not None and not probs:
            json.dump({'step': step, 'reviewer': rv, 'prompt_sha256': sha, 'calls': log, 'decision': d}, open(path, 'w'), ensure_ascii=False)
            return d
        q = prompt + '\n\nYOUR PREVIOUS ANSWER FAILED THESE CHECKS. Return a corrected JSON object.\n- ' + '\n- '.join(probs) + '\n\nYOUR PREVIOUS ANSWER\n' + raw[-30000:]
    fb = dict(d) if isinstance(d, dict) else {'id': uid}
    fb['validation'] = 'failed'; fb['validation_problems'] = log[-1]['problems']
    json.dump({'step': step, 'reviewer': rv, 'prompt_sha256': sha, 'calls': log, 'decision': fb}, open(path, 'w'), ensure_ascii=False)
    return fb


js = lambda d: json.dumps({k: v for k, v in d.items() if k not in ('quote_found', 'validation', 'validation_problems', 'changed')}, ensure_ascii=False, indent=1)
failed = lambda *ds: any(d.get('validation') == 'failed' for d in ds)


def pair(fn, keep=None):
    """Both reviewers in parallel; keep = {reviewer: answer} reused from round 4 (only the other side is asked)."""
    keep = keep or {}
    with ThreadPoolExecutor(2) as ex:
        f = {r: (None if r in keep else ex.submit(fn, r)) for r in 'AB'}
        return tuple(keep[r] if r in keep else f[r].result() for r in 'AB')


def seed_answers(seed, name):
    """Valid round-4 answers of step `name` (only for RERUN_FORMAT)."""
    st = next((s for s in seed or [] if s['step'] == name), None)
    return {r: st[r] for r in 'AB' if st and isinstance(st.get(r), dict) and st[r].get('validation') != 'failed'} if st else {}


# ------------------------------------------------------------------ end-of-round closing check
def open_decisive(led):
    return [c for c in led if c['resolution'] in ('OPEN', 'PENDING', 'MAINTAINED') and c['impact'] in DECISIVE_IMPACT]


SC_FILE = f'{OUT}/source_checks.json'
SOURCE_CHECKS = json.load(open(SC_FILE)) if os.path.exists(SC_FILE) else {}


def src_problems(step, uid=None):
    """Source problems that could change the decision, except those raised in steps the program has already checked
    against the original file without finding a transcription error (source_checks.json; protocol 5a)."""
    chk = SOURCE_CHECKS.get(uid) or {}
    if step.get('step') in (chk.get('steps') or []): return []
    els = chk.get('elements') or []      # elements already checked: the same problem raised again (e.g. in the challenge step, which has no SOURCE CHECK field) does not stop the rounds
    return [dict(x, by=r) for r in 'AB' for x in (step.get(r) or {}).get('source_problems') or [] if isinstance(x, dict) and x.get('could_change_decision') == 'yes'
            and not any(re.search(rf'(?<![A-Za-z0-9]){re.escape(e)}(?![0-9])', str(x.get('where') or '')) for e in els)]


def source_check_text(uid):
    chk = SOURCE_CHECKS.get(uid)
    return chk['result'] if chk else 'none'


def relevance(rec, steps, cur, full, text, tag):
    """ft_relevance by both systems; returns (closed, code, step record)."""
    uid = rec['id']; s = B.safe(uid); led = fx_closure.challenge_ledger(steps)
    op = open_decisive(led); uids = [c['uid'] for c in op]
    ca, cb = cur['A'].get('code') or '', cur['B'].get('code') or ''
    codes = 'same' if ca == cb else f'assessment A: {ca}; assessment B: {cb}'
    view = [{'challenge_uid': c['uid'], 'raised_by': c['by'], 'against': c['to'], 'claim_id': c['claim_id'], 'type': c['type'],
             'impact': c['impact'], 'reason': c['reason'], 'responses': [{'response': x[1], 'reason': x[2]} for x in c['responses']],
             'challenger_verdicts': [{'status': x[1], 'reason': x[2]} for x in c['verdicts']]} for c in op]
    o = {'A': 'B', 'B': 'A'}
    def prompt(r):
        return (PR['ft_relevance'].replace('{OWN}', js(cur[r])).replace('{OTHER}', js(cur[o[r]])).replace('{CODES}', codes)
                .replace('{OPEN}', json.dumps(view, ensure_ascii=False, indent=1)).replace('{REPORT}', full))
    a, b = pair(lambda r: call(tag, r, f'{tag}_{s}', prompt(r), uid, lambda d, r=r: validate_relevance(d, uid, uids, cur, text, cur[r].get('code') or '')))
    ok = {r: (d.get('validation') != 'failed' and holds(d) == 'yes') for r, d in (('A', a), ('B', b))}
    code = cur['A'].get('code') or ''; kind = 'not_decisive'
    if cur['A']['decision'] == 'EXCLUDE' and ca != cb:
        # different codes: one system's code changes by definition, so the overall answer cannot be "yes". The decision
        # holds when every separate and combined decision_changes is "no" for both; the code is set when both name the
        # same code under the combined effect, one of the two codes in dispute (protocol 5e).
        # v3.3: no answer may be cannot_tell, and the combined code answer must be definite (yes/no) with a code_after
        dec_ok = {r: d.get('validation') != 'failed' and all(x.get('decision_changes') == 'no' and x.get('code_changes') in ('yes', 'no')
                                                              for x in (d.get('items') or []) + [d.get('combined') or {}])
                  for r, d in (('A', a), ('B', b))}
        after = {(d.get('combined') or {}).get('code_after') for d in (a, b)}; kind = 'code_corrected' 
        code = next(iter(after)) if len(after) == 1 and dec_ok['A'] and dec_ok['B'] and next(iter(after)) in (ca, cb) else None
        ok = dec_ok
    closed = ok['A'] and ok['B'] and code is not None
    step = {'step': tag, 'A': a, 'B': b, 'open_challenges': uids, 'codes': codes,
            'program_check': {'A_holds': holds(a) if a.get('validation') != 'failed' else 'invalid', 'B_holds': holds(b) if b.get('validation') != 'failed' else 'invalid',
                              'code_after_agreed': code, 'closed': closed, 'kind': kind if closed else None}}
    return closed, code, step


def end_of_round(rec, steps, cur, k, full, text):
    """None (continue) or (final decision, code, how)."""
    sp = src_problems(steps[-1], rec['id'])
    if sp: return 'SOURCE_PROBLEM_REPORTED', '', 'source problem reported'
    led = fx_closure.challenge_ledger(steps); op = open_decisive(led)
    da, db = cur['A']['decision'], cur['B']['decision']
    if da == db and da in ('INCLUDE', 'EXCLUDE'):
        same_code = da == 'INCLUDE' or (cur['A'].get('code') == cur['B'].get('code'))
        if not op and same_code: return da, cur['A'].get('code') or '', 'agreement'
        closed, code, st = relevance(rec, steps, cur, full, text, f'relevance{k}')
        steps.append(st)
        if src_problems(st, rec['id']): return 'SOURCE_PROBLEM_REPORTED', '', 'source problem reported in the relevance step'
        if closed: return da, code, 'relevance'
        return None
    if da == db == 'UNCERTAIN' and not [c for c in op if c['impact'] == 'decision']:
        return 'ESCALATE (both UNCERTAIN; author material)', '', 'both uncertain'
    return None


def assess(rec, seed=None):
    uid = rec['id']; full, text, caps = structured(rec); s = B.safe(uid)
    keep = seed_answers(seed, 'independent')
    a, b = pair(lambda r: call('round1', r, f'r1_{s}', PR['ft_round1'].replace('{REPORT}', full), uid, lambda d: validate(d, text, uid)), keep)
    steps = [{'step': 'independent', 'A': a, 'B': b, 'paper_id': PIDS.get(uid), 'reused_from_round4': sorted(keep)}]
    if failed(a, b): return out(rec, steps, 'VALIDATION_FAILED', '')
    if src_problems(steps[-1], uid): return out(rec, steps, 'SOURCE_PROBLEM_REPORTED', '')
    other = {'A': b, 'B': a}
    keep = seed_answers(seed, 'challenge')
    ca, cb = pair(lambda r: call('challenge', r, f'ch_{s}', PR['ft_challenge'].replace('{OTHER}', js(other[r])).replace('{REPORT}', full), uid,
                                 lambda d: validate_challenge(d, text, uid, other[r])), keep)
    steps.append({'step': 'challenge', 'A': ca, 'B': cb, 'reused_from_round4': sorted(keep)})
    if failed(ca, cb): return out(rec, steps, 'VALIDATION_FAILED', '')
    o = {'A': 'B', 'B': 'A'}
    cur = {'A': a, 'B': b}
    against = {'A': cb.get('challenges') or [], 'B': ca.get('challenges') or []}
    for k in range(0, 4):
        r_ = end_of_round(rec, steps, cur, k, full, text)
        if r_: return out(rec, steps, r_[0], r_[1], how=r_[2])
        if k == 3: break
        led = fx_closure.challenge_ledger(steps)
        mine = {r: [c['challenge_id'] for c in led if c['by'] == r and c['resolution'] == 'PENDING'] for r in 'AB'}
        def prompt(r):
            yours = [dict(c, response={'response': c['status'], 'reason': c.get('response_reason')}) for c in led if c['by'] == r and c['resolution'] == 'PENDING']
            return (PR['ft_consensus'].replace('{OWN}', js(cur[r])).replace('{OTHER}', js(cur[o[r]]))
                    .replace('{AGAINST}', json.dumps(against[r], ensure_ascii=False, indent=1))
                    .replace('{YOURS}', json.dumps(yours, ensure_ascii=False, indent=1)).replace('{SOURCE_CHECK}', source_check_text(uid)).replace('{REPORT}', full))
        prev = dict(cur)
        keep = seed_answers(seed, f'consensus{k + 1}')
        na, nb = pair(lambda r: call(f'consensus{k + 1}', r, f'c{k + 1}_{s}', prompt(r), uid,
                                     lambda d, r=r: validate(d, text, uid, against=against[r], other=prev[o[r]], mine_answered=mine[r])), keep)
        for r, n in (('A', na), ('B', nb)): n['changed'] = n.get('decision') != prev[r].get('decision')
        steps.append({'step': f'consensus{k + 1}', 'A': na, 'B': nb, 'reused_from_round4': sorted(keep)})
        if failed(na, nb): return out(rec, steps, 'VALIDATION_FAILED', '')
        cur = {'A': na, 'B': nb}
        led = fx_closure.challenge_ledger(steps)
        against = {r: (cur[o[r]].get('challenges') or []) + [dict(c0, maintained_reason=c['maintain_reason']) for c in led if c['to'] == r and c['resolution'] == 'MAINTAINED'
                                                             for c0 in [{'challenge_id': c['challenge_id'], 'claim_id': c['claim_id'], 'type': c['type'], 'impact': c['impact'], 'reason': c['reason']}]]
                   for r in 'AB'}
    return out(rec, steps, 'ESCALATE (unresolved after 3 rounds; author material)', '')


def relevance_only(rec, r4):
    """RELEVANCE_REVIEW / CODE_ONLY: round-4 steps (3 consensus rounds used) + one ft_relevance step on the final assessments."""
    full, text, caps = structured(rec)
    steps = [dict(s_) for s_ in r4['steps']]
    last = fx_closure.last_assessment(steps); cur = {'A': last['A'], 'B': last['B']}
    for r in 'AB':      # evidence status of the current text (status labels may have changed since round 4)
        p = []; quotes(cur[r].get('evidence') or [], text, p)
    closed, code, st = relevance(rec, steps, cur, full, text, 'relevance_r5')
    steps.append(st)
    if src_problems(st, rec['id']): return out(rec, steps, 'SOURCE_PROBLEM_REPORTED', '', route='relevance_only')
    if closed: return out(rec, steps, cur['A']['decision'], code, how='relevance', route='relevance_only')
    fd = 'ESCALATE (unresolved after 3 rounds; author material)'
    return out(rec, steps, fd, '', route='relevance_only')


# ------------------------------------------------------------------ closing state
def closure(res, caps):
    """fx_closure.closure with the v3.2 rules: evidence-impact challenges never block; CHECKED_NUMBERS_ONLY blocks count
    as unchecked (a figure quote found in the caption excepted); relevance-closed reports are RESOLVED_NOT_DECISIVE."""
    last = fx_closure.last_assessment(res['steps'])
    for r in 'AB':
        for e in (last.get(r) or {}).get('evidence') or []:
            if e.get('block_status') == 'CHECKED_NUMBERS_ONLY':
                q = B.norm(e.get('quote')).strip('"\' .…'); cap = caps.get((e.get('block') or '').strip())
                if cap is not None and q and q in B.norm(cap):
                    e['block_status_note'] = 'CHECKED_NUMBERS_ONLY figure; quote found in the caption, which both readings compared'
                    e['block_status'] = 'CHECKED_TWO_READINGS'
    c = fx_closure.closure(res)
    led = c['ledger']; how = res.get('closed_by'); fd = res['final_decision_consensus']
    rel = next((s_ for s_ in reversed(res['steps']) if s_['step'].startswith('relevance')), None)
    relclosed = rel and rel['program_check']['closed'] and how == 'relevance'
    for x in led:
        if x['resolution'] in ('OPEN', 'PENDING', 'MAINTAINED'):
            if x['impact'] not in DECISIVE_IMPACT:
                x['resolution_at_close'] = 'CLOSED_NOT_DECISIVE'; x['close_reason'] = 'impact evidence: recorded for data extraction (v3.2 rule b)'
            elif relclosed and x['uid'] in rel['open_challenges']:
                x['resolution_at_close'] = 'CLOSED_NOT_DECISIVE'; x['close_reason'] = ('both systems: decision holds if accepted, separately and together; same code_after named by both (ft_relevance)'
                                                                          if rel['program_check'].get('kind') == 'code_corrected' else 'both systems: decision and code hold if accepted, separately and together (ft_relevance)')
    unsettled = [x for x in led if x['resolution'] in ('OPEN', 'PENDING', 'MAINTAINED') and x.get('resolution_at_close') != 'CLOSED_NOT_DECISIVE']
    c['unsettled_decisive'] = unsettled
    c['open_evidence_level'] = [x for x in led if x.get('resolution_at_close') == 'CLOSED_NOT_DECISIVE']
    c['ledger_counts'] = dict(collections.Counter(x.get('resolution_at_close') or x['resolution'] for x in led))
    unc = c['decisive_uncertain']
    if fd in ('INCLUDE', 'EXCLUDE'):
        if unsettled: st, routed = 'UNRESOLVED', 'ESCALATE (unresolved decisive challenge)'
        elif unc['A'] or unc['B']: st, routed = 'SOURCE_CHECK_NEEDED', 'SOURCE_CHECK (decisive evidence only from blocks whose transcription is not confirmed)'
        elif relclosed and rel['program_check'].get('kind') == 'code_corrected': st, routed = 'RESOLVED_CODE_CORRECTED', fd
        elif relclosed: st, routed = 'RESOLVED_NOT_DECISIVE', fd
        elif any(x['resolution'] in ('ACCEPTED', 'WITHDRAWN') for x in led): st, routed = 'RESOLVED_WITH_CORRECTION', fd
        else: st, routed = 'RESOLVED', fd
    elif fd == 'SOURCE_PROBLEM_REPORTED': st, routed = 'SOURCE_PROBLEM_REPORTED', 'SOURCE_CHECK (program check of the reported source problem; restart if repaired)'
    elif fd.startswith('ESCALATE (both UNCERTAIN'):
        last = fx_closure.last_assessment(res['steps'])
        mat = any((last.get(r) or {}).get('missing_evidence') for r in 'AB')
        st, routed = ('ADDITIONAL_EVIDENCE_NEEDED', fd) if mat else ('UNCERTAIN_IN_REPORT', 'ESCALATE (both UNCERTAIN; author judgement on what the report leaves open)')
    else:
        last = fx_closure.last_assessment(res['steps'])
        # v3.3: also code-only when the open challenges were all answered by both systems in the last relevance review as
        # not changing the decision (every separate and combined decision_changes "no"); only the code is then open
        dec_kept = bool(rel) and all(rel[r].get('validation') != 'failed' and all(x.get('decision_changes') == 'no' for x in (rel[r].get('items') or []) + [rel[r].get('combined') or {}])
                                     for r in 'AB') and rel['step'] == res['steps'][-1]['step']
        code_only = last['A'].get('decision') == last['B'].get('decision') == 'EXCLUDE' and last['A'].get('code') != last['B'].get('code') and (not unsettled or dec_kept)
        st, routed = ('CODE_UNRESOLVED', 'ESCALATE (exclusion code only)') if code_only else ('UNRESOLVED', fd)
    c['closing_state'] = st; c['final_after_closure'] = routed
    return c


def out(rec, steps, fd, code, how=None, route=None):
    s = B.safe(rec['id'])
    n = sum(len(json.load(open(f))['calls']) for f in glob.glob(f'{WORK}/*_{s}_[AB].json'))
    full, _, caps = structured(rec); os.makedirs(f'{OUT}/inputs', exist_ok=True)
    open(f'{OUT}/inputs/{s}.json', 'w').write(full)
    pid = json.load(open(f'{FS}/json/{s}.json')).get('paper_id')
    res = {'paper_id': pid, 'id': rec['id'], 'title': rec['title'], 'protocol': 'v3.3', 'route': route, 'steps': steps,
           'final_decision_consensus': fd, 'final_exclusion_code': code, 'closed_by': how,
           'decided_at': steps[-1]['step'], 'calls_round5': n, 'input_sha256': hashlib.sha256(full.encode()).hexdigest(),
           'prompt_sha256': HASH}
    res['final_decision'] = fd
    if fd != 'VALIDATION_FAILED':
        c = closure(res, caps); res['closure'] = c; res['final_decision'] = c['final_after_closure']
        if res['final_decision'] != fd: res['final_exclusion_code'] = ''
    return res


if __name__ == '__main__':
    from concurrent.futures import as_completed
    ids = [l.strip() for l in open(sys.argv[2]) if l.strip()]
    recs = {json.loads(l)['id']: json.loads(l) for l in open(f'{B.HERE}/ft_input.jsonl')}
    r4 = {json.loads(l)['id']: json.loads(l) for l in open(f'{R4}/ft_results.jsonl')}
    route = {v['id']: v['route'] for v in json.load(open(f'{R4}/reclassify_v32.json')).values()}
    RES = f'{OUT}/ft_results.jsonl'
    done = {json.loads(l)['id'] for l in open(RES)} if os.path.exists(RES) else set()
    todo = [i for i in ids if i not in done]

    def job(i):        # v3.3: every report from the independent assessment
        res = assess(recs[i]); res['route'] = 'independent_start'; return res
        rt = route.get(i, 'RESTART_SOURCE_REPAIRED')
        if rt in ('RELEVANCE_REVIEW', 'CODE_ONLY'): return relevance_only(recs[i], r4[i])
        if rt == 'RERUN_FORMAT':
            fs = r4[i]['steps']; cut = next(k for k, st in enumerate(fs) if any((st.get(r) or {}).get('validation') == 'failed' for r in 'AB'))
            res = assess(recs[i], seed=fs[:cut + 1]); res['route'] = 'rerun_format'; return res
        res = assess(recs[i]); res['route'] = 'new_assessment'; return res

    with ThreadPoolExecutor(int(os.environ.get('WORKERS', 3))) as ex, open(RES, 'a') as fh:
        futs = {ex.submit(job, i): i for i in todo}
        for n, f in enumerate(as_completed(futs), 1):
            i = futs[f]
            try:
                r = f.result()
            except Exception as e:
                with open(f'{OUT}/errors.log', 'a') as fe: fe.write(f'{i}\t{type(e).__name__}: {str(e)[:300]}\n')
                continue
            fh.write(json.dumps(r, ensure_ascii=False) + '\n'); fh.flush()
            print(time.strftime('%H:%M'), n, len(todo), r.get('paper_id'), r['final_decision'], (r.get('closure') or {}).get('closing_state'), flush=True)
    open(f'{OUT}/errors.log', 'a').close()
    print('ALLDONE')
