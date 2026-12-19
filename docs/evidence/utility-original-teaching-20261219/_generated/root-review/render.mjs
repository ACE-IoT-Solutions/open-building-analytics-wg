import { chromium } from '/tmp/oba-native-profiles-sql-portal-integration-20261216/web/node_modules/@playwright/test/index.mjs';
import { readFile,writeFile } from 'node:fs/promises';
import { renderNotes } from '/tmp/oba-native-profiles-sql-portal-integration-20261216/scripts/render-notes.mjs';
const root='/tmp/oba-native-profiles-sql-portal-integration-20261216';
let html='<body style="margin:0;background:#ddd">';
for(const slug of ['util-interval','util-monthly']) {
 const notes=await readFile(`${root}/rules/openfdd/${slug}/notes.md`,'utf8');
 const rendered=renderNotes(notes);
 if(!rendered.includes('class="katex"')||rendered.includes('katex-error')) throw Error('unrendered math '+slug);
 for(const fig of ['equipment','logic','aggregation']) {
  const svg=await readFile(`${root}/rules/openfdd/${slug}/figures/${fig}.svg`);
  html+=`<img width="940" height="340" alt="${slug} ${fig}" src="data:image/svg+xml;base64,${svg.toString('base64')}">`;
 }
}
const browser=await chromium.launch({headless:true});
try {
 const page=await browser.newPage({viewport:{width:1880,height:1020}});
 await page.route('**/*',route=>route.abort());
 await page.setContent(html);
 await page.waitForFunction(()=>[...document.images].every(i=>i.complete&&i.naturalWidth===940));
 await page.screenshot({path:'/tmp/oba-utility2-parent-current-review-20261219/six-figures.png',fullPage:true});
 await writeFile('/tmp/oba-utility2-parent-current-review-20261219/render.json',JSON.stringify({figures:6,imagesLoaded:true,mathRenderedForBoth:true,browser:browser.version(),network:false},null,2));
} finally {await browser.close();}
