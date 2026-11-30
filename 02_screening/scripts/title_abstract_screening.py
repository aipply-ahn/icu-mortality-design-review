"""Two-model title/abstract screening (PROTOCOL.md).

  python screening.py build                 # screening_input.jsonl from the records left after the rules
  python screening.py run [--pilot]         # round 1, quotation check, consensus rounds 1-3, consolidation
Reviewer A: claude -p (claude-opus-5-5, no tools). Reviewer B: codex exec (read-only). Every batch call is a fresh
process. Raw outputs go to work/ (internal); results to screening_results.jsonl and screening_summary.json
(pilot: pilot/)."""
import hashlib, json, os, random, re, subprocess, sys, time, unicodedata
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
S3 = os.path.dirname(HERE)
SEL = os.path.join(S3, '../../../paper/src/selection_v2')
ELIG = open(os.path.join(SEL, 'eligibility_definition.md')).read()
P1 = open(os.path.join(SEL, 'prompts/ta_round1.txt')).read().split('-' * 108 + '\n', 1)[1]
PC = open(os.path.join(SEL, 'prompts/ta_consensus.txt')).read().split('-' * 108 + '\n', 1)[1]
HASH = {n: hashlib.sha256(t.encode()).hexdigest() for n, t in (('ta_round1', P1), ('ta_consensus', PC), ('eligibility', ELIG))}
CODES = re.findall(r'^\| ([A-Z_]+) \|', ELIG, re.M)
BATCH, SEED, WORKERS = 40, 20261104, 4


# ------------------------------------------------------------------ input
def build():
    sys.path.insert(0, '/data2/project/ahnbi_c2/paper_EHR_survival_review/tools')
    from common import norm_doi, norm_title
    r = pd.read_csv(f'{S3}/raw_v6/records_after_rules.csv', dtype=str).fillna('')
    k = r[r.pubtype_excluded != 'True']
    ab, kw = {}, {}
    for src in ('pubmed', 'europepmc', 'openalex'):
        for it in json.load(open(f'{S3}/raw_v6/{src}_records.json'))['items']:
            keys = [norm_doi(it.get('doi')), 'pmid:' + str(it.get('pmid') or ''), 't:' + norm_title(it.get('title')), 'oa:' + str(it.get('oa_id') or '')]
            a = (it.get('abstract') or '').strip()
            for key in keys:
                if key and key not in ('pmid:', 't:', 'oa:'):
                    if len(a) > len(ab.get(key, '')):
                        ab[key] = a
                    if it.get('keywords') and key not in kw:
                        kw[key] = '; '.join(str(x) for x in it['keywords'][:15])
    add = {}
    for f in ('abstracts_added.json', 'abstracts_web.json', 'abstracts_manual.json'):   # later files take precedence
        for u, v in json.load(open(f'{S3}/raw_v6/{f}')).items():
            add[u] = v['abstract']
    out = []
    for _, x in k.iterrows():
        keys = [x.doi] + [d for d in x.other_dois.split(';') if d] + ['pmid:' + x.pmid, 't:' + norm_title(x.title), 'oa:' + x.uid]
        a = add.get(x.uid) or max((ab.get(key, '') for key in keys), key=len)
        out.append({'id': x.uid, 'title': x.title, 'abstract': a, 'journal': x.journal, 'year': x.year,
                    'keywords': next((kw[key] for key in keys if key in kw), ''), 'no_text': not bool(a.strip())})
    random.Random(SEED).shuffle(out)
    with open(f'{HERE}/screening_input.jsonl', 'w') as fh:
        for o in out:
            fh.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(len(out), 'records;', sum(o['no_text'] for o in out), 'with no text')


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
    last = f'{HERE}/work/tmp_{tag}.txt'
    p = subprocess.run(['codex', 'exec', '-s', 'read-only', '--skip-git-repo-check', '--output-last-message', last, '-'],
                       input=prompt, capture_output=True, text=True, timeout=3600, cwd='/tmp')
    m = re.search(r'^model: (\S+)', p.stdout + p.stderr, re.M)
    txt = open(last).read() if os.path.exists(last) else ''
    return txt, {'model': [m.group(1)] if m else []}


def parse(text, ids):
    arr = json.JSONDecoder().raw_decode(text[text.index('['):])[0]   # the first JSON array; text after it is ignored
    got = [a.get('id') for a in arr]
    if got != ids:
        raise ValueError(f'id mismatch: {len(got)} vs {len(ids)}')
    return arr


