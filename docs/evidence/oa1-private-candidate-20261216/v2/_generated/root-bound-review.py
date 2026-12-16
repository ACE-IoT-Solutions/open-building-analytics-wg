import csv,hashlib,io,json,struct,subprocess,tarfile
from pathlib import Path
root=Path('/tmp/oba-oa1-contract-draft-20261216');e=root/'docs/evidence';hand=e/'oa1-hand-authority-20261216/_generated';draft=e/'oa1-canonical-contract-draft-20261216/_generated';archive=e/'oa1-postgresql-oracle-20261216/_generated/first-probe.tar.gz'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert archive.read_bytes()==subprocess.check_output(['git','-C',str(root),'show','28058e73:'+str(archive.relative_to(root))])
roles=('mixed_air_temperature','return_air_temperature','outdoor_air_intake_temperature','outdoor_air_intake_minimum','supply_fan_operating_status','supply_fan_command','operating_status')
fields=('equipment_id','fault_hours','covered_hours','active_hours','fault_pct')
corpus=json.loads((draft/'corpus-index.json').read_text())['sourceCases'];bound=json.loads((draft/'all-bound-index.json').read_text())['cases'];raws={};groups={};count=0
with tarfile.open(archive) as t:
 for c in corpus:
  data=t.extractfile(c['archiveMember']).read();assert sha(data)==c['originalCsvSha256'];rows=[]
  for record in csv.DictReader(io.StringIO(data.decode())):
   assert tuple(record)==fields
   rows.append({k:(None if k!='equipment_id' and record[k]=='\\N' else record[k]) for k in fields})
  assert json.loads((draft/'source-decimal-oracles'/c['sourceCaseId']/'decimal-expected.json').read_text())=={'columns':list(fields),'rows':rows}
  raws[c['sourceCaseId']]=rows
 for b in bound:
  sid,equipment=b['sourceCaseId'],b['equipmentId'];p=hand/sid/'request.json';data=p.read_bytes();assert sha(data)==b['sourceHandRequestSha256']
  assert data==subprocess.check_output(['git','-C',str(root),'show','5e5f112f:'+str(p.relative_to(root))])
  source=json.loads(data);selected=[r for r in source['rows'] if r['equipment_id']==equipment];folder=draft/'all-bound'/b['id'];request=json.loads((folder/'request.json').read_text());expected=json.loads((folder/'expected.json').read_text())
  assert request['profileId']=='openfdd-minimum-oa-postgres-16b34032-v1' and request['ruleId']=='openfdd.oa-1'
  assert request['binding']['equipmentId']==equipment and request['binding']['physicalQualification']['fixtureOrSite']=='synthetic-hand-fixture'
  assert request['timestampUtc']==[r['timestamp_utc'] for r in selected]
  assert set(request['columns'])==set(roles)
  for role in roles:
   assert request['binding']['roles'][role]['column']==role
   assert len(request['columns'][role])==len(selected)
   for actual,r in zip(request['columns'][role],selected):
    original=r[role]
    assert (actual is None and original is None) or (type(actual) in (int,float) and type(original) in(int,float) and struct.pack('>d',float(actual))==struct.pack('>d',float(original)))
  assert request['parameterization']=={'adapter':'source-tuner-v1','pollSeconds':source['pollSeconds'],'overrides':source['params']}
  row=next((r for r in raws[sid] if r['equipment_id']==equipment),None)
  assert expected=={'profileId':request['profileId'],'equipmentId':equipment,'aggregate':row}
  groups.setdefault(sid,[]).append(equipment);count+=1
assert len(corpus)==74 and count==75 and len(groups)==74
out=Path('/tmp/oba-oa1-root-bound-review-20261216');out.mkdir(exist_ok=False)
receipt={'sourceCommit':subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip(),'originalArchiveSha256':sha(archive.read_bytes()),'originalArchiveGitBytes':'28058e73','handRequestGitBytes':'5e5f112f','sourceCSVs':74,'boundRequestsAndExactExpectedEnvelopes':75,'sourceNumericCellsBinary64IncludingSignedZero':True,'SQLNullMarkerOnlyNumericFields':True,'candidateOrOracleExecutions':0,'sourceMutations':0}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(receipt)
