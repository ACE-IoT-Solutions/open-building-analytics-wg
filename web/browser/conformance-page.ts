import { expect, type Page } from "@playwright/test";

interface Matrix {
  languages: string[];
  rules: {
    id: string;
    languages: Record<
      string,
      {
        status: string;
        reason: string;
        casesPassed: number;
        casesRequired: number;
      }
    >;
  }[];
}

/** Check every cell in one snapshot; browser round trips must not grow with the catalog. */
export async function expectEveryConformanceReason(page: Page, matrix: Matrix) {
  const rows = page
    .getByRole("table", {
      name: "Rule by language; inspect a status for the evidence or missing work.",
      exact: true,
    })
    .locator("tbody tr");
  await expect(rows).toHaveCount(matrix.rules.length);
  const observed = await rows.evaluateAll((elements) =>
    elements.map((row) => ({
      id: row.querySelector("th a")?.textContent?.trim(),
      cells: [...row.querySelectorAll("td")].slice(1).map((cell) => ({
        status: cell
          .querySelector("summary")
          ?.textContent?.replace(/\s+/g, " ")
          .trim(),
        reason: cell
          .querySelector("details p")
          ?.textContent?.replace(/\s+/g, " ")
          .trim(),
        cases: cell
          .querySelectorAll("details p")[1]
          ?.textContent?.replace(/\s+/g, " ")
          .trim(),
      })),
    })),
  );
  const normalize = (value: string) => value.replace(/\s+/g, " ").trim();
  expect(observed).toEqual(
    matrix.rules.map((rule) => ({
      id: rule.id,
      cells: matrix.languages.map((language) => ({
        status: normalize(rule.languages[language].status),
        reason: normalize(rule.languages[language].reason),
        cases: ["verified", "failing"].includes(rule.languages[language].status)
          ? `${rule.languages[language].casesPassed} / ${rule.languages[language].casesRequired} cases`
          : ["stale", "unverified"].includes(rule.languages[language].status)
            ? `Current case coverage is unverified (${rule.languages[language].casesRequired} required).`
            : undefined,
      })),
    })),
  );

  // Native details behavior is shared. Exercise real controls for each language and status.
  const representatives = new Map<string, { row: number; column: number }>();
  matrix.rules.forEach((rule, row) =>
    matrix.languages.forEach((language, column) => {
      if (!representatives.has(language))
        representatives.set(language, { row, column });
      const status = `status:${rule.languages[language].status}`;
      if (!representatives.has(status))
        representatives.set(status, { row, column });
    }),
  );
  const visited = new Set<string>();
  for (const { row, column } of representatives.values()) {
    const key = `${row}:${column}`;
    if (visited.has(key)) continue;
    visited.add(key);
    const cell = rows
      .nth(row)
      .getByRole("cell")
      .nth(column + 1);
    const details = cell.locator("details");
    const summary = details.locator("summary");
    if (visited.size === 1) {
      await summary.focus();
      await summary.press("Enter");
    } else await summary.click();
    await expect(details).toHaveAttribute("open", "");
    await expect(details.locator("p").first()).toBeVisible();
    await expect(cell).toContainText(
      matrix.rules[row].languages[matrix.languages[column]].reason,
    );
  }
}
