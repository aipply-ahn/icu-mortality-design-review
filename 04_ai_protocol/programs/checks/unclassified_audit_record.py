"""Round 12b: evidence record of the counterexample audit, with three separate judgments per counterexample (author request
2026-12-12): (1) the quotations occur in the report (mechanical check); (2) the task belongs to an eligible experiment
(experiment-scope step 7 for tasks that entered the coding; 'not reached' when the design was not established);
(3) the evidence, with the rest of the input description, establishes the design (the other model's check, and for the
conflicting cases the author's decision from the report). A model's agreement or rejection is recorded, not used in place of
the evidence. Output: paper/src/generated621/unclassified_audit_decisions.json. Usage: CODING_ITEMS=v2 python -I unclassified_audit_record.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unclassified_audit as U, numbers621 as M
sys.path.insert(0, os.path.join(M.CV, 'v12'))
import author_decisions as AD


def main():
    res = json.load(open(U.OUTF)); acc, author, aside = U.decide(res); out = {}
    for f, r in res.items():
        if not r['candidates']: continue
        cs = []
        for c in r['candidates']:
            v = c.get('verification') or {}
            cs.append(dict(by=c['by'], label=c['task']['label'], design=c['task']['design'], quotes=c['task']['quotes'], evidence_ids=c['task']['evidence_ids'],
                           quote_found=c['quotes_found'], other_model_check=v.get('verdict', 'not checked (quotations not found)'), other_model_reason=v.get('reason', '')))
        if f in AD.DEC: final = 'classified by the author: ' + AD.DEC[f][1].split(' (structural)')[0]
        elif f in AD.KEEP: final = 'kept without a classified task by the author: ' + AD.KEEP[f]
        elif f in acc: final = 'classified (counterexample confirmed, no rejection)' if M.G.get(f) else 'counterexample confirmed, but its experiment was found ineligible in step 7'
        elif f in author: final = 'kept without a classified task: the other model rejected the counterexample and no specific contrary evidence was found by the author'
        else: final = 'kept without a classified task: quotations not found'
        eligible = 'yes' if M.G.get(f) else ('no (step 7)' if f in acc and not M.G.get(f) else 'not reached')
        out[f] = dict(candidates=cs, eligible_experiment=eligible, design_established=bool(M.G.get(f)), final=final)
    json.dump(out, open(os.path.join(M.OUTD, 'unclassified_audit_decisions.json'), 'w'), ensure_ascii=False, indent=1)
    import collections
    print(len(out), collections.Counter(v['final'].split(':')[0] for v in out.values()))


if __name__ == '__main__':
    main()
