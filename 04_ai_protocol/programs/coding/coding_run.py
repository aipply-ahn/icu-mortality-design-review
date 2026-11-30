"""Two-system data coding of the included reports (2026-11-19; author: "다 전사 한 후에 케이네인스의 지침을 참고해서
코딩을 진행해"). Process taken from the KNHANES review (tools/oct_search/coding_run.py, data coding protocol r0):
per report and item group (items/ehr_items_<version>.json) Claude and Codex each code the items independently from the
same input (coding_render.py: the report with every citable ID, text only), isolated calls (no tools, no project files,
fresh Codex home), JSON schema enforced, raw output kept, answers reused only for an identical prompt + schema.
Answer per item: {item, status, values [{unit, value, kind}], evidence_ids, rationale, inconsistency, inconsistency_note};
group E also performance_rows [{task, model, analysis, dataset_role, dataset_or_split, subgroup, metric, value, ci,
threshold, evidence_id}].
Output: coding_v1/runs/<version>/calls.jsonl (one record per call), raw/ (CLI output, gzip).
Usage: coding_run.py FT [FT ...] [--workers N] [--groups A,B,...] [--items v1]"""
import concurrent.futures as cf, gzip, hashlib, json, os, shutil, subprocess, sys, tempfile, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_render as CR
VER = sys.argv[sys.argv.index('--items') + 1] if '--items' in sys.argv else os.environ.get('CODING_ITEMS', 'v1')
ITEMS = json.load(open(os.path.join(HERE, 'items', f'ehr_items_{VER}.json')))
OUT = os.path.join(HERE, 'runs', VER); RAW = os.path.join(OUT, 'raw'); LOCK = threading.Lock()
SCREENERS = {'claude': dict(model='claude-opus-5-5', effort=os.environ.get('CLAUDE_EFFORT', 'medium')), 'codex': dict(model='gpt-6.1-sol', effort='high')}
# Claude effort: high for the pilot and the first 402 calls; medium from 2026-11-19 12:50 (author: "지금까지 한거 놔두고 미디엄으로 해서
# 쭉진행해", after the weekly limit). Answers already made are kept (reuse is by prompt hash); each call records its effort.
CODEX_DISABLE = ['apps', 'plugins', 'hooks', 'browser_use', 'browser_use_external', 'in_app_browser', 'computer_use', 'skill_search', 'memories',
                 'shell_tool', 'unified_exec']
STATUS = ['reported', 'not_reported', 'unclear', 'not_applicable']
KIND = ['printed', 'derived', 'judged', 'approx']
S = {'type': 'string'}


def schema(group):
    item = {'type': 'object', 'additionalProperties': False,
            'required': ['item', 'status', 'values', 'evidence_ids', 'rationale', 'inconsistency', 'inconsistency_note'],
            'properties': {'item': {'type': 'string', 'enum': ITEMS['groups'][group]}, 'status': {'type': 'string', 'enum': STATUS},
                           'values': {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False, 'required': ['unit', 'value', 'kind'],
                                                                 'properties': {'unit': S, 'value': S, 'kind': {'type': 'string', 'enum': KIND}}}},
                           'evidence_ids': {'type': 'array', 'items': S}, 'rationale': S,
                           'inconsistency': {'type': 'string', 'enum': ['none', 'present', 'uncertain']}, 'inconsistency_note': S}}
    row = {'type': 'object', 'additionalProperties': False,
           'required': ['task', 'model', 'analysis', 'dataset_role', 'dataset_or_split', 'subgroup', 'metric', 'value', 'ci', 'threshold', 'evidence_id'],
           'properties': {'task': S, 'model': S, 'analysis': {'type': 'string', 'enum': ['main', 'sensitivity', 'comparator', 'other']},
                          'dataset_role': {'type': 'string', 'enum': ['apparent', 'internal', 'external', 'unclear']}, 'dataset_or_split': S,
                          'subgroup': S, 'metric': S, 'value': S, 'ci': S, 'threshold': S, 'evidence_id': S}}
    return {'type': 'object', 'additionalProperties': False, 'required': ['items', 'performance_rows'],
            'properties': {'items': {'type': 'array', 'items': item}, 'performance_rows': {'type': 'array', 'items': row}}}


