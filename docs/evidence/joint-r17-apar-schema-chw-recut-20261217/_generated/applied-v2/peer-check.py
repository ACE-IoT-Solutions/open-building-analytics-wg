import copy,hashlib,json,subprocess
from pathlib import Path
repo='/tmp/oba-apar-r-native-20261216'
base='docs/evidence/joint-r17-apar-schema-chw-recut-20261217/_generated/'
def git(path):return subprocess.check_output(['git','show','HEAD:'+path],cwd=repo)
def sha(body):return hashlib.sha256(body).hexdigest()
def encode(value):return (json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
plan=json.loads(git(base+'draft-plan.json'))
oldindexbody=git(base+'registered-v1/authority-index.json');oldcontractbody=git(base+'registered-v1/contract.json')
assert sha(oldindexbody)=='d216c41bcf164af4676aa23f8000c00359ddc88ba86c8393ed75778d95621ed4'
assert sha(oldcontractbody)==plan['oldContractSha256']
oldindex=json.loads(oldindexbody);newindex=copy.deepcopy(oldindex);names=[r['path'] for r in oldindex['files']];assert len(names)==len(set(names))==933
changes={r['path']:r for r in plan['changedAuthority']};assert set(changes)=={'spec/rule-card.schema.json','rules/openfdd/chw-1/notes.md'}
for row in newindex['files']:
 if row['path'] in changes:
  assert row['sha256']==changes[row['path']]['before'];row['sha256']=changes[row['path']]['after']
indexbody=encode(newindex);assert sha(indexbody)==plan['newAuthoritySha256']
oldcontract=json.loads(oldcontractbody);contract=copy.deepcopy(oldcontract);contract['authorityIndexSha256']=sha(indexbody);contract['authorityContractVersion']='oba-chw1-registered-authority-v2';contractbody=encode(contract);assert sha(contractbody)==plan['newContractSha256']
# Hash the exact committed source bodies, without importing recut or native evaluators.
data=subprocess.check_output(['git','cat-file','--batch'],input=''.join('HEAD:'+n+'\n' for n in names).encode(),cwd=repo);offset=0
for row in oldindex['files']:
 end=data.index(b'\n',offset);header=data[offset:end].split();assert header[1]==b'blob',row['path'];size=int(header[2]);offset=end+1;body=data[offset:offset+size];offset+=size+1;assert sha(body)==row['sha256'],row['path']
assert len(plan['postimages'])==10
for path,row in plan['postimages'].items():
 before=git(path);assert sha(before)==row['before'],path
 if path.endswith('/contract.json'):after=contractbody
 elif path.endswith('/authority-index.json'):after=indexbody
 else:
  assert before.count(plan['oldContractSha256'].encode())==1,path
  after=before.replace(plan['oldContractSha256'].encode(),plan['newContractSha256'].encode(),1)
 assert sha(after)==row['after'],path
result={'scope':'independent source/saved-ledger projection only; no writer, preparation, metadata validator, evaluator or package execution','source':subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip(),'all933CommittedPreimagesExact':True,'changedAuthority':list(changes),'unchangedAuthorityMembers':931,'newAuthoritySha256':sha(indexbody),'newContractSha256':sha(contractbody),'tenOutputsExact':True,'sixCodeChanges':'one exact contract hash token each; no arithmetic/expression changes','metadataReady':'Canonical schema/notes still old; explicit review/apply and fresh default-artifact preaccess still required'}
Path('/tmp/oba-joint-recut-independent-source-review-20261217/receipt.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
