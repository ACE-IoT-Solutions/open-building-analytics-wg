
let traceSession;
test.beforeEach(async ({ page }) => {
  traceSession = await page.context().browser()!.newBrowserCDPSession();
  await traceSession.send("Tracing.start", {
    categories: "v8,disabled-by-default-v8.gc,devtools.timeline,blink.user_timing",
    transferMode: "ReturnAsStream",
  });
});
test.afterEach(async ({}, testInfo) => {
  const completed = new Promise<any>((resolve) => traceSession.once("Tracing.tracingComplete", resolve));
  await traceSession.send("Tracing.end");
  const { stream } = await completed;
  let text = "";
  while (true) {
    const part = await traceSession.send("IO.read", { handle: stream });
    text += part.data;
    if (part.eof) break;
  }
  await traceSession.send("IO.close", { handle: stream });
  writeFileSync(testInfo.outputPath("v8-trace.json"), text);
});
