from copy import deepcopy
import hashlib,json,subprocess
from pathlib import Path
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');O=Path(__file__).parent
REF='48b5d6b56874c91c35309a6352b6a838323e4c7b'
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(d):return sha(json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode())
before=subprocess.check_output(['git','-C',str(R),'show',REF+':spec/rule-card.schema.json']);d=json.loads(before);assert (json.dumps(d,indent=2)+'\n').encode()==before
families={2:('economizerScreening',[f'econ-{n}'for n in range(1,7)]),3:('resetTrim',['reset-1','trim-1']),5:('scheduleRuntime',['sched-1','sched-247','sched-motor-offhrs','short-cycle'])};changed=[];branches=[]
for i,(pipe,ids)in families.items():
 props=d['allOf'][i]['then']['properties']['implementations']['properties'];old=deepcopy(props['r']);paths=[f'packages/r/R/{id}.R'for id in ids]
 assert old['properties']['status']=={'const':'not_implemented'}and old['properties']['path']=={'type':'null'}
 props['r']={'oneOf':[old,{'properties':{'status':{'const':'implemented'},'path':{'enum':paths},'expressible':{'const':True}}}]}
 changed.append(f'/allOf/{i}/then/properties/implementations/properties/r')
 for id,path in zip(ids,paths):
  branches.append({'properties':{'id':{'const':'openfdd.'+id},'family':{'const':'openfdd'},'pipeline':{'required':[pipe]},'implementations':{'properties':{'r':{'properties':{'path':{'const':path},'status':{'const':'implemented'},'expressible':{'const':True}}}}}}})
reserved=[b['properties']['implementations']['properties']['r']['properties']['path']['const']for b in branches]
reverse={'if':{'required':['implementations'],'properties':{'implementations':{'required':['r'],'properties':{'r':{'required':['path'],'properties':{'path':{'enum':reserved}}}}}}},'then':{'oneOf':branches}}
d['allOf'].append(reverse);after=(json.dumps(d,indent=2)+'\n').encode()
(O/'rule-card-before.json').write_bytes(before);(O/'rule-card-proposed.json').write_bytes(after)
receipt={'status':'SOURCE_ONLY_PROPOSAL_NOT_APPLIED','rootBaseline':REF,'beforeRawSha256':sha(before),'afterRawSha256':sha(after),'beforeCanonical':canonical(json.loads(before)),'afterCanonical':canonical(d),'changedRNodes':changed,'appendAllOfIndex':len(d['allOf'])-1,'reservedPaths':reserved,'mathOrExpectedChanges':False}
(O/'proposal.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
