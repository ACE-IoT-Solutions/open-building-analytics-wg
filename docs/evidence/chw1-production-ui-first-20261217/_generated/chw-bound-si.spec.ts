import {test,expect} from '@playwright/test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const root=new URL('.',import.meta.url).pathname;
const rows=JSON.parse(fs.readFileSync(root+'additional-hand-packet.json','utf8')).cases;
test('qualified source bound and literal SI requests plus frozen hand nullable empty bound full exports',async({page})=>{
 await page.goto('./#rules/openfdd.chw-1');const w=page.getByRole('region',{name:'Chilled-water native aggregate example · Level 1',exact:true});await expect(w).toBeVisible();
 for(const r of rows){
  await w.getByLabel('Complete raw JSON request',{exact:true}).fill(r.request);await w.getByRole('button',{name:'Evaluate aggregate',exact:true}).click();await expect(w.getByText('Complete native result ready.',{exact:true})).toBeVisible();
  for(const kind of ['request','response']){
   const waiting=page.waitForEvent('download');await w.getByRole('button',{name:kind==='request'?'Download exact request':'Download complete native result',exact:true}).click();const d=await waiting;const path=root+`additional-${r.id}-${kind}.json`;await d.saveAs(path);const b=fs.readFileSync(path);if(kind==='request')assert.equal(b.toString(),r.request);else assert.deepStrictEqual(JSON.parse(b.toString()),r.expected);
  }
  if(r.expected.aggregate===null){await expect(w.getByText('No source aggregate row was produced for physical equipment',{exact:false})).toBeVisible();await expect(w.locator('tbody tr')).toHaveCount(0);}
  else{await expect(w.locator('tbody tr')).toHaveCount(1);for(const value of Object.values(r.expected.aggregate))if(typeof value==='string')expect((await w.locator('tbody').innerText()).includes(value)).toBe(true);}
 }
});
