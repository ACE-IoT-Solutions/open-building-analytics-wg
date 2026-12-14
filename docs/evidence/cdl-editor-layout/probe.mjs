import {createRequire} from 'node:module';
import {readFileSync,readdirSync,mkdirSync,writeFileSync} from 'node:fs';
import {spawn} from 'node:child_process';
import assert from 'node:assert/strict';
const {chromium}=createRequire(new URL('../../../web/package.json', import.meta.url))('@playwright/test');
const projects=process.env.OBA_EDITOR_PROJECTS;
const beforeProjects=process.env.OBA_EDITOR_BEFORE_PROJECTS;
const beforeDist=process.env.OBA_EDITOR_BEFORE_DIST, afterDist=process.env.OBA_EDITOR_AFTER_DIST;
assert.ok(projects && beforeProjects && beforeDist && afterDist, 'Set both project and source-build directories');
const out=process.env.OBA_EDITOR_RECEIPTS || '/tmp/oba-editor-host-repair-receipts-20261214';mkdirSync(out,{recursive:true});
const paths=readdirSync(projects).filter(p=>p.endsWith('.project.json')).sort();assert.equal(paths.length,16);
const servers=[];let browser;
try {
 for (const [name,port] of [['before',54181],['after',54182]]) servers.push(spawn('python3',['-m','http.server',String(port),'--bind','127.0.0.1','--directory',name==='before'?beforeDist:afterDist],{stdio:'ignore'}));
 for (const port of [54181,54182]) for(let i=0;i<100;i++){try{if((await fetch(`http://127.0.0.1:${port}`)).ok)break;}catch{}await new Promise(r=>setTimeout(r,100));}
 browser=await chromium.launch(); const records=[];
 for (const [phase,port] of [['before',54181],['after',54182]]) {
  const context=await browser.newContext({viewport:{width:1440,height:1000}});const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
  for(const file of (phase==='before'?['g36.mzvav.fc06.project.json']:paths)){
   const id=file.replace('.project.json','');await page.goto(`http://127.0.0.1:${port}/#editor`);
   const button=page.getByRole('button',{name:'Editor',exact:true});if(await button.count())await button.click();
   await page.locator('input[type=file]').setInputFiles((phase==='before'?beforeProjects:projects)+'/'+file);
   await page.getByRole('heading',{name:id,exact:true}).waitFor();
   await page.locator('.graph-node .block-symbol').first().waitFor();
   const value=await page.evaluate(()=>{
    const symbols=Array.from(document.querySelectorAll('.graph-node .block-symbol'));
    const glyphs=symbols.map(el=>{const r=el.getBoundingClientRect(),h=el.parentElement.getBoundingClientRect();return {width:r.width,height:r.height,contained:r.left>=h.left-.1&&r.right<=h.right+.1&&r.top>=h.top-.1&&r.bottom<=h.bottom+.1};});
    const rects=Array.from(document.querySelectorAll('.graph-node')).map(n=>n.getBoundingClientRect());let overlaps=0;for(let i=0;i<rects.length;i++)for(let j=i+1;j<rects.length;j++){const a=rects[i],b=rects[j];if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>.5&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>.5)overlaps++;}return {overlaps,maxNodeHeight:Math.max(...rects.map(r=>r.height)),nodes:document.querySelectorAll('.graph-node').length,glyphs,validation:document.querySelector('.validation-strip')?.textContent,bodyWidth:document.body.scrollWidth};
   });
   assert.ok(value.nodes>0);assert.ok(value.glyphs.length>0);assert.ok(!/invalid/i.test(value.validation));
   if(phase==='after')assert.equal(value.overlaps,0);
   if(phase==='after')for(const g of value.glyphs){assert.equal(g.width,36);assert.equal(g.height,36);assert.equal(g.contained,true);}
   else assert.ok(value.glyphs.some(g=>g.width>200&&!g.contained));
   records.push({phase,id,nodeOverlaps:value.overlaps,maxNodeHeight:value.maxNodeHeight,nodes:value.nodes,glyphs:value.glyphs.length,firstGlyph:value.glyphs[0],allContained:value.glyphs.every(g=>g.contained),validation:value.validation});
   if(id==='g36.mzvav.fc06')await page.screenshot({path:`${out}/${phase}-fc06.png`});
  }
  assert.deepEqual(errors,[]);await context.close();
 }
 writeFileSync(out+'/receipt.json',JSON.stringify({verifiedAt:new Date().toISOString(),browserVersion:browser.version(),scope:'Actual isolated sibling source builds with licensed component stylesheet import; no diagnostic runtime injection',records,errors:[],limits:['No sibling main change, upstream PR or publication','Existing compiled sibling WASM copied byte for byte; no runtime rebuild','Functional import and containment only, no numerical/performance claim']},null,2)+'\n');
 console.log('Passed:',records.length,'imports; 16 repaired graphs');
} finally{await browser?.close();for(const s of servers)s.kill('SIGTERM');}
