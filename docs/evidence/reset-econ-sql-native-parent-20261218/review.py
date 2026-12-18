"""Independent saved-only whole-body review. No drivers, SDK imports or database calls."""
from pathlib import Path
import hashlib
import json
import math
import struct

base=Path('/tmp/oba-sql-reset-econ-native-first-20261218')
packet=Path('/tmp/oba-sql-reset-econ-source-inventory-20261218/freeze1')
out=Path('/tmp/oba-sql-eight-native-parent-saved-review-20261218')
class Number:
    def __init__(self,text,integer):self.text=text;self.integer=integer

def load(raw):
    def reject(s): raise ValueError(s)
    return json.loads(raw,parse_int=lambda s:Number(s,True),parse_float=lambda s:Number(s,False),parse_constant=reject)

nodes=0
numbers=0
def same(a,e,reset,path=''):
    global nodes,numbers
    nodes+=1
    if type(e) is Number:
        numbers+=1
        assert type(a) is Number,path
        af,ef=float(a.text),float(e.text)
        assert math.isfinite(af) and math.isfinite(ef),path
        assert struct.pack('>d',af)==struct.pack('>d',ef),path
        if reset and path.rsplit('/',1)[-1] in ('raw_fault','proof_active','gap_after','confirmed'):
            assert a.integer,path
    elif type(e) is dict:
        assert type(a) is dict and a.keys()==e.keys(),path
        for key in e: same(a[key],e[key],reset,path+'/'+key)
    elif type(e) is list:
        assert type(a) is list and len(a)==len(e),path
        if reset and path=='/source_summary':
            def keyed(rows):
                d={r['equipment_id']:r for r in rows}
                assert len(d)==len(rows) and all(type(k) is str for k in d)
                return d
            same(keyed(a),keyed(e),reset,path)
        else:
            for i,(av,ev) in enumerate(zip(a,e,strict=True)):same(av,ev,reset,path+'/'+str(i))
    else: assert type(a) is type(e) and a==e,path

def body(raw,expected,rule):
    a,e=load(raw),load(expected)
    reset=rule in ('openfdd.reset-1','openfdd.trim-1')
    if not reset and 'error' in e:
        assert type(a) is dict and set(a)=={'error'} and type(a['error']) is dict
        assert set(e)<= {'error','profileId'}
        assert all(k in a['error'] for k in e['error'])
        same({k:a['error'][k] for k in e['error']},e['error'],False)
    else:same(a,e,reset)

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
assert json.loads((base/'complete.json').read_bytes())['originalPerBackend']==425
manifest=json.loads((packet/'inputs/original425/manifest.json').read_bytes())
assert len(manifest['cases'])==425
transport=json.loads((packet/'inputs/reset-transport14.json').read_bytes())
assert len(transport)==14
checked=[]
for backend in ('postgres','duckdb'):
    dest=base/(backend+'-original425')
    complete=json.loads((dest/'complete.json').read_bytes())
    assert complete['originalCases']==425
    assert complete['inputManifestSha256']==sha(packet/'inputs/original425/manifest.json')
    seen=set()
    for r in manifest['cases']:
        identity=(r['ruleId'],r['caseId'])
        assert identity not in seen
        seen.add(identity)
        src=packet/'inputs/original425'/r['path'];actual=dest/r['path']
        assert sha(src/'request.json')==r['requestSha256']
        assert sha(src/'expected.json')==r['expectedSha256']
        assert json.loads((actual/'exit.json').read_bytes())=={'exitCode':0}
        assert sha(actual/'stdout')==json.loads((actual/'pass.json').read_bytes())['rawSha256']
        body((actual/'stdout').read_bytes(),(src/'expected.json').read_bytes(),r['ruleId'])
    for r in transport:
        actual=base/(backend+'-transport14')/r['name']
        assert json.loads((actual/'exit.json').read_bytes())=={'exitCode':0}
        assert (actual/'request.json').read_bytes()==r['line'].encode()
        body((actual/'stdout').read_bytes(),json.dumps(r['expected']).encode(),'openfdd.trim-1')
    scalar=base/(backend+'-scalars')
    for i in range(6):
        row=json.loads((scalar/('input-'+str(i)+'.json')).read_bytes())
        assert row['actualBits']==row['seedBits']
        if backend=='postgres':assert row['nativeHex']==row['seedBits']
    supplement=json.loads((packet/'inputs/HAND-PRIMITIVE-SUPPLEMENT.json').read_bytes())
    for r in supplement['numeric']:
        if 'coefficient' in r:
            row=json.loads((scalar/(r['id']+'.json')).read_bytes())
            assert row['expected']==r and row['actual']['value']==r['expectedText']
    for reached in (False,True):
        row=json.loads((scalar/('selected-'+str(reached)+'.json')).read_bytes())
        assert row['range_error'] is reached
    checked.append({'backend':backend,'originalBodies':len(seen),'transportBodies':14,'scalarControls':12})
for p in (base/'commands').glob('*-exit.json'):
    assert json.loads(p.read_bytes())['exitCode']==0,p
stop=json.loads((base/'owned-runtime-final.json').read_bytes())
assert stop['stopCode']==0 and not stop['postmasterPidExists']
a=json.loads((base/'dependencies-before-native.json').read_bytes())
b=json.loads((base/'dependencies-after-native.json').read_bytes())
assert a==b
receipt={'scope':'Independent saved-only whole native body and scalar review; no execution or replay','checked':checked,'comparisonNodes':nodes,'numericLeaves':numbers,'runtimeBeforeAfterIdentical':True,'ownedPostgresStopped':True,'canonicalAdmission':False}
with (out/'receipt.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(receipt))