def run_batch(kind, reviewer, name, prompt, ids):
    """One fresh reviewer call; cached in work/<name>_<reviewer>.json; retried once on a parse failure."""
    path = f'{HERE}/work/{name}_{reviewer}.json'
    if os.path.exists(path):
        cached = json.load(open(path))['decisions']
        if [d.get('id') for d in cached] == ids:   # a cached batch is reused only for the same records
            return cached
    text = ''
    for attempt in range(8):
        if attempt >= 2 and not re.search(r'limit|quota|rate', text, re.I):
            break                                     # two ordinary failures: give up on this batch
        if attempt >= 2:
            time.sleep(900)                           # usage limit reached: wait and try again
        t0 = time.strftime('%Y-%m-%dT%H:%M:%S%z')
        try:
            text = ''
            text, meta = call_claude(prompt) if reviewer == 'A' else call_codex(prompt, f'{name}_{reviewer}')
            dec = parse(text, ids)
            json.dump({'kind': kind, 'reviewer': reviewer, 'start': t0, 'meta': meta, 'attempt': attempt + 1,
                       'prompt_sha256': hashlib.sha256(prompt.encode()).hexdigest(), 'raw': text, 'decisions': dec},
                      open(path, 'w'), ensure_ascii=False)
            return dec
        except Exception as e:
            err = str(e)[:300]
    json.dump({'kind': kind, 'reviewer': reviewer, 'error': err}, open(path.replace('.json', '_error.json'), 'w'))
    return None


# ------------------------------------------------------------------ rules
def norm(s):
    s = unicodedata.normalize('NFKC', s or '').casefold()
    s = re.sub(r'[‘’‚‛′`]', "'", s)
    s = re.sub(r'[“”„″]', '"', s)
    s = re.sub(r'[‐-―−]', '-', s)
    return re.sub(r'\s+', ' ', s).strip()


def checked(d, rec):
    """Apply the quotation check: an EXCLUDE needs a valid code and a quotation found in the title or abstract."""
    d = dict(d)
    ok = d.get('decision') == 'EXCLUDE' and d.get('code') in CODES and norm(d.get('quote')) and \
        norm(d.get('quote')).strip('"\' .') in norm(rec['title'] + ' ' + rec['abstract'])
    if d.get('decision') == 'EXCLUDE':
        d['quote_check'] = 'found' if ok else 'not found'
        if not ok:
            d['decision'] = 'INFO_UNAVAILABLE' if rec['no_text'] else 'FULL_TEXT'
    elif rec['no_text'] and d.get('decision') == 'FULL_TEXT':
        d['decision'] = 'INFO_UNAVAILABLE'            # FULL_TEXT is not an allowed answer for no_text records
    elif not rec['no_text'] and d.get('decision') == 'INFO_UNAVAILABLE':
        d['decision'] = 'FULL_TEXT'
    return d


def final(a, b, rec):
    if a['decision'] == 'EXCLUDE' and b['decision'] == 'EXCLUDE':
        codes = sorted({a['code'], b['code']}, key=CODES.index)
        return 'EXCLUDE', codes[0], codes
    if rec['no_text']:
        return 'SCREENING_INFORMATION_UNAVAILABLE', None, []
    return 'FULL_TEXT', None, []


