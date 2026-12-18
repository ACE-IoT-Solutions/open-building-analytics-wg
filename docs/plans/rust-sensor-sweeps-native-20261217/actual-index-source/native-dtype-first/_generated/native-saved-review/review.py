"""Independent saved Result/body/bit review; no native, Source or SDK calls."""
import hashlib,json,math,struct
from pathlib import Path
base=Path('/tmp/oba-sensor-numeric-diff-native-tests-precall-20261218')
root=Path('/tmp/oba-oa1-contract-draft-20261216')
control=root/'packages/rust/crates/oba-rules/src/sensor_sweeps_candidate/data/numeric-diff-stage-controls.json'
assert hashlib.sha256(control.read_bytes()).hexdigest()=='1e0e1ab662a790dffb84fc02fd808203108464f7fae75e7781e83930a24d76a6'
cases=json.loads(control.read_bytes())['cases']
plan=json.loads((base/'launch-before.json').read_bytes())
for name,pin in plan['pins'].items():assert hashlib.sha256((base/name).read_bytes()).hexdigest()==pin

def raw(step):
    p=base/'first'/step
    assert json.loads((p/'exit.json').read_bytes())=={'exitCode':0}
    assert all(json.loads((p/'before-custody.json').read_bytes()).values())
    assert all(json.loads((p/'post-custody.json').read_bytes()).values())
    assert (p/'stderr').read_bytes()==b''
    lines=(p/'stdout').read_text().splitlines()
    assert any('test result: ok. 1 passed; 0 failed;' in line for line in lines)
    return [json.loads(line.split('\t',1)[1]) for line in lines if line.startswith('OBA_SENSOR_NUMERIC_DIFF_ACTUAL\t')]

def number(cell):
    variant=cell['variant']
    if variant=='Missing':return None
    if variant=='Integer':return float(cell['decimal'])
    if variant=='Float32':return float(struct.unpack('>f',bytes.fromhex(cell['bits']))[0])
    if variant=='Float64':return struct.unpack('>d',bytes.fromhex(cell['bits']))[0]
    raise AssertionError(variant)

def projection(cells):
    result=[]
    for c in cells:
        v=c['variant']
        if v=='Missing':result.append({'kind':'NaN'})
        elif v=='Boolean':result.append({'kind':'bool','value':c['value']})
        elif v=='Integer':result.append({'kind':'int','value':c['decimal']})
        else:
            value=number(c)
            result.append({'kind':'NaN'} if math.isnan(value) else {'kind':'float','bits':c['bits']})
    return result

rows=raw('source-projections');assert len(rows)==len(cases)==23
for row,case in zip(rows,cases,strict=True):
    assert row['caseId']==case['id']
    result=row['result'];assert result['variant']=='Ok' and result['rows']==case['rows']
    dtype={'Object':'object','Float32':'float32','Float64':'float64'}[result['dtype']]
    assert {'dtype':dtype,'values':projection(result['differences'])}==case['expected']['diff']
    assert {'dtype':dtype,'values':projection(result['absolute'])}==case['expected']['abs']
    expected=[]
    for cell in result['absolute']:
        value=number(cell)
        expected.append({'variant':'None'} if value is None or math.isnan(value) else {'variant':'Some','bits':struct.pack('>d',value).hex()})
    assert result['absolute_jumps']=={'variant':'Ok','values':expected}
errors=raw('private-invariants')
expected=[('row-out-of-bounds','Position',1),('missing-selected-cell','SelectedMissing',0),('selected-NaN','SelectedNaN',0),('number-kind-mismatch','Storage',0),('out-of-width-storage','Storage',0),('extension-storage-needs-separate-owner','ExtensionStorageNeedsOwner',None)]
assert len(errors)==len(expected)==6
for row,(name,variant,index) in zip(errors,expected,strict=True):
    assert row['caseId']==name and row['result']['variant']=='Err'
    error={'variant':variant}
    if index is not None:error['row']=index
    assert row['result']['error']==error
assert [r['caseId'] for r in rows]==plan['steps'][0]['expectedIds']
assert [r['caseId'] for r in errors]==plan['steps'][1]['expectedIds']
assert json.loads((base/'first/complete.json').read_bytes())=={'steps':2,'nativeStageRecords':29,'scope':'23 stage cases +6 private invariants only'}
receipt={'scope':'Independent saved-only full native dtype stage Result/projection/derived jump review','stageCases':23,'sourceObservationBasisRetained':2,'privateInvariantErrors':6,'allRowsDtypesValuesBitsMatch':True,'derivedJumpsBitsMatch':True,'allBeforeAfterCustodyChecks':True,'scientificOrBinaryCalls':0,'fullSensorQualification':False}
with Path('/tmp/oba-sensor-numeric-diff-native-parent-saved-review-20261218/receipt.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(receipt))
