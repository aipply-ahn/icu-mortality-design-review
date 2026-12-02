"""Cause of each unclassified design before the v9 re-review (프롬프트_v9_미분류재검토, item 2), per report in scope.
Run after structure_v9.py (reads runs/v2/structure_v9.jsonl and the coding before v9: final_items_before_v9.jsonl if present,
else final_items.jsonl).

Per report, from the v9 task.design outcome:
- still unclassified (agreed / reconciled): A 'missing' when every unclassified task says 'missing: ...', C 'other structure'
  when any says 'other structure: ...' (the description is kept);
- now classified (at least one task single_time_point / repeated / end_anchored where every task was unclassified before, or
  a previously unclassified task now classified): B (the earlier coding had the input-window information but the earlier
  rule asked for more) or D (the earlier coding missed or mislinked report information). Both AIs judge B vs D from the two
  codings with their quotes and evidence IDs (no report needed: the question is what the earlier coding contained);
  same answer -> that cause, else 'B/D (coders differ)';
- unresolved / failed in v9: the earlier coding is kept; cause 'v9 unresolved'.
Output v9/cause_v9.json (per report) and printed counts. Calls runs/v2/cause_v9_calls.jsonl.
Usage: CODING_ITEMS=v2 python -I cause_v9.py"""
import collections, concurrent.futures as cf, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_consensus as CS
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'cause_v9_calls.jsonl'); FRM._cache = None
DES = ('single_time_point', 'repeated', 'end_anchored')


def head(v):
    low = (v.get('value') or '').lower(); hits = [(low.find(c), c) for c in DES + ('unclassified',) if c in low]
    return min(hits)[1] if hits else 'none'


PROMPT = """A systematic review of ICU mortality prediction models classifies each prediction task into a design. Earlier rule (v6-v8):
a task was single_time_point only when the report showed one prediction task on a fixed admission-relative input window that
produces one mortality risk per evaluated unit, with performance computed on those units; when the input window was given but
the evaluated structure was not shown, the task was left unclassified. New rule (v9): the design is classified by the temporal
construction of the input (one fixed admission-relative window -> single_time_point; windows formed at several times ->
repeated; windows placed relative to death or discharge -> end_anchored); evaluation-record detail is not required.

EARLIER CODING (unclassified):
{old}

NEW CODING (v9, from the whole report by two independent coders and a check):
{new}

Question: why was the task unclassified before?
- B: the earlier coding already contained the information on which the new classification rests (the input window and its
  placement, quoted or cited), and the task was left unclassified because the earlier rule required more (e.g. explicit
  evidence of one prediction per evaluated unit);
- D: the earlier coding did not contain that information, or linked it to the wrong task or misread it, so the new coding
  rests on report content the earlier coding missed or mislinked.
Compare the quoted text and evidence IDs of the two codings. Answer B or D with one sentence of reason."""
SCH = FRM.obj(dict(cause={'type': 'string', 'enum': ['B', 'D']}, reason={'type': 'string'}))


def main():
    bf = os.path.join(OUT, 'final_items_before_v9.jsonl')
    OLD = {(r['paper_id'], r['item']): r for r in map(json.loads, open(bf if os.path.exists(bf) else os.path.join(OUT, 'final_items.jsonl')))}
    V9 = {o['paper_id']: o for o in map(json.loads, open(os.path.join(OUT, 'structure_v9.jsonl'))) if o['item'] == 'task.design'}
    scope_unc = set(open(os.path.join(HERE, 'v9', 'scope_unclassified.txt')).read().split())
    res = {}; jobs = []
    for f, o in sorted(V9.items()):
        old = (OLD.get((f, 'task.design')) or {}).get('final') or {}
        oh = [head(v) for v in old.get('values') or []]
        r = dict(old_heads=oh, scope='unclassified' if f in scope_unc else 'boundary', outcome=o['outcome'])
        if o['outcome'] not in ('agreed', 'reconciled'):
            r['cause'] = 'v9 unresolved'; res[f] = r; continue
        new = o['final']; nv = new.get('values') or []; nh = [head(v) for v in nv]; r['new_heads'] = nh
        r['new_values'] = [v.get('value') for v in nv]
        if f not in scope_unc: r['cause'] = 'boundary: ' + ('same' if sorted(set(nh)) == sorted(set(oh)) else 'changed'); res[f] = r; continue
        gained = any(h in DES for h in nh) and (not any(h in DES for h in oh) or nh.count('unclassified') < oh.count('unclassified'))
        if gained:
            jobs.append((f, CS.show(dict(old, item='task.design')), CS.show(dict(new, item='task.design')))); res[f] = r; continue
        un = [v.get('value') or '' for v in nv if head(v) in ('unclassified', 'none')]
        if any('other structure' in u.lower() for u in un):
            r['cause'] = 'C'; r['other_structure'] = [re.sub(r'(?s).*?other structure:\s*', '', u)[:300] for u in un if 'other structure' in u.lower()]
        else:
            r['cause'] = 'A'; r['missing'] = [re.sub(r'(?s).*?missing:\s*', '', u)[:300] for u in un]
        res[f] = r

    def judge(j):
        f, old, new = j
        a = FRM.both(PROMPT.format(old=old, new=new), SCH, f'{f}@cause-v9')
        return f, a
    with cf.ThreadPoolExecutor(8) as ex:
        for f, a in ex.map(judge, jobs):
            if not all(a): res[f]['cause'] = 'B/D (call failed)'; continue
            res[f]['judges'] = a
            res[f]['cause'] = a[0]['cause'] if a[0]['cause'] == a[1]['cause'] else 'B/D (coders differ)'
    json.dump(res, open(os.path.join(HERE, 'v9', 'cause_v9.json'), 'w'), ensure_ascii=False, indent=1)
    c = collections.Counter((r['scope'], r['cause']) for r in res.values())
    for k, v in sorted(c.items()): print(k, v)


if __name__ == '__main__':
    main()
