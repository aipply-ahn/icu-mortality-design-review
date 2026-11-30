"""Reports whose coding input changed after the recovery of tables / figures (2026-11-22): sha256 of coding_render.render
now vs runs/v2/render_hash_before_recovered.json. Writes runs/v2/recode_reports_r2.json and render_hash_after_recovered.json,
prints for each changed report whether recovered objects explain the change (RT/RF/RS lines) or only other parts changed."""
import hashlib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import coding_render as CR, coding_run as RUN
OUT = RUN.OUT
old = json.load(open(os.path.join(OUT, 'render_hash_before_recovered.json')))
new, ch = {}, []
for fid in sorted(old):
    t = CR.render(fid); new[fid] = hashlib.sha256(t.encode()).hexdigest()
    if new[fid] != old[fid]:
        ch.append(fid); print(fid, 'recovered lines', len(CR.recovered_lines(fid)), 'chars', len(t))
json.dump(new, open(os.path.join(OUT, 'render_hash_after_recovered.json'), 'w'), indent=0)
json.dump(ch, open(os.path.join(OUT, 'recode_reports_r2.json'), 'w'))
print('changed', len(ch), 'of', len(old))
