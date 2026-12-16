/** Display only the catalog's per-target evidence; draft/source review stays separate. */
import type { CatalogRule } from "./catalog";
export function runtimeEvidence(rule: CatalogRule | undefined): string {
  if (!rule) return "Runtime evidence unavailable in the current catalog.";
  return Object.entries(rule.verification)
    .map(
      ([language, cell]) => `${language}: ${cell.status.replaceAll("_", " ")}`,
    )
    .join("; ");
}
