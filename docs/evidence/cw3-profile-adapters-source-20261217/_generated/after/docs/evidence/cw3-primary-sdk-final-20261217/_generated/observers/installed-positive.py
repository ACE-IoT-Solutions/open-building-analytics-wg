import hashlib,json,struct,sys
from pathlib import Path
import open_building_analytics.condenser_water as api
base=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir()
module=Path(api.__file__).resolve().parent
assert 'site-packages' in str(module)
contract=json.loads((module/'source/_generated/contract.json').read_bytes())
manifest=json.loads((module/'bundle'/contract['qualifiedMembership']['path']).read_bytes())

def compare(a,e,path=''):
    assert type(a) is type(e),(path,type(a),type(e))
    if isinstance(e,float):assert struct.pack('>d',a)==struct.pack('>d',e),path
    elif isinstance(e,dict):
        assert a.keys()==e.keys(),path
        for k,v in e.items():compare(a[k],v,path+'/'+k)
    elif isinstance(e,list):
        assert len(a)==len(e),path
        for i,(x,y) in enumerate(zip(a,e,strict=True)):compare(x,y,path+'/'+str(i))
    else:assert a==e,(path,a,e)
for case in manifest['cases']:
    request=(module/'bundle'/case['request']['path']).read_bytes()
    expected=(module/'bundle'/case['expected']['path']).read_bytes()
    assert hashlib.sha256(request).hexdigest()==case['request']['sha256']
    actual=api.evaluate_exact(case['ruleId'],request)
    folder=out/case['caseId'];folder.mkdir()
    (folder/'request.json').write_bytes(request)
    (folder/'expected.json').write_bytes(expected)
    (folder/'actual.json').write_text(json.dumps(actual,indent=2,allow_nan=False)+'\n')
    compare(actual,json.loads(expected))
(out/'receipt.json').write_text(json.dumps(dict(module=str(module),python=sys.version,cases=len(manifest['cases']),scope='installed default public evaluate_exact; complete bodies exact primitive types/binary64'),indent=2)+'\n')
print('PASS',len(manifest['cases']))
