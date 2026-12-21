/** Metadata-only catalog discovery. This module never evaluates observations. */
import type { EquipmentVocabulary } from "./equipment";
export interface VerificationCell {
  status: string;
  reason: string | null;
  casesPassed: number;
  casesRequired: number;
  reports: string[];
}
export interface CatalogRule {
  id: string;
  title: string;
  family: string;
  category: string;
  equipment: string[];
  equipmentConceptIds: string[];
  equipmentFilterIds: string[];
  equipmentSearchTerms: string[];
  pointRequirements: {
    role: string;
    pointClass: string;
    label: string;
    ownerClass: string;
    collection: boolean;
    completeMembershipRequired: boolean;
    shape: string;
    reviewState: string;
  }[];
  summary: string;
  revision: number;
  status: string;
  requiredRoles: string[];
  optionalRoles?: string[];
  relatedInputs?: {
    kind: "multi-relation";
    headerMatchSufficient: false;
    relations: string[];
    note: string;
  };
  faultIdeas: string[];
  verification: Record<string, VerificationCell>;
  verifiedLanguages: string[];
  browserExampleDeclared: boolean;
  vectorCount: number;
  source: { path: string; sha256: string; commit: string | null; url: string };
  links: Record<string, string>;
}
export interface CatalogFamily {
  id: string;
  title: string;
  scope: string;
  limits: string[];
  ruleIds: string[];
  sourceIds: string[];
}
export interface Catalog {
  schemaVersion: string;
  specVersion: string;
  title: string;
  links: Record<string, string>;
  provenance: Record<string, unknown>;
  languages: string[];
  families: CatalogFamily[];
  roles: { name: string; unit: string; quantityKind: string }[];
  sources: { id: string; citation: string; url: string; status?: string }[];
  rules: CatalogRule[];
  equipmentVocabulary: EquipmentVocabulary;
  pointVocabulary: { id: string; label: string; sourceRoles: string[] }[];
}
export interface CatalogFilters {
  search: string;
  family: string;
  equipment: string;
  category: string;
  role: string;
  status: string;
  language: string;
  idea: string;
  columnsOnly: boolean;
}
export const emptyFilters = (): CatalogFilters => ({
  search: "",
  family: "",
  equipment: "",
  category: "",
  role: "",
  status: "",
  language: "",
  idea: "",
  columnsOnly: false,
});
export function declaredRoles(rule: CatalogRule): string[] {
  return [...rule.requiredRoles, ...(rule.optionalRoles || [])];
}
export function columnReadiness(
  rule: CatalogRule,
  columns: ReadonlySet<string>,
): string {
  if (rule.relatedInputs?.headerMatchSufficient === false)
    return `Separate related inputs required: ${rule.relatedInputs.relations.join(", ")}. ${rule.relatedInputs.note}`;
  const missing = missingRoles(rule, columns);
  return missing.length
    ? `Missing declared columns: ${missing.join(", ")}`
    : "All required history columns selected; qualified bindings and usable evidence still need checking.";
}
export function missingRoles(
  rule: CatalogRule,
  columns: ReadonlySet<string>,
): string[] {
  return rule.requiredRoles.filter((name) => !columns.has(name));
}
export function filterRules(
  rules: readonly CatalogRule[],
  filters: CatalogFilters,
  columns: ReadonlySet<string>,
): CatalogRule[] {
  const query = filters.search.trim().toLowerCase();
  return rules.filter((rule) => {
    if (filters.family && rule.family !== filters.family) return false;
    if (
      filters.equipment &&
      !rule.equipmentFilterIds.includes(filters.equipment) &&
      !rule.equipment.includes(filters.equipment)
    )
      return false;
    if (filters.category && rule.category !== filters.category) return false;
    if (
      filters.role &&
      !declaredRoles(rule).includes(filters.role) &&
      !rule.pointRequirements.some(
        (requirement) => requirement.pointClass === filters.role,
      )
    )
      return false;
    if (filters.status && rule.status !== filters.status) return false;
    if (filters.language && !rule.verifiedLanguages.includes(filters.language))
      return false;
    if (filters.idea && !rule.faultIdeas.includes(filters.idea)) return false;
    if (
      filters.columnsOnly &&
      (rule.relatedInputs?.headerMatchSufficient === false ||
        missingRoles(rule, columns).length)
    )
      return false;
    return (
      !query ||
      [
        rule.id,
        rule.title,
        rule.summary,
        rule.family,
        rule.category,
        ...rule.equipment,
        ...rule.equipmentSearchTerms,
        ...rule.pointRequirements.flatMap((requirement) => [
          requirement.label,
          requirement.pointClass,
        ]),
        ...declaredRoles(rule),
        ...rule.faultIdeas,
      ]
        .join(" ")
        .toLowerCase()
        .includes(query)
    );
  });
}
let pending: Promise<Catalog> | undefined;
export function loadCatalog(): Promise<Catalog> {
  if (!pending) {
    pending = fetch(new URL("./rules.json?schema=1.1.0", document.baseURI))
      .then(async (response) => {
        if (!response.ok)
          throw new Error("The rule catalog could not be loaded.");
        const value = await response.json();
        if (
          value.schemaVersion !== "1.1.0" ||
          !Array.isArray(value.rules) ||
          !Array.isArray(value.roles) ||
          !Array.isArray(value.families) ||
          value.equipmentVocabulary?.scope !== "discovery-only" ||
          !Array.isArray(value.equipmentVocabulary?.concepts) ||
          !value.rules.every(
            (rule: CatalogRule) =>
              Array.isArray(rule.equipmentFilterIds) &&
              Array.isArray(rule.equipmentConceptIds) &&
              Array.isArray(rule.equipmentSearchTerms),
          )
        )
          throw new Error("The rule catalog format is unsupported.");
        return value as Catalog;
      })
      .catch((error) => {
        pending = undefined;
        throw error;
      });
  }
  return pending;
}
