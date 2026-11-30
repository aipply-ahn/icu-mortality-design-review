"""Analysis export of the coding (author decision on 의견요청25 v7, 2026-11-25): what may enter an analysis is decided per field,
mechanically, and checked.
- usable: status reported, no open flag, analysis_status not pending -> values exported as the analysis values.
- not_reported / unclear / not_applicable: no analysis values; any text left in 'values' (placeholders such as 'not stated',
  or related timing) is moved to 'note' and never counted as a value.
- pending (settle -> author, quote_fix not_supported, repeated_check disagreement, any flag still open): no analysis values;
  the current coding is kept in 'pending_value' for reference only.
Only the field concerned is pending: other fields of the same report are unaffected.
Task level (v8 review, item 2): fields coded per task keep each task's value apart. Every non-pending row with values gets
'task_values' [{unit, value, task_class}]: task_class 'established' when that value fixes the task's fact (task.design: a category
head single_time_point / repeated / end_anchored; other items: a value that is not a placeholder / unclear marker), else
'unclear'. A row whose item status is unclear (some task left open) therefore keeps its established tasks for task-level
analysis. Study-level counts count a study once per category (see v7_summary.py).
Output runs/v2/analysis_items.jsonl + checks printed (no exported value outside 'usable'; every row has one class)."""
import collections, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN
OUT = RUN.OUT
FLAGS = ('v6_flag', 'design_flag', 'reverify_flag', 'corr_flag', 'holdout_flag', 'quote_unverified')
DESIGN = ('single_time_point', 'repeated', 'end_anchored')
UNCL = re.compile(r'^\s*(unclassified|unclear|not (stated|reported|specified|given|described|established)|none\b|n/?a\b|unknown)', re.I)


def task_class(item, v):
    t = (v.get('value') or '').strip()
    if item == 'task.design':
        low = t.lower(); hits = [(low.find(c), c) for c in DESIGN + ('unclassified',) if c in low]
        return 'established' if hits and min(hits)[1] in DESIGN else 'unclear'
    return 'unclear' if UNCL.match(t) else 'established'


PLACE = re.compile(r'^\s*(not (stated|reported|specified|given|described)|none|n/?a|unknown|unclear)\b', re.I)


def main():
    rows = [json.loads(l) for l in open(os.path.join(OUT, 'final_items.jsonl'))]; out = []; n = collections.Counter(); notes = collections.Counter()
    for r in rows:
        f = r['final'] or {}; st = f.get('status'); vals = f.get('values') or []
        pending = r.get('analysis_status') == 'pending' or any(r.get(k) for k in FLAGS if k not in ('holdout_flag', 'quote_unverified'))
        o = dict(paper_id=r['paper_id'], item=r['item'], status=st, evidence_ids=f.get('evidence_ids') or [])
        if r['item'] == 'validation.route' and r.get('holdout_method'): o['holdout_method'] = r['holdout_method']; o['holdout_flag'] = r.get('holdout_flag')
        if pending: o['class'] = 'pending'; o['pending_value'] = vals; o['values'] = []
        elif st == 'reported': o['class'] = 'usable'; o['values'] = vals
        else:
            o['class'] = st or 'missing'; o['values'] = []
            if vals:
                o['note'] = vals
                for v in vals: notes['placeholder' if PLACE.match(v.get('value') or '') else 'related information'] += 1
        if not pending and vals and st in ('reported', 'unclear'):
            o['task_values'] = [dict(unit=v.get('unit'), value=v.get('value'), task_class=task_class(r['item'], v)) for v in vals]
            if st == 'unclear': o.pop('note', None)
        if r.get('quote_unverified'): o['quote_unverified'] = True
        n[o['class']] += 1; out.append(o)
    bad = [o for o in out if o['values'] and o['class'] != 'usable']
    assert not bad, len(bad)
    with open(os.path.join(OUT, 'analysis_items.jsonl'), 'w') as fo:
        for o in out: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    print('classes', dict(n)); print('values moved to note (non-reported rows)', dict(notes))
    pend = collections.Counter(o['item'] for o in out if o['class'] == 'pending' and o['item'] != 'performance.estimate')
    tv = collections.Counter((o['class'], t['task_class']) for o in out for t in o.get('task_values', []))
    print('task values (row class, task class)', {str(k): v for k, v in tv.items()})
    dz = collections.Counter(c for o in out if o['item'] == 'task.design' and o['class'] == 'unclear' for c in
                             {min((t['value'].lower().find(c), c) for c in DESIGN if c in t['value'].lower())[1] for t in o.get('task_values', []) if t['task_class'] == 'established'})
    print('design: established task categories inside unclear-status rows (studies)', dict(dz))
    print('pending by item', dict(pend.most_common()))


if __name__ == '__main__':
    main()
