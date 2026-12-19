"""Data/source integrity and complete-envelope shape only; zero source math calls."""
from pathlib import Path
import ast
from fractions import Fraction
import hashlib
import json
import os
import subprocess

ROOT=Path(__file__).parent
sha=lambda b:hashlib.sha256(b).hexdigest()
original=json.loads((ROOT/'hand28.json').read_bytes())
assert sha((ROOT/'hand28.json').read_bytes())=='6d5e1d07de90eb5e076947d400d33f6b309e68bc7a6742313758fa597613a169'
PKEYS={'rule_id','equipment_id','site_id','building_id','equipment_type','status','applicable','missing_roles','fault_hours','fault_pct','sample_count','fault_sample_count','metrics','evidence','notes','params_fingerprint'}
full=ROOT/'full-hand28-corrected1'
for r in original['records']:
 p=json.loads((full/r['id']/'pandas-expected.json').read_bytes())
 s=json.loads((full/r['id']/'sql-expected.json').read_bytes())
 row=p['results'][0];actual=row['result'];owned=r['expectedOwnedScience']
 assert set(actual)==PKEYS
 assert row['raw']==owned['pandasPublishedRaw'] and row['confirmed']==owned['pandasPublishedConfirmed']
 assert actual['status']==owned['pandasStatus'] and actual['fault_sample_count']==owned['pandasFaultSampleCount']
 assert actual['fault_pct']==owned['pandasGenericFaultPct']
 assert abs(actual['fault_hours']-float(Fraction(owned['faultHoursExactRational'])))<=1e-12
 assert abs(s['rows'][0]['fault_hours']-float(Fraction(owned['faultHoursExactRational'])))<=1e-12
 assert abs(s['rows'][0]['covered_hours']-float(Fraction(owned['sqlCoveredHoursExactRational'])))<=1e-12
first=json.loads((ROOT/'full-hand28/MANIFEST.json').read_bytes())
corrected=json.loads((full/'MANIFEST.json').read_bytes())
assert len(first['files'])==len(corrected['files'])==112
for a,b in zip(first['files'],corrected['files']):
 assert a['path']==b['path']
 old=json.loads((ROOT/'full-hand28'/a['path']).read_bytes());new=json.loads((full/b['path']).read_bytes())
 if a['path'].endswith('pandas-request.json'):
  new['frames'][0]['columns']['run-proof']=new['frames'][0]['columns'].pop('operating_status')
 elif a['path'].endswith('pandas-expected.json'):
  metrics=new['results'][0]['result']['metrics']
  if 'run_proof_source'in metrics:metrics['run_proof_source']='run-proof'
 assert new==old

folders=['full-hand28-corrected1','domain-hand-first','domain-hand-two-role-first','domain-hand-carriers-first']
files=[];pcount=scount=wire_errors=0
for folder in folders:
 d=json.loads((ROOT/folder/'MANIFEST.json').read_bytes())
 for r in d['files']:
  path=ROOT/folder/r['path'];raw=path.read_bytes()
  assert len(raw)==r['bytes'] and sha(raw)==r['sha256']
  value=json.loads(raw)
  files.append(dict(path=path.relative_to(ROOT).as_posix(),bytes=len(raw),sha256=sha(raw)))
  if path.name=='pandas-request.json':pcount+=1
  if path.name=='sql-request.json':scount+=1
  if path.name=='sql-expected.json'and'error'in value:wire_errors+=1
assert pcount==scount==44 and wire_errors==2
(ROOT/'combined-hand-MANIFEST.json').write_text(json.dumps(dict(status='UNEXECUTED_FULL_HAND_PROPOSAL',files=files,pandasRequests=pcount,sqlRequests=scount,sqlWireOnlyGuards=wire_errors,sourceOrNativeCalls=0),indent=2)+'\n')

# A new final source manifest supplements (does not rewrite) initial static receipt.
source=ROOT/'reference-source-closure'
paths=sorted(p.relative_to(source).as_posix()for p in source.rglob('*')if p.is_file()or p.is_symlink())
env=dict(os.environ,GIT_NO_LAZY_FETCH='1',GIT_TERMINAL_PROMPT='0')
r=subprocess.run(['git','-C','/tmp/oba-openfdd-source','ls-tree','-r','16b34032255f76fc4ff527c094c1b63f6f7085bd','--',*paths],env=env,capture_output=True)
assert r.returncode==0,r.stderr
modes={line.split('\t')[1]:line.split()[0]for line in r.stdout.decode().splitlines()}
objects={line.split('\t')[1]:line.split()[2]for line in r.stdout.decode().splitlines()}
assert set(paths)==set(modes)
members={}
for path in paths:
 p=source/path
 if modes[path]=='120000':
  assert p.is_symlink()and p.resolve().is_relative_to(source.resolve())
  raw=p.readlink().as_posix().encode();record=dict(mode=modes[path],target=raw.decode())
 else:
  assert not p.is_symlink();raw=p.read_bytes();record=dict(mode=modes[path])
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==objects[path]
 record.update(bytes=len(raw),sha256=sha(raw),gitBlob=objects[path]);members[path]=record
(ROOT/'reference-source-final-MANIFEST.json').write_text(json.dumps(dict(source='16b34032255f76fc4ff527c094c1b63f6f7085bd',members=members,scope='static source/resource object closure only; no actual import claim'),indent=2)+'\n')
actors=[]
for p in (ROOT/'actors').glob('*.py'):
 raw=p.read_bytes();ast.parse(raw,filename=str(p));actors.append(dict(path=p.name,sha256=sha(raw),bytes=len(raw),lines=len(raw.splitlines())))
assert all(r['lines']<500 for r in actors)
receipt=dict(scope='Independent local metadata integrity checks, not independent scientific peer/oracle evidence',original28Preserved=True,fullHandPairs=44,sqlWireOnlyGuards=2,completeOriginalResultKeys=17,sourceFiles=len(members),sourceBytes=sum(r['bytes']for r in members.values()),sourceInternalSymlinks=sum(r['mode']=='120000'for r in members.values()),sourceGitObjectsExact=True,actorASTs=actors,sourceImports=0,candidateImports=0,oracleCalls=0,builds=0,limitations=['Full hand assumptions require independent review','No actual import/dependency/native binary closure executed yet','Additional domain witnesses remain before broad native acceptance'])
(ROOT/'full-proposal-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
