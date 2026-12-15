import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const p='/tmp/oba-econ-worker-proof-20261215';
const apis=[];
for(const path of [p+'/baseline-pkg',p+'/package-proof/browser']){const api=await import(pathToFileURL(path+'/oba_wasm.js'));api.initSync({module:readFileSync(path+'/oba_wasm_bg.wasm')});apis.push(api)}
const [before,api]=apis,cards=api.list_rules();assert.deepEqual(cards,before.list_rules());
const native=cards.filter(c=>c.implementations.rust.status!=='not_implemented');for(const c of native)api.ensure_native(c.id);
const cases=JSON.parse(readFileSync(p+'/cases355.json'));let batch;
for(const c of cases){try{batch=new api.EconomizerBatch(c.ruleId,c.request);batch.run(c.ruleId,c.params);break}catch{batch?.free();batch=undefined}}
assert(batch);let controls=0,reads=0;
const proxy=new Proxy({},{get(){reads++;throw Error('premature request decode')}});
for(const c of cards.filter(c=>c.implementations.rust.status==='not_implemented'))for(const f of [()=>new api.EconomizerBatch(c.id,proxy),()=>batch.run(c.id,proxy),()=>api.run_economizer(c.id,proxy),()=>api.preflight_economizer(c.id,proxy)]){
 let error;try{f()}catch(e){error=JSON.parse(String(e))}assert.equal(error?.code,'not_implemented');assert.equal(error?.path,'/ruleId');controls++;
}
assert.equal(reads,0);batch.free();console.log(JSON.stringify({catalogObjectsExact:cards.length,positiveNativePreflights:native.length,unavailableApisGuardComparisons:controls,proxyReads:reads,coreFromExtractedCrate:true}));
