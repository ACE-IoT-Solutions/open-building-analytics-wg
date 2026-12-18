"""Actual post-run source/runtime/artifact closure; saved/file reads only."""
import hashlib,json,sys,tarfile,zipfile
from pathlib import Path
B=Path(__file__).parent;ROOT=B/'root-source';sys.path.insert(0,str(ROOT))
from conformance.provenance import corpus_digest
import jsonschema

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
source=load(B/'root-source-before.json');moved={x['path'] for x in [load(p) for p in (B/'copied-historical-reports').glob('*.receipt.json')]}
assert len(moved)==2
for row in source['members']:
 p=ROOT/row['path']
 if row['path'] in moved:p=B/'copied-historical-reports'/p.name
 assert p.is_file() and p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],row['path']
runtime=load(B/'runtime-before-native.json')
for path,row in runtime['files'].items():
 p=Path(path);assert p.is_file() and p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],path
for row in load(B/'postgres-binaries-before.json').values():assert sha(Path(row['path']))==row['sha256']
# All production package bytes agree through original and rebuilt distributions/installations.
pkg=B/'production-source/source/aircx';expected={p.relative_to(pkg).as_posix():sha(p) for p in pkg.rglob('*') if p.is_file()}
assert len(expected)==787
for p in [*list((B/'dist').glob('*.whl')),*list((B/'rebuilt-dist').glob('*.whl'))]:
 with zipfile.ZipFile(p) as z:
  names=[n for n in z.namelist() if n.startswith('aircx/') and not n.endswith('/')];assert len(names)==len(set(names))
  assert {n.removeprefix('aircx/'):hashlib.sha256(z.read(n)).hexdigest() for n in names}==expected
for name in ('production','extracted'):
 p=B/(name+'-env/lib/python3.13/site-packages/aircx')
 assert {x.relative_to(p).as_posix():sha(x) for x in p.rglob('*') if x.is_file() and '__pycache__' not in x.parts}==expected
p=next((B/'dist').glob('*.tar.gz'))
with tarfile.open(p) as t:
 actual={m.name.split('/aircx/',1)[1]:hashlib.sha256(t.extractfile(m).read()).hexdigest() for m in t.getmembers() if m.isfile() and '/aircx/' in m.name}
 assert actual==expected
for engine in ('duckdb','postgres'):
 report=load(ROOT/'conformance/results'/('sql-'+engine+'.json'));jsonschema.validate(report,load(ROOT/'conformance/results.schema.json'))
assert load(B/'commands/portability-and-ordinary-first-exit.json')['exit']==0
assert load(B/'commands/pg-stop-first-exit.json')['exit']==0
digest=corpus_digest(ROOT,'sql');assert digest==load(B/'ordinary-membership-before.json')['corpusDigest']
rows=dict(source=source['source'],sourceInputMembers=len(source['members']),runtimeMembers=len(runtime['files']),productionPayloadMembers=787,sourceRuntimeArtifactDrift=0,postCorpusDigest=digest,ownedServerStop=0,scientificReplaysByVerifier=0)
with (B/'post-closure-first.json').open('x') as f:json.dump(rows,f,indent=2);f.write('\n')
print('Post source/runtime/artifact/report-schema closure PASS')
