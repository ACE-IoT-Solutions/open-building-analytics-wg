"""Post-execution source/artifact/runtime custody; saved bytes only."""
import hashlib,json
from pathlib import Path
B=Path(__file__).parent;OLD=Path('/tmp/oba-apar-sql-production-first-20261217')
def sha(x):return hashlib.sha256(x).hexdigest()
def save(p,x):
 with p.open('x') as f:json.dump(x,f,indent=2);f.write('\n')
counts={}
for folder in (OLD,B):
 source=json.loads((folder/'root-source-before.json').read_bytes());n=0
 for r in source['members']:
  raw=(folder/'root-source'/r['path']).read_bytes();assert len(raw)==r['bytes'] and sha(raw)==r['sha256'];n+=1
 runtime=json.loads((folder/'runtime-before-native.json').read_bytes())
 for r in runtime['files'].values():
  raw=Path(r['path']).read_bytes();assert len(raw)==r['bytes'] and sha(raw)==r['sha256']
 for r in json.loads((folder/'postgres-binaries-before.json').read_bytes()).values():assert sha(Path(r['path']).read_bytes())==r['sha256']
 assert json.loads((folder/'commands/pg-stop-first-exit.json').read_bytes())['returncode']==0
 counts[str(folder)]=dict(sourceMembers=n,runtimeMembers=len(runtime['files']),serverStopped=True)
receipt=json.loads((OLD/'artifact-receipt.json').read_bytes());site=OLD/'production-env/lib/python3.13/site-packages'
for name,h in receipt['payload'].items():assert sha((site/name).read_bytes())==h
for name in ('wheel','sdist'):assert sha(Path(receipt[name]['path']).read_bytes())==receipt[name]['sha256']
digest=json.loads((B/'actual-digest-inputs-first.json').read_bytes())
for engine in ('postgres','duckdb'):assert json.loads((B/(engine+'-ordinary-first.json')).read_bytes())['corpusDigest']==digest['digest']
# Explicit source gate/provenance helper dependencies augment digest-source closure.
gate=json.loads((B/'logs/source-artifact-reuse-gate-first.stdout').read_bytes());additional=set(gate['provenance']['sourceFiles'])
additional.update(['scripts/apar_profiles.py','scripts/apar_axon_custody.py','scripts/apar_sql_schema.py','scripts/joint_schema_custody.py','scripts/r12_schema_admission.py','scripts/validate_cards.py'])
# Keep all metadata helper sources to make isolated historical/custody inspection possible.
additional.update(p.relative_to(B/'root-source').as_posix() for p in (B/'root-source/scripts').rglob('*.py'))
files={r['path'] for r in digest['files']}|additional
rows=[dict(path=p,bytes=(B/'root-source'/p).stat().st_size,sha256=sha((B/'root-source'/p).read_bytes())) for p in sorted(files)]
save(B/'portable-source-selection.json',dict(files=rows,scope='Actual SQL digest inputs plus producer source/provenance dependencies and metadata-helper Python sources; complete original context member hashes also retained, unused foreign-language/build/archive payloads not recopied'))
save(B/'closure-post.json',dict(passed=True,epochs=counts,artifactPayloadsUnchanged=len(receipt['payload']),sourceSelectedForPortable=len(rows),correctedDigest=digest['digest'],noCandidateCalls=True,limits=['Actual CLI temporary binding/params files were removed by reviewed transport; original case token bytes/extractor source and argv retained, not falsely labeled captured temporary bytes','Selected runtime distribution files and used executable pinned; not a hermetic OS/standard-library archive']))
print('POST CLOSURE PASS',counts,'portable source',len(rows))
