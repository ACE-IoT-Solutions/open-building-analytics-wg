import {chromium} from '/tmp/oba-openfdd-ahu-screening-metadata-20261214/web/node_modules/playwright/index.mjs';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const browser=await chromium.launch({headless:true});
try {
 const page=await browser.newPage();let url='';page.on('worker',w=>{if(w.url().includes('engine.worker'))url=w.url()});
 await page.goto('http://127.0.0.1:54317/#rules/g36.mzvav.fc01');
 for(let n=0;n<100&&!url;n++)await new Promise(r=>setTimeout(r,50));assert.ok(url,'actual production worker must load');
 const result=await page.evaluate(async url=>{
  const worker=new Worker(url,{type:'module'});let id=0;
  const request=payload=>new Promise(resolve=>{worker.onmessage=({data})=>resolve(data);worker.postMessage({...payload,requestId:++id})});
  const listed=await request({type:'list'});const cards=listed.result;const nim=cards.filter(c=>c.implementations.rust.status==='not_implemented');const controls=[];
  for(const card of nim){
   for(const variant of ['missing-input','bad-utc']){
    const response=await request({type:'run',ruleId:card.id,params:{bad:true},...(variant==='bad-utc'?{input:{timestamps:new Float64Array(),timestampsUtc:['not UTC'],columns:{}}}:{})});controls.push({id:card.id,variant,error:response.error});
   }
  }
  worker.terminate();return {catalog:cards.length,nim:nim.length,controls};
 },url);
 assert.equal(result.catalog,81);assert.equal(result.nim,22);assert.equal(result.controls.length,44);assert.ok(result.controls.every(c=>c.error?.includes('not_implemented')));
 fs.writeFileSync('/tmp/oba-apar-native-composition-peer-20261214/worker-availability.json',JSON.stringify(result,null,2)+'\n');console.log('Actual final production worker:22NIM×missing-input/bad-UTC=44 early refusals PASS');
}finally{await browser.close()}
