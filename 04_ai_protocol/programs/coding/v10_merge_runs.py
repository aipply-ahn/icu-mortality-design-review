"""Round 10: merge the full run (run1) with the two targeted reruns into runs/v2/structure_v10.jsonl.
rerun4 (FT0098, FT0830, FT0980, FT0373): task-inventory check relaxed to the task part of unit labels (model / dataset
qualifiers and 'all tasks' rows no longer counted as missing). rerun7 (FT0050, FT0234, FT0291, FT0373, FT0623, FT0687,
FT1052): writer and checker told not to judge experiment eligibility (decided later by task_scope; eligibility v2.1 frozen).
A later run replaces every item of the reports it covers."""
import json, os, collections
R = '/data2/project/ahnbi_c2/paper_EHR_survival_review/results/derived/search_v3/coding_v1/runs/v2'
rows = collections.OrderedDict()
for f in ('structure_v10_run1.jsonl', 'structure_v10_rerun4.jsonl', 'structure_v10_rerun7.jsonl'):
    batch = [json.loads(l) for l in open(os.path.join(R, f))]
    ids = {o['paper_id'] for o in batch}
    for k in [k for k in rows if k[0] in ids]: del rows[k]
    for o in batch: rows[(o['paper_id'], o['item'])] = dict(o, v10_run=f.split('_')[-1].split('.')[0])
with open(os.path.join(R, 'structure_v10.jsonl'), 'w') as fo:
    for o in rows.values(): fo.write(json.dumps(o, ensure_ascii=False) + '\n')
print('reports', len({k[0] for k in rows}), 'rows', len(rows))
print(collections.Counter(o['outcome'] for o in rows.values() if o['item'] == 'task.design'))
