from pathlib import Path
import hashlib, json, shutil, subprocess
root=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg')
out=Path(__file__).parent
assert shutil.disk_usage(out).free >= 3*1024**3
stage=out/'source'; stage.mkdir()
names=subprocess.check_output(['git','ls-files','packages/r','rules'],cwd=root).decode().splitlines()
names=[n for n in names if n.startswith('packages/r/') or n.endswith('/card.yaml')]
pins={}
for name in names:
 p=root/name
 if not p.is_file(): continue
 q=stage/name; q.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,q)
 pins[name]=hashlib.sha256(q.read_bytes()).hexdigest()
(out/'source-before.json').write_text(json.dumps({'source':'7ddff8de55d3eabfd7dd1e094101f1662127ee30','files':pins},indent=2)+'\n')
name='oba-r-economizer-source-quality-first-20261217'
image='4f83f7b8d585507be79c0793ed5698c425a96b342d283655319b32f90c2ee37e'
def run(label,args,allowed=(0,)):
 with (out/(label+'.stdout')).open('xb') as so,(out/(label+'.stderr')).open('xb') as se:
  r=subprocess.run(args,stdout=so,stderr=se)
 (out/(label+'.json')).write_text(json.dumps({'command':args,'exit':r.returncode},indent=2)+'\n')
 assert r.returncode in allowed,(label,r.returncode)
def inside(label,code): run(label,['podman','exec','--workdir','/work/source',name,'Rscript','--vanilla','-e',code])
run('name-absent',['podman','container','exists',name],(1,))
run('create',['podman','create','--name',name,'--pull=never','--network=none','--read-only','--tmpfs','/work:rw,size=2g','--tmpfs','/tmp:rw,size=512m','--cpus=1','--memory=1g','--pids-limit=256',image,'sleep','infinity'])
run('start',['podman','start',name])
run('inspect',['podman','inspect',name])
run('copy',['podman','cp',str(stage),name+':/work/source'])
inside('runtime-first','print(R.version); print(sessionInfo()); print(sapply(c("roxygen2","lintr","styler"), function(x) as.character(packageVersion(x))))')
inside('parse-first','paths <- list.files("packages/r", pattern="[.]R$", recursive=TRUE, full.names=TRUE); for(p in paths) parse(p); cat("SOURCE PARSE PASS",length(paths),"files; NO function calls\n")')
print('SOURCE PARSE completed; no math or test calls',flush=True)
