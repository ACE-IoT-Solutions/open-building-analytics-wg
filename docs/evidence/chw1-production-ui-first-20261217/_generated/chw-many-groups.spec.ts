import {test,expect} from '@playwright/test';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const root=new URL('.',import.meta.url).pathname;
const request=fs.readFileSync(root+'many-groups-hand/request.json');
const expected=JSON.parse(fs.readFileSync(root+'many-groups-hand/expected.json','utf8'));
test('independent403 groups every seven-column row all2002003 pages full original exports and keyboard Clear',async({page})=>{
 await page.goto('./#rules/openfdd.chw-1');const w=page.getByRole('region',{name:'Chilled-water native aggregate example · Level 1',exact:true});await expect(w).toBeVisible();await w.getByLabel('Complete JSON request file',{exact:true}).setInputFiles({name:'hand403.json',mimeType:'application/json',buffer:request});await w.getByRole('button',{name:'Evaluate aggregate',exact:true}).click();await expect(w.getByText('Complete native result ready.',{exact:true})).toBeVisible();
 const records=[];
 for(const [pageIndex,start] of [0,200,400].entries()){
  if(pageIndex){const next=w.getByRole('button',{name:'Next groups',exact:true});await next.focus();await page.keyboard.press('Enter');}
  const subset=expected.groups.slice(start,start+200);await expect(w.locator('tbody tr')).toHaveCount(subset.length);
  const cells=await w.locator('tbody tr').evaluateAll(rows=>rows.map(tr=>Array.from(tr.querySelectorAll('td')).map(td=>td.textContent?.trim())));
  const want=subset.map((g:any)=>[JSON.stringify(g.equipmentId),JSON.stringify(g.sourceEquipmentId),...['equipment_id','fault_hours','covered_hours','active_hours','fault_pct'].map(k=>k==='equipment_id'?JSON.stringify(g.aggregate[k]):g.aggregate[k]===null?'NULL':g.aggregate[k])]);assert.deepStrictEqual(cells,want);records.push({start,rows:cells});
 }
 await expect(w.getByRole('button',{name:'Next groups',exact:true})).toBeDisabled();const prev=w.getByRole('button',{name:'Previous groups',exact:true});await prev.focus();await page.keyboard.press('Enter');await expect(w.locator('tbody tr')).toHaveCount(200);await expect(w.locator('tbody tr').first()).toContainText(expected.groups[200].equipmentId);
 for(const kind of ['request','response']){const waiting=page.waitForEvent('download');await w.getByRole('button',{name:kind==='request'?'Download exact request':'Download complete native result',exact:true}).click();const d=await waiting;const f=root+`many-groups-${kind}-actual.json`;await d.saveAs(f);const b=fs.readFileSync(f);if(kind==='request')assert.deepStrictEqual(b,request);else assert.deepStrictEqual(JSON.parse(b.toString()),expected);}
 fs.writeFileSync(root+'many-groups-pages-actual.json',JSON.stringify(records,null,2));
 await w.getByRole('button',{name:'Clear request and result',exact:true}).click();await expect(w.locator('tbody tr')).toHaveCount(0);await expect(w.getByRole('button',{name:'Download complete native result',exact:true})).toHaveCount(0);await expect(w.getByLabel('Complete raw JSON request',{exact:true})).toHaveValue('');
});
