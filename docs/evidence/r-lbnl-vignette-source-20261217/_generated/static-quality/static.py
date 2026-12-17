from pathlib import Path
import subprocess,shutil,json,hashlib,re,sys
r=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg');o=Path(__file__).parent;s=o/'source';assert shutil.disk_usage(o).free>=3*1024**3
assert s.is_dir()  # Existing first-copy preserved; no native/container calls occurred.
for n in subprocess.check_output(['git','ls-files','packages/r'],cwd=r).decode().splitlines():
 p=r/n
 if p.is_file():q=s/n;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
sys.path.insert(0,str(r));from conformance.provenance import corpus_digest
assert corpus_digest(r,'r')==corpus_digest(s,'r')=='6cf73c0957a8355b628c9275ebcd72c80f583dd2e2c048410609646bebfc8b05'
html=(r/'packages/r/vignettes/lbnl-command-position.Rhtml').read_text();blocks=re.findall(r'<!--begin[.]rcode[^\n]*\n(.*?)end[.]rcode-->',html,re.S);assert len(blocks)==8
(o/'chunks-before.json').write_text(json.dumps(blocks)+'\n')
(o/'source-before.json').write_text(json.dumps({'source':subprocess.check_output(['git','rev-parse','HEAD'],cwd=r).decode().strip(),'corpusDigest':'6cf73c0957a8355b628c9275ebcd72c80f583dd2e2c048410609646bebfc8b05','files':{p.relative_to(s).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()for p in s.rglob('*')if p.is_file()}},indent=2)+'\n')
def run(label,args):
 with(o/(label+'.stdout')).open('xb')as so,(o/(label+'.stderr')).open('xb')as se:q=subprocess.run(args,stdout=so,stderr=se)
 (o/(label+'.json')).write_text(json.dumps({'argv':args,'exit':q.returncode},indent=2)+'\n');print(label,q.returncode,flush=True);assert q.returncode==0
name='oba-r-lbnl-vignette-current-20261217';image='4f83f7b8d585507be79c0793ed5698c425a96b342d283655319b32f90c2ee37e'
run('current-create',['podman','create','--name',name,'--pull=never','--network=none','--read-only','--tmpfs','/work:rw,size=2g','--tmpfs','/tmp:rw,size=512m','--cpus=1','--memory=1g','--pids-limit=256',image,'sleep','infinity'])
run('current-start',['podman','start',name]);run('current-inspect',['podman','inspect',name]);run('current-source-copy',['podman','cp',str(s),name+':/work/source']);run('current-chunks-copy',['podman','cp',str(o/'chunks-before.json'),name+':/work/chunks-before.json'])
code='''R.cache::setCacheRootPath("/tmp/r-cache");blocks<-jsonlite::fromJSON("/work/chunks-before.json",simplifyVector=FALSE);out<-list();n<-0L;dir.create("/work/qa-chunks");for(i in seq_along(blocks)){old<-parse(text=blocks[[i]],keep.source=FALSE);styled<-paste(styler::style_text(blocks[[i]]),collapse="\\n");stopifnot(identical(old,parse(text=styled,keep.source=FALSE)));path<-paste0("/work/qa-chunks/",i,".R");writeLines(styled,path);z<-lintr::lint(path,linters=lintr::linters_with_defaults(line_length_linter=lintr::line_length_linter(100L),object_usage_linter=NULL));if(length(z)){print(z);n<-n+length(z)};out[[i]]<-styled};jsonlite::write_json(out,"/work/chunks-styled.json",auto_unbox=TRUE,pretty=TRUE);cat("PARSE8 ASTequal;LINT",n,"\\n");stopifnot(n==0L)'''
run('current-static-first',['podman','exec',name,'Rscript','--vanilla','-e',code]);run('current-styled-export',['podman','cp',name+':/work/chunks-styled.json',str(o/'chunks-styled.json')])
print('STATIC ONLY complete; no native example/render/build yet',flush=True)
