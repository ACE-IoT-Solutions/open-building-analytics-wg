import {readFileSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const path=process.argv[2],out=process.argv[3];
const api=await import(pathToFileURL(path+'/oba_wasm.js'));
api.initSync({module:readFileSync(path+'/oba_wasm_bg.wasm')});
const reports=[];
for(const f of JSON.parse(readFileSync('/tmp/oba-apar-output-proof-20261215/fixtures.json'))){
 const n=2000;
 const b=new api.AparBatch(f.ruleId,Float64Array.from({length:n},(_,i)=>1767225600+i*60),Object.fromEntries(Object.entries(f.columns).map(([k,v])=>[k,new Float64Array(n).fill(v)])),new Array(n).fill(f.binding.equipmentId));
 const o=b.run(f.ruleId,f.params,f.binding);b.free();
 const arrays=[o.raw,o.confirmed,...Object.values(o.timeline),...Object.values(o.diagnostics)];
 const buffers=[...new Set(arrays.map(a=>a.buffer))];
 reports.push({ruleId:f.ruleId,rows:n,series:arrays.length,buffers:buffers.length,bytes:buffers.reduce((s,b)=>s+b.byteLength,0),seriesBytes:arrays.reduce((s,a)=>s+a.byteLength,0)});
}
writeFileSync(out,JSON.stringify(reports,null,2)+'\n');
