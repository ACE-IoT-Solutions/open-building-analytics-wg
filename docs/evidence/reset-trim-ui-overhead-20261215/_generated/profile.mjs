import {createRequire} from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
const root='/tmp/oba-reset-trim-ui-overhead-20261215';
const require=createRequire(root+'/web/package.json');
const {chromium}=require('@playwright/test');
const {SourceMapConsumer}=require('source-map-js');
const out=process.argv[2];fs.mkdirSync(out,{recursive:true});
const base=JSON.parse(fs.readFileSync(root+'/rules/openfdd/reset-1/vectors/R-fault/case.json','utf8')).request;
const source=base.history[0];base.history=Array.from({length:2000},(_,i)=>({...source,timestamp_utc:new Date(i*300000).toISOString()}));
const browser=await chromium.launch();
try{
 const page=await browser.newPage();
 await page.addInitScript(()=>{
  window.__resetProbe={events:[],last:null};
  const ActualWorker=window.Worker;
  window.Worker=class extends ActualWorker{
   constructor(...args){super(...args);this.addEventListener('message',({data})=>{if(data.result?.timelineCount===2000){window.__resetProbe.last=data.result;window.__resetProbe.events.push({phase:'reply',time:performance.now(),token:data.result.token});}});}
   postMessage(message,...rest){if(message.type==='evaluate'||message.type==='clear')window.__resetProbe.events.push({phase:message.type,time:performance.now(),id:message.id});return super.postMessage(message,...rest);}
  };
  document.addEventListener('input',event=>{if(event.target?.id==='reset-trim-confirm_min')window.__resetProbe.events.push({phase:'input',time:performance.now(),value:event.target.value});},true);
 });
 await page.goto('http://127.0.0.1:4259/#rules/openfdd.reset-1');
 await page.getByRole('button',{name:'Evaluate native RESET/TRIM',exact:true}).waitFor();
 await page.getByLabel('Original raw JSON request',{exact:true}).fill(JSON.stringify(base));
 await page.getByRole('button',{name:'Evaluate native RESET/TRIM',exact:true}).click();
 await page.locator('[data-view-index="0"]').waitFor();
 const cdp=await page.context().newCDPSession(page);await cdp.send('Profiler.enable');await cdp.send('Profiler.setSamplingInterval',{interval:100});await cdp.send('Performance.enable');
 const before=await cdp.send('Performance.getMetrics');await cdp.send('Profiler.start');
 const interactions=await page.evaluate(async()=>{
  window.__resetProbe.events=[];const root=document.querySelector('#reset-trim-workspace');const input=document.querySelector('#reset-trim-confirm_min');const keys=['equipment_id','timestamp_utc','held_seconds','gap_after','proof_active','raw_fault','streak_elapsed','confirmed'];const phases=[];
  for(let iteration=0;iteration<6;iteration++){
   const one=await new Promise((resolve,reject)=>requestAnimationFrame(()=>{
    const prior=root.querySelector('[data-view-index]')?.getAttribute('data-token');let count=0;
    const timer=setTimeout(()=>{observer.disconnect();reject(new Error('Native complete200-row DOM diagnostic timed out'));},5000);
    const observer=new MutationObserver(()=>{
     const ended=performance.now(),view=root.querySelector('[data-view-index="0"]');if(!view||view.getAttribute('data-token')===prior)return;const native=window.__resetProbe.last;if(native?.token!==view.getAttribute('data-token')||native.timelineCount!==2000)return;const rows=[...view.querySelectorAll('[data-native-row]')];if(rows.length!==200)return;
     for(let i=0;i<200;i++){const cells=[...rows[i].querySelectorAll('td')];if(cells.length!==9||cells[0].textContent!==String(i))return;for(let j=0;j<keys.length;j++)if(cells[j+1].textContent!==String(native.timeline.rows[i][keys[j]]))return;}
     clearTimeout(timer);observer.disconnect();const events=window.__resetProbe.events.splice(0);const entered=events.find(e=>e.phase==='input'),posted=events.find(e=>e.phase==='evaluate'),reply=events.find(e=>e.phase==='reply');resolve({iteration,events,complete:ended,inputToPostMs:posted.time-entered.time,postToReplyMs:reply.time-posted.time,replyToCompleteMs:ended-reply.time,overallMs:ended-entered.time,fullRows:2000,verifiedRows:200,verifiedFields:9,mutationCallbacks:++count});
    });observer.observe(root,{subtree:true,childList:true,attributes:true});input.value=String(iteration%2?60:0);input.dispatchEvent(new Event('input',{bubbles:true}));
   }));phases.push(one);
  }return phases;
 });
 const {profile}=await cdp.send('Profiler.stop');const after=await cdp.send('Performance.getMetrics');
 fs.writeFileSync(path.join(out,'main.cpuprofile'),JSON.stringify(profile));fs.writeFileSync(path.join(out,'phases.json'),JSON.stringify({qualification:'diagnostic attribution only; instrumented under non-acceptance conditions',interactions,before,after},null,2));
 const consumers=new Map();function locate(frame){try{const file=path.basename(new URL(frame.url).pathname);let consumer=consumers.get(file);if(!consumer){consumer=new SourceMapConsumer(JSON.parse(fs.readFileSync(root+'/web/dist/assets/'+file+'.map','utf8')));consumers.set(file,consumer);}const p=consumer.originalPositionFor({line:frame.lineNumber+1,column:frame.columnNumber});return `${p.source||frame.url}:${p.line||0} ${p.name||frame.functionName}`;}catch{return frame.functionName||frame.url||'(unlabelled)';}}
 const nodes=new Map(profile.nodes.map(n=>[n.id,n]));const parent=new Map();for(const n of profile.nodes)for(const id of n.children||[])parent.set(id,n.id);const self=new Map(),inclusive=new Map();for(let i=0;i<profile.samples.length;i++){const weight=(profile.timeDeltas[i]||0)/1000;let id=profile.samples[i];const label=locate(nodes.get(id).callFrame);self.set(label,(self.get(label)||0)+weight);const seen=new Set();while(id){const label=locate(nodes.get(id).callFrame);if(!seen.has(label)){inclusive.set(label,(inclusive.get(label)||0)+weight);seen.add(label);}id=parent.get(id);}}
 const top=map=>[...map].sort((a,b)=>b[1]-a[1]).slice(0,35);fs.writeFileSync(path.join(out,'profile-summary.json'),JSON.stringify({selfMs:top(self),inclusiveMs:top(inclusive)},null,2));console.log(JSON.stringify({phases:interactions.map(({iteration,inputToPostMs,postToReplyMs,replyToCompleteMs,overallMs})=>({iteration,inputToPostMs,postToReplyMs,replyToCompleteMs,overallMs})),topSelf:top(self).slice(0,15)},null,2));
}finally{await browser.close();}
