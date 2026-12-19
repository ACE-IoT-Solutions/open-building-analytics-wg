import { chromium } from '/tmp/oba-native-profiles-sql-portal-integration-20261216/web/node_modules/@playwright/test/index.mjs';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
const base='/tmp/oba-zone3-original-teaching-source-20261218';
const out='/tmp/oba-zone-teaching-parent-review-20261218';
await mkdir(out,{recursive:true});
let html='<html><body style="margin:0;background:#ddd">';
for(const rule of ['zone-co2-hi','zone-rh','zone-temp-sp']) for(const fig of ['equipment','logic','timing']) {
 const svg=await readFile(`${base}/${rule}/figures/${fig}.svg`);
 html+=`<img width="960" height="360" alt="${rule} ${fig}" src="data:image/svg+xml;base64,${svg.toString('base64')}">`;
}
html+='</body></html>';
const browser=await chromium.launch({headless:true});
try {
 const page=await browser.newPage({viewport:{width:1920,height:1800},deviceScaleFactor:1});
 await page.route('**/*',route=>route.abort());
 await page.setContent(html);
 await page.waitForFunction(()=>[...document.images].every(i=>i.complete&&i.naturalWidth===960));
 await page.screenshot({path:`${out}/nine-figures.png`,fullPage:true});
 await writeFile(`${out}/render.json`,JSON.stringify({figures:9,localDataOnly:true,browser:browser.version(),allImagesLoaded:true},null,2)+'\n');
} finally {await browser.close();}
