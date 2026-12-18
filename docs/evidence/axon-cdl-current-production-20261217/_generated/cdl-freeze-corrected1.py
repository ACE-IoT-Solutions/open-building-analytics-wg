"""Saved CDL source/binary/graph/report custody only; no numerical replay."""
import hashlib,json,runpy,sys
from pathlib import Path
B=Path(__file__).parent;R=B/'source';sys.path.insert(0,str(R));rows=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
report=json.loads((B/'cdl-first.json').read_bytes());actual={(r['ruleId'],r['caseId']) for r in report['results']};assert len(actual)==len(report['results'])==1005 and len({x[0] for x in actual})==16
assert all(r['pass'] and r['level']==2 and r['differences']==[] for r in report['results'])
expected=set()
for p in (R/'rules').rglob('card.yaml'):
 c=json.loads(p.read_bytes())
 if c['implementations']['cdl']['status']=='not_implemented':continue
 for f in (p.parent/'vectors').glob('*/case.json'):expected.add((c['id'],json.loads(f.read_bytes())['id']))
assert expected==actual
identity=json.loads((B/'cdl-artifacts/execution-identity.json').read_bytes());assert identity['mode']=='locked-cargo';binary=Path(identity['binary']);assert sha(binary)==identity['sha256']==sha(Path(identity['producedBinary']))
for name,h in identity['sources'].items():assert sha(R/'packages/cdl'/name)==h,name
for p in (B/'cdl-artifacts').rglob('*'):
 if p.is_file():rows.append(dict(path=p.relative_to(B).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
meta=runpy.run_path(str(R/'conformance/provenance.py'));current=meta['corpus_digest'](R,'cdl');assert current==report['corpusDigest']
value=dict(source='b73848631e598228e8ddcd7f28105f6008d68ae4',report=str(B/'cdl-first.json'),reportSha256=sha(B/'cdl-first.json'),cases=1005,rules=16,allPass=True,exactIndependentMembership=True,corpusDigest=current,executionIdentity=identity,artifactFiles=rows,compilerActualTools=json.loads((B/'cdl-actual-tool-executables.json').read_bytes()),minimumToolchainEstablished=False,scope='Actual Rust1.99 normal generated CDL only; no native replay in this saved verifier; full graphs and used binary retained')
with (B/'cdl-freeze-first.json').open('x') as f:json.dump(value,f,indent=2)
print('CDL SAVED SOURCE/EXECUTOR PASS',len(rows),sum(r['bytes'] for r in rows),current)
