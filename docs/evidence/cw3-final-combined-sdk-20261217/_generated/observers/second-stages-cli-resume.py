import json,os,subprocess,shutil
from pathlib import Path
b=Path(__file__).parent;rows=[]
env=dict(os.environ,CARGO_HOME='/tmp/oba-fc06-cargo-cache',CARGO_TARGET_DIR=str(b/'consumer-target'),CARGO_INCREMENTAL='0',CARGO_BUILD_JOBS='2')
for label,directory in [('cli','cli-source')]:
 for phase,args in [('lock',['cargo','+1.85.0','generate-lockfile','--offline']),('build',['cargo','+1.85.0','build','--offline','--locked'])]:
  assert shutil.disk_usage(b).free>3*1024**3
  with (b/(label+'-'+phase+'-corrected-scalar.log')).open('wb') as log:p=subprocess.run(args,cwd=b/directory,env=env,stdout=log,stderr=subprocess.STDOUT)
  rows.append({'stage':label+'-'+phase,'command':args,'cwd':str(b/directory),'exitCode':p.returncode});(b/'second-stages-cli-resume.json').write_text(json.dumps(rows,indent=2)+'\n');print(label,phase,p.returncode,flush=True)
  if p.returncode:raise SystemExit(p.returncode)
with (b/'rust-profile-first.log').open('wb') as log:p=subprocess.run(['/tmp/oba-oa1-public-full-env-20261216/bin/python',str(b/'rust-profile.py')],cwd=b,env=env,stdout=log,stderr=subprocess.STDOUT)
rows.append({'stage':'core21-and-normalCLI21','exitCode':p.returncode});(b/'second-stages-cli-resume.json').write_text(json.dumps(rows,indent=2)+'\n');print('core21/CLI21',p.returncode,flush=True);raise SystemExit(p.returncode)
