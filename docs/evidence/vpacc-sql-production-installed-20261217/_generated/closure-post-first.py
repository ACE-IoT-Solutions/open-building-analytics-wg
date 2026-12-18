"""Post source/artifact/runtime read-only custody and portable source selection."""
import hashlib,json
from pathlib import Path
B=Path(__file__).parent;R=B/'root-source'
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,x):
 with p.open('x') as f:json.dump(x,f,indent=2);f.write('\n')
source=json.loads((B/'root-source-before.json').read_bytes());replaced=[]
for r in source['members']:
 p=R/r['path']
 if r['path'] in ('conformance/results/sql-duckdb.json','conformance/results/sql-postgres.json'):
  p=B/'copied-historical-reports'/p.name;replaced.append(r['path'])
 raw=p.read_bytes();assert len(raw)==r['bytes'] and sha(raw)==r['sha256'],r['path']
runtime=json.loads((B/'runtime-before-native.json').read_bytes())
for r in runtime['files'].values():
 b=Path(r['path']).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256']
for r in json.loads((B/'postgres-binaries-before.json').read_bytes()).values():assert sha(Path(r['path']).read_bytes())==r['sha256']
assert json.loads((B/'commands/pg-stop-first-exit.json').read_bytes())['returncode']==0
for phase in ('production','default'):
 receipt=json.loads((B/(phase+'-artifact-receipt.json')).read_bytes());site=B/(phase+'-env/lib/python3.13/site-packages')
 for name,h in receipt['payload'].items():assert sha((site/name).read_bytes())==h
 for name in ('wheel','sdist'):assert sha(Path(receipt[name]['path']).read_bytes())==receipt[name]['sha256']
receipt=json.loads((B/'extracted-artifact-receipt.json').read_bytes());site=B/'extracted-env/lib/python3.13/site-packages'
for name,h in receipt['payload'].items():assert sha((site/name).read_bytes())==h
assert sha(Path(receipt['wheelPath']).read_bytes())==receipt['wheelSha256']
digest=json.loads((B/'actual-digest-inputs-first.json').read_bytes())
for engine in ('duckdb','postgres'):assert json.loads((R/'conformance/results'/('sql-'+engine+'.json')).read_bytes())['corpusDigest']==digest['digest']
paths={r['path'] for r in digest['files']};paths.update(p.relative_to(R).as_posix() for p in (R/'scripts').rglob('*.py'))
paths.update(['packages/sql/tools/prepare_vpacc_artifact.py','packages/sql/vpacc-pyproject.toml','packages/sql/harness/vpacc.py','packages/sql/harness/vpacc_artifact.py','conformance/vpacc.py','conformance/tests/test_vpacc_sql_production_metadata.py'])
for r in json.loads((B/'logs/production-artifact-gate-first.stdout').read_bytes())['provenance']['metadataMembers']:paths.add(r['path'])
rows=[dict(path=p,bytes=(R/p).stat().st_size,sha256=sha((R/p).read_bytes())) for p in sorted(paths)]
save(B/'portable-source-selection.json',dict(files=rows,scope='Actual current SQL digest closure and explicit producer/metadata helper dependencies; complete original55962 source manifest separately preserved. Unused foreign generated/archive payloads stay external.'))
save(B/'closure-post.json',dict(passed=True,sourceMembers=len(source['members']),sourceChanges=0,copiedHistoricalReportsPreserved=replaced,generatedCurrentReportsSeparate=True,runtimeMembers=len(runtime['files']),ownedServerStopped=True,currentDigest=digest['digest'],selectedSourceMembers=len(rows),artifactsUnchanged=True,noCandidateCalls=True,limits=['Read-only shared dependency site is pinned; not a hermetic OS/stdlib image.','Temporary CLI files removed by maintained bridge; exact original input/request binding/parameter raw hex retained in first sidecars, not falsely reported as still-live temp files.','Three default physical cards are deliberately NIM producer variant; canonical current production3 are implemented.']))
print('POST CLOSURE PASS',len(source['members']),len(rows),digest['digest'])
