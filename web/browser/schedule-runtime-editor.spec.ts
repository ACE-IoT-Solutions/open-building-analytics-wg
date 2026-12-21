import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import { scheduleCohort, scheduleIds } from "./schedule-runtime-fixtures";
for (const slug of scheduleIds)
  for (const viewport of [
    { width: 390, height: 844 },
    { width: 1280, height: 900 },
  ])
    for (const count of slug === "sched-motor-offhrs" && viewport.width === 390
      ? [2000, 100000]
      : [2000]) {
      test(`${slug} ${count}rows complete raw editor keyboard scrolling and exact export at${viewport.width}px`, async ({
        page,
      }) => {
        test.setTimeout(120000);
        await page.setViewportSize(viewport);
        const fixture = scheduleCohort(slug, count);
        // Preserve caller Unicode, JSON whitespace and numeric lexemes, not only parsed values.
        const text = JSON.stringify(fixture.request)
          .replace('"hand-site"', '"源-🌡️-é"')
          .replace('"pollSeconds":300', '"pollSeconds":3e2')
          .replace('"profile":', '"profile":  ');
        await page.goto("./#rules/" + fixture.ruleId);
        const editor = page.getByLabel(
          "Complete source request, including parameters",
        );
        await editor.fill(text);
        await expect(editor).toHaveValue(text);
        await expect(editor).toHaveAttribute("wrap", "off");
        await editor.focus();
        await editor.press(
          process.platform === "darwin" ? "Meta+ArrowRight" : "End",
        );
        const end = await editor.evaluate((el) => {
          const input = el as HTMLTextAreaElement;
          return {
            value: input.value,
            selection: input.selectionStart,
            width: input.getBoundingClientRect().width,
            scrollWidth: input.scrollWidth,
            scrollLeft: input.scrollLeft,
            clientWidth: input.clientWidth,
            pageOverflow:
              document.documentElement.scrollWidth - window.innerWidth,
            whiteSpace: getComputedStyle(input).whiteSpace,
            overflow: getComputedStyle(input).overflowX,
          };
        });
        expect(end.value).toBe(text);
        expect(end.selection).toBe(text.length);
        expect(end.scrollWidth).toBeGreaterThan(end.clientWidth);
        expect(end.scrollLeft).toBeGreaterThan(0);
        expect(end.width).toBeLessThanOrEqual(viewport.width);
        expect(end.pageOverflow).toBeLessThanOrEqual(1);
        expect(end.whiteSpace).toBe("pre");
        expect(end.overflow).toBe("auto");
        await editor.press(
          process.platform === "darwin" ? "Meta+ArrowLeft" : "Home",
        );
        await expect
          .poll(() =>
            editor.evaluate((el) => (el as HTMLTextAreaElement).selectionStart),
          )
          .toBe(0);
        // Chromium on Linux can retain its native padding as scrollLeft after Home.
        // The first character must remain visible; do not require an OS-specific origin.
        const padding = await editor.evaluate((el) =>
          parseFloat(getComputedStyle(el).paddingLeft),
        );
        await expect
          .poll(() =>
            editor.evaluate((el) => (el as HTMLTextAreaElement).scrollLeft),
          )
          .toBeLessThanOrEqual(padding);
        await expect(editor).toHaveValue(text);
        await page
          .getByRole("button", { name: "Evaluate in native WASM", exact: true })
          .click();
        const result = page.getByRole("region", {
          name: "Native schedule runtime result",
          exact: true,
        });
        await expect(result.locator("tbody tr")).toHaveCount(200);
        const visible = await result.evaluate((root) => {
          const fields = [...root.querySelectorAll("thead th")].map((th) =>
            th.textContent!.trim(),
          );
          return [...root.querySelectorAll("tbody tr")].map((row) =>
            Object.fromEntries(
              [...row.querySelectorAll("td")].map((cell, i) => [
                fields[i],
                JSON.parse(cell.textContent!),
              ]),
            ),
          );
        });
        expect(visible).toEqual(
          Array.from({ length: 200 }, (_, i) =>
            Object.fromEntries(
              Object.entries(fixture.expected.trace).map(([key, values]) => [
                key,
                values[i],
              ]),
            ),
          ),
        );
        const downloads: import("@playwright/test").Download[] = [];
        page.on("download", (download) => downloads.push(download));
        await result
          .getByRole("button", {
            name: "Export exact full request and native response",
          })
          .click();
        await expect.poll(() => downloads.length).toBe(2);
        for (const download of downloads) {
          const actual = readFileSync((await download.path())!, "utf8");
          if (download.suggestedFilename().includes("requestJson"))
            expect(actual).toBe(text);
          else {
            const response = JSON.parse(actual);
            expect(response.trace).toEqual(fixture.expected.trace);
            expect(response.summary).toEqual(fixture.expected.summary);
          }
        }
        await expect(editor).toHaveValue(text);
      });
    }
