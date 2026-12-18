"""Maintained cached-image library rebuild and real ordinary Axon producer."""
import hashlib,json,os,subprocess
from pathlib import Path
B=Path(__file__).parent;R=B/'source';PY=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/bin/python3.13');IMAGE='477cbdb3f5a5f5fb64e59c4b536040c89f2c014272fb5507f838347d685a292a'
env=dict(os.environ,PYTHONOPTIMIZE='0',TMPDIR=str(B/'tmp'));env.pop('PYTHONPATH',None)
def save(p,x):
 with p.open('x') as f:json.dump(x,f,indent=2);f.write('\n')
def run(label,args):
 args=list(map(str,args));save(B/'commands'/(label+'.json'),dict(argv=args,cwd=str(R),launcherSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
 with (B/'logs'/(label+'.stdout')).open('xb') as o,(B/'logs'/(label+'.stderr')).open('xb') as e:r=subprocess.run(args,cwd=R,env=env,stdout=o,stderr=e)
 save(B/'commands'/(label+'-exit.json'),dict(returncode=r.returncode));print(label,r.returncode,flush=True)
 if r.returncode:raise RuntimeError('FIRST Axon failure: '+label)
assert subprocess.run(['podman','container','exists','oba-axon-ahus-20261214'],capture_output=True).returncode==1
p=R/'packages/axon/src/xeto/aceiot.oba/funcs.xeto';expected=hashlib.sha256(p.read_bytes()).hexdigest();count=len([p for p in (R/'packages/axon/src').rglob('*') if p.is_file()])
command=['podman','run','--rm','--pull=never','--name','oba-axon-mount-proof-b738-20261217','--cpus=1','--memory=128m','--network=none','--read-only','-v',str(R)+':/work:ro','--entrypoint','/bin/sh',IMAGE,'-c','sha256sum /work/packages/axon/src/xeto/aceiot.oba/funcs.xeto; find /work/packages/axon/src -type f | wc -l']
run('axon-mounted-source-first',command);lines=(B/'logs/axon-mounted-source-first.stdout').read_text().splitlines();assert lines[0].split()[0]==expected and int(lines[1])==count and count>0
save(B/'axon-mount-proof.json',dict(hostSha256=expected,actualContainerSha256=lines[0].split()[0],hostSourceFiles=count,actualContainerSourceFiles=int(lines[1])))
run('axon-generated-check-first',[PY,R/'packages/axon/harness/generate_lib.py','--check'])
run('axon-library-build-first',[PY,R/'packages/axon/harness/build_lib.py'])
run('axon-normal-first',[PY,'-m','packages.axon.runner','--rules','*','--out',B/'axon-first.json'])
assert subprocess.run(['podman','container','exists','oba-axon-ahus-20261214'],capture_output=True).returncode==1
save(B/'axon-complete.json',dict(report=str(B/'axon-first.json'),ownedEphemeralRuntimeAbsent=True,actualCachedImage=IMAGE))
print('AXON NORMAL COMPLETE',flush=True)
