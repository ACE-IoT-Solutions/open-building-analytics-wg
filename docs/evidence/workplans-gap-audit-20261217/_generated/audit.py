import json,re,hashlib,subprocess,collections
from pathlib import Path
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');O=Path(__file__).parent;REF='0975494e28a29cfecef99f95ec4f44fc474479b8';pins={}
def raw(p):
 b=subprocess.check_output(['git','-C',str(R),'show',REF+':'+p]);pins[p]={'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)};return b
names=['00-foundation','01-rule-spec-and-conformance','02-rule-catalog','03-learning-portal','04-python-rust-sql','05-r-axon-cdl'];fs=[]
for name in names:
 p='docs/plans/'+name+'.md';lines=raw(p).decode().splitlines();old=raw('docs/evidence/plan-verification-20261215/'+name+'.md').decode();states=dict(re.findall(r'^\| ([A-Z]+\d+\.\d+) \| ([^|]+) \|',old,re.M))
 for i,line in enumerate(lines):
  m=re.match(r'^#{2,3} ([A-Z]+\d+) —',line)
  if m:section=m[1];n=0
  if re.match(r'^- \[[ x]\] ',line):
   n+=1;fid=f'{section}.{n}';text=[line[6:]];j=i+1
   while j<len(lines)and lines[j].startswith('      '):text.append(lines[j].strip());j+=1
   fs.append(dict(id=fid,plan=p,line=i+1,text=' '.join(text),historicalState=states[fid].strip(),gapRefs=[]))
assert len(fs)==len({f['id']for f in fs})==257
idx={f['id']:f for f in fs};gs=json.loads((O/'gap-definitions.json').read_text())
for g in gs:
 g['planRefs']=[dict(feature=f,path=idx[f]['plan'],line=idx[f]['line'])for f in g['features']]
 for f in g['features']:idx[f]['gapRefs'].append(g['id'])
 for p in g['evidence']:
  if Path(p).is_absolute():
   b=Path(p).read_bytes();pins[p]={'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'externalSavedReceipt':True}
  elif (R/p).is_file():raw(p)
paths=subprocess.check_output(['git','-C',str(R),'ls-tree','-r','--name-only',REF],text=True).splitlines()
cs=[json.loads(raw(p))for p in paths if p.startswith('rules/')and p.endswith('/card.yaml')];assert len(cs)==121
up={Path(p).stem for p in paths if p.startswith('rules/openfdd/_generated/')and p.endswith('.json')and Path(p).name!='roles.json'}
present={c['id'].split('.',1)[1]for c in cs if c['family']=='openfdd'};present={'fc13-sat-high'if i=='fc13'else i for i in present}
assert len(up)==89 and len(present)==38 and present<=up
reports={}
for p in paths:
 if p.startswith(('conformance/results/','conformance/profile-results/'))and p.endswith('.json'):
  x=json.loads(raw(p));rs=x.get('results',[]);reports[p]=dict(rows=len(rs),allPassed=all(r.get('pass')is True for r in rs),recordedDigest=x.get('corpusDigest'),freshness='not recomputed; jointfreeze refresh pending')
meta=dict(sourceRef=REF,featureCounts=dict(collections.Counter(f['plan'][11:13]for f in fs)),cards=121,families=dict(collections.Counter(c['family']for c in cs)),reviewStates=dict(collections.Counter(c['status']for c in cs)),declaredNativeNotNewVerification={l:sum(c['implementations'][l]['status']in('implemented','verified')for c in cs)for l in ['python','rust','r','sql','axon','cdl']},missingOpenFDDSourceIDs=sorted(up-present),reports=reports)
for name,v in [('features257.json',fs),('gaps.json',gs),('metadata.json',meta),('consulted-pins.json',pins)]: (O/name).write_text(json.dumps(v,indent=2)+'\n')
print(json.dumps(dict(features=len(fs),gaps=len(gs),missingOpenFDD=len(up-present),consultedPins=len(pins))))
