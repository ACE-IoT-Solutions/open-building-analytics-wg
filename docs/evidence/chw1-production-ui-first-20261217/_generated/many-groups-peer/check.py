"""Source/arithmetic only: no imports from implementation, no native execution."""
from pathlib import Path
from collections import defaultdict
from fractions import Fraction
from datetime import datetime
import json,hashlib
P=Path('/tmp/oba-chw-many-groups-hand-20261217');R=Path('/tmp/oba-oa1-contract-draft-20261216');O=Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();read=lambda p:json.loads(p.read_bytes())
f=read(P/'hand-freeze.json');base=R/'rules/openfdd/chw-1/native-vectors/healthy'
for name,pin in f['sourceFiles'].items():assert sha(base/name)==pin
for name,pin in f['files'].items():assert sha(P/name)==pin
r=read(P/'request.json');e=read(P/'expected.json');b=read(base/'request.json');be=read(base/'expected.json')
assert set(r)==set(b) and {k:r[k]for k in r if k not in ('bindings','rows')}=={k:b[k]for k in b if k not in ('bindings','rows')}
assert len(r['bindings'])==len(e['groups'])==403 and len(r['rows'])==2418
by=defaultdict(list)
for row in r['rows']:by[row['equipment_id']].append(row)
assert len(by)==403
for i,(binding,expected) in enumerate(zip(r['bindings'],e['groups'])):
 key=f'GROUP-{i:04d}';hw=f'synthetic-qualified-water-loop-paging-{i:04d}'
 assert binding['sourceEquipmentId']==key and binding['hardwareRef']==hw
 assert binding['roles']==b['bindings'][0]['roles']
 q=binding['physicalQualification'];bq=b['bindings'][0]['physicalQualification']
 assert q.keys()==bq.keys() and {k:v for k,v in q.items()if k not in ('siteRef','analysisBoundaryRef')}=={k:v for k,v in bq.items()if k not in ('siteRef','analysisBoundaryRef')}
 assert q['siteRef']=='independent-synthetic-paging-hand' and q['analysisBoundaryRef']==f'explicit-independent-loop-{i:04d}'
 rows=by[key];assert len(rows)==6
 for row,original in zip(rows,b['rows']):assert row=={**original,'equipment_id':key}
 times=[datetime.fromisoformat(row['timestamp_utc'])for row in rows];assert len(set(times))==6
 holds=[Fraction((y-x).total_seconds())for x,y in zip(times,times[1:])]+[Fraction(0)]
 assert holds==[300]*5+[0] and sum(holds)==1500 and Fraction(1500,3600)==Fraction(5,12)
 original=be['groups'][0];assert expected=={**original,'equipmentId':hw,'sourceEquipmentId':key,'aggregate':{**original['aggregate'],'equipment_id':key}}
 assert all(row['return_chilled_water_temperature']-row['supply_chilled_water_temperature']==4 and row['pump_operating_status']==1 and row['operating_status']==1 for row in rows)
assert [x['equipment_id']for x in r['rows']]==[f'GROUP-{i:04d}'for _ in range(6)for i in range(402,-1,-1)]
assert [g['sourceEquipmentId']for g in e['groups']]==sorted(by)
assert [len(e['groups'][n:n+200])for n in range(0,403,200)]==[200,200,3]
result={'result':'CLEAR','scope':'independent source/arithmetic only before native execution','groups':403,'observations':2418,'perGroupRows':6,'perGroupHeldSeconds':1500,'coveredAndActiveHoursRational':'5/12','faultSeconds':0,'pages':[200,200,3],'sourceFilesVerified':3,'literalDecimalStringsCopiedFromOriginalPinnedExpected':True,'requestSha256':sha(P/'request.json'),'expectedSha256':sha(P/'expected.json'),'nativeExecution':False}
(O/'receipt.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
