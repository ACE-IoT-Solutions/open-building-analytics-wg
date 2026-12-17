from pathlib import Path
import hashlib,json,shutil,subprocess
r=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg');o=Path(__file__).parent;s=o/'source';s.mkdir()
assert shutil.disk_usage(o).free>=3*1024**3
files=subprocess.check_output(['git','ls-files','packages/r','rules'],cwd=r).decode().splitlines();pins={}
for name in files:
 if not(name.startswith('packages/r/') or name.endswith('/card.yaml')):continue
 p=r/name
 if not p.is_file():continue
 q=s/name;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q);pins[name]=hashlib.sha256(q.read_bytes()).hexdigest()
(o/'source-before.json').write_text(json.dumps({'source':'d992f03b','files':pins},indent=2)+'\n')
changed=subprocess.check_output(['git','diff','--name-only','0db6b401..HEAD','--','packages/r'],cwd=r).decode().splitlines()
selected=[n for n in changed if n.endswith('.R') and (r/n).is_file()]
(o/'selected.json').write_text(json.dumps(selected,indent=2)+'\n')
name='oba-r12-source-quality-first-20261217';image='4f83f7b8d585507be79c0793ed5698c425a96b342d283655319b32f90c2ee37e'
def run(label,args,allowed=(0,)):
 with(o/(label+'.stdout')).open('xb')as so,(o/(label+'.stderr')).open('xb')as se:q=subprocess.run(args,stdout=so,stderr=se)
 (o/(label+'.json')).write_text(json.dumps({'command':args,'exit':q.returncode},indent=2)+'\n');assert q.returncode in allowed,(label,q.returncode)
def inside(label,code):run(label,['podman','exec','--workdir','/work/source',name,'Rscript','--vanilla','-e',code])
run('absent',['podman','container','exists',name],(1,));run('create',['podman','create','--name',name,'--pull=never','--network=none','--read-only','--tmpfs','/work:rw,size=2g','--tmpfs','/tmp:rw,size=512m','--cpus=1','--memory=1g','--pids-limit=256',image,'sleep','infinity']);run('start',['podman','start',name]);run('inspect',['podman','inspect',name]);run('copy',['podman','cp',str(s),name+':/work/source']);run('selected-copy',['podman','cp',str(o/'selected.json'),name+':/work/selected.json'])
inside('runtime-first','print(R.version);print(sessionInfo())')
inside('parse-first','p<-list.files("packages/r",pattern="[.]R$",recursive=TRUE,full.names=TRUE);for(x in p)parse(x);cat("SOURCE PARSE",length(p),"files; no kernel/helper/test calls\\n")')
inside('style-first','R.cache::setCacheRootPath("/tmp/r-cache");p<-unlist(jsonlite::fromJSON("/work/selected.json"));styler::style_file(p)')
inside('lintr-first','p<-unlist(jsonlite::fromJSON("/work/selected.json"));n<-0L;for(x in p){z<-lintr::lint(x);if(length(z)){print(z);n<-n+length(z)}};cat("LINT COUNT",n,"\\n");stopifnot(n==0L)')
print('SOURCE quality complete; no scientific calls',flush=True)
