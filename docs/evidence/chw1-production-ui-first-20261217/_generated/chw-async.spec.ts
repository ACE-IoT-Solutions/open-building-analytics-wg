import {test,expect} from '@playwright/test';
import fs from 'node:fs';
const root=new URL('.',import.meta.url).pathname;
const rows=JSON.parse(fs.readFileSync(root+'fixtures.json','utf8'));
const healthy=rows.find((r:any)=>r.id==='healthy').request;
async function open(page:any){await page.goto('./#rules/openfdd.chw-1');const w=page.getByRole('region',{name:'Chilled-water native aggregate example · Level 1',exact:true});await expect(w).toBeVisible();return w;}
test('held real case fetch cannot replace newer edit or Clear',async({page})=>{
 const w=await open(page);await w.getByRole('button',{name:'Load original 66 cases',exact:true}).click();
 const select=w.getByRole('combobox',{name:'Source case',exact:true});await expect(select.locator('option')).toHaveCount(67);
 let release!:()=>void;let entered!:()=>void;let arrival=new Promise<void>(r=>entered=r);let hold=new Promise<void>(r=>release=r);
 await page.route('**/vectors/openfdd.chw-1/native/healthy/request.json',async route=>{entered();await hold;await route.continue();});
 await select.selectOption('healthy');await arrival;
 await w.getByLabel('Complete raw JSON request',{exact:true}).fill('true');release();await expect.poll(async()=>page.request.get('./vectors/openfdd.chw-1/native/healthy/request.json').then(r=>r.status())).toBe(200);
 await expect(w.getByLabel('Complete raw JSON request',{exact:true})).toHaveValue('true');await expect(w.getByRole('button',{name:'Download complete native result',exact:true})).toHaveCount(0);
 arrival=new Promise<void>(r=>entered=r);hold=new Promise<void>(r=>release=r);
 await select.selectOption('healthy');await arrival;await w.getByRole('button',{name:'Clear request and result',exact:true}).click();release();
 await expect(w.getByLabel('Complete raw JSON request',{exact:true})).toHaveValue('');await expect(w.getByRole('button',{name:'Download complete native result',exact:true})).toHaveCount(0);
 fs.writeFileSync(root+'held-case-receipt.json',JSON.stringify({realPinnedSourceFetch:true,newerEditPreserved:true,clearPreserved:true}));
});
test('held actual File.arrayBuffer cannot replace edited text Clear or disposed route',async({page})=>{
 await page.addInitScript(()=>{
  const original=File.prototype.arrayBuffer;
  (window as any).__fileHolds=[];
  File.prototype.arrayBuffer=function(){return new Promise((resolve,reject)=>{(window as any).__fileHolds.push(()=>original.call(this).then(resolve,reject));});};
 });
 const w=await open(page);let count=0;
 for(const action of ['edit','clear','route']){
  await w.getByLabel('Complete JSON request file',{exact:true}).setInputFiles({name:'held.json',mimeType:'application/json',buffer:Buffer.from(healthy)});
  await expect.poll(()=>page.evaluate(()=>(window as any).__fileHolds.length)).toBe(++count);
  if(action==='edit')await w.getByLabel('Complete raw JSON request',{exact:true}).fill('true');
  else if(action==='clear')await w.getByRole('button',{name:'Clear request and result',exact:true}).click();
  else {await page.goto('./#rules/openfdd.oa-1');await expect(w).toHaveCount(0);}
  await page.evaluate((i:number)=>(window as any).__fileHolds[i](),count-1);
  if(action!=='route'){await expect(w.getByLabel('Complete raw JSON request',{exact:true})).toHaveValue(action==='edit'?'true':'');await expect(w.getByRole('button',{name:'Download complete native result',exact:true})).toHaveCount(0);}
 }
 fs.writeFileSync(root+'held-file-receipt.json',JSON.stringify({actualFileReadsHeld:3,editClearRoutePreserved:true,scientificEvaluation:false}));
});
