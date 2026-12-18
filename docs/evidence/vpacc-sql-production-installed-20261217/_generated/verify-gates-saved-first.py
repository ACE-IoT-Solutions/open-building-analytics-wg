"""Closed saved-only metadata gate membership and exact owned code/pointer checks."""
import json
from pathlib import Path
B=Path(__file__).parent;POLICY='oba-vpacc-6964-corrected-60s-v1';ids=['vpacc.airflow','vpacc.zone-temperature','vpacc.reheat-differential'];profiles={'oba-vpacc-postgres-v1':'postgres','oba-vpacc-duckdb-v1':'duckdb'}
def lines(n):return [json.loads(x) for x in (B/'logs'/(n+'.stdout')).read_bytes().splitlines()]
def error(row,code,path):assert row['actual']=={'policyId':POLICY,'error':{'code':code,'path':path}}
a=lines('production-api-gates-first');expected={r+'@'+p for r in ids for p in profiles}|{'unknown-'+str(n) for n in range(4)}|{'profile-0','profile-1'};assert len(a)==12 and {r['id'] for r in a}==expected
for r in a:
 assert r['engineImported']is False
 if '@'in r['id']:assert r['kind']=='return' and r['actual']==profiles[r['id'].split('@')[1]]
 elif r['id'].startswith('unknown-'):error(r,'unknown_rule','/ruleId')
 else:error(r,'invalid_configuration','/profile')
a=lines('default-api-gates-first');assert len(a)==9 and {r['id'] for r in a}=={r+'-'+route for r in ids for route in ('typed','csv','json')}
for r in a:
 assert r['engineImported']is False and r['kind']=='not_implemented';rid=r['id'].rsplit('-',1)[0];assert r['actual']=={'exception':'NotImplementedError','message':'not_implemented: no native SQL kernel for '+rid}
for name,path in [('path','/card/implementations/sql'),('status',None),('notes','/card/source'),('extra','/card/source'),('policy','/card/pipeline'),('source','/card/source')]:
 a=lines('forgery-'+name+'-first');assert len(a)==1 and a[0]['id']=='forgery-'+name and a[0]['engineImported']is False
 if path:error(a[0],'invalid_configuration',path)
 else:assert a[0]['kind']=='not_implemented'
for n,rid in enumerate(ids):
 stem='default-cli-'+str(n)+'-first';assert json.loads((B/'commands'/(stem+'-exit.json')).read_bytes())['returncode']==3;assert (B/'logs'/(stem+'.stdout')).read_bytes()==b'';assert (B/'logs'/(stem+'.stderr')).read_text()=='not_implemented: no native SQL kernel for '+rid+'\n'
for n in range(2):
 stem='unknown-cli-'+str(n)+'-first';assert json.loads((B/'commands'/(stem+'-exit.json')).read_bytes())['returncode']==2;assert json.loads((B/'logs'/(stem+'.stdout')).read_bytes())=={'policyId':POLICY,'error':{'code':'unknown_rule','path':'/ruleId'}}
assert json.loads((B/'logs/profile-cli-first.stdout').read_bytes())=={'policyId':POLICY,'error':{'code':'invalid_configuration','path':'/profile'}}
for name in ('default','payload'):
 stem='bridge-reject-'+name+'-first';assert json.loads((B/'commands'/(stem+'-exit.json')).read_bytes())['returncode']==1
 if name=='default':assert b'VPACC installed source provenance differs' in (B/'logs'/(stem+'.stderr')).read_bytes()
 else:assert b'Installed VPACC artifact gate refused' in (B/'logs'/(stem+'.stderr')).read_bytes()
with (B/'gates-saved-verification-first.json').open('x') as f:json.dump(dict(passed=True,apiMetadataObservations=27,directBridgeArtifactRejections=2,literalCLIRoutes=6,noCandidateCalls=True,limits='Literal CLI observations establish expected preaccess output with nonexistent files; engine-absence assertion is observed in API actor, not claimed instrumented in separate CLI child.'),f,indent=2)
print('SAVED GATES PASS 27+2+6')
