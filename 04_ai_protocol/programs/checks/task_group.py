"""Round 11 item 3 (author decision 2026-12-10, 프롬프트_v11_결정검토의견.txt): analysis prediction tasks.
The coded task inventory (rule 12a-v10 viii: every input set, design or outcome its own coded task) is kept unchanged. For the
analysis, coded tasks of a study that pose the same prediction question are linked into one ANALYSIS TASK: same design (and
end-anchored subtype), same input window or prediction time (placement and length), same input history, same mortality
outcome (event and horizon). Coded tasks that differ only in input variables or modalities, feature selection, algorithm,
dataset or cohort, preprocessing or evaluation split are variants of one analysis task.
Both AIs read the coded task labels and design values of the study (not the report: the question is how the coded tasks
relate) and partition them. The analysis tasks are the common refinement of the two partitions: two coded tasks share an
analysis task only when both AIs put them together (no 'coders differ' state is needed).
Studies with one classified coded task are one analysis task without a call.
Calls: runs/v2/task_group_calls.jsonl; output: paper/src/generated621/task_group.json {study: {key, groups, claude, codex}}.
Usage: CODING_ITEMS=v2 python -I task_group.py"""
import collections, concurrent.futures as cf, hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numbers621 as M
sys.path.insert(0, M.CV)
import coding_field_rules as FRM
FRM.CALLS = os.path.join(M.R2, 'task_group_calls.jsonl'); FRM._cache = None
P = """A systematic review of ICU mortality-prediction studies coded the evaluated prediction tasks of one study separately for
every input set, design and outcome. For the analysis, coded tasks that pose the SAME PREDICTION QUESTION are linked into one
analysis task. Same prediction question = same design (single_time_point / repeated / end_anchored, and for end_anchored
the same subtype), same input window or prediction time (placement and length, e.g. first 6 h vs first 24 h are different),
same input history (e.g. 'simple' vs 'cumulative' history are different), and same mortality outcome (event and horizon,
e.g. death within 48 h vs within 30 days are different).
Coded tasks that differ ONLY in the input variables or modalities (feature sets, adding notes, images, ECG or length of
stay), feature selection, the algorithm or model, the dataset or cohort, preprocessing, or the evaluation split are variants
of one analysis task.
Decide from the labels and values below. When it is unclear whether two coded tasks differ in window, history or outcome,
keep them apart. Return a partition: groups of task numbers, every task number in exactly one group.

CODED TASKS OF THE STUDY
{tasks}"""
OUTF = os.path.join(M.OUTD, 'task_group.json')


def task_list(f): return M.TASKV[f]


def key(f): return hashlib.sha256(json.dumps(task_list(f)).encode()).hexdigest()[:16]


def valid(gs, n): return sorted(i for g in gs for i in g) == list(range(1, n + 1))


def refine(a, b, n):
    ga = {i: k for k, g in enumerate(a) for i in g}; gb = {i: k for k, g in enumerate(b) for i in g}
    out = collections.OrderedDict()
    for i in range(1, n + 1): out.setdefault((ga[i], gb[i]), []).append(i)
    return list(out.values())


def one(f):
    T = task_list(f); n = len(T)
    if n <= 1: return f, dict(key=key(f), groups=[[1]] if n else [], agree=True)
    tasks = '\n'.join(f'{k + 1}. [{d}] {u} :: {v[:300]}' for k, (d, u, v) in enumerate(T))
    SCH = FRM.obj(dict(groups={'type': 'array', 'items': {'type': 'array', 'items': {'type': 'integer'}}}))
    res = {w: FRM.ask(w, P.format(tasks=tasks), SCH, f'{f}@taskgroup') for w in ('claude', 'codex')}
    ok = {w: r and valid(r['groups'], n) for w, r in res.items()}
    if not all(ok.values()):   # an invalid partition counts as 'keep every coded task apart'
        for w in res:
            if not ok[w]: res[w] = dict(groups=[[i] for i in range(1, n + 1)], invalid=True)
    g = refine(res['claude']['groups'], res['codex']['groups'], n)
    same = sorted(map(sorted, res['claude']['groups'])) == sorted(map(sorted, res['codex']['groups']))
    return f, dict(key=key(f), groups=g, agree=same, claude=res['claude'], codex=res['codex'])


def main():
    S = [f for f in M.STUDIES if M.TASKV[f]]
    print('studies', len(S), 'with >=2 coded tasks', sum(len(M.TASKV[f]) > 1 for f in S), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: R = dict(ex.map(one, S))
    json.dump(R, open(OUTF, 'w'), ensure_ascii=False, indent=1)
    print('coded tasks', sum(len(M.TASKV[f]) for f in S), 'analysis tasks', sum(len(v['groups']) for v in R.values()))
    print('partitions identical', collections.Counter(v['agree'] for f, v in R.items() if len(M.TASKV[f]) > 1))
    print('invalid', [f for f, v in R.items() if v.get('claude', {}).get('invalid') or v.get('codex', {}).get('invalid')], flush=True)


if __name__ == '__main__':
    main()
