# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: economizer-native.spec.ts >> all 104 prior rule pages retain their teaching headings and no economizer workspace
- Location: browser/economizer-native.spec.ts:376:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByRole('heading', { name: 'Economizer temperature evidence is inconsistent', exact: true, level: 1 })
Expected: visible
Timeout: 5000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByRole('heading', { name: 'Economizer temperature evidence is inconsistent', exact: true, level: 1 }) with timeout 5000ms
  - waiting for getByRole('heading', { name: 'Economizer temperature evidence is inconsistent', exact: true, level: 1 })

```

```yaml
- link "Skip to content":
  - /url: "#main"
- banner:
  - link "Open Building Analytics":
    - /url: "#rules"
  - paragraph: Understand the rule. Inspect the evidence. Investigate the building.
  - navigation "Main":
    - link "Learn":
      - /url: "#learn"
    - link "Rule library":
      - /url: "#rules"
    - link "Playground":
      - /url: "#playground"
    - link "Conformance":
      - /url: "#conformance"
    - link "Glossary":
      - /url: "#glossary"
    - link "About":
      - /url: "#about"
  - text: Theme
  - combobox "Theme":
    - option "Dark" [selected]
    - option "Light"
  - text: Units
  - combobox "Units":
    - option "SI" [selected]
    - option "Imperial"
- main:
  - status: Loading rule…
- contentinfo:
  - text: Educational screening output · SI evaluation · Explicit unknowns · Original explanations ·
  - link "Licenses and notices":
    - /url: ./licenses/THIRD_PARTY_NOTICES.md
