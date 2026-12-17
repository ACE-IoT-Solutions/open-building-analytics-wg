import {test,expect,type Page,type Locator} from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
const inputRoot=new URL('.',import.meta.url).pathname;
const root=inputRoot+'corrected-discoveryfixed/';fs.mkdirSync(root,{recursive:true});
const rows=JSON.parse(fs.readFileSync(inputRoot+'fixtures.json','utf8'));
const row=(id:string)=>{const r=rows.find((r:any)=>r.id===id);assert(r);return r;};
const sha=(b:any)=>crypto.createHash('sha256').update(b).digest('hex');
async function open(page:Page){
 await page.addInitScript(()=>{
  const Original=window.Worker;
  (window as any).__chwWorkers=[];(window as any).__chwEvents=[];
  window.Worker=class extends Original{
   constructor(url:any,opts:any){super(url,opts);if(String(url).includes('chilledWater')){
    (window as any).__chwWorkers.push(this);(window as any).__chwEvents.push({kind:'worker',url:String(url)});
    this.addEventListener('message',e=>(window as any).__chwEvents.push({kind:'reply',data:e.data}));}}
   postMessage(data:any){if((window as any).__chwWorkers.includes(this))(window as any).__chwEvents.push({kind:'post',data});super.postMessage(data);}
   terminate(){(window as any).__chwEvents.push({kind:'terminate'});super.terminate();}
  };
 });
 await page.goto('./#rules/openfdd.chw-1');
 const w=page.getByRole('region',{name:'Chilled-water native aggregate example · Level 1',exact:true});await expect(w).toBeVisible();return w;
}
async function download(page:Page,w:Locator,button:string,name:string){
 const pending=page.waitForEvent('download');await w.getByRole('button',{name:button,exact:true}).click();const d=await pending;await d.saveAs(root+name);return fs.readFileSync(root+name);
}
async function run(page:Page,w:Locator,id:string){
 const r=row(id);await w.getByLabel('Complete raw JSON request',{exact:true}).fill(r.request);
 await w.getByRole('button',{name:'Evaluate aggregate',exact:true}).click();
 await expect(w.getByText(r.expected.error ? `Native request refused: ${r.expected.error.code}; no partial group result.` : 'Complete native result ready.',{exact:true})).toBeVisible();
 const b=await download(page,w,'Download complete native result','actual-'+id+'.json');assert.deepStrictEqual(JSON.parse(b.toString()),r.expected);
 const q=await download(page,w,'Download exact request','request-'+id+'.json');assert.equal(q.toString(),r.request);return r;
}
test.beforeEach(async({page})=>{
 (page as any).__qa={outbound:[],pageErrors:[]};
 page.on('pageerror',error=>(page as any).__qa.pageErrors.push(String(error)));
 page.on('request',request=>{const u=new URL(request.url());if(!['127.0.0.1','localhost',''].includes(u.hostname))(page as any).__qa.outbound.push(request.url());});
});
test.afterEach(async({page},info)=>{
 fs.writeFileSync(root+`browser-observations-${info.testId}.json`,JSON.stringify((page as any).__qa,null,2));
 expect((page as any).__qa.outbound).toEqual([]);expect((page as any).__qa.pageErrors).toEqual([]);
 try{fs.writeFileSync(root+`events-${info.testId}.json`,JSON.stringify(await page.evaluate(()=>(window as any).__chwEvents??[]),null,2));}catch(e){fs.writeFileSync(root+`events-read-error-${info.testId}.txt`,String(e));}
});
test('literal66 picker198 assets SHA links and actual anchor download',async({page,request})=>{
 const w=await open(page);expect(await page.evaluate(()=>(window as any).__chwWorkers.length)).toBe(0);
 await w.getByRole('button',{name:'Load original 66 cases',exact:true}).click();
 const select=w.getByRole('combobox',{name:'Source case',exact:true});await expect(select.locator('option')).toHaveCount(67);
 const links=page.locator('a[href*="vectors/openfdd.chw-1/native/"]');expect(await links.count()).toBe(198);
 const ledger=[];
 for(const r of rows)for(const n of ['case','request','expected']){
  const url=`./vectors/openfdd.chw-1/native/${r.id}/${n}.json`;const response=await request.get(url);expect(response.ok()).toBe(true);const b=await response.body();assert.equal(sha(b),r.files[n].sha256);ledger.push({id:r.id,name:n,sha256:sha(b)});
 }
 fs.writeFileSync(root+'assets198.json',JSON.stringify(ledger,null,2));
 const pending=page.waitForEvent('download');await page.locator('a[href="./vectors/openfdd.chw-1/native/healthy/request.json"]').click();const d=await pending;await d.saveAs(root+'anchor-healthy-request.json');assert.equal(sha(fs.readFileSync(root+'anchor-healthy-request.json')),row('healthy').files.request.sha256);
 await select.selectOption('healthy');await expect(w.getByLabel('Complete raw JSON request',{exact:true})).toHaveValue(row('healthy').request);
 const events=await page.evaluate(()=>(window as any).__chwEvents);assert(events.some((e:any)=>e.kind==='reply'&&e.data.result?.ready===true));
});
test('frozen native envelopes exact five fields null empty source IDs empty batch and atomic22003',async({page})=>{
 const w=await open(page);
 for(const id of ['healthy','null-empty-ordinary-all-resolved-null','empty-text-source-label','empty','whole-batch-atomic-overflow']){
  const r=await run(page,w,id);
  if(r.expected.error){await expect(w.getByText('22003',{exact:true})).toBeVisible();await expect(w.locator('tbody tr')).toHaveCount(0);}
  else if(r.expected.groups.length){
   await expect(w.locator('thead th')).toHaveCount(7);await expect(w.locator('tbody tr')).toHaveCount(r.expected.groups.length);
   for(const name of ['equipment_id','fault_hours','covered_hours','active_hours','fault_pct'])await expect(w.getByRole('columnheader',{name,exact:true})).toBeVisible();
  }else await expect(w.getByText('The complete batch contains zero source groups.',{exact:true})).toBeVisible();
 }
});
test('original file bytes CRLF decimal text invalidUTF8 and loneUTF16 native refusals and downloads',async({page})=>{
 const w=await open(page);const original=row('healthy').request.replaceAll('\n','\r\n');
 await w.getByLabel('Complete JSON request file',{exact:true}).setInputFiles({name:'original.json',mimeType:'application/json',buffer:Buffer.from(original)});
 await expect(w.getByLabel('Complete raw JSON request',{exact:true})).toHaveValue(original.replaceAll('\r\n','\n'));
 await w.getByRole('button',{name:'Evaluate aggregate',exact:true}).click();await expect(w.getByText('Complete native result ready.',{exact:true})).toBeVisible();
 const q=await download(page,w,'Download exact request','file-original-request.json');assert.equal(q.toString(),original);
 const b=await download(page,w,'Download complete native result','file-original-result.json');assert.deepStrictEqual(JSON.parse(b.toString()),row('healthy').expected);
 await w.getByLabel('Complete JSON request file',{exact:true}).setInputFiles({name:'invalid.json',mimeType:'application/json',buffer:Buffer.from([0xff,0,123])});
 await expect(w.getByText('The file is not valid UTF-8.',{exact:false})).toBeVisible();await expect(w.getByRole('button',{name:'Download complete native result',exact:true})).toHaveCount(0);
 await w.getByRole('button',{name:'Evaluate aggregate',exact:true}).click();await expect(w.getByText('strict_json',{exact:true})).toBeVisible();
 const bad=await download(page,w,'Download exact request','invalid-utf8-request.json');assert.deepStrictEqual([...bad],[255,0,123]);
 const err=await download(page,w,'Download complete native result','invalid-utf8-response.json');assert.equal(JSON.parse(err.toString()).error.code,'strict_json');
 await w.getByLabel('Complete raw JSON request',{exact:true}).evaluate((node:any)=>{node.value='"'+String.fromCharCode(0xd800)+'"';node.dispatchEvent(new Event('input',{bubbles:true}));});await w.getByRole('button',{name:'Evaluate aggregate',exact:true}).click();await expect(w.getByText('strict_json',{exact:true})).toBeVisible();
 const raw=await download(page,w,'Download complete native result','lone-utf16-response.json');assert.equal(JSON.parse(raw.toString()).error.code,'strict_json');
});
test('actual ownership edit clear route and staleRPC error invalidate exports with fresh recovery',async({page})=>{
 const w=await open(page);await run(page,w,'healthy');await w.getByLabel('Complete raw JSON request',{exact:true}).fill('true');await expect(w.getByRole('button',{name:'Download complete native result',exact:true})).toHaveCount(0);
 await run(page,w,'healthy');
 await page.evaluate(()=>{const workers=(window as any).__chwWorkers;workers.at(-1).postMessage({id:99999,type:'export',token:'deliberately-stale'});});
 await expect(w.getByRole('button',{name:'Download complete native result',exact:true})).toHaveCount(0);await expect(w.getByRole('alert')).toContainText('stale_snapshot');
 await run(page,w,'healthy');await w.getByRole('button',{name:'Clear request and result',exact:true}).click();await expect(w.getByLabel('Complete raw JSON request',{exact:true})).toHaveValue('');await expect(w.getByRole('button',{name:'Download complete native result',exact:true})).toHaveCount(0);
 await run(page,w,'healthy');const before=await page.evaluate(()=>(window as any).__chwEvents.filter((e:any)=>e.kind==='terminate').length);await page.goto('./#rules/openfdd.oa-1');await expect(w).toHaveCount(0);expect(await page.evaluate(()=>(window as any).__chwEvents.filter((e:any)=>e.kind==='terminate').length)).toBeGreaterThan(before);
});
test('desktop mobile light dark keyboard200percent scopedaxe and bounded layouts',async({page})=>{
 const w=await open(page);await run(page,w,'null-empty-ordinary-all-resolved-null');
 const reports=[];
 for(const width of [1440,390])for(const theme of ['light','dark'] as const){
  await page.setViewportSize({width,height:1000});await page.emulateMedia({colorScheme:theme});
  await w.screenshot({path:root+`workspace-${width}-${theme}.png`});
  const axe=await new AxeBuilder({page}).include('.chw-workspace').analyze();reports.push({width,theme,violations:axe.violations});expect(axe.violations).toEqual([]);
  const overflow=await w.evaluate(el=>el.getBoundingClientRect().right>innerWidth+1);expect(overflow).toBe(false);
 }
 await w.getByLabel('Complete raw JSON request',{exact:true}).focus();await page.keyboard.press('Tab');await expect(w.getByRole('button',{name:'Evaluate aggregate',exact:true})).toBeFocused();
 await page.setViewportSize({width:780,height:1000});await page.evaluate(()=>{document.documentElement.style.zoom='2';});await w.screenshot({path:root+'workspace-200percent.png'});expect(await w.evaluate(el=>el.getBoundingClientRect().width>0)).toBe(true);
 fs.writeFileSync(root+'axe.json',JSON.stringify(reports,null,2));
});
