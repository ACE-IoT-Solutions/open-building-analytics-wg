# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: apar-metadata.spec.ts >> APAR availability filters retain definitions without inventing verification
- Location: browser/apar-metadata.spec.ts:96:1

# Error details

```
Error: expect(received).toBe(expected) // Object.is equality

Expected: true
Received: false
```

# Test source

```ts
  11  |   );
  12  | 
  13  | test("all 28 APAR draft definitions expose native Python/Rust/R/Axon and explicit remaining gaps", async ({
  14  |   page,
  15  | }) => {
  16  |   test.setTimeout(120000);
  17  |   expect(cards.map((card) => card.id)).toEqual(
  18  |     Array.from(
  19  |       { length: 28 },
  20  |       (_, index) => `apar.r${String(index + 1).padStart(2, "0")}`,
  21  |     ),
  22  |   );
  23  |   const workers: string[] = [];
  24  |   const errors: string[] = [];
  25  |   page.on("worker", (worker) => workers.push(worker.url()));
  26  |   page.on("pageerror", (error) => errors.push(error.message));
  27  |   for (const card of cards) {
  28  |     expect(card.status).toBe("draft");
  29  |     for (const [language, implementation] of Object.entries(
  30  |       card.implementations,
  31  |     ) as [string, { status: string; path: string | null }][]) {
  32  |       if (["python", "rust", "r", "axon"].includes(language)) {
  33  |         expect(implementation.status).toBe("implemented");
  34  |         expect(implementation.path).not.toBeNull();
  35  |       } else {
  36  |         expect(implementation.status).toBe("not_implemented");
  37  |         expect(implementation.path).toBeNull();
  38  |       }
  39  |     }
  40  |     await page.goto(`/#rules/${card.id}`);
  41  |     const article = page.getByRole("article").filter({
  42  |       has: page.getByRole("heading", {
  43  |         level: 1,
  44  |         name: card.title,
  45  |         exact: true,
  46  |       }),
  47  |     });
  48  |     await expect(article.getByRole("heading", { level: 1 })).toHaveText(
  49  |       card.title,
  50  |     );
  51  |     await expect(
  52  |       article.locator(".badge").filter({ hasText: /^draft/ }),
  53  |     ).toBeVisible();
  54  |     await expect(article).toContainText("APAR modes are not G36 states");
  55  |     await expect(article).toContainText(
  56  |       "starts occupied and mode clocks concurrently",
  57  |     );
  58  |     await expect(article).toContainText(
  59  |       "Only exact 60-second links contribute duration",
  60  |     );
  61  |     await expect(article.getByRole("status")).toContainText("fault seconds");
  62  |     await expect(
  63  |       article.getByRole("heading", { name: "Try the rule", exact: true }),
  64  |     ).toHaveCount(1);
  65  |     await expect(
  66  |       article.getByRole("combobox", { name: "Example", exact: true }),
  67  |     ).toHaveCount(1);
  68  |     await expect(
  69  |       article.getByText("See this condition in the operating-state system", {
  70  |         exact: true,
  71  |       }),
  72  |     ).toHaveCount(0);
  73  |     const eligibility = article.getByRole("heading", {
  74  |       name: "Input eligibility",
  75  |       exact: true,
  76  |     });
  77  |     if (card.id === "apar.r02" || card.id === "apar.r18") {
  78  |       await expect(eligibility).toBeVisible();
  79  |       const section = eligibility.locator("..");
  80  |       await expect(section).toContainText(
  81  |         "False or unknown eligibility is unassessed",
  82  |       );
  83  |       await expect(section).toContainText(
  84  |         "valid role-local measurement banks and occupied/mode clocks continue",
  85  |       );
  86  |       await expect(section).not.toContainText("fan activation");
  87  |       await expect(section).not.toContainText("Commissioning test mode");
  88  |     } else {
  89  |       await expect(eligibility).toHaveCount(0);
  90  |     }
  91  |   }
  92  |   expect(workers.some((url) => url.includes("engine.worker"))).toBe(true);
  93  |   expect(errors).toEqual([]);
  94  | });
  95  | 
  96  | test("APAR availability filters retain definitions without inventing verification", async ({
  97  |   page,
  98  |   request,
  99  | }) => {
  100 |   const catalog = await (await request.get("/rules.json")).json();
  101 |   const apar = catalog.rules.filter(
  102 |     (rule: { family: string }) => rule.family === "apar",
  103 |   );
  104 |   expect(apar).toHaveLength(28);
  105 |   expect(
  106 |     apar.every(
  107 |       (rule: { verifiedLanguages: string[] }) =>
  108 |         JSON.stringify([...rule.verifiedLanguages].sort()) ===
  109 |         JSON.stringify(["axon", "python", "r", "rust"]),
  110 |     ),
> 111 |   ).toBe(true);
      |     ^ Error: expect(received).toBe(expected) // Object.is equality
  112 |   await page.goto("/#rules");
  113 |   await page.getByLabel("Family", { exact: true }).selectOption("apar");
  114 |   await page.getByLabel("Review status", { exact: true }).selectOption("draft");
  115 |   await expect(page.locator(".catalog-cards article")).toHaveCount(28);
  116 |   await page
  117 |     .getByLabel("Vector-verified language", { exact: true })
  118 |     .selectOption("python");
  119 |   await expect(page.locator(".catalog-cards article")).toHaveCount(28);
  120 |   await page
  121 |     .getByLabel("Vector-verified language", { exact: true })
  122 |     .selectOption("");
  123 |   await expect(page.locator(".catalog-cards article")).toHaveCount(28);
  124 | });
  125 | 
  126 | for (const id of ["apar.r02", "apar.r18", "apar.r21"]) {
  127 |   test(`${id}: mobile finite bounds and logic remain accessible with keyboard navigation`, async ({
  128 |     page,
  129 |   }) => {
  130 |     await page.setViewportSize({ width: 390, height: 844 });
  131 |     await page.goto(`/#rules/${id}`);
  132 |     await page.addStyleTag({
  133 |       content: "body {font-family:Arial,sans-serif;font-size:18px}",
  134 |     });
  135 |     const bounds = page.getByRole("region", {
  136 |       name: "Parameter defaults and bounds",
  137 |       exact: true,
  138 |     });
  139 |     await bounds.scrollIntoViewIfNeeded();
  140 |     await expect(bounds).toHaveAttribute("tabindex", "0");
  141 |     await expect(bounds).toContainText("1.7976931348623157e+308");
  142 |     const boundsOverflow = await bounds.evaluate(
  143 |       (element) => element.scrollWidth > element.clientWidth,
  144 |     );
  145 |     await bounds.focus();
  146 |     await expect(bounds).toBeFocused();
  147 |     await page.keyboard.press("ArrowRight");
  148 |     if (boundsOverflow) {
  149 |       await expect
  150 |         .poll(() => bounds.evaluate((element) => element.scrollLeft))
  151 |         .toBeGreaterThan(0);
  152 |     } else {
  153 |       expect(await bounds.evaluate((element) => element.scrollLeft)).toBe(0);
  154 |       await expect(bounds).toBeFocused();
  155 |     }
  156 |     const logic = page.getByRole("region", {
  157 |       name: "Rule expression diagram viewer",
  158 |       exact: true,
  159 |     });
  160 |     await logic.scrollIntoViewIfNeeded();
  161 |     expect(
  162 |       await logic.evaluate(
  163 |         (element) => element.scrollWidth > element.clientWidth,
  164 |       ),
  165 |     ).toBe(true);
  166 |     await logic.focus();
  167 |     await expect(logic).toBeFocused();
  168 |     await page.keyboard.press("ArrowRight");
  169 |     await expect
  170 |       .poll(() => logic.evaluate((element) => element.scrollLeft))
  171 |       .toBeGreaterThan(0);
  172 |     expect(
  173 |       await page.evaluate(
  174 |         () => document.documentElement.scrollWidth <= innerWidth,
  175 |       ),
  176 |     ).toBe(true);
  177 |     const audit = await new AxeBuilder({ page }).analyze();
  178 |     expect(audit.violations).toEqual([]);
  179 |   });
  180 | }
  181 | 
```