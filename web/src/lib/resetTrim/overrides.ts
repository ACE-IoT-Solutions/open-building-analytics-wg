import { member, members } from "./json";
import { editParameter } from "../economizer/parameters";

export interface Overrides {
  parameters?: string;
  poll?: string;
  values: Record<string, string>;
}
export function sourceSyntax(source: string) {
  const spans = members(source),
    parameters = spans.get("parameters"),
    poll = spans.get("poll_seconds");
  return {
    spans,
    parameters: parameters ? source.slice(...parameters) : "",
    poll: poll ? source.slice(...poll) : "",
  };
}
export function editOverride(
  syntax: ReturnType<typeof sourceSyntax> | undefined,
  current: Overrides,
  name: string,
  text: string,
): Overrides {
  const next = { ...current, values: { ...current.values } };
  if (name === "poll_seconds")
    next.poll = member(editParameter('{"poll_seconds":0}', name, text), name);
  else
    next.parameters = editParameter(
      current.parameters ?? syntax?.parameters ?? "",
      name,
      text,
    );
  next.values[name] = member(
    editParameter('{"value":0}', "value", text),
    "value",
  );
  return next;
}
/** Replace only edited top-level fragments; retain every other source byte. */
export function effectiveRequest(
  source: string,
  overrides: Overrides,
  spans?: Map<string, [number, number]>,
): string {
  const changes = [
    ["parameters", overrides.parameters],
    ["poll_seconds", overrides.poll],
  ].filter((entry): entry is [string, string] => entry[1] !== undefined);
  if (!changes.length) return source;
  const locations = spans ?? members(source);
  const replacements = changes.map(([key, value]) => {
    const span = locations.get(key);
    if (!span) throw new Error(`Missing request member ${key}.`);
    return { span, value };
  });
  replacements.sort((a, b) => b.span[0] - a.span[0]);
  return replacements.reduce(
    (text, { span, value }) =>
      text.slice(0, span[0]) + value + text.slice(span[1]),
    source,
  );
}
