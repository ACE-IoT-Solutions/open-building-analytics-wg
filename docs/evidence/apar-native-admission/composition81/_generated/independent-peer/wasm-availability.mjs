import fs from 'node:fs';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const root='/tmp/oba-apar-native-admission-20261214';
const api=await import(pathToFileURL(root+'/web/pkg/oba_wasm.js').href);
api.initSync({module:fs.readFileSync(root+'/web/pkg/oba_wasm_bg.wasm')});
const cards=api.list_rules();assert.equal(cards.length,81);
const unavailable=cards.filter(c=>c.implementations.rust.status==='not_implemented');assert.equal(unavailable.length,22);
const native=cards.filter(c=>c.implementations.rust.status!=='not_implemented');assert.equal(native.length,59);
for(const c of native)api.ensure_native(c.id);
const results=[];
for(const card of unavailable){
 for(const name of ['ensure_native','run','run_source','run_apar']){
  let touched=false,error;
  const columns=new Proxy({}, {ownKeys(){touched=true;throw new Error('columns evaluated before availability')}});
  const params={};params.circular=params;
  try{
   if(name==='ensure_native')api[name](card.id);
   else if(name==='run_apar')api[name](card.id,[],columns,params,{bad:true},['mixed']);
   else api[name](card.id,[],columns,params,['mixed']);
  }catch(e){error=String(e)}
  assert.match(error,/not_implemented/);assert.equal(touched,false);
  results.push({id:card.id,api:name,error,columnsTouched:touched});
 }
}
let unknown;try{api.ensure_native('unknown.no-such-rule')}catch(e){unknown=String(e)}assert.match(unknown,/Unknown rule/);
fs.writeFileSync('/tmp/oba-apar-native-composition-peer-20261214/wasm-availability.json',JSON.stringify({catalog:81,nativePreflightPositives:59,unavailable:22,guardControls:results.length,unknown,results},null,2)+'\n');
console.log('59 positive native preflights;22 known NIM×4 APIs=88 early refusals;unknown ID refusal PASS');