# ------------------------------------------------------------------ run
def run(pilot):
    os.makedirs(f'{HERE}/work', exist_ok=True)
    out = f'{HERE}/pilot' if pilot else HERE
    os.makedirs(out, exist_ok=True)
    recs = [json.loads(l) for l in open(f'{HERE}/screening_input.jsonl')]
    if pilot:
        recs = recs[:BATCH]
    by = {r['id']: r for r in recs}
    show = lambda r: {k: r[k] for k in ('id', 'title', 'abstract', 'journal', 'year', 'keywords', 'no_text')}
    jobs = []
    for i in range(0, len(recs), BATCH):
        b = recs[i:i + BATCH]
        prompt = P1.replace('{ELIGIBILITY}', ELIG).replace('{RECORDS}', json.dumps([show(r) for r in b], ensure_ascii=False, indent=1))
        name = f'{"pilot_" if pilot else ""}r1_b{i // BATCH + 1:04d}'
        for rv in 'AB':
            jobs.append(('round1', rv, name, prompt, [r['id'] for r in b]))
    hist = {r['id']: {'round1': {}, 'consensus': []} for r in recs}
    with ThreadPoolExecutor(WORKERS * 2) as ex:
        for job, dec in zip(jobs, ex.map(lambda j: run_batch(*j), jobs)):
            if dec is None:
                continue
            for d in dec:
                hist[d['id']]['round1']['claude' if job[1] == 'A' else 'gpt'] = checked(d, by[d['id']])
    # records a reviewer left undecided (a batch that failed twice) are sent again in batches of 10
    for size, rv, key in ((10, 'A', 'claude'), (10, 'B', 'gpt'), (1, 'A', 'claude'), (1, 'B', 'gpt')):
        left = [r for r in recs if key not in hist[r['id']]['round1']]
        jobs = []
        for i in range(0, len(left), size):
            b = left[i:i + size]
            prompt = P1.replace('{ELIGIBILITY}', ELIG).replace('{RECORDS}', json.dumps([show(r) for r in b], ensure_ascii=False, indent=1))
            jobs.append(('round1', rv, f'{"pilot_" if pilot else ""}r1fix{size}_' + re.sub(r'[^A-Za-z0-9]', '_', b[0]['id'])[-40:], prompt, [r['id'] for r in b]))
        with ThreadPoolExecutor(WORKERS * 2) as ex:
            for job, dec in zip(jobs, ex.map(lambda j: run_batch(*j), jobs)):
                for d in dec or []:
                    hist[d['id']]['round1'][key] = checked(d, by[d['id']])
    cur = {u: (h['round1'].get('claude'), h['round1'].get('gpt')) for u, h in hist.items()}
    for k in (1, 2, 3):
        dis = [u for u, (a, b) in cur.items() if a and b and a['decision'] != b['decision']]
        if not dis:
            break
        jobs = []
        for i in range(0, len(dis), BATCH):
            ids = dis[i:i + BATCH]
            for rv in 'AB':
                items = []
                for u in ids:
                    a, b = cur[u]
                    mine, other = (a, b) if rv == 'A' else (b, a)
                    pick = lambda d: {x: d.get(x, '') for x in ('decision', 'code', 'reason', 'quote')}
                    items.append({**show(by[u]), 'your_previous': pick(mine), 'other_reviewer': pick(other)})
                prompt = PC.replace('{ELIGIBILITY}', ELIG).replace('{ITEMS}', json.dumps(items, ensure_ascii=False, indent=1))
                jobs.append(('consensus', rv, f'{"pilot_" if pilot else ""}c{k}_b{i // BATCH + 1:04d}', prompt, ids))
        with ThreadPoolExecutor(WORKERS * 2) as ex:
            res = list(ex.map(lambda j: run_batch(*j), jobs))
        new = {u: {} for u in dis}
        for job, dec in zip(jobs, res):
            for d in dec or []:
                new[d['id']]['claude' if job[1] == 'A' else 'gpt'] = checked(d, by[d['id']])
        for u in dis:
            a = new[u].get('claude', cur[u][0]); b = new[u].get('gpt', cur[u][1])
            hist[u]['consensus'].append({'round': k, 'claude': a, 'gpt': b})
            cur[u] = (a, b)
    with open(f'{out}/screening_results.jsonl', 'w') as fh:
        counts = {}
        for u, h in hist.items():
            a, b = cur[u]
            if not (a and b):
                fd, code, codes, at = 'MISSING_DECISION', None, [], None
            else:
                fd, code, codes = final(a, b, by[u])
                at = 'round 1' if not h['consensus'] else f"consensus round {len(h['consensus'])}"
                if a['decision'] != b['decision']:
                    at = 'after consensus round 3 (unresolved)'
            counts[fd] = counts.get(fd, 0) + 1
            fh.write(json.dumps({'id': u, 'title': by[u]['title'], 'no_text': by[u]['no_text'], **h,
                                 'final_decision': fd, 'final_exclusion_code': code, 'exclusion_codes_given': codes,
                                 'decided_at': at}, ensure_ascii=False) + '\n')
    r1 = [(h['round1'].get('claude', {}).get('decision'), h['round1'].get('gpt', {}).get('decision')) for h in hist.values()]
    r1 = [x for x in r1 if all(x)]
    agree = sum(a == b for a, b in r1) / len(r1) if r1 else None
    labs = sorted({v for x in r1 for v in x})
    pe = sum((sum(a == l for a, _ in r1) / len(r1)) * (sum(b == l for _, b in r1) / len(r1)) for l in labs) if r1 else 0
    kappa = (agree - pe) / (1 - pe) if r1 and pe < 1 else None
    models = {}
    for f in os.listdir(f'{HERE}/work'):
        if f.endswith('.json') and not f.endswith('_error.json') and (f.startswith('pilot_') == pilot):
            j = json.load(open(f'{HERE}/work/{f}'))
            models.setdefault(j['reviewer'], set()).update(j['meta'].get('model', []))
    json.dump({'records': len(recs), 'prompt_sha256': HASH, 'models': {k: sorted(v) for k, v in models.items()},
               'claude_code': subprocess.run(['claude', '--version'], capture_output=True, text=True).stdout.strip(),
               'codex_cli': subprocess.run(['codex', '--version'], capture_output=True, text=True).stdout.strip(),
               'round1_agreement': agree, 'round1_kappa': kappa,
               'consensus_records_per_round': [sum(1 for h in hist.values() if len(h['consensus']) >= k) for k in (1, 2, 3)],
               'final_counts': counts}, open(f'{out}/screening_summary.json', 'w'), indent=1)
    print(json.dumps(counts), 'agreement', agree, 'kappa', kappa)


if __name__ == '__main__':
    build() if sys.argv[1] == 'build' else run('--pilot' in sys.argv)
