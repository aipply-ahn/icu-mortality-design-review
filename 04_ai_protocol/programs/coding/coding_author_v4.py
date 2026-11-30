"""Author decisions on the 7 open cases of 의견요청25 v4 (2026-11-24; author: '프롬프트.txt 반영해' = external review of v4,
kept as screening_ft/adjudication/versions/의견요청25_v4외부검토_v4.txt). Rules unchanged.
Reading A (general rule 12, kept): a fixed input time window alone does not establish one record per stay or one
prediction per stay; input time range, prediction schedule and record unit are separate facts. One record / one
prediction per patient or stay is established only when the report's data construction and output structure show it
(e.g. one input sequence or matrix per patient with one output each), whether the window is counted from admission or
from discharge.
Reading B: a training/testing evaluation within one stated single cohort with no other data source is an internal
hold-out; random allocation, split unit and train/test independence are separate facts that need their own words.
'random_split (internal hold-out; method not stated)' may be used, keeping 'method not stated'; it is not counted as a
confirmed random split in the analysis.
Each case: Claude writes the final coding from the whole input, the fixed rule and the decision; Codex checks (one
revision); the decision is the author's: a coding not accepted keeps the last draft with the objection
(author_v4_unconfirmed). Output: runs/v2/author_v4_applied.jsonl; final_items.jsonl / author_queue.jsonl updated
(before: *_before_author_v4.jsonl). Usage: CODING_ITEMS=v2 coding_author_v4.py"""
import collections, concurrent.futures as cf, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_author_v3 as A3
import coding_run as RUN, coding_field_rules as FRM
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'author_v4_calls.jsonl'); FRM._cache = None
READ_A = ("Author's reading of general rule 12 (rule kept): a fixed input time window alone (e.g. 'within the first 24 h of ICU "
          "admission', 'within seven days before ICU discharge') does not establish one record per stay or one prediction per "
          "stay; input time range, prediction schedule and record unit are separate facts. Code one_time / one per stay only "
          "when the report's data construction and output structure show one input record (sequence, matrix or row) per "
          "patient or stay with one output each; otherwise not_reported. The window may be counted from admission or discharge.")
READ_B = ("Author's reading: an evaluation on training/testing data within one stated single cohort with no other data source "
          "is an internal hold-out: code 'random_split (internal hold-out; method not stated)', keeping 'method not stated'. "
          "Random allocation, split unit and train/test independence are not established without their own words.")
DIR4 = {
    ('FT0766', 'task.schedule'): READ_A + " Decision for this case: not_reported (the first-24-h input window alone does not establish one_time).",
    ('FT1165', 'validation.split_unit'): READ_A + " Decision for this case: not_reported (that each record holds 24 h from ICU admission does not establish one record per ICU stay).",
    ('FT0463', 'task.evaluation_records'): READ_A + " Decision for this case: not_reported on the present evidence, including the pre-ICU block (block 3); re-examine only if the input states explicitly that each evaluation record is one admission.",
    ('FT0954', 'task.schedule'): READ_A + " Decision for this case: one_time if and only if the input states that each patient has one input sequence or matrix and one output; the discharge-anchored window is not a reason to exclude it, but the seven-day range alone is not enough. Otherwise not_reported.",
    ('FT0471', 'validation.route'): READ_B + " Decision for this case: training dataset apparent; testing dataset 'random_split (internal hold-out; method not stated)' if the input confirms the study used the single MIMIC-IV cohort only.",
    ('FT0243', 'task.history_start'): "Decision for this case: record the history start per task. For the validation-cohort-2 Trend Score B task, a fixed 3-day window before the prediction time ('the data from three days prior', 'a fixed 3-day interval'); keep not_reported for the other tasks.",
    ('FT0291', 'performance.estimate'): "Decision for this case: the report itself calls the adaptation-strategy comparison (source-only transfer, calibration-only updating, target-domain retraining, pooled training) a sensitivity analysis, so those rows take analysis = sensitivity, kept apart from the main-model performance; keep everything else of the current coding that the input supports.",
}


def main():
    w = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 7
    for n in ('final_items', 'author_queue'):
        b = os.path.join(OUT, f'{n}_before_author_v4.jsonl')
        if not os.path.exists(b): shutil.copy(os.path.join(OUT, n + '.jsonl'), b)
    rows = [json.loads(l) for l in open(os.path.join(OUT, 'final_items_before_author_v4.jsonl'))]; R = {(r['paper_id'], r['item']): r for r in rows}
    aq = [json.loads(l) for l in open(os.path.join(OUT, 'author_queue_before_author_v4.jsonl'))]
    rules = json.load(open(os.path.join(OUT, 'field_rules_decided.json')))['rules']
    Q = []
    for k in DIR4:
        q = dict(R[k]); q['final'] = q.get('final') or q.get('final_v3_unconfirmed')   # the open rows: last draft shown as current final
        Q.append(q)
    with cf.ThreadPoolExecutor(w) as ex:
        res = list(ex.map(lambda q: A3.write(q, rules.get(q['item']) or '(no field rule: the item definition and the general rules apply)', DIR4[(q['paper_id'], q['item'])]), Q))
    log = []
    for q, o in zip(Q, res):
        k = (q['paper_id'], q['item']); out = o['outcome'].replace('author_v3', 'author_v4')
        if o.get('final'):
            R[k]['final_before_author_v4'] = R[k]['final']; R[k]['final'] = o['final']; R[k]['how'] = out
        log.append(dict(paper_id=k[0], item=k[1], direction=DIR4[k], **dict(o, outcome=out)))
    left = [q for q in aq if R[(q['paper_id'], q['item'])]['final'] is None]
    for name, data in (('final_items', rows), ('author_queue', left), ('author_v4_applied', log)):
        with open(os.path.join(OUT, name + '.jsonl'), 'w') as f:
            for x in data: f.write(json.dumps(x, ensure_ascii=False) + '\n')
    print('author v4', dict(collections.Counter(x['outcome'] for x in log)), 'left', len(left), 'final open', sum(1 for r in rows if r['final'] is None), flush=True)
    for x in log: print(x['paper_id'], x['item'], x['outcome'], (x.get('final') or {}).get('status'), str([v.get('value') for v in (x.get('final') or {}).get('values', [])])[:200], flush=True)


if __name__ == '__main__':
    main()
