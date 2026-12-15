import assert from 'node:assert/strict';
import {readFileSync,readdirSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const root='/tmp/oba-apar-output-buffers-20261215';
const baseline='/tmp/oba-apar-output-proof-20261215/baseline-pkg';
const candidate=root+'/web/pkg';
const apis=[];
for(const path of [baseline,candidate]){
 const api=await import(pathToFileURL(path+'/oba_wasm.js'));
 api.initSync({module:readFileSync(path+'/oba_wasm_bg.wasm')});apis.push(api);
}
let count=0;
for(const rule of readdirSync(root+'/rules/apar').sort()){
 for(const vector of readdirSync(root+'/rules/apar/'+rule+'/vectors').sort()){
  const path=root+'/rules/apar/'+rule+'/vectors/'+vector;
  const c=JSON.parse(readFileSync(path+'/case.json'));
  const [headers,...rows]=readFileSync(path+'/input.csv','utf8').trim().split(/\r?\n/).map(r=>r.split(','));
  const times=apis[0].apar_utc_seconds(rows.map(r=>r[0]));
  const labels=headers.includes('equipment_id')?rows.map(r=>r[headers.indexOf('equipment_id')]):undefined;
  const columns=Object.fromEntries(headers.slice(1).filter(h=>h!=='equipment_id').map(h=>[h,Float64Array.from(rows.map(r=>r[headers.indexOf(h)]===''?NaN:Number(r[headers.indexOf(h)])))]));
  const outputs=apis.map(api=>{const batch=new api.AparBatch('apar.'+rule,times,columns,labels);try{return batch.run('apar.'+rule,c.params,c.aparBinding)}finally{batch.free()}});
  assert.deepEqual(outputs[1],outputs[0],rule+'/'+vector);
  const series=o=>({raw:o.raw,confirmed:o.confirmed,...Object.fromEntries(Object.entries(o.timeline).map(([k,v])=>['timeline.'+k,v])),...Object.fromEntries(Object.entries(o.diagnostics).map(([k,v])=>['diagnostics.'+k,v]))});
  const [before,after]=outputs.map(series);
  assert.deepEqual(Object.keys(after),Object.keys(before));
  for(const key of Object.keys(before))assert.deepEqual(new Uint8Array(after[key].buffer,after[key].byteOffset,after[key].byteLength),new Uint8Array(before[key].buffer,before[key].byteOffset,before[key].byteLength),rule+'/'+vector+'/'+key);
  count++;
 }
}
assert.equal(count,351);console.log(JSON.stringify({cases:count,fullOutputDeepEqual:true,baseline,candidate}));
