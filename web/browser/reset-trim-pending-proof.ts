/** Pending rendering checks use actual paint and native interaction, not visibility alone. */
import {
  expect,
  type Locator,
  type Page,
  type TestInfo,
} from "@playwright/test";

export async function readyFindWitness(region: Locator): Promise<string> {
  return region.evaluate((element) => {
    const style = getComputedStyle(element);
    if (style.opacity !== "1" || style.visibility !== "visible")
      throw new Error("Ready rendering must remain visible and opaque");
    const token = element
      .querySelector("tbody td:nth-child(2)")!
      .textContent!.trim();
    const selection = getSelection()!;
    const range = document.createRange();
    range.setStart(element, 0);
    range.collapse(true);
    selection.removeAllRanges();
    selection.addRange(range);
    const search = window as typeof window & {
      find(
        text: string,
        matchCase: boolean,
        backwards: boolean,
        wrap: boolean,
      ): boolean;
    };
    if (
      !token ||
      !search.find(token, false, false, false) ||
      !element.contains(selection.anchorNode)
    )
      throw new Error("Ready result Find witness required");
    selection.removeAllRanges();
    return token;
  });
}

async function blankPaint(page: Page, region: Locator, info: TestInfo) {
  const expected = await region.evaluate((element) => {
    const bounds = element.getBoundingClientRect();
    let ancestor = element.parentElement;
    let color: RegExpMatchArray | null = null;
    while (ancestor && !color) {
      color = getComputedStyle(ancestor).backgroundColor.match(
        /^rgb\((\d+),\s*(\d+),\s*(\d+)\)$/,
      );
      ancestor = ancestor.parentElement;
    }
    if (!color)
      throw new Error(
        "Opaque ancestor background required for blank paint proof",
      );
    return {
      clip: {
        x: bounds.x + scrollX,
        y: bounds.y + scrollY,
        width: bounds.width,
        height: bounds.height,
      },
      rgb: color.slice(1).map(Number),
    };
  });
  const png = await page.screenshot({ clip: expected.clip, fullPage: true });
  await info.attach("pending-blank-paint", {
    body: png,
    contentType: "image/png",
  });
  const pixels = await page.evaluate(
    async ({ encoded, rgb }) => {
      const response = await fetch(`data:image/png;base64,${encoded}`);
      const bitmap = await createImageBitmap(await response.blob());
      const canvas = new OffscreenCanvas(bitmap.width, bitmap.height);
      const context = canvas.getContext("2d")!;
      context.drawImage(bitmap, 0, 0);
      const data = context.getImageData(0, 0, bitmap.width, bitmap.height).data;
      let mismatches = 0;
      for (let index = 0; index < data.length; index += 4)
        if (
          data[index] !== rgb[0] ||
          data[index + 1] !== rgb[1] ||
          data[index + 2] !== rgb[2] ||
          data[index + 3] !== 255
        )
          mismatches++;
      bitmap.close();
      return { width: canvas.width, height: canvas.height, mismatches };
    },
    { encoded: png.toString("base64"), rgb: expected.rgb },
  );
  expect(
    pixels.mismatches,
    "Pending subtree must paint only its ancestor background",
  ).toBe(0);
  return pixels;
}