PROMPT = """You are one of two independent reviewers coding a research report for a methodological systematic review of
machine-learning models that predict mortality of intensive care unit (ICU) patients from structured electronic health
record (EHR) data. The review asks how prediction tasks are designed (who is at risk at the prediction time, when
predictions are made, how much history they use, what counts as death, which records are evaluated, and timing
relative to death or discharge), how inputs are processed, and how models are validated. Below the instructions is the
whole report: body paragraphs, tables (cell by cell, with column headers and row labels), figures (printed elements),
and supplementary text, each piece with its ID in square brackets. Code the items of this group.

GENERAL RULES
{rules}

ITEMS (code every item exactly once, in this order)
{items}
{perf}
Answer in the given JSON form. values: [] when status is not_applicable, and when not_reported unless the item allows
a derived value; otherwise one entry per unit of the item (unit "" when the value applies to the whole study), with
kind per value: printed | derived | judged | approx. Cite IDs exactly as they appear (without brackets). rationale: one
sentence.

REPORT
{report}"""
PERF = """
PERFORMANCE ROWS: list every reported performance value of a mortality prediction as one row (task as named in your
task labels, model, analysis main | sensitivity | comparator | other, dataset_role apparent | internal | external |
unclear, dataset_or_split as named, subgroup or "", metric as printed, value exactly as printed, ci as printed or "",
threshold or "", evidence_id = the cell or paragraph or figure element). Leave the list empty if none, and empty for
groups other than this one. For items other than performance.estimate do not repeat the rows; for performance.estimate
give status and evidence and leave values empty (the rows carry the values).
"""


def codex_home(d):
    h = os.path.join(d, 'codex_home'); os.makedirs(h)
    shutil.copy2(os.path.expanduser('~/.codex/auth.json'), os.path.join(h, 'auth.json'))
    return h


def keep_raw(tag, who, stdout, meta):
    fn = os.path.join(RAW, f"{tag.replace('/', '_').replace('@', '_')}-{who}-{time.time_ns()}-{os.getpid()}-{threading.get_ident()}.json.gz")
    with gzip.open(fn, 'wt') as f: json.dump(dict(meta=meta, stdout=stdout), f)
    meta.update(raw_file=os.path.basename(fn), raw_sha256=hashlib.sha256(open(fn, 'rb').read()).hexdigest())


def text_call(who, prompt, sch, tag):
    """One isolated text-only call (KNHANES coding_run.text_call)."""
    cfg = SCREENERS[who]; d = tempfile.mkdtemp(prefix='coding-'); t0 = time.time()
    h = lambda x: hashlib.sha256(x.encode()).hexdigest()
    meta = dict(request=dict(tag=tag, assessor=who, model=cfg['model'], effort=cfg['effort'], prompt_sha256=h(prompt), schema_sha256=h(json.dumps(sch, sort_keys=True))))
    try:
        if who == 'claude':
            cmd = ['claude', '-p', '--safe-mode', '--model', cfg['model'], '--effort', cfg['effort'], '--tools', '', '--setting-sources', '',
                   '--strict-mcp-config', '--no-session-persistence', '--output-format', 'stream-json', '--verbose', '--json-schema', json.dumps(sch)]
            p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=d, timeout=3600)
            ev = [json.loads(l) for l in p.stdout.splitlines() if l.startswith('{')]
            r = [e for e in ev if e.get('type') == 'result']
            meta.update(seconds=round(time.time() - t0, 1), exit=p.returncode); keep_raw(tag, who, p.stdout, meta)
            if p.returncode or not r: return None, f'claude exit {p.returncode}: {(p.stderr or p.stdout)[-300:]}', meta
            r = r[-1]
            if r.get('is_error') or r.get('subtype') != 'success': return None, f"claude error: {str(r.get('result'))[:300]}", meta
            if cfg['model'] not in (r.get('modelUsage') or {}): return None, 'claude: unexpected model', meta
            return r.get('structured_output'), None, meta
        sf = os.path.join(d, 'schema.json'); json.dump(sch, open(sf, 'w')); of = os.path.join(d, 'out.json')
        cmd = ['codex', 'exec', '--ignore-user-config', '--ignore-rules', '--skip-git-repo-check', '--ephemeral', '-s', 'read-only', '-C', d,
               '-m', cfg['model'], '-c', f'model_reasoning_effort="{cfg["effort"]}"', '--output-schema', sf, '-o', of, '--json']
        for f in CODEX_DISABLE: cmd += ['--disable', f]
        cmd += ['-c', 'project_doc_max_bytes=0', '-c', 'memories.use_memories=false', '-c', 'memories.generate_memories=false', '-c', 'web_search="disabled"']
        p = subprocess.run(cmd + ['-'], input=prompt, capture_output=True, text=True, cwd=d, timeout=3600, env=dict(os.environ, CODEX_HOME=codex_home(d)))
        meta.update(seconds=round(time.time() - t0, 1), exit=p.returncode); keep_raw(tag, who, p.stdout, meta)
        if p.returncode: return None, f'codex exit {p.returncode}: {(p.stderr or p.stdout)[-300:]}', meta
        types = []
        for l in p.stdout.splitlines():
            try: types.append(json.loads(l).get('type'))
            except Exception: pass
        if 'turn.completed' not in types or 'turn.failed' in types: return None, 'codex: turn not completed', meta
        return json.load(open(of)), None, meta
    except Exception as e:
        return None, f'{who}: {e!r}'[:300], meta
    finally:
        shutil.rmtree(d, ignore_errors=True)


