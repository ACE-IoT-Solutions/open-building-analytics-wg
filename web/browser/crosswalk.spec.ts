import { expect, test } from "@playwright/test";
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";

function currentCard(family: string, name: string) {
  const path = resolve("../rules", family, name, "card.yaml");
  return existsSync(path) ? JSON.parse(readFileSync(path, "utf8")) : null;
}

test("existing source card links replace the stale absent-card message", async ({
  page,
}) => {
  await page.goto("/#rules/g36.mzvav.fc01");
  const variants = page.getByRole("region", {
    name: "Rule variants",
    exact: true,
  });
  const card = variants.getByRole("link", {
    name: `OBA card: openfdd.fc1 (${currentCard("openfdd", "fc1").status})`,
    exact: true,
  });
  await expect(card).toHaveAttribute("href", "#rules/openfdd.fc1");
  await expect(variants).not.toContainText(
    "its OBA card is still being authored",
  );
  await expect(
    variants.getByRole("link", {
      name: "openfdd.fc1 at the pinned upstream commit",
    }),
  ).toHaveAttribute(
    "href",
    /16b34032255f76fc4ff527c094c1b63f6f7085bd\/sql\/fdd\/postgres\/rules\/fc1_duct_static_low.sql$/,
  );
  await card.click();
  await expect(page).toHaveURL(/#rules\/openfdd.fc1$/);
  await expect(page.getByRole("heading", { level: 1 })).toContainText(
    "pressure",
  );
});

test("source variant availability follows the actual catalog", async ({
  page,
}) => {
  await page.goto("/#rules/oba.sensor.flatline");
  const variants = page.getByRole("region", {
    name: "Rule variants",
    exact: true,
  });
  const card = currentCard("openfdd", "sv-flatline");
  const link = variants.locator('a[href="#rules/openfdd.sv-flatline"]');
  if (card) {
    await expect(link).toContainText(`(${card.status})`);
    await expect(variants).not.toContainText(
      "its OBA card is still being authored",
    );
  } else {
    await expect(variants).toContainText(
      "its OBA card is still being authored",
    );
    await expect(link).toHaveCount(0);
  }
  await expect(
    variants.getByRole("link", {
      name: "openfdd.sv-flatline at the pinned upstream commit",
    }),
  ).toBeVisible();
});

test("cross-family links retain the authored policy differences", async ({
  page,
}) => {
  await page.goto("/#rules/apar.r26");
  const variants = page.getByRole("region", {
    name: "Rule variants",
    exact: true,
  });
  await expect(variants).toContainText("No cross-family conformance asserted");
  await expect(variants).toContainText("APAR raw min then one allowance");
  const target = currentCard("g36.mzvav", "fc02");
  const related = variants.getByRole("link", {
    name: `${target.id}: ${target.title} (${target.status})`,
    exact: true,
  });
  await expect(related).toContainText(currentCard("g36.mzvav", "fc02").status);
  await related.click();
  await expect(page).toHaveURL(/#rules\/g36.mzvav.fc02$/);
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Mixed");
});
