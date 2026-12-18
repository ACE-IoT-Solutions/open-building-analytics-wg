"""Saved-only complete ordinary membership/currentness and compiled artifact closure."""
import hashlib,json,sys,subprocess
from pathlib import Path
B=Path(__file__).parent;R=B/'source';sys.path.insert(0,str(R))
from packages.axon.harness.library_guard import verify_library,source_files
from conformance.provenance import corpus_digest
p=B/'axon-993-first.json';report=json.loads(p.read_bytes());rows=report['results'];actual={(r['ruleId'],r['caseId']) for r in rows};assert len(actual)==len(rows)==1769 and len({r[0] for r in actual})==59
assert all(r['pass'] and r['level']==2 and r['differences']==[] for r in rows)
expected=set()
for card in (R/'rules').rglob('card.yaml'):
 d=json.loads(card.read_bytes())
 if d['implementations']['axon']['status']=='not_implemented':continue
 for case in (card.parent/'vectors').glob('*/case.json'):expected.add((d['id'],json.loads(case.read_bytes())['id']))
assert actual==expected
witness=verify_library(R/'packages/axon',R);digest=corpus_digest(R,'axon');assert digest==report['corpusDigest'];assert subprocess.run(['podman','container','exists','oba-axon-ahus-20261214'],capture_output=True).returncode==1
files=[]
for folder in ('build','lib'):
 for f in (R/'packages/axon'/folder).rglob('*'):
  if f.is_file() and '__pycache__' not in f.parts:files.append(dict(path=f.relative_to(R).as_posix(),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
post=[];allowed={'packages/axon/harness/apar_api.py','packages/axon/native/apar/api.axon','packages/axon/src/xeto/aceiot.oba/funcs.xeto'}
for old in json.loads((B/'source-before.json').read_bytes())['files']:
 f=R/old['path'];h=hashlib.sha256(f.read_bytes()).hexdigest()
 if h!=old['sha256']:assert old['path'] in allowed,old['path']
 post.append(dict(path=old['path'],sha256=h,bytes=f.stat().st_size))
with (B/'axon-freeze-first.json').open('x') as out:json.dump(dict(source='993df32783cfbcd61dba7c9cfec47511dbcc1df7',report=str(p),reportSha256=hashlib.sha256(p.read_bytes()).hexdigest(),cases=1769,rules=59,exactMembership=True,corpusDigest=digest,libraryWitness=witness,maintainedSource=source_files(R/'packages/axon'),artifactFiles=files,sourcePost=post,ownedRuntimeAbsent=True,nativeMetadata95=json.loads((B/'native-sql-metadata-first/receipt-corrected1.json').read_bytes()),limits=['Source413 existing fixed chunk labels retain parsed bodies but overwrite earlier raw chunk streams; retained current raw streams are not falsely claimed complete413raw','Metadata-helper first observer misclassified nested expected error strings; saved-only corrected delimiter parser, not native replay','Unrelated parameter/othercap refusals Python-only plus unchanged native equality source review']),out,indent=2)
print('AXON SAVED/COMPILED CLOSURE PASS',len(files),digest)
