"""Carry a change of the publication-type stage (screen_rules.py) into the later stages without rerunning them.
Records that the type stage now excludes are removed from title/abstract screening and from full-text retrieval and
assessment; every later decision about the remaining records is unchanged. Counts and round-1 agreement are
recomputed on the remaining records. The removed records are listed in type_update_removed.csv.
Run after screen_rules.py; it is safe to run again."""
import json, os
import pandas as pd

S3 = os.path.dirname(os.path.abspath(__file__))
r = pd.read_csv(f'{S3}/raw_v6/records_after_rules.csv', dtype=str).fillna('')
kept = set(r[r.pubtype_excluded != 'True'].uid)
lab = dict(zip(r.uid, r.labels))


def kappa(pairs):
    pairs = [p for p in pairs if all(p)]
    if not pairs:
        return None, None
    agree = sum(a == b for a, b in pairs) / len(pairs)
    labs = {v for p in pairs for v in p}
    pe = sum((sum(a == l for a, _ in pairs) / len(pairs)) * (sum(b == l for _, b in pairs) / len(pairs)) for l in labs)
    return agree, (agree - pe) / (1 - pe) if pe < 1 else None


removed = []
# title/abstract screening
ta = [json.loads(l) for l in open(f'{S3}/screening_ta/screening_results.jsonl')]
for x in ta:
    if x['id'] not in kept:
        removed.append({'id': x['id'], 'title': x['title'], 'type_label': lab.get(x['id'], ''), 'ta_decision': x['final_decision']})
ta = [x for x in ta if x['id'] in kept]
with open(f'{S3}/screening_ta/screening_results.jsonl', 'w') as fh:
    for x in ta:
        fh.write(json.dumps(x, ensure_ascii=False) + '\n')
inp = [l for l in open(f'{S3}/screening_ta/screening_input.jsonl') if json.loads(l)['id'] in kept]
open(f'{S3}/screening_ta/screening_input.jsonl', 'w').writelines(inp)
sm = json.load(open(f'{S3}/screening_ta/screening_summary.json'))
counts = {}
for x in ta:
    counts[x['final_decision']] = counts.get(x['final_decision'], 0) + 1
agree, kap = kappa([(x['round1'].get('claude', {}).get('decision'), x['round1'].get('gpt', {}).get('decision')) for x in ta])
sm.update(records=len(ta), final_counts=counts, round1_agreement=agree, round1_kappa=kap,
          consensus_records_per_round=[sum(1 for x in ta if len(x['consensus']) >= k) for k in (1, 2, 3)],
          type_stage_update='records excluded by a later publication-type rule were removed (type_update_removed.csv)')
json.dump(sm, open(f'{S3}/screening_ta/screening_summary.json', 'w'), indent=1)
ftset = {x['id'] for x in ta if x['final_decision'] == 'FULL_TEXT'}

# full-text retrieval and assessment
for fn in ('fulltext/retrieval_results.csv', 'fulltext/not_retrieved.csv'):
    t = pd.read_csv(f'{S3}/{fn}', dtype=str).fillna('')
    t[t.id.isin(ftset)].to_csv(f'{S3}/{fn}', index=False)
for fn in ('screening_ft/ft_results.jsonl', 'screening_ft/ft_input.jsonl'):
    if os.path.exists(f'{S3}/{fn}'):
        rows = [l for l in open(f'{S3}/{fn}') if json.loads(l)['id'] in ftset]
        open(f'{S3}/{fn}', 'w').writelines(rows)
fs = json.load(open(f'{S3}/screening_ft/ft_summary.json'))
ft = [json.loads(l) for l in open(f'{S3}/screening_ft/ft_results.jsonl')]
c = {}
for x in ft:
    c[x['final_decision']] = c.get(x['final_decision'], 0) + 1
fs['final_counts'] = c
fs['type_stage_update'] = 'reports excluded by a later publication-type rule were removed (type_update_removed.csv)'
json.dump(fs, open(f'{S3}/screening_ft/ft_summary.json', 'w'), indent=1)
old = pd.read_csv(f'{S3}/type_update_removed.csv', dtype=str) if os.path.exists(f'{S3}/type_update_removed.csv') else pd.DataFrame()
pd.concat([old, pd.DataFrame(removed)]).drop_duplicates('id').to_csv(f'{S3}/type_update_removed.csv', index=False)
print('TA records', len(ta), counts, 'agreement', round(agree, 4), 'kappa', round(kap, 3))
print('full-text set', len(ftset), '| FT results', len(ft), c, '| removed now', len(removed))
