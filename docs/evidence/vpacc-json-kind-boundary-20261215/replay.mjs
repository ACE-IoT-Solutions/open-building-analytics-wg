import assert from 'node:assert/strict';
import fs from 'node:fs';
import init,* as api from './wasm/oba_wasm.js';
import initOld,* as old from '/tmp/oba-vpacc-native-production-20261215/web/pkg/oba_wasm.js';
await init({module_or_path:fs.readFileSync(new URL('./wasm/oba_wasm_bg.wasm',import.meta.url))});
await initOld({module_or_path:fs.readFileSync('/tmp/oba-vpacc-native-production-20261215/web/pkg/oba_wasm_bg.wasm')});
const cap=f=>{try{return {ok:f()}}catch(e){return {error:JSON.parse(String(e))}}};
const root='/tmp/oba-vpacc-json-kind-proof-20261215/';
let count=0;
const vp=[];
for(const raw of fs.readFileSync('/tmp/oba-vpacc-first-native-replay-20261215/requests.jsonl','utf8').trim().split('\n')){
 const id=JSON.parse(raw).ruleId,a=cap(()=>api.run_vpacc(id,raw)),b=cap(()=>old.run_vpacc(id,raw));
 assert.deepEqual(a,b,`VP ${count++}`);vp.push(a);
}
assert.equal(count,85);
fs.writeFileSync(root+'vp85-actual.jsonl',vp.map(x=>x.ok).join('\n')+'\n');
const cases=JSON.parse(fs.readFileSync('/tmp/oba-econ-worker-proof-20261215/cases355.json'));
for(const c of cases){
 const before=cap(()=>old.run_economizer(c.ruleId,c.request));
 assert.deepEqual(cap(()=>api.run_economizer(c.ruleId,c.request)),before,`Econ direct ${count}`);
 const batch=new api.EconomizerBatch(c.ruleId,c.request);
 assert.deepEqual(cap(()=>batch.run(c.ruleId,c.params)),before,`Econ retained ${count}`);batch.free();count++;
}
assert.equal(count,440);
const controls=JSON.parse(fs.readFileSync('/tmp/oba-vpacc-ordinary-json-kind-probe-20261215/controls.json'));
const fixed=[];
for(const c of controls){const a=JSON.parse(api.run_vpacc('vpacc.airflow',c.request));assert.deepEqual(a,c.expected);fixed.push({id:c.id,actual:a});}
for(const c of JSON.parse(fs.readFileSync(root+'econ-controls.json'))){
 const batch=new api.EconomizerBatch(c.rule,'{}');
 const actual={direct:cap(()=>api.run_economizer(c.rule,c.request)),preflight:cap(()=>api.preflight_economizer(c.rule,c.request)),retained:cap(()=>batch.run(c.rule,JSON.stringify(JSON.parse(c.request).params)))};
 for(const x of Object.values(actual)) {assert.equal(x.error.code,c.expected.code);assert.equal(x.error.path,c.expected.path);}
 assert.deepEqual(cap(()=>batch.run(c.rule,'{}')),cap(()=>api.run_economizer(c.rule,'{}')));
 batch.free(); fixed.push({id:c.id,actual});
}
fs.writeFileSync(root+'corrected-controls.json',JSON.stringify(fixed,null,2)+'\n');
console.log(JSON.stringify({vp85RawByteExact:true,econ355DirectAndRetainedRawByteExact:true,correctedControls:fixed.length,freshRecoveryAfterObjectRefusal:true}));
