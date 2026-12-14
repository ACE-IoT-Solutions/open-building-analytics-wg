import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const require=createRequire('/Users/acedrew/aceiot-projects/open-building-analytics-wg/web/package.json');
const {chromium}=require('@playwright/test');
const AxeBuilder=require('@axe-core/playwright').default;
const root='/tmp/oba-c11-root-admission-20261214';
const browser=await chromium.launch();
try{
 const context=await browser.newContext({viewport:{width:390,height:844}});
 const page=await context.newPage(),requests=[];
 page.on('request',r=>requests.push(r.url()));
 await page.goto(pathToFileURL(root+'/docs/review/rule-review.html').href);
 assert.equal(await page.locator('tbody tr').count(),16);
 assert.equal(await page.locator('script').count(),0);
 const region=page.getByRole('region',{name:'Rule review table',exact:true});
 await region.focus();await page.keyboard.press('ArrowRight');
 await page.waitForFunction(()=>document.querySelector('.table-scroll').scrollLeft>0);
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 const axe=await new AxeBuilder({page}).analyze();
 assert.deepEqual(axe.violations.filter(v=>['serious','critical'].includes(v.impact)),[]);
 assert.ok(requests.every(u=>u.startsWith('file:')||u.startsWith('data:')));
 await page.screenshot({path:'/tmp/oba-c11-root-review-mobile.png',fullPage:false});
 const receipt={scope:'Actual standalone generated HTML reviewer artifact; no portal/performance/native acceptance implied',rows:16,viewport:[390,844],keyboardPan:true,noDocumentOverflow:true,scripts:0,seriousCriticalAxe:0,requests};
 writeFileSync('/tmp/oba-c11-root-browser.json',JSON.stringify(receipt,null,2)+'\n');
 console.log(JSON.stringify(receipt));
}finally{await browser.close();}
