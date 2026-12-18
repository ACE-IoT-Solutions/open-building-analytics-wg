// New artifact metadata only; scientific bytes differ solely in two attribution digests.
import {readFileSync,readdirSync,statSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {isDeepStrictEqual} from 'node:util';
import {createHash} from 'node:crypto';
const root='/tmp/oba-native-profiles-sql-portal-integration-20261216';
const out='/tmp/oba-rust-zerohex-wasm-bundle-final-20261218';
const hash=b=>createHash('sha256').update(b).digest('hex');
const save=(name,value)=>writeFileSync(join(out,name),JSON.stringify(value,null,2)+'\n',{flag:'wx'});
function* walk(p) {for(const n of readdirSync(p).sort()){const x=join(p,n);if(statSync(x).isDirectory())yield*walk(x);else yield x;}}
const paths=[...walk(join(root,'rules'))].filter(p=>p.endsWith('/card.yaml'));
const inputs=Object.fromEntries(paths.map(p=>[p,hash(readFileSync(p))]));
save('metadata-before.json',{cards:inputs,wasmSha256:hash(readFileSync(join(root,'web/pkg/oba_wasm_bg.wasm'))),observerSha256:hash(readFileSync(new URL(import.meta.url)))});
const wasm=await import(pathToFileURL(join(root,'web/pkg/oba_wasm.js')));
wasm.initSync({module:readFileSync(join(root,'web/pkg/oba_wasm_bg.wasm'))});
const actual=paths.map(p=>({path:p,value:wasm.describe(JSON.parse(readFileSync(p)).id)}));
save('metadata-actual-first.json',{list:wasm.list_rules(),actual});
for(const row of actual) if(!isDeepStrictEqual(row.value,JSON.parse(readFileSync(row.path)))) throw Error('Card metadata differs');
const checks=[['minimum-oa','preflight_minimum_oa','openfdd.oa-1'],['chilled-water','preflight_chilled_water','openfdd.chw-1'],
 ...['sched-1','sched-247','sched-motor-offhrs','short-cycle'].map(id=>[id,'preflight_schedule_runtime','openfdd.'+id])];
const outcomes=[];
for(const [id,method,selected] of checks){const value=wasm[method](selected);outcomes.push({id,method,selected,value});
 save('preflight-'+id+'-first.json',outcomes.at(-1));if(value!=='{}')throw Error('Native availability differs: '+id);}
for(const [p,h]of Object.entries(inputs))if(hash(readFileSync(p))!==h)throw Error('Card changed');
save('metadata-complete.json',{cards:actual.length,metadataPreflights:outcomes.length,kernelCalls:0,
 reuse:'Prior1005 canonical and10 zerohex bodies, supported by exact whole-WASM attribution-SHA inverse and unchanged JS/types/package files'});
console.log('Final WASM121 metadata and6 preflights PASS; zero kernel replay');
