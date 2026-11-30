"""Two-model full-text assessment (PROTOCOL.md in this folder).

  python screening_ft.py build              # ft_input.jsonl and work/texts/<id>.txt from the retrieved full texts
  python screening_ft.py run [--pilot N]    # round 1, quotation check, consensus rounds 1-3, consolidation
Reviewer A: claude -p (claude-opus-5-5, no tools). Reviewer B: codex exec (read-only). One report per call; every call
is a fresh process. Raw outputs go to work/ (internal); results to ft_results.jsonl and ft_summary.json."""
import hashlib, json, os, re, subprocess, sys, time, unicodedata
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
S3 = os.path.dirname(HERE)
FT = f'{S3}/fulltext'
SEL = os.path.join(S3, '../../../paper/src/selection_v2')
# FT_ELIG: eligibility file in selection_v2 (default the v2.0 definition); FT_OUT: subfolder for a separate assessment
# round (its own work/ for raw answers and its own results); report texts always come from work/texts.
ELIG = open(os.path.join(SEL, os.environ.get('FT_ELIG', 'eligibility_definition.md'))).read()
OUTDIR = os.path.join(HERE, os.environ['FT_OUT']) if os.environ.get('FT_OUT') else HERE
WORK = f'{OUTDIR}/work'
P1 = open(os.path.join(SEL, 'prompts/ft_round1.txt')).read().split('-' * 108 + '\n', 1)[1]
PC = open(os.path.join(SEL, 'prompts/ft_consensus.txt')).read().split('-' * 108 + '\n', 1)[1]
HASH = {n: hashlib.sha256(t.encode()).hexdigest() for n, t in (('ft_round1', P1), ('ft_consensus', PC), ('eligibility', ELIG))}
CODES = re.findall(r'^\| ([A-Z_]+) \|', ELIG, re.M)
MAXCHARS, MINCHARS, WORKERS = 150000, 300, 4
PRECOPY = {x['id'] for x in json.load(open(f'{HERE}/preprint_copies.json'))} if os.path.exists(f'{HERE}/preprint_copies.json') else set()
safe = lambda u: re.sub(r'[^A-Za-z0-9]', '_', u)[:150]


# ------------------------------------------------------------------ input
def extract(path):
    """Text with page markers. PDF: pdftotext per page; XML/HTML: tags removed, section titles kept; TXT as is."""
    if path.endswith('.pdf'):
        t = subprocess.run(['pdftotext', path, '-'], capture_output=True, text=True).stdout
        return '\n'.join(f'[page {i + 1}]\n{p.strip()}' for i, p in enumerate(t.split('\f')) if p.strip())
    s = open(path, errors='ignore').read()
    if path.endswith(('.xml', '.html')):
        s = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', s)
        s = re.sub(r'(?i)<(title|article-title)[^>]*>', '\n\n## ', s)
        s = re.sub(r'(?i)</?(p|sec|div|br|tr|li|table-wrap|caption)[^>]*>', '\n', s)
        s = re.sub(r'<[^>]+>', ' ', s)
        s = re.sub(r'&nbsp;', ' ', s); s = re.sub(r'&amp;', '&', s); s = re.sub(r'&lt;', '<', s); s = re.sub(r'&gt;', '>', s)
    s = re.sub(r'[ \t]+', ' ', s)
    return re.sub(r'\n\s*\n+', '\n\n', s).strip()


