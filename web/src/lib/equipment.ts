/** Discovery metadata only; these concepts never qualify a building or its points. */
export interface EquipmentConcept {
  id: string;
  label: string;
  kind: "equipment" | "system" | "location" | "source-scope";
  aliases: string[];
  broader: string[];
  ontologyAliases?: string[];
  basis: string;
  equipmentClass?: string;
  shape?: string;
}
export interface EquipmentVocabulary {
  scope: "discovery-only";
  matching: "broader-or-narrower";
  provenance: Record<string, unknown>;
  concepts: EquipmentConcept[];
}
const groups = [
  ["equipment", "Equipment"],
  ["system", "Systems and loops"],
  ["location", "Spaces"],
  ["source-scope", "Other source scopes"],
] as const;

export function equipmentOptions(
  vocabulary: EquipmentVocabulary,
  rules: readonly { equipmentFilterIds: string[] }[],
) {
  const used = new Set(rules.flatMap((rule) => rule.equipmentFilterIds));
  return groups
    .map(([kind, label]) => {
      const concepts = vocabulary.concepts.filter(
        (concept) => concept.kind === kind && used.has(concept.id),
      );
      const ids = new Set(concepts.map((concept) => concept.id));
      const visited = new Set<string>();
      const choices: { id: string; label: string; depth: number }[] = [];
      function visit(concept: EquipmentConcept, depth: number) {
        if (visited.has(concept.id)) return;
        visited.add(concept.id);
        choices.push({ id: concept.id, label: concept.label, depth });
        for (const child of concepts.filter((row) =>
          row.broader.includes(concept.id),
        ))
          visit(child, depth + 1);
      }
      for (const concept of concepts.filter(
        (row) => !row.broader.some((id) => ids.has(id)),
      ))
        visit(concept, 0);
      for (const concept of concepts) visit(concept, 0);
      return { kind, label, choices };
    })
    .filter((group) => group.choices.length);
}
