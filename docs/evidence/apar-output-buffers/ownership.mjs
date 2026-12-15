import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const root='/tmp/oba-apar-output-buffers-20261215';
const api=await import(pathToFileURL(root+'/web/pkg/oba_wasm.js'));
api.initSync({module:readFileSync(root+'/web/pkg/oba_wasm_bg.wasm')});
const f=JSON.parse(readFileSync('/tmp/oba-apar-output-proof-20261215/fixtures.json'))[24];
const arrays=o=>[o.raw,o.confirmed,...Object.values(o.timeline),...Object.values(o.diagnostics)];
const bytes=a=>new Uint8Array(a.buffer,a.byteOffset,a.byteLength).slice();
for(const n of [0,1,2000]){
 const b=new api.AparBatch(f.ruleId,Float64Array.from({length:n},(_,i)=>1767225600+i*60),Object.fromEntries(Object.entries(f.columns).map(([k,v])=>[k,new Float64Array(n).fill(v)])),new Array(n).fill(f.binding.equipmentId));
 const first=b.run(f.ruleId,f.params,f.binding),second=b.run(f.ruleId,f.params,f.binding);
 const views=arrays(first),buffers=[...new Set(views.map(a=>a.buffer))];
 assert.equal(buffers.length,2);assert(views.every(a=>a.length===n));
 assert(arrays(second).every(a=>!buffers.includes(a.buffer)));
 for(let i=0;i<views.length;i++)for(let j=i+1;j<views.length;j++){
  const a=views[i],c=views[j];if(a.buffer===c.buffer)assert(a.byteOffset+a.byteLength<=c.byteOffset||c.byteOffset+c.byteLength<=a.byteOffset);
 }
 const original=views.map(bytes);
 if(n)for(let index=0;index<views.length;index++){
  const v=views[index],saved=v[0];v[0]=v instanceof Int8Array?42:123.456;
  for(let j=0;j<views.length;j++)if(j!==index)assert.deepEqual(bytes(views[j]),original[j]);
  v[0]=saved;
 }
 const sent=structuredClone(first,{transfer:buffers});
 assert(views.every(a=>a.byteLength===0));
 arrays(sent).forEach((v,i)=>assert.deepEqual(bytes(v),original[i]));
 const third=b.run(f.ruleId,f.params,f.binding);arrays(third).forEach((v,i)=>assert.deepEqual(bytes(v),bytes(arrays(second)[i])));
 b.free();arrays(sent).forEach((v,i)=>assert.deepEqual(bytes(v),original[i]));
}
console.log(JSON.stringify({rows:[0,1,2000],buffersPerRun:2,disjointRanges:true,independentElementMutation:true,freshRunBuffers:true,uniqueTransferDetachesAllViews:true,transferPreservesAllBytes:true,transferredDataSurvivesFurtherRunAndBatchFree:true}));