def build():
    os.makedirs(f'{HERE}/work/texts', exist_ok=True)
    scr = {json.loads(l)['id']: json.loads(l) for l in open(f'{S3}/screening_ta/screening_results.jsonl')}
    meta = pd.read_csv(f'{S3}/raw_v6/records_after_rules.csv', dtype=str).fillna('').set_index('uid')
    res = pd.read_csv(f'{FT}/retrieval_results.csv', dtype=str).fillna('')
    flags = pd.read_csv(f'{FT}/retrieval_flags.csv', dtype=str).set_index('id').flag.to_dict()
    out = []
    for _, r in res[res.status == 'ok'].iterrows():
        # a page-by-page transcription made from the page images replaces an unreadable or garbled text layer
        ocr = f'{FT}/files_ocr/{safe(r.id)}.txt'
        t = open(ocr).read() if os.path.exists(ocr) else extract(f'{FT}/{r.file}')
        m = meta.loc[r.id] if r.id in meta.index else None
        rec = {'id': r.id, 'title': scr[r.id]['title'], 'journal': m['journal'] if m is not None else '',
               'year': m['year'] if m is not None else '', 'doi': m['doi'] if m is not None else '',
               'file': r.file, 'route': r.route, 'chars': len(t), 'truncated': len(t) > MAXCHARS,
               'unreadable': len(re.sub(r'\[page \d+\]|\s', '', t)) < MINCHARS, 'retrieval_flag': flags.get(r.id, '')}
        open(f'{HERE}/work/texts/{safe(r.id)}.txt', 'w').write(t[:MAXCHARS])
        out.append(rec)
    with open(f'{HERE}/ft_input.jsonl', 'w') as fh:
        for o in out:
            fh.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(len(out), 'reports;', sum(o['unreadable'] for o in out), 'unreadable;', sum(o['truncated'] for o in out), 'truncated')


def report(rec):
    t = open(f'{HERE}/work/texts/{safe(rec["id"])}.txt').read()
    head = (f'id: {rec["id"]}\ntitle: {rec["title"]}\njournal: {rec["journal"]}\nyear: {rec["year"]}\ndoi: {rec["doi"]}\n'
            + (f'note: the text was cut at {MAXCHARS} characters\n' if rec['truncated'] else '')
            + ('note: the text is a preprint copy of this published report (journal and DOI above); judge peer review '
               'from the published record, not from the preprint header\n' if rec['id'] in PRECOPY else '') + '\n')
    return head + t, t


# ------------------------------------------------------------------ reviewers
def call_claude(prompt):
    p = subprocess.run(['claude', '-p', '--model', 'claude-opus-5-5', '--output-format', 'json', '--tools', ''],
                       input=prompt, capture_output=True, text=True, timeout=3600)
    try:
        j = json.loads(p.stdout)
    except Exception:
        return p.stdout + p.stderr, {'model': []}
    return j.get('result', ''), {'model': list((j.get('modelUsage') or {}).keys())}


def call_codex(prompt, tag):
    last = f'{WORK}/tmp_{tag}.txt'
    p = subprocess.run(['codex', 'exec', '-s', 'read-only', '--skip-git-repo-check', '--output-last-message', last, '-'],
                       input=prompt, capture_output=True, text=True, timeout=3600, cwd='/tmp')
    m = re.search(r'^model: (\S+)', p.stdout + p.stderr, re.M)
    txt = open(last).read() if os.path.exists(last) else ''
    return txt or (p.stdout + p.stderr)[-2000:], {'model': [m.group(1)] if m else []}


def parse(text, uid):
    d = json.JSONDecoder(strict=False).raw_decode(text[text.index('{'):])[0]   # the first JSON object; text after it is ignored
    if d.get('id') != uid:
        raise ValueError('id mismatch')
    return d


def run_call(kind, reviewer, name, prompt, uid):
    """One fresh reviewer call; cached in work/<name>_<reviewer>.json."""
    path = f'{WORK}/{name}_{reviewer}.json'
    sha = hashlib.sha256(prompt.encode()).hexdigest()
    if os.path.exists(path):
        j = json.load(open(path))
        if j.get('prompt_sha256') == sha:            # a cached answer is reused only for the same prompt
            return j['decision']
    text, err = '', ''
    for attempt in range(8):
        if attempt >= 2 and not re.search(r'limit|quota|rate', text, re.I):
            break                                     # two ordinary failures: give up on this call
        if attempt >= 2:
            time.sleep(900)                           # usage limit reached: wait and try again
        t0 = time.strftime('%Y-%m-%dT%H:%M:%S%z')
        try:
            text = ''
            text, meta = call_claude(prompt) if reviewer == 'A' else call_codex(prompt, f'{name}_{reviewer}')
            d = parse(text, uid)
            json.dump({'kind': kind, 'reviewer': reviewer, 'start': t0, 'meta': meta, 'attempt': attempt + 1,
                       'prompt_sha256': sha, 'raw': text, 'decision': d}, open(path, 'w'), ensure_ascii=False)
            return d
        except Exception as e:
            err = f'{type(e).__name__}: {str(e)[:200]} | {text[-300:]}'
    json.dump({'kind': kind, 'reviewer': reviewer, 'error': err}, open(path.replace('.json', '_error.json'), 'w'))
    return None


