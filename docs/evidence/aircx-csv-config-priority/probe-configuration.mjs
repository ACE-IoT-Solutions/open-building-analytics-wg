// Configuration ABI controls only. No invented frames or detector expectations.
import {readFileSync,readdirSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const root=resolve(process.argv[2]),positive=process.argv[4]==='positive',rows=[];
const wasm=await import(pathToFileURL(resolve(root,'web/pkg/oba_wasm.js')));
wasm.initSync({module:readFileSync(resolve(root,'web/pkg/oba_wasm_bg.wasm'))});
for(const folder of readdirSync(resolve(root,'rules/aircx'))) {
 const dir=resolve(root,'rules/aircx',folder),card=JSON.parse(readFileSync(resolve(dir,'card.yaml')));
 const b=JSON.parse(readFileSync(resolve(dir,'vectors',card.workedExample,'case.json'))).binding;
 const controls=[[JSON.stringify({aircx_binding:b}),positive?{identityColumn:b.identityColumn}:{error:{code:'not_implemented',path:'/conditionId'}}]];
 for(const value of [null,true,{},'bad JSON'])controls.push([value,{error:{code:positive?'invalid_shape':'not_implemented',path:positive?'/request':'/conditionId'}}]);
 if(positive)for(const[text,code,path]of[
  [JSON.stringify({aircx_binding:{...b,profileId:'bad'},parameters:{bad:1}}),'unsupported_profile','/binding/profileId'],
  [JSON.stringify({aircx_binding:b,parameters:{bad:1}}),'invalid_configuration','/parameters/bad'],
  [`{"aircx_binding":${JSON.stringify(b)},"parameters":{"minimumSamples":1e400}}`,'invalid_configuration','/parameters/minimumSamples']
 ])controls.push([text,{error:{code,path}}]);
 for(const[input,expected]of controls){const actual=JSON.parse(wasm.preflight_aircx_configuration(card.id,input));assert.deepEqual(actual,expected);rows.push({id:card.id,actual});}
}
assert.deepEqual(JSON.parse(wasm.preflight_aircx_configuration('unknown',null)),{error:{code:'unknown_rule',path:'/conditionId'}});
writeFileSync(process.argv[3],JSON.stringify({positive,count:rows.length+1,rows},null,2)+'\n');console.log(rows.length+1,'passed');
