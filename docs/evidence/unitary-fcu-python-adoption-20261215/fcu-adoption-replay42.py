import copy,hashlib,json,subprocess,sys
from pathlib import Path
import open_building_analytics
from open_building_analytics.unitary_fcu import evaluate_request
from open_building_analytics.unitary_fcu.public import IDS,IMPLEMENTATION
base=Path('/tmp/oba-fcu-first-full-replay-20261215')
package=Path(open_building_analytics.__file__).parent
changes=[]
for p in package.joinpath('data').rglob('card.yaml'):
 c=json.loads(p.read_text())
 if c['id'] not in IDS:continue
 original=copy.deepcopy(c)
 c['implementations']['python']['status']='implemented'
 c['implementations']['python']['path']=IMPLEMENTATION
 p.write_text(json.dumps(c))
 check=copy.deepcopy(c)
 check['implementations']['python']=original['implementations']['python']
 assert check==original
 changes.append(c['id'])
assert sorted(changes)==list(IDS)
records=json.loads((base/'records.json').read_text())
results=[]; groups={}
for r in records:
 request=(base/r['request']).read_bytes(); expected=(base/r['expected']).read_bytes()
 assert hashlib.sha256(request).hexdigest()==r['requestSha256']
 assert hashlib.sha256(expected).hexdigest()==r['expectedSha256']
 answer=evaluate_request(r['ruleId'],request.decode())
 results.append({'id':r['id'],'apiEqual':answer==json.loads(expected)})
 groups.setdefault(r['ruleId'],[]).append((request.decode(),json.loads(expected),r['id']))
for rule,values in groups.items():
 p=subprocess.run([sys.executable,'-m','open_building_analytics.unitary_fcu',rule],input='\n'.join(v[0].strip() for v in values)+'\n',capture_output=True,text=True,check=True)
 answers=[json.loads(x) for x in p.stdout.splitlines()]
 assert len(answers)==len(values)
 for a,v in zip(answers,values):
  next(r for r in results if r['id']==v[2])['cliEqual']=a==v[1]
Path('/tmp/fcu-adoption-replay42-results.json').write_text(json.dumps({'overlay':'installed wheel physical five-card python status/path only','records':results},indent=2)+'\n')
print('API',sum(r['apiEqual'] for r in results),'CLI',sum(r['cliEqual'] for r in results),'total',len(results))