# ------------------------------------------------------------------ rules
def norm(s):
    s = unicodedata.normalize('NFKC', s or '').casefold()
    s = re.sub(r'[‘’‚‛′`]', "'", s)
    s = re.sub(r'[“”„″]', '"', s)
    s = re.sub(r'[‐-―−]', '-', s)
    s = re.sub(r'-\s+', '', s)                       # hyphenation at line ends in extracted text
    return re.sub(r'\s+', ' ', s).strip()


def checked(d, text):
    """Quotation check. Each quotation is looked up in the report text (normalised). An EXCLUDE needs a valid code and
    a quotation found in the text; an INCLUDE needs at least one quotation found. Otherwise the decision counts as
    UNCERTAIN."""
    d = dict(d)
    body = norm(text)
    found = []
    for e in d.get('evidence') or []:
        q = norm(e.get('quote')).strip('"\' .…')
        found.append(bool(q) and q in body)
    d['quote_found'] = found
    dec = d.get('decision')
    ok = (dec == 'EXCLUDE' and d.get('code') in CODES and any(found)) or (dec == 'INCLUDE' and any(found)) or dec == 'UNCERTAIN'
    if not ok:
        d['decision_as_returned'] = dec
        d['decision'] = 'UNCERTAIN'
        d['quote_check'] = 'failed'
    return d


def settled(a, b):
    return a['decision'] == b['decision'] and a['decision'] in ('INCLUDE', 'EXCLUDE')


def final(a, b):
    if a['decision'] == b['decision'] == 'INCLUDE':
        return 'INCLUDE', None, []
    if a['decision'] == b['decision'] == 'EXCLUDE':
        codes = sorted({a['code'], b['code']}, key=CODES.index)
        return 'EXCLUDE', codes[0], codes
    return 'AUTHOR_ADJUDICATION', None, []


