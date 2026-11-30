"""Round 3 of the value categories (v11 review, 2026-11-27, item 6): the 687 values on which the two AIs still differed after
round 2 had been put into categories by the keyword rules of numbers621.py, which may show classification failures as
real categories ('Another stated ...') or move studies into the leading categories of Figure 3 / Table 1.
Now every study that uses such a value is read in full: both AIs see the report, the coded value, the item's guide and
categories (same as value_classify.py), and classify the value for this study. Same answer -> the value's category
(value_cats.json, round 3). Still different -> the value stays unresolved and numbers621.py counts it as
'Coders differ (not classified)', never through the keyword rules.
Calls: runs/v2/value_source_check_calls.jsonl; output: generated621/value_source_check.jsonl (one row per study x value);
failed calls are not written (retried next run).
Usage: CODING_ITEMS=v2 python -I value_source_check.py"""
import collections, concurrent.futures as cf, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numbers621 as M
import value_classify as VCL
sys.path.insert(0, M.CV)
import coding_field_rules as FRM, coding_render as CR
FRM.CALLS = os.path.join(M.R2, 'value_source_check_calls.jsonl'); FRM._cache = None
S = {'type': 'string'}; NUM = {'type': ['number', 'null']}
ALL = sorted({c for cats, g in VCL.CATS.values() for c in cats})
P = """A systematic review of ICU mortality-prediction studies coded the items below for this report. For each coded value,
read the report and classify the value FOR THIS REPORT into the categories of its item (only categories listed for that
item). Give every category that applies (usually one), hours where the category asks for it (else null), min_stay_h /
max_stay_h only for later-event selections (else null), and a short note citing the report (section, table or quote).

VALUES
{vals}

REPORT
{input}"""
OUTF = os.path.join(M.OUTD, 'value_source_check.jsonl')


def targets():
    U = json.load(open(os.path.join(M.OUTD, 'value_classify_unresolved.json')))
    key = {(x['item'], x['design'], x['value']) for x in U}; T = collections.defaultdict(list)
    for f in M.STUDIES:
        if not M.G[f]: continue
        for it in sorted({k[0] for k in key}):
            for t in M.est(M.BY[f].get(it)):
                for d in M.groups_of(f, t.get('unit')):
                    if (it, d, t['value']) in key and (it, d, t['value']) not in T[f]: T[f].append((it, d, t['value']))
    return T


def one(f, vs):
    vals = '\n'.join(f"V{i} item={it} [design group: {d}]\n   categories: {', '.join(VCL.CATS[it][0])}\n   guide: {VCL.CATS[it][1]}\n   value: {v}" for i, (it, d, v) in enumerate(vs))
    SCH = FRM.obj(dict(values={'type': 'array', 'items': FRM.obj(dict(id=S, cats={'type': 'array', 'items': {'type': 'string', 'enum': ALL}}, hours=NUM, min_stay_h=NUM, max_stay_h=NUM, note=S))}))
    res = {w: FRM.ask(w, P.format(vals=vals, input=CR.render(f)), SCH, f'{f}@vsrc') for w in ('claude', 'codex')}
    if not all(res.values()): return []
    rv = {w: {r['id'].lstrip('V'): r for r in res[w].get('values', [])} for w in res}; out = []
    for i, (it, d, v) in enumerate(vs):
        a, b = rv['claude'].get(str(i)), rv['codex'].get(str(i))
        if not (a and b): continue
        ok = set(VCL.CATS[it][0])
        for r in (a, b): r['cats'] = [c for c in r['cats'] if c in ok]
        same = bool(a['cats']) and VCL.key(a) == VCL.key(b)
        out.append(dict(paper_id=f, item=it, design=d, value=v, agree=same, claude=a, codex=b))
    return out


def main():
    T = targets(); done = {(o['paper_id'], o['item'], o['design'], o['value']) for o in map(json.loads, open(OUTF))} if os.path.exists(OUTF) else set()
    T = {f: [x for x in vs if (f, *x) not in done] for f, vs in T.items()}; T = {f: vs for f, vs in T.items() if vs}
    print('studies', len(T), 'value uses', sum(map(len, T.values())), flush=True)
    with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda f: one(f, T[f]), sorted(T)))
    with open(OUTF, 'a') as fo:
        for o in (o for r in res for o in r): fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    allv = [json.loads(l) for l in open(OUTF)]
    print('written', sum(map(len, res)), '| all:', dict(collections.Counter(o['agree'] for o in allv)), flush=True)


if __name__ == '__main__':
    main()
