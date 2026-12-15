import { test } from "@playwright/test";
import { writeFileSync } from "node:fs";
import "./economizer-w3-performance.spec";
let session;
test.beforeEach(async ({ page }) => {
  session = await page.context().browser()!.newBrowserCDPSession();
  await session.send("Tracing.start", {categories:"v8,disabled-by-default-v8.gc,disabled-by-default-v8.cpu_profiler,devtools.timeline",transferMode:"ReturnAsStream"});
});
test.afterEach(async ({}, info) => {
 const done=new Promise<any>(resolve=>session.once("Tracing.tracingComplete",resolve));
 await session.send("Tracing.end");const {stream}=await done;let text="";
 while(true){const part=await session.send("IO.read",{handle:stream});text+=part.data;if(part.eof)break;}
 await session.send("IO.close",{handle:stream});writeFileSync(info.outputPath("v8-trace.json"),text);
});