# ------------------------------------------------------------------ run
def run(pilot, tag=''):
    # tag: an added batch (reports retrieved after the main run), assessed with the current definition; only reports
    # not yet in ft_results.jsonl are taken, and results go to ft_results_<tag>.jsonl
    out = '_pilot' if pilot else (f'_{tag}' if tag else '')
    os.makedirs(WORK, exist_ok=True)
    recs = [json.loads(l) for l in open(f'{HERE}/ft_input.jsonl')]
    if os.environ.get('FT_IDS'):                       # optional subset: a JSON list of report ids
        keep = set(json.load(open(os.environ['FT_IDS'])))
        recs = [r for r in recs if r['id'] in keep]
    if pilot:
        recs = recs[:pilot]
    if tag:
        done = {json.loads(l)['id'] for l in open(f'{HERE}/ft_results.jsonl')}
        recs = [r for r in recs if r['id'] not in done]
    by = {r['id']: r for r in recs}
    texts = {r['id']: report(r) for r in recs}
    todo = [r for r in recs if not r['unreadable']]
    pick = lambda d: {x: d.get(x, '') for x in ('decision', 'code', 'reason', 'evidence')}
    jobs = [('round1', rv, f'r1_{safe(r["id"])}', P1.replace('{ELIGIBILITY}', ELIG).replace('{REPORT}', texts[r['id']][0]), r['id'])
            for r in todo for rv in 'AB']
    hist = {r['id']: {'round1': {}, 'consensus': []} for r in recs}
    with ThreadPoolExecutor(WORKERS * 2) as ex:
        for job, d in zip(jobs, ex.map(lambda j: run_call(*j), jobs)):
            if d is not None:
                hist[job[4]]['round1']['claude' if job[1] == 'A' else 'gpt'] = checked(d, texts[job[4]][1])
    cur = {u: (h['round1'].get('claude'), h['round1'].get('gpt')) for u, h in hist.items()}
    for k in (1, 2, 3):
        dis = [u for u, (a, b) in cur.items() if a and b and not settled(a, b)]
        if not dis:
            break
        jobs = []
        for u in dis:
            a, b = cur[u]
            for rv in 'AB':
                mine, other = (a, b) if rv == 'A' else (b, a)
                prev = json.dumps({'your_previous': pick(mine), 'other_reviewer': pick(other)}, ensure_ascii=False, indent=1)
                prompt = PC.replace('{ELIGIBILITY}', ELIG).replace('{PREVIOUS}', prev).replace('{REPORT}', texts[u][0])
                jobs.append(('consensus', rv, f'c{k}_{safe(u)}', prompt, u))
        with ThreadPoolExecutor(WORKERS * 2) as ex:
            res = list(ex.map(lambda j: run_call(*j), jobs))
        new = {u: {} for u in dis}
        for job, d in zip(jobs, res):
            if d is not None:
                new[job[4]]['claude' if job[1] == 'A' else 'gpt'] = checked(d, texts[job[4]][1])
        for u in dis:
            a = new[u].get('claude', cur[u][0]); b = new[u].get('gpt', cur[u][1])
            hist[u]['consensus'].append({'round': k, 'claude': a, 'gpt': b})
            cur[u] = (a, b)
    counts = {}
    with open(f'{OUTDIR}/ft_results{out}.jsonl', 'w') as fh:
        for u, h in hist.items():
            a, b = cur[u]
            if by[u]['unreadable']:
                fd, code, codes, at = 'AUTHOR_ADJUDICATION', None, [], 'text not readable (scanned without text layer)'
            elif not (a and b):
                fd, code, codes, at = 'MISSING_DECISION', None, [], None
            else:
                fd, code, codes = final(a, b)
                at = 'round 1' if not h['consensus'] else f"consensus round {len(h['consensus'])}"
                if fd == 'AUTHOR_ADJUDICATION':
                    at = 'after consensus round 3 (unresolved)'
            counts[fd] = counts.get(fd, 0) + 1
            fh.write(json.dumps({'id': u, 'title': by[u]['title'], 'file': by[u]['file'], 'retrieval_flag': by[u]['retrieval_flag'],
                                 **h, 'final_decision': fd, 'final_exclusion_code': code, 'exclusion_codes_given': codes,
                                 'decided_at': at}, ensure_ascii=False) + '\n')
    r1 = [(h['round1'].get('claude', {}).get('decision'), h['round1'].get('gpt', {}).get('decision')) for h in hist.values()]
    r1 = [x for x in r1 if all(x)]
    agree = sum(a == b for a, b in r1) / len(r1) if r1 else None
    labs = sorted({v for x in r1 for v in x})
    pe = sum((sum(a == l for a, _ in r1) / len(r1)) * (sum(b == l for _, b in r1) / len(r1)) for l in labs) if r1 else 0
    kappa = (agree - pe) / (1 - pe) if r1 and pe < 1 else None
    models = {}
    for f in os.listdir(WORK):
        if f.endswith('.json') and not f.endswith('_error.json'):
            j = json.load(open(f'{WORK}/{f}'))
            models.setdefault(j['reviewer'], set()).update(j['meta'].get('model', []))
    json.dump({'reports': len(recs), 'prompt_sha256': HASH, 'models': {k: sorted(v) for k, v in models.items()},
               'claude_code': subprocess.run(['claude', '--version'], capture_output=True, text=True).stdout.strip(),
               'codex_cli': subprocess.run(['codex', '--version'], capture_output=True, text=True).stdout.strip(),
               'round1_agreement': agree, 'round1_kappa': kappa,
               'quote_check_failures_round1': sum(1 for h in hist.values() for d in h['round1'].values() if d.get('quote_check') == 'failed'),
               'consensus_reports_per_round': [sum(1 for h in hist.values() if len(h['consensus']) >= k) for k in (1, 2, 3)],
               'eligibility_file': os.environ.get('FT_ELIG', 'eligibility_definition.md'),
               'final_counts': counts}, open(f'{OUTDIR}/ft_summary{out}.json', 'w'), indent=1)
    print(json.dumps(counts), 'agreement', agree, 'kappa', kappa)