def prompt_for(group, report):
    items = '\n'.join(f'- {i}: {ITEMS["items"][i]}' for i in ITEMS['groups'][group])
    return PROMPT.format(rules='\n'.join(f'- {r}' for r in ITEMS['general_rules']), items=items, perf=PERF if group.startswith('E_') else '', report=report)


def main():
    ids = [a for a in sys.argv[1:] if a.startswith('FT')]
    workers = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 6
    groups = sys.argv[sys.argv.index('--groups') + 1].split(',') if '--groups' in sys.argv else list(ITEMS['groups'])
    groups = [g for g in ITEMS['groups'] if any(g.startswith(x) for x in groups)]
    os.makedirs(RAW, exist_ok=True)
    f = os.path.join(OUT, 'calls.jsonl'); done = set()
    if os.path.exists(f):
        for l in open(f):
            r = json.loads(l)
            if r.get('answer'): done.add((r['paper_id'], r['group'], r['assessor'], r['prompt_sha256']))
    jobs = []
    for fid in ids:
        rep = CR.render(fid)
        for g in groups:
            p = prompt_for(g, rep); ps = hashlib.sha256(p.encode()).hexdigest()
            for w in ('claude', 'codex'):
                if (fid, g, w, ps) not in done: jobs.append((fid, g, w, p, ps))
    print('coding calls', len(jobs), flush=True)

    def one(j):
        fid, g, w, p, ps = j; sch = schema(g)
        res, err, meta = text_call(w, p, sch, f'{fid}@coding-{g}')
        ok = res is not None and isinstance(res.get('items'), list)
        # every item of the group must be answered (2026-11-23: one Claude answer, FT0631 B, gave 11 of 22 items, one twice)
        if ok and not set(ITEMS['groups'][g]) <= {x.get('item') for x in res['items']}: ok, err = False, 'incomplete: items missing'
        rec = dict(paper_id=fid, group=g, assessor=w, prompt_sha256=ps, items_version=ITEMS['version'], answer=res if ok else None,
                   error=None if ok else (err or 'invalid'), call=meta)
        with LOCK, open(f, 'a') as fo: fo.write(json.dumps(rec, ensure_ascii=False) + '\n')
        print(fid, g, w, 'ok' if ok else ('FAIL ' + str(rec['error'])[:120]), meta.get('seconds'), flush=True)
        return ok
    with cf.ThreadPoolExecutor(workers) as ex: res = list(ex.map(one, jobs))
    print('done', sum(res), 'ok,', len(res) - sum(res), 'failed', flush=True)


if __name__ == '__main__':
    main()
