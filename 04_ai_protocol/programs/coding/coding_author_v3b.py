"""Second pass on the author_v3_unconfirmed cases (2026-11-23). coding_author_v3.py let Claude write and Codex check; 26 of
60 codings were still not accepted after one revision. As in coding_residual.py the roles are swapped once: Codex writes
the final coding from the whole input, the fixed rule, the author's direction (or none) and every objection so far
(including the earlier draft); Claude checks it; one revision.
  accepted                    -> final, how author_v3b
  not accepted, direction     -> the author's direction is a decision: the last v3 draft stays (author_v3_unconfirmed),
                                 both objections recorded
  not accepted, no direction  -> no author decision exists for this case: the row goes back to author_queue.jsonl
                                 (final = None, both drafts and objections kept) for 의견요청25 v4
Input: runs/v2/author_v3_applied.jsonl, final_items.jsonl (before: *_before_author_v3b.jsonl).
Output: runs/v2/author_v3b_applied.jsonl, final_items.jsonl / author_queue.jsonl updated; calls author_v3b_calls.jsonl.
Usage: CODING_ITEMS=v2 coding_author_v3b.py [--workers N]"""
import collections, concurrent.futures as cf, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_author_v3 as A3
import coding_run as RUN, coding_consensus as CS, coding_field_rules as FRM, coding_render as CR, coding_residual as CRS
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'author_v3b_calls.jsonl'); FRM._cache = None


def write(q, rule, direction, prior):
    inp = CR.render(q['paper_id']); T = FRM.texts(q['paper_id']); kw = dict(FRM.kw(q['item']), rule=rule)
    cod = '\n'.join(f"{k}: {CS.show(v)}" for k, v in (('Claude', q.get('claude')), ('Codex', q.get('codex')),
                                                       ('draft of the previous pass', prior['final'])) if v)
    pr = f"\n- the checker of the previous pass objected to that draft: {prior['objection']}"
    sch = RUN.schema(q['group'])['properties']['items']['items']; tag = f"{q['paper_id']}@authv3b-{q['item']}"
    last = None
    for rnd in ('', '-rev'):
        fin = FRM.ask('codex', A3.TASK.format(remind=CRS.REMIND, principle=A3.PRINCIPLE, direction=direction, codings=cod, problems=pr, input=inp, **kw), sch, tag + rnd)
        if not fin: return dict(outcome='write failed')
        fin['item'] = q['item']
        bad = [i for i in fin['evidence_ids'] if i not in T]
        if bad: fin['evidence_ids'] = [i for i in fin['evidence_ids'] if i in T]; fin['invalid_evidence_ids'] = bad
        c = FRM.ask('claude', A3.CHK.format(principle=A3.PRINCIPLE, direction=direction, final=CS.show(fin), input=inp, **kw), FRM.CHECK, tag + rnd + '-check')
        if not c: return dict(outcome='check failed', final=fin)
        if c['verdict'] == 'ok': return dict(outcome='author_v3b', final=fin)
        pr += f"\n- a checker found a problem in an earlier draft ({CS.show(fin)}): {c['problem']}"; last = (fin, c['problem'])
    return dict(outcome='not accepted', final=last[0], objection=last[1])


def main():
    w = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 8
    for n in ('final_items', 'author_queue'):
        b = os.path.join(OUT, f'{n}_before_author_v3b.jsonl')
        if not os.path.exists(b): shutil.copy(os.path.join(OUT, n + '.jsonl'), b)
    rows = [json.loads(l) for l in open(os.path.join(OUT, 'final_items_before_author_v3b.jsonl'))]; R = {(r['paper_id'], r['item']): r for r in rows}
    left = [json.loads(l) for l in open(os.path.join(OUT, 'author_queue_before_author_v3b.jsonl'))]
    rules = json.load(open(os.path.join(OUT, 'field_rules_decided.json')))['rules']
    todo = [x for x in map(json.loads, open(os.path.join(OUT, 'author_v3_applied.jsonl'))) if x['outcome'] == 'author_v3_unconfirmed']
    def one(x):
        k = (x['paper_id'], x['item']); q = dict(R[k]); q['final'] = None   # the v3 draft is passed as prior, not as current final
        return write(q, rules.get(x['item']) or '(no field rule: the item definition and the general rules apply)', x['direction'], x)
    with cf.ThreadPoolExecutor(w) as ex: res = list(ex.map(one, todo))
    log = []
    for x, o in zip(todo, res):
        k = (x['paper_id'], x['item']); r = R[k]; hasdir = x['direction'] != A3.NODIR
        if o['outcome'] == 'author_v3b':
            r['final_v3_unconfirmed'] = r['final']; r['final'] = o['final']; r['how'] = 'author_v3b'; res_ = 'accepted'
        elif hasdir:
            r['author_v3b'] = o; res_ = 'direction kept (v3 draft, unconfirmed)'
        else:
            r['author_v3b'] = o; r['final_v3_unconfirmed'] = r['final']; r['final'] = None; r['how'] = 'open (author v4)'
            left.append(dict(r, v3=x, v3b=o)); res_ = 'back to author'
        log.append(dict(paper_id=k[0], item=k[1], direction=x['direction'], has_direction=hasdir, result=res_, v3_objection=x['objection'], **o))
    for name, data in (('final_items', rows), ('author_queue', left), ('author_v3b_applied', log)):
        with open(os.path.join(OUT, name + '.jsonl'), 'w') as f:
            for y in data: f.write(json.dumps(y, ensure_ascii=False) + '\n')
    print('author v3b', dict(collections.Counter((y['has_direction'], y['result']) for y in log)), 'author queue', len(left),
          'final open', sum(1 for r in rows if r['final'] is None), flush=True)


if __name__ == '__main__':
    main()
