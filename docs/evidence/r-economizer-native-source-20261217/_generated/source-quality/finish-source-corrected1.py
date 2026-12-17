from pathlib import Path
import json, subprocess
out=Path(__file__).parent
name='oba-r-economizer-source-quality-first-20261217'
def run(label,args):
 with (out/(label+'.stdout')).open('xb') as so,(out/(label+'.stderr')).open('xb') as se:
  r=subprocess.run(args,stdout=so,stderr=se)
 (out/(label+'.json')).write_text(json.dumps({'command':args,'exit':r.returncode},indent=2)+'\n')
 assert r.returncode == 0,(label,r.returncode)
def inside(label,code): run(label,['podman','exec','--workdir','/work/source',name,'Rscript','--vanilla','-e',code])
prefix='pins<-jsonlite::fromJSON("/work/eco-pins.json",simplifyVector=FALSE)$sourceFiles; paths<-names(pins); paths<-paths[grepl("[.]R$",paths)]; '
inside('format-token-witness-corrected1',prefix+'''tokens<-function(p){d<-getParseData(parse(p,keep.source=TRUE));d<-d[d$terminal & !d$token %in% c("COMMENT","'{'","'}'","';'"),];d<-d[order(d$line1,d$col1),c("token","text")];rownames(d)<-NULL;d}; for(p in paths){a<-tokens(file.path("/work/before",p));b<-tokens(p);stopifnot(identical(a,b));cat(p,"EXACT tokens except braces/comments/semicolon separators\\n")}; cat("Tool-added singleton braces require source review; no claim AST byte identity\\n")''')
inside('lintr-first',prefix+'issues<-unlist(lapply(paths,function(p) lintr::lint(p)),recursive=FALSE); print(issues); stopifnot(length(issues)==0)')
inside('roxygen-first','roxygen2::roxygenise("packages/r"); cat("ROXYGEN generated docs/NAMESPACE only\\n")')
inside('manifest-first','source("packages/r/R/provenance.R"); m<-.oba_source_manifest(getwd()); jsonlite::write_json(m,"packages/r/inst/source-manifest.json",auto_unbox=TRUE,pretty=TRUE); cat("SOURCE manifest functions",length(m$functions),"\\n")')
run('export-after',['podman','cp',name+':/work/source/packages/r',str(out/'package-after')])
print('Source quality/generation complete; no scientific calls',flush=True)
