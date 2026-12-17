from pathlib import Path
import os,subprocess,json,sys
out=Path(__file__).resolve().parent
root=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg')
env=os.environ.copy();env.update(UV_NO_SYNC='1',PYTHONDONTWRITEBYTECODE='1')
steps=[('metadata-boundary-first',[str(root/'.venv/bin/python'),'-m','pytest','conformance/tests/test_apar_axon_custody.py','conformance/tests/test_apar_r_custody.py','packages/axon/tests/test_apar_public_boundary.py','packages/axon/tests/test_apar_normal_boundary.py','--basetemp',str(out/'pytest-tmp'),'-o','cache_dir='+str(out/'pytest-cache'),'--junitxml='+str(out/'pytest-first.xml')]),('official-lint-first',['make','lint'])]
for name,argv in steps:
 print('START',name,flush=True)
 with (out/(name+'.log')).open('xb') as log:rc=subprocess.run(argv,cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT).returncode
 (out/(name+'-exit.json')).write_text(json.dumps({'exit':rc,'argv':argv,'source':'60216d02','python':sys.version})+'\n')
 print('END',name,rc,flush=True)
 if rc:raise SystemExit(rc)
