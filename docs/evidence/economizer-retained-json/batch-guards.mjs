import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const root='/tmp/oba-economizer-worker-performance-20261215';
const candidatePath=process.argv[2]??root+'/web/pkg';
const api=await import(pathToFileURL(candidatePath+'/oba_wasm.js'));
api.initSync({module:readFileSync(candidatePath+'/oba_wasm_bg.wasm')});
const cases=JSON.parse(readFileSync('/tmp/oba-econ-worker-proof-20261215/cases355.json'));
const capture=f=>{try{return{ok:f()}}catch(e){return{error:JSON.parse(String(e))}}};
let fresh=0,priority=0;
for(let n=1;n<=6;n++){
 const c=cases.find(c=>c.ruleId==='openfdd.econ-'+n&&!capture(()=>api.run_economizer(c.ruleId,c.request)).error);
 const request=JSON.parse(c.request),b=new api.EconomizerBatch(c.ruleId,c.request);
 const values=[{}, {confirmationSeconds:0}, {confirmationSeconds:30}, {pollSeconds:60}, false, {unknown:0}, {confirmationSeconds:0}];
 for(const params of values){
  const text=JSON.stringify(params),before=capture(()=>api.run_economizer(c.ruleId,JSON.stringify({...request,params}))),after=capture(()=>b.run(c.ruleId,text));
  assert.deepEqual(after,before);fresh++;
 }
 const malformed={...request,frame:{timestamps:['bad'],columns:{}},weather:{timestamps:['bad'],columns:{}},params:false};
 const bad=new api.EconomizerBatch(c.ruleId,JSON.stringify(malformed));
 for(const params of [false,{unknown:1},{},request.params??null]){
  const text=JSON.stringify(params);assert.deepEqual(capture(()=>bad.run(c.ruleId,text)),capture(()=>api.run_economizer(c.ruleId,JSON.stringify({...malformed,params}))));priority++;
 }
 const mismatched={...request,economizerBinding:{...request.economizerBinding,equipmentId:'OTHER'}};
 const other=new api.EconomizerBatch(c.ruleId,JSON.stringify(mismatched));
 assert.deepEqual(capture(()=>other.run(c.ruleId,'{}')),capture(()=>api.run_economizer(c.ruleId,JSON.stringify({...mismatched,params:{}}))));priority++;
 let reads=0;const proxy=new Proxy({},{get(){reads++;throw Error('read before availability')}});
 for(const id of ['unknown.rule','g36.fcu.fc01'])for(const f of [()=>new api.EconomizerBatch(id,proxy),()=>b.run(id,proxy)]){
  const got=capture(f);assert.equal(got.error.code,id==='unknown.rule'?'unknown_rule':'not_implemented');priority++;
 }
 assert.equal(reads,0);b.free();bad.free();other.free();
}
console.log(JSON.stringify({freshParameterComparisons:fresh,typedPriorityComparisons:priority,unknownAndUnavailableBeforeJsDecode:true,invalidParametersBeforeBadHistoryAndWeather:true,newBindingsAndSourcesChecked:true,recoveryAfterParameterRefusal:true}));
