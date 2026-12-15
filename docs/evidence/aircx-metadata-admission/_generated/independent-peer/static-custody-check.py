"""Static custody, identity, counts, and stored number/hex consistency; no FDD math."""
import collections,hashlib,json,struct
from pathlib import Path
root=Path('/tmp/oba-aircx-reviewed-hand-corpus-20261214')
own=Path('/tmp/oba-aircx-full-corpus-foundation-peer-20261215')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
master=root/'docs/evidence/aircx-final-pre-native-handoff/manifest.json'
assert sha(master)=='c28f5045144207f6e5e7e6473f4fba542f1cb67f1f91de06c8d1fe851a4eca48'
m=json.loads(master.read_text());pins=[]
for part in m['parts']:
 p=root/part['path'];assert sha(p)==part['sha256'];d=json.loads(p.read_text());files=d['files'];assert len(files)==part['fileCount']
 for item in files:assert sha(root/item['path'])==item['sha256'];pins.append(item['path'])
assert len(pins)==len(set(pins))==1330
index=json.loads((own/'verified-index.json').read_text());ids={v['id']for v in index};assert len(ids)==len(index)==454
hexcount=0
bits=lambda v:struct.pack('>d',float(v))
def check(v):
 global hexcount
 if isinstance(v,dict):
  if 'wireHex'in v:
   value=v.get('value',v.get('effectiveWireValue'));assert type(value)in(int,float);assert bits(value)==bits(float.fromhex(v['wireHex']));hexcount+=1
  for q in v.values():check(q)
 elif isinstance(v,list):
  for q in v:check(q)
for row in index:
 c=json.loads((root/row['casePath']).read_text());e=json.loads((root/row['expectedPath']).read_text());env=e['envelope'];count=sum(x['repeat']for x in c['input']['blocks']);assert env['inputCount']==count
 assert sum(x['repeat']for x in e['observationBlocks'])==count
 for name in ['profileId','conditionId','groupId','equipmentId']:assert env[name]==c['binding'][name]
 check(e)
ledger=root/'docs/evidence/aircx-hand-corpus/coverage-ledger';counts=collections.Counter();authorities=[]
for f in ['operational121.json','source30.json','clock23.json']:
 d=json.loads((ledger/f).read_text())['records'];assert len({v['id']for v in d})==len(d)
 for row in d:
  counts[row['status']]+=1;assert sha(root/row['sourcePath'])==row.get('sourceFileSha256',row.get('sourceSha256'));assert set(row['caseIds'])<=ids;authorities.append(row['authority']+':'+row['id'])
assert len(authorities)==len(set(authorities))==174
assert dict(counts)=={'retained_abstract':14,'whole_behavioral':132,'primitive_or_admission':26,'justified_abstract_only':2}
out={'scope':'Static inspection only; no detector or numerical evaluator','master':sha(master),'pinsVerified':len(pins),'uniqueWholeCases':len(ids),'headerIdentitiesAndInputRLECounts':454,'storedValueHexBitConsistency':hexcount,'ledgerRecords':174,'ledgerAllSourceHashesAndReferencedCaseIdsVerified':True,'ledgerStatusCounts':dict(counts)}
p=own/'static-custody-results.json';p.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
