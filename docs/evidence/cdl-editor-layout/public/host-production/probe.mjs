import {createRequire} from 'node:module';
import {readFileSync,readdirSync,mkdirSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const {chromium}=createRequire(process.env.OBA_EDITOR_BROWSER_PACKAGE_JSON || new URL('../../../../../web/package.json',import.meta.url))('@playwright/test');
const base='https://ace-iot-solutions.github.io/ace-cdl-explorer/';
const projects=process.env.OBA_EDITOR_PROJECTS;assert.ok(projects,'Set OBA_EDITOR_PROJECTS to the exported sixteen-project directory');
const out=process.env.OBA_EDITOR_RECEIPTS || '/tmp/oba-cdl-host-public-20261214';mkdirSync(out,{recursive:true});
const before=await (await fetch(base)).text();
const browser=await chromium.launch();
try{
 const context=await browser.newContext({viewport:{width:1440,height:1000}});
 const page=await context.newPage(),errors=[],records=[];page.on('pageerror',e=>errors.push(e.message));
 const files=readdirSync(projects).filter(p=>p.endsWith('.project.json')).sort();assert.equal(files.length,16);
 for(const file of files){
  const id=file.replace('.project.json','');await page.goto(base+'#editor');
  const button=page.getByRole('button',{name:'Editor',exact:true});if(await button.count())await button.click();
  await page.locator('input[type=file]').setInputFiles(projects+'/'+file);
  await page.getByRole('heading',{name:id,exact:true}).waitFor();
  await page.locator('.graph-node .block-symbol').first().waitFor();
  const expected=JSON.parse(readFileSync(projects+'/'+file,'utf8')).graph.blocks.length;
  await page.waitForFunction(n=>document.querySelectorAll('.graph-node').length===n,expected);
  await page.evaluate(async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));});
  const value=await page.evaluate(()=>{
   const glyphs=Array.from(document.querySelectorAll('.graph-node .block-symbol')).map(el=>{
    const r=el.getBoundingClientRect(),h=el.parentElement.getBoundingClientRect();
    return{width:r.width,height:r.height,contained:r.left>=h.left-.1&&r.right<=h.right+.1&&r.top>=h.top-.1&&r.bottom<=h.bottom+.1};
   });
   const rs=Array.from(document.querySelectorAll('.graph-node')).map(el=>el.getBoundingClientRect());let overlaps=0;
   for(let i=0;i<rs.length;i++)for(let j=i+1;j<rs.length;j++){
    const a=rs[i],b=rs[j];if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>.5&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>.5)overlaps++;
   }
   return{nodes:rs.length,glyphs,overlaps,validation:document.querySelector('.validation-strip')?.textContent};
  });
  console.log(id,JSON.stringify({nodes:value.nodes,overlaps:value.overlaps,glyph:value.glyphs[0]})); if(value.overlaps){writeFileSync(out+'/failure.json',JSON.stringify({id,...value},null,2));await page.screenshot({path:out+'/failure.png'});}
  assert.ok(value.nodes>0);assert.equal(value.overlaps,0);assert.ok(!/invalid/i.test(value.validation));
  for(const g of value.glyphs){assert.equal(g.width,36);assert.equal(g.height,36);assert.equal(g.contained,true);}
  records.push({id,nodes:value.nodes,nodeOverlaps:value.overlaps,glyphs:value.glyphs.length,allContained:true,validation:value.validation,inputSha256:createHash('sha256').update(readFileSync(projects+'/'+file)).digest('hex')});
  if(id==='g36.mzvav.fc06')await page.screenshot({path:out+'/fc06.png'});
 }
 assert.deepEqual(errors,[]);const after=await(await fetch(base)).text();assert.equal(after,before);
 const receipt={baseUrl:base,verifiedAt:new Date().toISOString(),deploymentCommit:'173eb23f0d488d97137dfdcdc134c81c09e9d021',deploymentRun:49354458211,browserVersion:browser.version(),htmlSha256:createHash('sha256').update(before).digest('hex'),htmlStable:true,records,totalNodes:records.reduce((n,x)=>n+x.nodes,0),pageErrors:errors,scope:'Actual published host project import/glyph containment/node placement after exact node count, fonts ready and two paint frames; no new numerical or timing claim'};
 writeFileSync(out+'/acceptance.json',JSON.stringify(receipt,null,2)+'\n');console.log('Public host accepted',records.length,'imports,',receipt.totalNodes,'nodes');
}finally{await browser.close();}
