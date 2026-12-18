import hashlib,json,os,subprocess
from pathlib import Path
B=Path(__file__).parent;R=B/'source';PY='/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/bin/python3.13';env=dict(os.environ,OBA_REPOSITORY_ROOT=str(R),PYTHONOPTIMIZE='0',TMPDIR=str(B/'tmp'));env.pop('PYTHONPATH',None)
def run(label,args):
 args=list(map(str,args))
 with (B/'commands'/(label+'.json')).open('x') as f:json.dump(dict(argv=args,cwd=str(R)),f,indent=2)
 with (B/'logs'/(label+'.stdout')).open('xb') as o,(B/'logs'/(label+'.stderr')).open('xb') as e:p=subprocess.run(args,cwd=R,env=env,stdout=o,stderr=e)
 with (B/'commands'/(label+'-exit.json')).open('x') as f:json.dump(dict(returncode=p.returncode),f)
 print(label,p.returncode,flush=True)
 if p.returncode:raise RuntimeError(label)
run('axon-generated-check-993-first',[PY,R/'packages/axon/harness/generate_lib.py','--check','--repository',R])
run('axon-library-build-993-first',[PY,R/'packages/axon/harness/build_lib.py'])
run('axon-native-metadata95-first',[PY,B/'native-sql-metadata-controls-first.py'])
run('axon-normal-993-first',[PY,'-m','packages.axon.runner','--rules','*','--root',R,'--out',B/'axon-993-first.json'])
print('AXON993 ORDINARY COMPLETE',flush=True)
