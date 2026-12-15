const fs = require('node:fs'), assert = require('node:assert/strict');
const {spawnSync} = require('node:child_process');
const real = require('/tmp/oba-aircx-wasm-unavailable-current-20261215/oba_wasm.js');
const pos = require('/tmp/oba-aircx-wasm-positive-current-20261215/oba_wasm.js');
const ids = Object.keys(JSON.parse(fs.readFileSync('packages/rust/crates/oba-rules/src/aircx/data/conditions.json')));
const records = [];
function check(id, actual, code, path) {assert.deepEqual(actual,{error:{code,path}});records.push({id,actual});}
for(const id of ids) {
 let gets=0;const proxy=new Proxy({}, {get(){gets++;throw Error('read');}});
 check('wasm-'+id,JSON.parse(real.run_aircx(id,proxy)),'not_implemented','/conditionId');assert.equal(gets,0);
 const r=spawnSync('target/debug/oba-cli',['aircx','--rule',id,'--request','/missing/file'],{encoding:'utf8'});
 assert.equal(r.status,2);check('cli-'+id,JSON.parse(r.stdout),'not_implemented','/conditionId');
}
check('unknown',JSON.parse(real.run_aircx('not.a.rule',undefined)),'unknown_rule','/conditionId');
const req=JSON.parse(fs.readFileSync('/tmp/oba-aircx-rust-production-replay-current-20261215/requests.jsonl','utf8').split('\n').find(l=>l.includes('aircx.econ.insufficient-economizing')));
const id=req.conditionId;delete req.conditionId;
function probe(name,edit,code,path) {const r=structuredClone(req);edit(r);check(name,JSON.parse(pos.run_aircx(id,JSON.stringify(r))),code,path);}
probe('binding-before-input',r=>{r.aircx_binding=null;r.parameters={bad:1};r.frame=null;},'invalid_configuration','/binding');
probe('params-before-input',r=>{r.parameters={bad:1};r.frame=null;},'invalid_configuration','/parameters/bad');
for(const [i,value] of [[],{}].entries()) {
 probe('proof-'+i,r=>{r.aircx_binding.proof.kind=value;},'invalid_configuration','/binding/proof/kind');
 probe('method-'+i,r=>{r.aircx_binding.economizerMethod=value;},'invalid_configuration','/binding/economizerMethod');
}
probe('submicro',r=>{r.frame.rows=r.frame.rows.slice(0,2);r.frame.rows[0]={values:r.frame.rows[0].values,timestampUtc:'1970-01-01T00:00:00Z'};r.frame.rows[1]={values:r.frame.rows[1].values,timestampUtc:'1970-01-01T00:01:00.0000001Z'};},'invalid_timestamp','/input/rows/1/timestamp');
probe('original-labels',r=>{const k=r.aircx_binding.identityColumn;r.aircx_binding.equipmentId='01';r.frame.rows=r.frame.rows.slice(0,2);r.frame.rows[0].values[k]='01';r.frame.rows[1].values[k]='1';},'mixed_equipment',`/input/rows/1/values/${req.aircx_binding.identityColumn}`);
check('object',JSON.parse(pos.run_aircx(id,{})),'invalid_shape','/request');
check('bad-json',JSON.parse(pos.run_aircx(id,'{')),'invalid_shape','/request');
fs.writeFileSync('/tmp/oba-aircx-rust-boundary-controls-20261215.json',JSON.stringify({count:records.length,passed:records.length,records},null,2)+'\n');console.log(records.length+' passed');
