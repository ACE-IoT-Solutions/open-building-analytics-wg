"""Fresh committed source and production/default packages; no scientific calls."""
import hashlib,importlib.metadata,json,os,shutil,subprocess,sys,tarfile,zipfile
from pathlib import Path
B=Path(__file__).parent;R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');S='7a87f8e980053f76b237156dbf359ca56c7bb8a9';PY=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/bin/python3.13');SITE=PY.parent.parent/'lib/python3.13/site-packages'
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,x):
 with p.open('x') as f:json.dump(x,f,indent=2);f.write('\n')
for n in ('commands','logs','tmp','root-source'):(B/n).mkdir()
env=dict(os.environ,PYTHONOPTIMIZE='0',TMPDIR=str(B/'tmp'),UV_CACHE_DIR='/tmp/oba-vpacc-sql-finite-corrected1-20261217/uv-cache',UV_LINK_MODE='copy');env.pop('PYTHONPATH',None)
def run(n,args,cwd=B):
 args=list(map(str,args));save(B/'commands'/(n+'.json'),dict(argv=args,cwd=str(cwd),driverSha256=sha(Path(__file__).read_bytes())))
 with (B/'logs'/(n+'.stdout')).open('xb') as o,(B/'logs'/(n+'.stderr')).open('xb') as e:p=subprocess.run(args,cwd=cwd,env=env,stdout=o,stderr=e)
 save(B/'commands'/(n+'-exit.json'),dict(returncode=p.returncode));print(n,p.returncode,flush=True)
 if p.returncode:raise RuntimeError('FIRST setup failure '+n)
save(B/'start.json',dict(source=S,python=sys.version,executable=sys.executable,site=str(SITE),driverSha256=sha(Path(__file__).read_bytes()),diskFree=shutil.disk_usage(B).free))
assert shutil.disk_usage(B).free>3*1024**3
with (B/'logs/source-archive.stderr').open('xb') as err:
 p=subprocess.Popen(['git','archive',S],cwd=R,stdout=subprocess.PIPE,stderr=err)
 with tarfile.open(fileobj=p.stdout,mode='r|') as t:t.extractall(B/'root-source',filter='data')
 assert p.wait()==0
pins=[dict(path=p.relative_to(B/'root-source').as_posix(),bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in sorted((B/'root-source').rglob('*')) if p.is_file()]
save(B/'root-source-before.json',dict(commit=S,members=pins));print('SOURCE',len(pins),flush=True)
producer=B/'root-source/packages/sql/tools/prepare_vpacc_artifact.py'
uv=shutil.which('uv');assert uv
for phase in ('default','production'):
 ctx=B/(phase+'-source');run(phase+'-produce',[PY,producer,'--root',R,'--source',S,'--out',ctx,'--phase',phase])
 run(phase+'-build',[PY,'-m','hatchling','build','-t','wheel','-t','sdist'],ctx)
 wheel,=list((ctx/'dist').glob('*.whl'));sdist,=list((ctx/'dist').glob('*.tar.gz'))
 expected={p.relative_to(ctx).as_posix():sha(p.read_bytes()) for p in sorted((ctx/'vpacc').rglob('*')) if p.is_file()}
 with zipfile.ZipFile(wheel) as z:
  names=[n for n in z.namelist() if n.startswith('vpacc/') and not n.endswith('/')];assert len(names)==len(set(names));assert {n:sha(z.read(n)) for n in names}==expected
 with tarfile.open(sdist) as t:
  obs={}
  for m in t:
   if not m.isfile():continue
   rel=Path(*Path(m.name).parts[1:]).as_posix()
   if rel.startswith('vpacc/'):assert rel not in obs;obs[rel]=sha(t.extractfile(m).read())
  assert obs==expected
 v=B/(phase+'-env');run(phase+'-venv',[uv,'venv','--offline','--python',PY,v]);site=v/'lib/python3.13/site-packages';(site/'owned-readonly-dependencies.pth').write_text(str(SITE)+'\n')
 run(phase+'-install',[uv,'pip','install','--offline','--no-deps','--python',v/'bin/python',wheel])
 installed=site/'vpacc';assert {('vpacc/'+p.relative_to(installed).as_posix()):sha(p.read_bytes()) for p in installed.rglob('*') if p.is_file() and '__pycache__' not in p.parts}==expected
 save(B/(phase+'-artifact-receipt.json'),dict(sourceCommit=S,payload=expected,payloadFiles=len(expected),installedRoot=str(installed),wheel=dict(path=str(wheel),bytes=wheel.stat().st_size,sha256=sha(wheel.read_bytes())),sdist=dict(path=str(sdist),bytes=sdist.stat().st_size,sha256=sha(sdist.read_bytes()))))
 if phase=='production':
  dst=B/'sdist-extracted';dst.mkdir()
  with tarfile.open(sdist) as t:t.extractall(dst,filter='data')
  extract,=list(dst.iterdir());run('extracted-sdist-build',[PY,'-m','hatchling','build','-t','wheel'],extract)
  ew,=list((extract/'dist').glob('*.whl'))
  with zipfile.ZipFile(ew) as z:assert {n:sha(z.read(n)) for n in z.namelist() if n.startswith('vpacc/') and not n.endswith('/')}==expected
  v=B/'extracted-env';run('extracted-venv',[uv,'venv','--offline','--python',PY,v]);(v/'lib/python3.13/site-packages/owned-readonly-dependencies.pth').write_text(str(SITE)+'\n');run('extracted-install',[uv,'pip','install','--offline','--no-deps','--python',v/'bin/python',ew])
  save(B/'extracted-artifact-receipt.json',dict(wheelPath=str(ew),wheelSha256=sha(ew.read_bytes()),payload=expected))
save(B/'preparation-complete.json',dict(source=S,scientificCalls=0,variants=['default','production','sdist-extracted']))