```

# Test source

```ts
  291 |   });
  292 |   const evaluate = workspace.getByRole("button", {
  293 |     name: "Evaluate native economizer",
  294 |     exact: true,
  295 |   });
  296 |   await expect(evaluate).toBeEnabled();
  297 |   const binding = workspace.getByLabel("Explicit economizer binding JSON", {
  298 |     exact: true,
  299 |   });
  300 |   await binding.fill(JSON.stringify(request.economizerBinding));
  301 |   await workspace
  302 |     .getByLabel("UTC calendar timestamp column", { exact: true })
  303 |     .fill("clock");
  304 |   const history = workspace.getByLabel("History CSV", { exact: true });
  305 |   const historyFile = {
  306 |     name: "qualified.csv",
  307 |     mimeType: "text/csv",
  308 |     buffer: csv,
  309 |   };
  310 |   await history.setInputFiles(historyFile);
  311 |   const result = workspace.getByRole("region", {
  312 |     name: "Exact native economizer result",
  313 |   });
  314 |   const download = workspace.getByRole("button", {
  315 |     name: "Download exact native result JSON",
  316 |   });
  317 |   for (const edit of [
  318 |     async () => {
  319 |       await history.setInputFiles(historyFile);
  320 |     },
  321 |     async () => {
  322 |       await binding.fill(
  323 |         JSON.stringify({ ...request.economizerBinding, sourceRoleColumns: {} }),
  324 |       );
  325 |     },
  326 |     async () => {
  327 |       await workspace
  328 |         .getByLabel("Equipment identity column (optional)", { exact: true })
  329 |         .fill("identity");
  330 |     },
  331 |     async () => {
  332 |       await workspace
  333 |         .getByLabel("Optional passive weather CSV", { exact: true })
  334 |         .setInputFiles({
  335 |           name: "weather.csv",
  336 |           mimeType: "text/csv",
  337 |           buffer: Buffer.from(
  338 |             "clock,weather_service_air_temperature\n2026-01-01T00:00:00Z,16",
  339 |           ),
  340 |         });
  341 |     },
  342 |     async () => {
  343 |       await workspace
  344 |         .getByLabel("Weather UTC calendar timestamp column", { exact: true })
  345 |         .fill("new_clock");
  346 |     },
  347 |   ]) {
  348 |     await binding.fill(JSON.stringify(request.economizerBinding));
  349 |     await workspace
  350 |       .getByLabel("Weather UTC calendar timestamp column", { exact: true })
  351 |       .fill("clock");
  352 |     await evaluate.click();
  353 |     await expect(result).toBeVisible();
  354 |     await edit();
  355 |     await expect(result).toHaveCount(0);
  356 |     await expect(download).toBeDisabled();
  357 |   }
  358 |   await workspace
  359 |     .getByLabel("Weather UTC calendar timestamp column", { exact: true })
  360 |     .fill("clock");
  361 |   await evaluate.click();
  362 |   const view = workspace.getByRole("region", {
  363 |     name: "Observation-index native result view",
  364 |     exact: true,
  365 |   });
  366 |   await expect(view).toHaveAttribute("data-view-index", "0");
  367 |   const token = await view.getAttribute("data-token");
  368 |   await workspace
  369 |     .getByLabel("Parameter overrides JSON", { exact: true })
  370 |     .fill('{"pollSeconds":301}');
  371 |   await expect(view).not.toHaveAttribute("data-token", token!);
  372 |   await expect(view).toHaveAttribute("data-view-index", "0");
  373 |   await expect(download).toBeEnabled();
  374 | });
  375 | 
  376 | test("all 104 prior rule pages retain their teaching headings and no economizer workspace", async ({
  377 |   page,
  378 | }) => {
  379 |   test.setTimeout(120000);
  380 |   const { readdirSync } = await import("node:fs");
  381 |   const files = readdirSync("src/data/generated").filter(
  382 |     (name) =>
  383 |       name.startsWith("rule-") && !name.startsWith("rule-openfdd.econ-"),
  384 |   );
  385 |   expect(files).toHaveLength(104);
  386 |   for (const file of files) {
  387 |     const card = JSON.parse(readFileSync(`src/data/generated/${file}`, "utf8"));
  388 |     await page.goto(`./#rules/${card.id}`);
  389 |     await expect(
  390 |       page.getByRole("heading", { level: 1, name: card.title, exact: true }),
> 391 |     ).toBeVisible();
      |       ^ Error: expect(locator).toBeVisible() failed
  392 |     await expect(
  393 |       page.getByRole("heading", { name: "Equation", exact: true }),
  394 |     ).toBeVisible();
  395 |     await expect(
  396 |       page.getByRole("region", { name: "Native economizer workspace" }),
  397 |     ).toHaveCount(0);
  398 |   }
  399 | });
  400 | 
  401 | test("all six pages display governing mathematics and populated symbols", async ({
  402 |   page,
  403 | }) => {
  404 |   for (let number = 1; number <= 6; number++) {
  405 |     await page.goto(`./#rules/openfdd.econ-${number}`);
  406 |     const equation = page.getByRole("region", {
  407 |       name: "Fault equation",
  408 |       exact: true,
  409 |     });
  410 |     await expect(equation).not.toContainText("source screening procedure");
  411 |     expect(await equation.locator(".katex-html .mrel").count()).toBeGreaterThan(
  412 |       0,
  413 |     );
  414 |     const symbols = page.getByRole("region", {
  415 |       name: "Symbols and quantities",
  416 |       exact: true,
  417 |     });
  418 |     expect(await symbols.locator("tbody tr").count()).toBeGreaterThan(0);
  419 |     await page
  420 |       .getByText("Worked-example derivation and notes", { exact: true })
  421 |       .click();
  422 |     const notes = page.locator("details").filter({
  423 |       has: page.getByText("Worked-example derivation and notes", {
  424 |         exact: true,
  425 |       }),
  426 |     });
  427 |     expect(await notes.locator(".katex-html").count()).toBeGreaterThan(0);
  428 |     for (const text of await notes.locator(".katex-html").allTextContents())
  429 |       expect(text.trim()).not.toBe("");
  430 |     expect(await notes.innerText()).not.toMatch(
  431 |       /\$\$|\\(?:land|lor|text|frac)\{/,
  432 |     );
  433 |   }
  434 | });
  435 | 
```