from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys
P=Path(__file__).resolve().parent;S=P/'source';PYTHON='/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/bin/python';H=lambda b:hashlib.sha256(b).hexdigest()
env={**os.environ,'PYTHONPATH':str(S),'OBA_REPOSITORY_ROOT':str(S),'PYTHONDONTWRITEBYTECODE':'1','UV_NO_SYNC':'1'}
steps=[('generator-first',[PYTHON,'packages/axon/harness/generate_lib.py']),('library-first',[PYTHON,'packages/axon/harness/build_lib.py']),('default-guards-first',[PYTHON,str(P/'run-default-guards-first.py')]),('prepared-pytest-first',[PYTHON,'-m','pytest','packages/axon/tests','conformance/tests/test_apar_axon_custody.py','conformance/tests/test_apar_r_custody.py','conformance/tests/test_aircx_r_custody.py','--basetemp',str(P/'pytest-tmp'),'-o','cache_dir='+str(P/'pytest-cache'),'--junitxml='+str(P/'pytest-first.xml')])]
steps += [(name+'-first',[PYTHON,'packages/axon/harness/'+name+'.py']) for name in ['contracts','utilities','utility_contracts','guide_example']]
steps += [('normal59-first',[PYTHON,'-m','packages.axon.runner','--root',str(S),'--rules','*','--out',str(P/'normal59-first.json')])]
for name,argv in steps:
 assert shutil.disk_usage(P).free>=3*1024**3
 (P/'live-progress.json').write_text(json.dumps({'phase':name,'status':'RUNNING','pid':os.getpid(),'argv':argv})+'\n');print('START',name,flush=True)
 with (P/(name+'.log')).open('xb') as log:rc=subprocess.run(argv,cwd=S,env=env,stdout=log,stderr=subprocess.STDOUT).returncode
 (P/(name+'-exit.json')).write_text(json.dumps({'phase':name,'exit':rc,'argv':argv})+'\n');print('END',name,rc,flush=True)
 if (S/'packages/axon/build/generated').is_dir():shutil.copytree(S/'packages/axon/build/generated',P/(name+'-generated'))
 if name=='library-first' and rc==0:
  files={}
  for rel in ['lib/xeto/aceiot.oba.xetolib','build/library-witness.json','build/apar-card-witness.json','build/runtime/image-witness.json','src/xeto/aceiot.oba/funcs.xeto']:
   q=S/'packages/axon'/rel;b=q.read_bytes();files[rel]={'bytes':len(b),'sha256':H(b)}
  (P/'actual-build-artifacts.json').write_text(json.dumps(files,indent=2)+'\n')
 if rc:
  (P/'live-progress.json').write_text(json.dumps({'phase':name,'status':'STOPPED FIRST FAILURE','exit':rc})+'\n');raise SystemExit(rc)
(P/'live-progress.json').write_text(json.dumps({'phase':'COMPLETE','status':'PASS','scope':'one default59/1769, no overlays'})+'\n')
