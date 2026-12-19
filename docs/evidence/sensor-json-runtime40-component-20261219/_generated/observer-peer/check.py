"""Source/data reconciliation only; never imports the frozen actors or evaluates controls."""
from pathlib import Path
import hashlib
import difflib
import io
import json
import os
import stat
import tokenize

P = Path('/tmp/oba-sensor-json-runtime-observer-traceback1-final1-precall-20261219')
OLD = Path('/tmp/oba-sensor-json-runtime-observer-precall-20261219')
F = Path('/tmp/oba-sensor-json-runtime-source-precall-20261218')
RUST = Path('/tmp/oba-oa1-contract-draft-20261216')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((P/'MANIFEST.json').read_bytes())
assert sha(P/'MANIFEST.json')=='78860b39bb55a1a8e6ffc480ef09958a4606f97ff64944627e9189b12fbf64ba'
assert len(manifest['files'])==19
for row in manifest['files']:
    q=P/row['path'];assert stat.S_ISREG(q.lstat().st_mode)
    assert q.stat().st_size==row['bytes'] and sha(q)==row['sha256']
    assert stat.S_IMODE(q.stat().st_mode)==row['mode']
launch=json.loads((P/'launch-before.json').read_bytes());assert sha(P/'launch-before.json')=='93b0479ed219332b1eeef099575ce282fcff327e154d7435b940ed7b48ca3180'
assert len(launch['pins'])==17
for name,h in launch['pins'].items():assert sha(P/name)==h
assert not (P/'first').exists() and (P/'tmp').is_dir() and not list((P/'tmp').iterdir())
oldmanifest=json.loads((OLD/'MANIFEST.json').read_bytes());assert sha(OLD/'MANIFEST.json')=='685a56160fcee9db9c2a6748e7b2cc93a583d591f8d6efb2e6b6902766114cb8'
for row in oldmanifest['files']:assert sha(OLD/row['path'])==row['sha256']
controls=json.loads((F/'CONTROLS.json').read_bytes());assert sha(F/'CONTROLS.json')=='33c5c002439f567b8eabb15922fc54e60af9d7c848f13bce1bb6795612fca5e2'
plan=json.loads((P/'PLAN.json').read_bytes());assert sha(P/'PLAN.json')==launch['planSha256'] and (P/'PLAN.json').read_bytes()==(OLD/'PLAN.json').read_bytes()
for row,c in zip(plan['cases'],controls['controls'],strict=True):
    for dest,src in [('caseId','id'),('arguments','action'),('context','context'),('expected','expected'),('assertedHandPrediction','assertedHandPrediction'),('sourceBasis','sourceBasis')]:assert row[dest]==c[src]
assert len(plan['cases'])==40 and sum(x['assertedHandPrediction'] for x in plan['cases'])==39
for name in ['actor.py','component_context.py','component_ops.py','component_compare.py','observer_custody.py','launch.py']:
    assert (P/name).read_bytes()==(OLD/name).read_bytes(),name
assert (P/'input-snapshots.json').read_bytes()==(OLD/'input-snapshots.json').read_bytes()
new=(P/'component_capture.py').read_text();old=(OLD/'component_capture.py').read_text();start=new.index('        if not result.ok:\n            # Exception pickle preserves args')
end=new.index('        self.outcomes.append',start);block=new[start:end]
assert 'traceback.format_tb(result.error.__traceback__)' in block and '.open("x")' in block and 'stream.flush()' in block
assert 'format_exception' not in block and 'str(result.error)' not in block and 'repr(' not in block
assert new.index('        self.opaque(',new.index('    def call(')) < start < new.index('        self.outcomes.append') < new.index('        projected =')
reverse=(new[:start]+new[end:]).replace('\nimport traceback\n','\n',1)
def tokens(s):
    ignored={tokenize.ENCODING,tokenize.NL,tokenize.NEWLINE,tokenize.COMMENT,tokenize.ENDMARKER}
    return [(x.type,x.string) for x in tokenize.generate_tokens(io.StringIO(s).readline) if x.type not in ignored]
a,b=tokens(old),tokens(reverse)
deltas=[x for x in difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_opcodes() if x[0]!='equal']
assert len(deltas)==2
for tag,i,j,k,l in deltas:
    assert tag=='insert' and b[k:l]==[(tokenize.OP,',')] and a[i]==(tokenize.OP,')')
# Both insertions are the displayed node.update keyword-call trailing commas only.
assert [a[i-1][1] for _,i,_,_,_ in deltas]==['0',']']
env=launch['environment'];assert 'PYTHONINTMAXSTRDIGITS' not in env and 'PYTHONPATH' not in env and 'PYTHONHOME' not in env
assert env['PYTHONHASHSEED']=='0' and env['PYTHONDONTWRITEBYTECODE']=='1'
assert launch['argv'][1:4]==['-P','-S','-B'] and launch['launchCommand'][1:4]==['-I','-S','-B']
snap=json.loads((P/'input-snapshots.json').read_bytes());physical={};links=[]
def walk(x):
    if isinstance(x,dict):
        if {'path','sha256','bytes','mode'}<=set(x) and isinstance(x['mode'],int):
            q=Path(x['path']);q=q if q.is_absolute() else RUST/q
            old=physical.setdefault(str(q),x);assert all(old[k]==x[k] for k in ['sha256','bytes','mode'])
        if {'root','links'}<=set(x):
            for n,row in x['links'].items():links.append((Path(x['root'])/n,row))
        for v in x.values():walk(v)
    elif isinstance(x,list):
        for v in x:walk(v)
walk(snap)
for name,row in physical.items():
    q=Path(name);assert q.stat().st_size==row['bytes'] and stat.S_IMODE(q.stat().st_mode)==row['mode'],name
    assert sha(q)==row['sha256'],name
for q,row in links:
    assert q.is_symlink() and os.readlink(q)==row['target'] and str(q.resolve())==row['resolved']
print(json.dumps(dict(status='SOURCE_DATA_TRACEBACK_SUCCESSOR_CLEAR',manifestFiles=19,launchPins=17,controls=40,conditional=39,held=1,originalPacketUnchanged=True,actorPlanOpsContextUnchanged=True,tracebackDeltaOnly=True,actualPhysicalPins=len(physical),actualLinks=len(links),targetImports=0,controlCalls=0,scienceCalls=0),indent=2))
