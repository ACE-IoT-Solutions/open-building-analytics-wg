import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const proof='/tmp/oba-econ-worker-proof-20261215';
const baseline=await import(pathToFileURL(proof+'/baseline-pkg/oba_wasm.js'));
const candidatePath=process.argv[2]??'/tmp/oba-economizer-worker-performance-20261215/web/pkg';
const candidate=await import(pathToFileURL(candidatePath+'/oba_wasm.js'));
for(const [api,path] of [[baseline,proof+'/baseline-pkg'],[candidate,candidatePath]])api.initSync({module:readFileSync(path+'/oba_wasm_bg.wasm')});
const result=f=>{try{return{ok:f()}}catch(e){return{error:JSON.parse(String(e))}}};
let count=0;
for(const c of JSON.parse(readFileSync(proof+'/cases355.json'))){
 const before=result(()=>baseline.run_economizer(c.ruleId,c.request));
 const direct=result(()=>candidate.run_economizer(c.ruleId,c.request));
 const batch=result(()=>{const b=new candidate.EconomizerBatch(c.ruleId,c.request);try{return b.run(c.ruleId,c.params)}finally{b.free()}});
 assert.deepEqual(direct,before,'direct'+count);assert.deepEqual(batch,before,'prepared'+count);count++;
}
assert.equal(count,355);console.log(JSON.stringify({cases:count,directRawJsonByteExact:true,batchRawJsonByteExact:true,fullTypedFailureEnvelopesExact:true,lexicalParameterFragmentsPreserved:true}));
