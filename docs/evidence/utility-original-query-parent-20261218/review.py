"""Saved original utility row/type review. No pickle loading, imports or database calls."""
from decimal import Decimal
import hashlib,json,struct
from pathlib import Path
packet=Path('/tmp/oba-utility-original-query-corrected2-precall-20261218')
base=Path('/tmp/oba-utility-original-query-corrected2-first-20261218')
cases=json.loads((packet/'inputs/hand-worksheet.json').read_bytes())['examples']
bindings=json.loads((packet/'inputs/render-bindings.json').read_bytes())
assert len(cases)==len(bindings)==24
assert hashlib.sha256((packet/'inputs/hand-worksheet.json').read_bytes()).hexdigest()=='a33f6324135d9f2396a2c848081e5c337546e9b68b2ad736e17a984acc2fa816'
terminal=json.loads((base/'terminal.json').read_bytes())
assert terminal=={'pass':True,'firstFailure':None,'stopExit':0,'serverPidFileAbsent':True,'zeroDrift':True}
assert (base/'original24.stderr').read_bytes()==b''
assert json.loads((base/'actual/complete.json').read_bytes())['cases']==24
meta=json.loads((base/'actual/server-metadata.json').read_bytes())
assert meta['row'][1]=='17.12 (Homebrew)' and meta['row'][2:6]==['UTF8','C','C','UTC'] and meta['row'][7]==170012
before=json.loads((base/'before-custody.json').read_bytes());after=json.loads((base/'after-custody.json').read_bytes())
assert before['actual']==after['actual'] and before['zeroDrift'] and after['zeroDrift']
progress=[json.loads(line) for line in (base/'actual/progress.jsonl').read_bytes().splitlines()]
assert len(progress)==24
cells=0;decimal_cells=0;float_cells=0;null_cells=0
for i,(case,binding) in enumerate(zip(cases,bindings,strict=True)):
    path=base/'actual'/f'{i:02}'
    assert json.loads((path/'input.json').read_bytes())==case
    assert json.loads((path/'binding.json').read_bytes())==binding
    assert json.loads((path/'comparison.json').read_bytes())=={'pass':True}
    assert (path/'raw-fetched.pickle').is_file() and (path/'raw-fetched.pickle').stat().st_size>0
    values=json.loads((path/'renderer-values.json').read_bytes())
    for key,expected in binding['sourceControls'].items():assert type(values[key]) in (int,float) and type(expected) in (int,float) and struct.pack('>d',float(values[key]))==struct.pack('>d',float(expected))
    actual=json.loads((path/'raw-fetched.json').read_bytes())
    expected=case['expectedSourceRows'];columns=actual['columns'];names=[c['name'] for c in columns]
    assert names==list(expected[0]) and len(actual['rows'])==len(expected)
    for col in columns:assert col['oid']==case['expectedSourceColumnTypes'][col['name']]['oid']
    for row,wanted in zip(actual['rows'],expected,strict=True):
        assert len(row)==len(names)
        for name,cell in zip(names,row,strict=True):
            cells+=1;value=wanted[name]
            if cell['kind']=='decimal':
                decimal_cells+=1
                assert type(value) is str and cell['text']==value
                d=Decimal(value).as_tuple()
                assert cell['tuple']==[d.sign,list(d.digits),d.exponent] and d.exponent==-1
            elif cell['kind']=='float8':
                float_cells+=1
                assert type(value) is float and cell['bits']==struct.pack('>d',value).hex()
            elif cell['kind']=='NoneType':
                null_cells+=1
                assert value is None and cell['value'] is None
            else:assert cell['kind']==type(value).__name__ and type(cell['value']) is type(value) and cell['value']==value
    assert progress[i]=={'number':i,'rule':binding['rule'],'id':binding['id'],'pass':True}
    assert (path/'rendered.sql').stat().st_size>0
for name in ('version','initdb','start','original24','stop'):
    assert json.loads((base/(name+'.json')).read_bytes())['exit']==0
receipt={'scope':'Independent saved-only whole original utility row/type comparison; no query replay or pickle loads','originalQueryCases':24,'typedCells':cells,'decimalCellsScaleOne':decimal_cells,'exactFloat8Cells':float_cells,'nullCells':null_cells,'allColumnOidsMatch':True,'rendererControlsMatch':True,'runtimeAndInputBeforeAfterIdentical':True,'ownedPostgresStopped':True,'nativeCandidateQualification':False,'priorSetupFailuresRetained':2}
with Path('/tmp/oba-utility-original-query-parent-saved-review-20261218/receipt.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(receipt))
