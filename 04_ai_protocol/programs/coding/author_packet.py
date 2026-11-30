"""Author packet for the pending rows (v8 review, item 3): group the pending rows by report and by common cause, so that one
author decision settles linked fields (task split, scope of an input window, repeated-prediction structure). Per report, one
AI (Claude) reads the rows' positions / objections (not a new judgement of the report) and writes: the underlying question(s),
each with the fields it decides, the two readings with their printed pieces, and whether the fields are independent.
Priority (review v8): 1 task.design and linked temporal structure; 2 validation.route, validation.split_unit; 3
task.prediction_time, task.history_start; 4 record clock time, training / evaluation records; 5 processing.fit_scope; 6 other.
Output runs/v2/author_packet.jsonl (no coding change)."""
import collections, concurrent.futures as cf, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_run as RUN, coding_field_rules as FRM, coding_render as CR, coding_consensus as CS
OUT = RUN.OUT
FRM.CALLS = os.path.join(OUT, 'author_packet_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}
PRI = {'task.design': 1, 'task.schedule': 1, 'validation.route': 2, 'validation.split_unit': 2, 'task.prediction_time': 3, 'task.history_start': 3,
       'task.record_clock_time': 4, 'task.training_records': 4, 'task.evaluation_records': 4, 'processing.fit_scope': 5}
P = """Below are coding fields of one report in a systematic review that two AIs could not settle, with each side's position.
Do not judge the report anew. Group the fields by the underlying question that decides them (e.g. whether the 24 h and 48 h
analyses are separate tasks; whether an input window applies to all datasets; whether one model is updated over time). For
each question give: question (one sentence an author can answer by reading the cited pieces), fields it decides, reading_a and
reading_b (each with the printed piece IDs it rests on). Fields with unrelated issues get their own question.

FIELDS
{rows}"""


def one(f, rows):
    txt = '\n\n'.join(f"[{r['item']}]\nCURRENT (not used in analysis): {CS.show(r['final'])[:1500]}\nPOSITIONS / OBJECTION: {json.dumps(r.get('author_issue') or r.get('evidence_issue') or {}, ensure_ascii=False)[:2500]}" for r in rows)
    SCH = FRM.obj(dict(questions={'type': 'array', 'items': FRM.obj(dict(question=S, fields={'type': 'array', 'items': S}, reading_a=S, reading_b=S))}))
    res = FRM.ask('claude', P.format(rows=txt), SCH, f'{f}@author-packet')
    qs = (res or {}).get('questions', [])
    for q in qs: q['priority'] = min([PRI.get(x, 6) for x in q['fields']] or [6])
    return dict(paper_id=f, title=CR._IDS[f]['title'], fields=[r['item'] for r in rows], questions=qs, priority=min([q['priority'] for q in qs] or [6]))


def main():
    by = collections.defaultdict(list)
    for r in map(json.loads, open(os.path.join(OUT, 'final_items.jsonl'))):
        if r.get('analysis_status') == 'pending': by[r['paper_id']].append(r)
    print('reports', len(by), 'rows', sum(map(len, by.values())), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda f: one(f, by[f]), sorted(by)))
    res.sort(key=lambda o: (o['priority'], o['paper_id']))
    with open(os.path.join(OUT, 'author_packet.jsonl'), 'w') as fo:
        for o in res: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    print('questions', sum(len(o['questions']) for o in res), 'by priority', dict(collections.Counter(q['priority'] for o in res for q in o['questions'])),
          'multi-field questions', sum(len(q['fields']) > 1 for o in res for q in o['questions']), flush=True)


if __name__ == '__main__':
    main()
