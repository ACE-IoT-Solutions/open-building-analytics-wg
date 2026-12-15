import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const pkg=path.resolve(process.argv[2]||'web/pkg');
const native=await import(pathToFileURL(path.join(pkg,'oba_wasm.js')).href);
const root=process.cwd();
native.initSync({module:fs.readFileSync(path.join(pkg,'oba_wasm_bg.wasm'))});
const out=[];
for(const [api,id,folder] of [['run','g36.mzvav.fc01','g36.mzvav/fc01'],['run_source','openfdd.fc1','openfdd/fc1'],['run_apar','apar.r04','apar/r04']]){
 const dir=path.join(root,'rules',folder,'vectors');
 const choices=fs.readdirSync(dir).sort();
 if(choices.includes('fault'))choices.splice(0,0,'fault');
 let fixture;
 for(const name of choices){
  const p=path.join(dir,name);if(!fs.existsSync(path.join(p,'case.json')))continue;
  const [headers,...data]=fs.readFileSync(path.join(p,'input.csv'),'utf8').trimEnd().split(/\r?\n/).map(l=>l.split(','));
  if(data.length<2)continue;
  const c=JSON.parse(fs.readFileSync(path.join(p,'case.json'),'utf8'));
  const columns=Object.fromEntries(headers.filter(h=>!['timestamp_utc','equipment_id'].includes(h)).map(h=>[h,Float64Array.from(data.slice(0,2),r=>r[headers.indexOf(h)]===''?NaN:Number(r[headers.indexOf(h)]))]));
  fixture={caseId:name,c,columns,ids:headers.includes('equipment_id')?data.slice(0,2).map(r=>r[headers.indexOf('equipment_id')]):undefined};break;
 }
 for(const [kind,timestamps] of [['Float64Array',new Float64Array([0,60])],['plain-number-array',[0,60]],['plain-boolean-array',[false,60]],['Float32Array',new Float32Array([0,60])],['plain-text-array',['0','60']]]){
  let result;
  try{
   const args=api==='run_apar'?[id,timestamps,fixture.columns,fixture.c.params,fixture.c.aparBinding,fixture.ids]:[id,timestamps,fixture.columns,fixture.c.params,fixture.ids];
   const v=native[api](...args);result={accepted:true,timeline:Array.from(v.timeline.timestamps),summary:v.summary};
  }catch(e){result={accepted:false,error:String(e)};}
  out.push({api,id,caseId:fixture.caseId,kind,expectedAccepted:kind==='Float64Array',observed:result});
 }
}
fs.writeFileSync(process.argv[3]||'/tmp/oba-apar-native-wasm-ingress-after.json',JSON.stringify(out,null,2)+'\n');
console.log(JSON.stringify(out.map(x=>({api:x.api,kind:x.kind,accepted:x.observed.accepted,timeline:x.observed.timeline,error:x.observed.error})),null,2));

if(out.some(row=>row.observed.accepted!==row.expectedAccepted)) throw new Error('Typed timestamp API admission differs from independent hand controls');
