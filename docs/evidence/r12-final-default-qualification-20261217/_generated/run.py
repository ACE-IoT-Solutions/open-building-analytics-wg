from pathlib import Path
import subprocess,json,hashlib,shutil
O=Path(__file__).parent
images={'current':'4f83f7b8d585507be79c0793ed5698c425a96b342d283655319b32f90c2ee37e','previous':'64fd5d52dc6e1c66c614ba0feef73463c99667bfa6c28b6fe270807a719a5486'}
def run(label,args,stdin=None,binaryout=None):
 with(O/(label+'.stderr')).open('xb')as se,(O/(label+'.stdout')).open('xb')as so:
  if stdin:
   with Path(stdin).open('rb')as inp:q=subprocess.run(args,stdin=inp,stdout=so,stderr=se)
  elif binaryout:
   with Path(binaryout).open('xb')as out:q=subprocess.run(args,stdout=out,stderr=se)
  else:q=subprocess.run(args,stdout=so,stderr=se)
 (O/(label+'.json')).write_text(json.dumps({'argv':args,'exit':q.returncode},indent=2)+'\n');print(label,q.returncode,flush=True)
 if q.returncode:raise RuntimeError(label)
for version,image in images.items():
 name='oba-r12-final-default-corrected1-'+version+'-20261217';started=False
 try:
  assert shutil.disk_usage(O).free>=3*1024**3
  run(version+'-create',['podman','create','--name',name,'--pull=never','--network=none','--read-only','--tmpfs','/work:rw,size=2g','--tmpfs','/tmp:rw,size=512m','--cpus=1','--memory=1g','--pids-limit=256',image,'sleep','infinity'])
  run(version+'-start',['podman','start',name]);started=True
  run(version+'-inspect',['podman','inspect',name])
  run(version+'-source-transfer',['podman','exec','-i',name,'tar','-xzf','-','-C','/work'],stdin=O/'source-context.tar.gz')
  def r(label,tail,lib=False):run(version+'-'+label,['podman','exec',*(['--env','R_LIBS=/work/installed']if lib else []),'--workdir','/work/source',name,*tail])
  r('metadata-check-first',['Rscript','--vanilla','packages/r/tools/sync-cards.R','/work/source','--check'])
  r('runtime-first',['Rscript','--vanilla','-e','print(R.version);print(sessionInfo())'])
  r('static-test-check-first',['Rscript','--vanilla','-e','invisible(parse("packages/r/tests/testthat/test-catalog.R")); x <- lintr::lint("packages/r/tests/testthat/test-catalog.R"); print(x); stopifnot(length(x) == 0L)'])
  r('build-first',['R','CMD','build','--no-manual','packages/r'])
  r('library-mkdir',['mkdir','/work/installed'])
  r('install-first',['R','CMD','INSTALL','--library=/work/installed','openbuildinganalytics_0.1.0.tar.gz'])
  r('check-first',['R','CMD','check','--no-manual','openbuildinganalytics_0.1.0.tar.gz'],True)
  r('normal97-first',['Rscript','--vanilla','packages/r/conformance/run.R','--root','/work/source','--out','/work/normal97-first.json','--diagnostics-out','/work/normal97-actuals-first.json'],True)
  (O/(version+'-complete.json')).write_text(json.dumps({'build':True,'install':True,'check':True,'normalExecuted':True})+'\n')
 finally:
  if started:
   try:run(version+'-all-outputs-export',['podman','exec',name,'tar','-czf','-','-C','/work','.'],binaryout=O/(version+'-all-outputs.tar.gz'))
   finally:run(version+'-idle-top',['podman','top',name]);run(version+'-stop',['podman','stop',name])
print('BOTH final default artifacts/check/normal terminal',flush=True)
