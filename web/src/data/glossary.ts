import projection from "./glossary.generated.json";

export interface GlossaryEntry {
  id: string;
  term: string;
  definition: string;
  aliases: string[];
  lessonIds: string[];
}
// This checked projection is a presentation of spec/README.md, not a second authority.
export const glossary: readonly GlossaryEntry[] = projection.entries;
export const glossaryAuthority = projection.authority;
