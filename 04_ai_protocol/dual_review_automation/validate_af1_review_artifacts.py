#!/usr/bin/env python3
"""Independent artifact validation; successful execution is not scientific sign-off."""
import argparse, hashlib, json
from pathlib import Path
import openpyxl

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def validate(input_path, output_dir, integration=False):
    manifest=output_dir/('integration.json' if integration else 'report.json')
    report=json.loads(manifest.read_text())
    required=['integrated.xlsx','ambiguous_values.md','decisions.md'] if integration else ['corrected.xlsx','ambiguous_values.md','evidence.md']
    for f in required:
        assert (output_dir/f).is_file() and (output_dir/f).stat().st_size, f'Missing/empty {f}'
    assert report['input_sha256']==sha(input_path), 'Wrong input SHA'
    a=openpyxl.load_workbook(input_path); b=openpyxl.load_workbook(output_dir/required[0])
    assert a.sheetnames==b.sheetnames, 'Sheet list changed'
    actual={}; format_changes=[]; formulas=0
    for s in a.sheetnames:
        x,y=a[s],b[s]
        assert (x.max_row,x.max_column)==(y.max_row,y.max_column), f'Shape changed {s}'
        assert list(x.merged_cells.ranges)==list(y.merged_cells.ranges), f'Merges changed {s}'
        for row in x:
            for c in row:
                d=y[c.coordinate]
                if c.value!=d.value: actual[(s,c.coordinate)]=(c.value,d.value)
                if c.has_style and c._style!=d._style: format_changes.append(f'{s}!{c.coordinate}')
                if c.data_type=='f':
                    formulas+=1
                    assert c.value==d.value, f'Formula unexpectedly changed: {s}!{c.coordinate}'
    declared={}
    for c in report['changes']:
        assert c.get('reason') and c.get('evidence'), f'Missing provenance {c}'
        k=(c['sheet'],c['cell']); assert k not in declared, f'Duplicate declaration {k}'
        declared[k]=(c['old'],c['new'])
    assert actual==declared, f'Cell manifest mismatch: actual={len(actual)} declared={len(declared)} missing={list(actual.keys()-declared.keys())[:8]} extra={list(declared.keys()-actual.keys())[:8]}'
    assert not format_changes, f'Cell formats changed: {format_changes[:8]}'
    keys={}
    for sheet in ('Studies','Tasks','Reporting'):
        ws=b[sheet]; headers=[c.value for c in ws[1]]
        # The first column holds the canonical record key on these sheets.
        ids=[ws.cell(i,1).value for i in range(2,ws.max_row+1)]
        assert all(ids), f'Missing keys in {sheet}'
        assert len(ids)==len(set(ids)), f'Duplicate canonical keys in {sheet}'
        assert ids==[a[sheet].cell(i,1).value for i in range(2,a[sheet].max_row+1)], f'Keys changed {sheet}'
        keys[sheet]=len(ids)
    assert set(c.value for c in b['Tasks']['A'][1:])==set(c.value for c in b['Reporting']['A'][1:]), 'Tasks/Reporting keys mismatch'
    for s in ('Studies','Tasks','AUROC_records'):
        ws=b[s]
        for col in ws.iter_cols():
            header=str(col[0].value or '').lower()
            if 'auroc' in header and ('largest' in header or header in ('auroc','max auroc','first auroc')):
                for c in col[1:]:
                    if isinstance(c.value,(float,int)): assert 0<=c.value<=1, f'AUROC range {s}!{c.coordinate}: {c.value}'
    # Scientific scope may remain incomplete in a valid intermediate revision.
    # Artifact validation never substitutes for the separate two-reviewer stop gate.
    result=dict(artifact_validation_passed=True,input_sha256=sha(input_path),output_sha256=sha(output_dir/required[0]),changed_cells=len(actual),sheets=len(b.sheetnames),canonical_counts=keys,formulas_preserved=formulas,scientific_signoff=False)
    (output_dir/'independent_artifact_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output_dir',type=Path);p.add_argument('--integration',action='store_true');a=p.parse_args()
    print(json.dumps(validate(a.input,a.output_dir,a.integration),ensure_ascii=False))
