import { glossary } from "../data/glossary";
export interface GlossaryRun {
  text: string;
  term?: string;
}
const aliases = new Map(
  glossary.flatMap((entry) =>
    entry.aliases.map((alias) => [alias.toLowerCase(), entry.id] as const),
  ),
);
const escape = (text: string) => text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const pattern = [...aliases.keys()]
  .sort((a, b) => b.length - a.length)
  .map(escape)
  .join("|");

/** Link the first narrative use per lesson, preserving every source character. */
export function glossaryRuns(text: string, seen: Set<string>): GlossaryRun[] {
  const runs: GlossaryRun[] = [];
  let cursor = 0;
  for (const match of text.matchAll(new RegExp(`\\b(${pattern})\\b`, "gi"))) {
    const id = aliases.get(match[0].toLowerCase())!;
    if (seen.has(id)) continue;
    if (match.index > cursor)
      runs.push({ text: text.slice(cursor, match.index) });
    runs.push({ text: match[0], term: id });
    seen.add(id);
    cursor = match.index + match[0].length;
  }
  if (cursor < text.length) runs.push({ text: text.slice(cursor) });
  return runs;
}
