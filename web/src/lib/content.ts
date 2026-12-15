import type { Rule } from "./generated/cards";
export type { Rule, RuleIndex } from "./generated/cards";

const pages = import.meta.glob("../data/generated/rule-*.json");
export async function loadRule(id: string): Promise<Rule> {
  const load = pages[`../data/generated/rule-${id}.json`];
  if (!load) throw new Error(`Unknown rule: ${id}`);
  const module = (await load()) as { default: Rule };
  return module.default;
}

export type CanonicalRule = Rule & {
  pipeline: Exclude<
    Rule["pipeline"],
    | { profile: unknown }
    | { vpacc: unknown }
    | { sourceScreening: unknown }
    | { economizerScreening: unknown }
    | { aircx: unknown }
    | { resetTrim: unknown }
  >;
};
/** Metadata distinction only; never evaluate source AST or timing in the browser. */
export function isCanonicalRule(rule: Rule): rule is CanonicalRule {
  return (
    !("profile" in rule.pipeline) &&
    !("vpacc" in rule.pipeline) &&
    !("sourceScreening" in rule.pipeline) &&
    !("economizerScreening" in rule.pipeline) &&
    !("aircx" in rule.pipeline) &&
    !("resetTrim" in rule.pipeline)
  );
}
