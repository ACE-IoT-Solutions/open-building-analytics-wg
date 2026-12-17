import {test,expect} from '@playwright/test';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const root=new URL('.',import.meta.url).pathname;
for(const [variant,port] of [['nim',4365],['badcard',4366]] as const)test(`actual ${variant} compiled profile boot refuses before file or case access`,async({page})=>{
 await page.addInitScript(()=>{
  (window as any).__negative={fileReads:0,fetches:[],posts:[]};const original=window.fetch,WorkerOriginal=window.Worker;
  window.fetch=(...args)=>{(window as any).__negative.fetches.push(String(args[0]));return original(...args);};
  File.prototype.arrayBuffer=function(){(window as any).__negative.fileReads++;throw Error('poison file payload reached');};
  window.Worker=class extends WorkerOriginal{postMessage(data:any){(window as any).__negative.posts.push(data);super.postMessage(data);}};
 });
 await page.goto(`http://127.0.0.1:${port}/#rules/openfdd.chw-1`);const w=page.getByRole('region',{name:'Chilled-water native aggregate example · Level 1',exact:true});await expect(w).toBeVisible();
 await w.getByRole('button',{name:'Load original 66 cases',exact:true}).click();await expect(w.getByRole('alert')).toContainText('profile_unavailable');await expect(w.getByRole('combobox',{name:'Source case',exact:true}).locator('option')).toHaveCount(1);
 await w.getByLabel('Complete JSON request file',{exact:true}).setInputFiles({name:'poison.json',mimeType:'application/json',buffer:Buffer.from([255,0,123])});await expect(w.getByRole('alert')).toContainText('profile_unavailable');
 const waiting=page.waitForEvent('download');await w.getByRole('button',{name:'Download native refusal',exact:true}).click();const d=await waiting;await d.saveAs(root+`negative-${variant}-refusal.json`);const actual=JSON.parse(fs.readFileSync(root+`negative-${variant}-refusal.json`,'utf8'));const expected=JSON.parse(fs.readFileSync(`/tmp/oba-chw-wasm-physical-negatives-20261217/${variant}/known-selector-poison-payload.json`,'utf8'));assert.deepStrictEqual(actual,expected);
 const ledger=await page.evaluate(()=>(window as any).__negative);fs.writeFileSync(root+`negative-${variant}-ledger.json`,JSON.stringify(ledger,null,2));expect(ledger.fileReads).toBe(0);expect(ledger.fetches.filter((url:string)=>url.includes('chw1-aggregate')||url.includes('/vectors/'))).toEqual([]);expect(ledger.posts.some((row:any)=>row.type==='boot')).toBe(true);expect(ledger.posts.some((row:any)=>row.type==='evaluate')).toBe(false);await expect(w.getByRole('button',{name:'Download complete native result',exact:true})).toHaveCount(0);
});
