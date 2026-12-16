import { expect, test } from "@playwright/test";
import { fcuCases, fcuIds } from "./unitary-fcu-fixtures";
const positive = process.env.FCU_FIXTURE_KIND === "positive";
for (const ruleId of fcuIds)
  test(`${ruleId} mounted complete native literals and source contracts`, async ({
    page,
  }) => {
    await page.goto("./#rules/" + ruleId);
    const workspace = page.getByRole("region", {
      name: "FCU native workspace",
      exact: true,
    });
    await workspace
      .getByText("Reviewed complete native examples and source contract", {
        exact: true,
      })
      .click();
    const examples = fcuCases.filter((row) => row.ruleId === ruleId);
    const links = workspace.getByRole("link", {
      name: "Original native request",
      exact: true,
    });
    await expect(links).toHaveCount(examples.length);
    for (let i = 0; i < examples.length; i++) {
      const row = links.nth(i).locator("..");
      const text = await row.innerText();
      const fixture = examples.find((example) => text.includes(example.id))!;
      expect(fixture).toBeTruthy();
      const request = await page.request.get(
        (await links.nth(i).getAttribute("href"))!,
      );
      expect(request.ok()).toBe(true);
      expect(await request.text()).toBe(fixture.request);
      const expected = await page.request.get(
        (await row
          .getByRole("link", {
            name: "Independent full expectation",
            exact: true,
          })
          .getAttribute("href"))!,
      );
      expect(expected.ok()).toBe(true);
      expect(await expected.json()).toEqual(fixture.expected);
      const authority = await page.request.get(
        (await row
          .getByRole("link", { name: "Source authority", exact: true })
          .getAttribute("href"))!,
      );
      expect((await authority.json()).authorityId).toBe(fixture.id);
    }
    const seen = new Set<string>();
    async function schema(url: string) {
      const absolute = new URL(url, page.url()).href.split("#")[0];
      if (seen.has(absolute)) return;
      seen.add(absolute);
      const response = await page.request.get(absolute);
      expect(response.ok()).toBe(true);
      const body = await response.json();
      const refs: string[] = [];
      function walk(value: unknown) {
        if (value && typeof value === "object")
          for (const [key, item] of Object.entries(value)) {
            if (key === "$ref" && typeof item === "string") refs.push(item);
            else walk(item);
          }
      }
      walk(body);
      for (const ref of refs) await schema(new URL(ref, absolute).href);
    }
    for (const name of ["Request schema", "Complete response schema"])
      await schema(
        (await workspace
          .getByRole("link", { name, exact: true })
          .getAttribute("href"))!,
      );
    for (const name of [
      "Scientific source contract",
      "Diagnostic profile and compatibility scope",
      "Operational resolution",
    ])
      expect(
        (
          await page.request.get(
            (await workspace
              .getByRole("link", { name, exact: true })
              .getAttribute("href"))!,
          )
        ).ok(),
      ).toBe(true);
    const select = workspace.getByLabel("Complete native example", {
      exact: true,
    });
    if (!positive) await expect(select).toBeDisabled();
    else {
      await select.selectOption("0");
      await expect(
        workspace.getByLabel("Original FCU request JSON", { exact: true }),
      ).toHaveValue(examples[0].request);
      await select.selectOption("");
      await expect(
        workspace.getByLabel("Original FCU request JSON", { exact: true }),
      ).toHaveValue("");
    }
  });
