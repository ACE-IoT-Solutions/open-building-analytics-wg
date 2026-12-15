const fs=require('fs'),w=require(process.argv[2]);
const qs=fs.readFileSync('/tmp/oba-economizer-overlay-replay-355-20261215/requests.jsonl','utf8').trim().split('\n').map(JSON.parse),records=[];let getters=0;
const poison=new Proxy({},{get(){getters++;throw Error('getter')}});
function check(name,fn,code,path){let e;try{fn()}catch(x){try{e=JSON.parse(String(x))}catch(_){e={code:'untyped'}}}records.push({name,pass:e?.code===code&&e?.path===path,actual:e??null});}
for(const api of ['run_economizer','preflight_economizer']){
 for(const [id,code] of [['unknown.rule','unknown_rule'],['vpacc.airflow','not_implemented'],['g36.mzvav.fc01','unknown_rule']])
  for(const x of [false,0,'',null,poison])check(`${api}:${id}:${typeof x}`,()=>w[api](id,x),code,'/ruleId');
 for(let n=1;n<=6;n++){
  const id=`openfdd.econ-${n}`;let q=structuredClone(qs.find(q=>q.ruleId===id));
  for(const x of [false,0,null,poison])check(`${api}:${id}:ABI:${typeof x}`,()=>w[api](id,x),'invalid_input','/input');
  q.ruleId='unknown.rule';check(`${api}:${id}:identity`,()=>w[api](id,JSON.stringify(q)),'invalid_input','/ruleId');
  q=structuredClone(qs.find(q=>q.ruleId===id));q.params=false;q.economizerBinding=null;q.frame=null;
  check(`${api}:${id}:params-first`,()=>w[api](id,JSON.stringify(q)),'invalid_parameter','/params');
 }
}
const out={passed:records.filter(r=>r.pass).length,failed:records.filter(r=>!r.pass).length,getters,records};fs.writeFileSync(process.argv[3],JSON.stringify(out,null,2)+'\n');if(out.failed||getters)process.exitCode=1;
