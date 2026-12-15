import fs from 'node:fs';
import assert from 'node:assert/strict';
import init,* as api from './wasm/oba_wasm.js';
const root='/tmp/oba-vpacc-json-kind-proof-20261215/';
const controls=[
 ['escaped-object',String.raw`{"params":{"coverageFloor":{"$serde_json::private::Numb\u0065r":"0.5"}}}`,'invalid_parameter','/params/coverageFloor'],
 ['object-private-first',String.raw`{"params":{"coverageFloor":{"$serde_json::private::Number":"0.5","z":0}}}`,'invalid_parameter','/params/coverageFloor'],
 ['object-private-last',String.raw`{"params":{"coverageFloor":{"z":0,"$serde_json::private::Number":"0.5"}}}`,'invalid_parameter','/params/coverageFloor'],
 ['duplicate-container-last-object',String.raw`{"params":{"coverageFloor":0},"params":{"coverageFloor":{"$serde_json::private::Number":"0.5"}}}`,'invalid_parameter','/params/coverageFloor'],
 ['duplicate-container-last-scalar',String.raw`{"params":{"coverageFloor":{"$serde_json::private::Number":"0.5"}},"params":{"coverageFloor":0}}`,'invalid_configuration','/vpaccBinding'],
 ['newline-escaped-pointer-lexical',String.raw`{"params":{"z":0,"a/b~\n":0}}`,'invalid_parameter','/params/a~1b~0\n'],
 ['huge-exponent',String.raw`{"params":{"coverageFloor":1e999}}`,'invalid_parameter','/params/coverageFloor'],
 ['huge-int',String.raw`{"params":{"coverageFloor":9007199254740993}}`,'invalid_parameter','/params/coverageFloor'],
 ['tiny-negative-signed-zero',String.raw`{"params":{"coverageFloor":-1e-999}}`,'invalid_configuration','/vpaccBinding'],
 ['signed-zero',String.raw`{"params":{"coverageFloor":-0.0}}`,'invalid_configuration','/vpaccBinding'],
];
// Expected source-owned refusals are persisted before initializing/querying the engine.
fs.writeFileSync(root+'transport-edge-controls.json',JSON.stringify(controls,null,2)+'\n');
await init({module_or_path:fs.readFileSync(new URL('./wasm/oba_wasm_bg.wasm',import.meta.url))});
const actual=[];
for(const [name,raw,code,path] of controls){const value=JSON.parse(api.run_vpacc('vpacc.airflow',raw));assert.deepEqual(value.error,{code,path},name);actual.push({name,actual:value});}
let reads=0;const proxy=new Proxy({},{get(){reads++;throw Error('caller accessed')}});
for(const id of ['vpacc.missing','g36.fcu.fc01']){
 const value=JSON.parse(api.run_vpacc(id,proxy));
 assert.equal(value.error.code,id==='vpacc.missing'?'unknown_rule':'unknown_rule');
}
for(const f of [()=>api.run_economizer('unknown.rule',proxy),()=>api.preflight_economizer('g36.fcu.fc01',proxy),()=>new api.EconomizerBatch('unknown.rule',proxy)]){
 try{f();assert.fail('must refuse')}catch(e){assert.match(String(e),/unknown_rule|not_implemented/);}
}
assert.equal(reads,0);
fs.writeFileSync(root+'transport-edge-actual.json',JSON.stringify({controls:actual,callerPropertyReads:reads},null,2)+'\n');
console.log(JSON.stringify({sourceOwnedEdgeControls:actual.length,callerPropertyReads:reads}));