export async function assertPendingConcealment(
  page: Page,
  region: Locator,
  witness: string,
  info: TestInfo,
) {
  await expect(region).toHaveCSS("opacity", "0");
  await expect(region).toHaveAttribute("inert", "");
  await expect(region).toHaveAttribute("aria-hidden", "true");
  expect(await region.getAttribute("data-token")).toBeNull();
  expect(await region.getAttribute("data-view-index")).toBeNull();
  await expect(
    region.locator("[data-native-row], [data-summary-row]"),
  ).toHaveCount(0);
  await expect(region.locator("input")).toHaveCount(3);
  await expect(region.locator("input:disabled")).toHaveCount(0);
  await expect(region.locator('.table-scroll[tabindex="0"]')).toHaveCount(2);
  await expect(page.locator("#reset-trim-confirm_min")).toBeEnabled();
  await expect(page.locator("#reset-trim-poll")).toBeEnabled();
  await expect(
    page.getByLabel("Original raw JSON request", { exact: true }),
  ).toBeEnabled();
  await expect(
    page.getByRole("button", { name: "Clear RESET/TRIM session", exact: true }),
  ).toBeEnabled();
  for (const name of [
    "Download effective request JSON",
    "Apply effective request to editor",
    "Clear control overrides and evaluate original source",
    "Evaluating full native batch…",
    "Download exact native response JSON",
  ])
    await expect(
      page.getByRole("button", { name, exact: true }),
    ).toBeDisabled();
  const paint = await blankPaint(page, region, info);
  const focus = await region.evaluate((element) => {
    const outside = document.querySelector<HTMLElement>(
      "#reset-trim-confirm_min",
    )!;
    outside.focus();
    let events = 0;
    const count = () => events++;
    element.addEventListener("focusin", count);
    const owners = [
      ...element.querySelectorAll<HTMLElement>("input,.table-scroll"),
    ];
    const preserved = owners.map((owner) => {
      owner.focus();
      return document.activeElement === outside;
    });
    element.removeEventListener("focusin", count);
    return { owners: owners.length, preserved, events };
  });
  expect(focus).toEqual({
    owners: 5,
    preserved: [true, true, true, true, true],
    events: 0,
  });
  for (let index = 0; index < 35; index++) {
    await page.keyboard.press("Tab");
    expect(
      await region.evaluate((element) =>
        element.contains(document.activeElement),
      ),
    ).toBe(false);
  }
  const find = await region.evaluate((element, token) => {
    const selection = getSelection()!;
    const range = document.createRange();
    range.setStart(element, 0);
    range.collapse(true);
    selection.removeAllRanges();
    selection.addRange(range);
    const search = window as typeof window & {
      find(
        text: string,
        matchCase: boolean,
        backwards: boolean,
        wrap: boolean,
      ): boolean;
    };
    const found = search.find(token, false, false, false);
    const inside = found && element.contains(selection.anchorNode);
    selection.removeAllRanges();
    return { found, inside };
  }, witness);
  expect(
    find.inside,
    "Find may match another page copy but never pending result text",
  ).toBe(false);
  await region.evaluate((element) => {
    const state = { events: [] as string[] };
    (element as HTMLElement & { pendingEvents: typeof state }).pendingEvents =
      state;
    for (const type of ["click", "input", "change", "focusin"])
      element.addEventListener(
        type,
        (event) => state.events.push(event.type),
        true,
      );
  });
  const pointerTargets = [];
  for (let index = 0; index < 5; index++) {
    const point = await region.evaluate((element, ownerIndex) => {
      const owner = element.querySelectorAll<HTMLElement>(
        "input,.table-scroll",
      )[ownerIndex];
      owner.scrollIntoView({ block: "center" });
      const bounds = owner.getBoundingClientRect();
      const x =
        (Math.max(0, bounds.left) + Math.min(innerWidth, bounds.right)) / 2;
      const y =
        (Math.max(0, bounds.top) + Math.min(innerHeight, bounds.bottom)) / 2;
      if (x < 0 || x >= innerWidth || y < 0 || y >= innerHeight)
        throw new Error("Visible hit intersection required");
      return {
        x,
        y,
        inside: element.contains(document.elementFromPoint(x, y)),
      };
    }, index);
    expect(point.inside).toBe(false);
    await page.mouse.click(point.x, point.y);
    pointerTargets.push(point);
  }
  const drag = await region.evaluate((element) => {
    getSelection()!.removeAllRanges();
    const cell = element.querySelector<HTMLElement>("tbody td:nth-child(2)")!;
    cell.scrollIntoView({ block: "center", inline: "center" });
    const bounds = cell.getBoundingClientRect();
    return {
      x: Math.max(1, bounds.left + 2),
      y: Math.min(innerHeight - 2, Math.max(2, bounds.top + bounds.height / 2)),
      end: Math.min(innerWidth - 2, bounds.right - 2),
    };
  });
  await page.mouse.move(drag.x, drag.y);
  await page.mouse.down();
  await page.mouse.move(drag.end, drag.y, { steps: 8 });
  await page.mouse.up();
  const selected = await page.evaluate(() => getSelection()!.toString());
  expect(selected).not.toContain(witness);
  expect(
    await region.evaluate(
      (element) =>
        (element as HTMLElement & { pendingEvents: { events: string[] } })
          .pendingEvents.events,
    ),
  ).toEqual([]);
  const cdp = await page.context().newCDPSession(page);
  const ax = await cdp.send("Accessibility.getFullAXTree");
  const names = ax.nodes
    .filter((node) => !node.ignored)
    .map((node) => node.name?.value || "");
  for (const name of [
    "Native RESET/TRIM timeline",
    "Native RESET/TRIM source summaries",
    "Original response row index",
    "Timeline row scrubber",
    "Summary row index",
  ])
    expect(names).not.toContain(name);
  await cdp.detach();
  await info.attach("pending-native-protections", {
    body: JSON.stringify({
      paint,
      focus,
      find,
      pointerTargets,
      selected,
      axResultOwnersAbsent: true,
    }),
    contentType: "application/json",
  });
}
