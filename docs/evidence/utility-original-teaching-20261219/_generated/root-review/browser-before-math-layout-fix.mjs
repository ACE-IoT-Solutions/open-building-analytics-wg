import {chromium,expect} from '/tmp/oba-native-profiles-sql-portal-integration-20261216/web/node_modules/@playwright/test/index.mjs';
import AxeBuilder from '/tmp/oba-native-profiles-sql-portal-integration-20261216/web/node_modules/@axe-core/playwright/dist/index.mjs';
import {readFile,writeFile} from 'node:fs/promises';
const root='/tmp/oba-native-profiles-sql-portal-integration-20261216',out='/tmp/oba-utility2-parent-current-review-20261219';
const browser=await chromium.launch({headless:true});const results=[];
try {
 for(const slug of ['util-interval','util-monthly']) for(const width of [1280,390]) for(const theme of ['light','dark']) {
  const context=await browser.newContext({viewport:{width,height:844}});const page=await context.newPage(),errors=[],external=[];
  page.on('pageerror',e=>errors.push(String(e)));
  page.on('request',r=>{if(!r.url().startsWith('http://127.0.0.1:53792/')&&!r.url().startsWith('blob:'))external.push(r.url());});
  await page.addInitScript(t=>localStorage.setItem('oba-theme',t),theme);
  await page.goto(`http://127.0.0.1:53792/#rules/openfdd.${slug}`);
  const section=page.getByRole('region',{name:'Original utility teaching diagrams',exact:true});
  await expect(section).toBeVisible();await expect(section.locator('img')).toHaveCount(3);
  await expect.poll(()=>section.locator('img').evaluateAll(imgs=>imgs.every(i=>i.complete&&i.naturalWidth===940))).toBe(true);
  const notes=page.getByText('Worked-example derivation and notes',{exact:true});await notes.click();
  await expect(page.locator('.katex').first()).toBeVisible();expect(await page.locator('.katex-error').count()).toBe(0);
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBe(true);
  if(width===390){const viewer=section.locator('.utility-figure-scroll').first();await viewer.focus();await page.keyboard.press('ArrowRight');await expect.poll(()=>viewer.evaluate(e=>e.scrollLeft)).toBeGreaterThan(0);}
  for(const [index,kind] of ['equipment','logic','aggregation'].entries()) {
   const event=page.waitForEvent('download');await section.getByRole('link',{name:'Download original SVG · CC BY 4.0',exact:true}).nth(index).click();
   const download=await event;expect(await readFile(await download.path())).toEqual(await readFile(`${root}/rules/openfdd/${slug}/figures/${kind}.svg`));
  }
  const scan=await new AxeBuilder({page}).analyze();
  const severe=scan.violations.filter(v=>['serious','critical'].includes(v.impact));
  await writeFile(`${out}/axe-${slug}-${width}-${theme}.json`,JSON.stringify(scan,null,2));
  expect(severe).toEqual([]);expect(errors).toEqual([]);expect(external).toEqual([]);
  await section.screenshot({path:`${out}/page-${slug}-${width}-${theme}.png`});
  results.push({slug,width,theme,figures:3,downloads:3,math:true,overflow:false,keyboardPan:width===390,severeAccessibility:severe,pageErrors:errors,externalRequests:external});
  await context.close();
 }
 await writeFile(`${out}/browser-result.json`,JSON.stringify({browser:browser.version(),results},null,2));
 console.log(`PASS ${results.length} page/theme/viewport combinations; 24 byte-identical downloads`);
}finally{await browser.close();}