def amend():
    """Protocol amendment (eligibility definition v1.3, 2026-11-06): the rules for information a report does not give
    were added after the first run left 281 reports unresolved. Only those reports are reassessed, in up to three
    further consensus rounds that start from the last decisions of the first run and use the amended definition.
    The first-run results stay in ft_results_v1.2.jsonl; ft_results.jsonl is rewritten with the amended rounds."""
    res = [json.loads(l) for l in open(f'{HERE}/ft_results_v1.2.jsonl')]
    recs = {json.loads(l)['id']: json.loads(l) for l in open(f'{HERE}/ft_input.jsonl')}
    pick = lambda d: {x: d.get(x, '') for x in ('decision', 'code', 'reason', 'evidence')}
    last = lambda h: (h['consensus'][-1]['claude'], h['consensus'][-1]['gpt']) if h['consensus'] else \
        (h['round1'].get('claude'), h['round1'].get('gpt'))
    target = [h for h in res if h['final_decision'] == 'AUTHOR_ADJUDICATION' and all(last(h))]
    texts = {h['id']: report(recs[h['id']]) for h in target}
    cur = {h['id']: last(h) for h in target}
    hist = {h['id']: [] for h in target}
    for k in (1, 2, 3):
        dis = [u for u, (a, b) in cur.items() if not settled(a, b)]
        if not dis:
            break
        jobs = []
        for u in dis:
            a, b = cur[u]
            for rv in 'AB':
                mine, other = (a, b) if rv == 'A' else (b, a)
                prev = json.dumps({'your_previous': pick(mine), 'other_reviewer': pick(other)}, ensure_ascii=False, indent=1)
                prompt = PC.replace('{ELIGIBILITY}', ELIG).replace('{PREVIOUS}', prev).replace('{REPORT}', texts[u][0])
                jobs.append(('amended_consensus', rv, f'a{k}_{safe(u)}', prompt, u))
        with ThreadPoolExecutor(WORKERS * 2) as ex:
            out = list(ex.map(lambda j: run_call(*j), jobs))
        new = {u: {} for u in dis}
        for job, d in zip(jobs, out):
            if d is not None:
                new[job[4]]['claude' if job[1] == 'A' else 'gpt'] = checked(d, texts[job[4]][1])
        for u in dis:
            a = new[u].get('claude', cur[u][0]); b = new[u].get('gpt', cur[u][1])
            hist[u].append({'round': k, 'claude': a, 'gpt': b})
            cur[u] = (a, b)
    counts = {}
    with open(f'{HERE}/ft_results.jsonl', 'w') as fh:
        for h in res:
            if h['id'] in cur:
                h['amended_consensus'] = hist[h['id']]
                fd, code, codes = final(*cur[h['id']])
                h.update(final_decision=fd, final_exclusion_code=code, exclusion_codes_given=codes,
                         decided_at=f"amended consensus round {len(hist[h['id']])}" if fd != 'AUTHOR_ADJUDICATION'
                         else 'after amended consensus round 3 (unresolved)')
            counts[h['final_decision']] = counts.get(h['final_decision'], 0) + 1
            fh.write(json.dumps(h, ensure_ascii=False) + '\n')
    sm = json.load(open(f'{HERE}/ft_summary_v1.2.json'))
    sm.update({'amendment': {'eligibility_version': 'v1.3 (2026-11-06)', 'eligibility_sha256': HASH['eligibility'],
                             'ft_consensus_sha256': HASH['ft_consensus'], 'reports_reassessed': len(target),
                             'reports_per_round': [sum(1 for v in hist.values() if len(v) >= k) for k in (1, 2, 3)]},
               'final_counts_before_amendment': sm['final_counts'], 'final_counts': counts})
    json.dump(sm, open(f'{HERE}/ft_summary.json', 'w'), indent=1)
    print(json.dumps(counts))


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        build()
    elif sys.argv[1] == 'amend':
        amend()
    else:
        run(int(sys.argv[sys.argv.index('--pilot') + 1]) if '--pilot' in sys.argv else 0,
            sys.argv[sys.argv.index('--add') + 1] if '--add' in sys.argv else '')
