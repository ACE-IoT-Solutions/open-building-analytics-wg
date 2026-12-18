"""Root-approved exact generated metadata, actual maintained library/normal producer."""
import hashlib,json,os,subprocess
from pathlib import Path
B=Path(__file__).parent;R=B/'source';PY=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/bin/python3.13');env=dict(os.environ,OBA_REPOSITORY_ROOT=str(R),PYTHONOPTIMIZE='0',TMPDIR=str(B/'tmp'));env.pop('PYTHONPATH',None)
def run(label,args):
 args=list(map(str,args));p=B/'commands'/(label+'.json')
 with p.open('x') as f:json.dump(dict(argv=args,cwd=str(R),repository=str(R),launcherSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),f,indent=2)
 with (B/'logs'/(label+'.stdout')).open('xb') as o,(B/'logs'/(label+'.stderr')).open('xb') as e:r=subprocess.run(args,cwd=R,env=env,stdout=o,stderr=e)
 with (B/'commands'/(label+'-exit.json')).open('x') as f:json.dump(dict(returncode=r.returncode),f)
 print(label,r.returncode,flush=True)
 if r.returncode:raise RuntimeError('FIRST corrected Axon phase failure: '+label)
run('axon-generated-check-corrected1',[PY,R/'packages/axon/harness/generate_lib.py','--check','--repository',R])
run('axon-library-build-first',[PY,R/'packages/axon/harness/build_lib.py'])
run('axon-normal-first',[PY,'-m','packages.axon.runner','--rules','*','--repository',R,'--out',B/'axon-first.json'])
assert subprocess.run(['podman','container','exists','oba-axon-ahus-20261214'],capture_output=True).returncode==1
with (B/'axon-complete.json').open('x') as f:json.dump(dict(actualReport=str(B/'axon-first.json'),ownedEphemeralRuntimeAbsent=True),f)
print('AXON NORMAL COMPLETE',flush=True)
