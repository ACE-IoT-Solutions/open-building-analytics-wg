import type { TerminalSetbackPresentation } from "./terminalSetbackPresentation";
import type { Rule as GeneratedRule } from "./generated/cards";
export type { RuleIndex } from "./generated/cards";

export type Rule = GeneratedRule & {
  terminalSetbackPresentation?: TerminalSetbackPresentation;
  zoneComfortPresentation?: {
    profileId: string;
    availability: string;
    numericDomain: string;
    readiness: string;
    configuration: unknown;
    parameters: {
      name: string;
      unit: string;
      default: number | null;
      description: string;
    }[];
    figures: { kind: string; title: string; alt: string; url: string }[];
    examples: {
      id: string;
      kind: string;
      files: { name: string; url: string; sha256: string }[];
    }[];
  };
  utilitySIPresentation?: {
    figures?: { kind: string; title: string; alt: string; url: string }[];
    profileId: string;
    conformanceLevel: 1;
    coverage: string;
    historyRolesOptional: true;
    relatedInputs: string[];
    readiness: string;
    examples: {
      id: string;
      title: string;
      kind: string;
      basis: unknown;
      inputFormat: string;
      links: Record<string, string>;
      requestJson: string;
      expectedJson: string;
      typedSqlJson: string;
      sha256: Record<string, string>;
    }[];
  };
  condenserWaterPresentation?: {
    profileId: string;
    flow: { steps: string[]; disclosure: string };
    examples: {
      id: string;
      kind: string;
      files: { name: string; url: string; sha256: string }[];
    }[];
  };
  chilledWaterPresentation?: {
    profileId: string;
    examples: {
      id: string;
      kind: string;
      files: { name: string; url: string; sha256: string }[];
    }[];
    figures: {
      kind: string;
      title: string;
      alt: string;
      graph: {
        nodes: { id: string; label: string }[];
        edges: { from: string; to: string }[];
      };
    }[];
  };
  unitarySZVAVNative?: {
    legacyConditionCount: number;
    profileId: string;
    authorityId: string;
    stateScope: string;
    examples: {
      id: string;
      requestJson: string;
      url: string;
      expectedUrl: string;
      authorityUrl: string;
      sha256: Record<string, string>;
    }[];
    contracts: { path: string; url: string; sha256: string }[];
  };
  unitaryFCUNative?: {
    id: string;
    requestJson: string;
    url: string;
    expectedUrl: string;
    authorityUrl: string;
  }[];
  scheduleRuntimePresentation?: {
    figures: {
      id: string;
      title: string;
      source: string;
      graph: {
        nodes: { id: string; label: string }[];
        edges: { from: string; to: string }[];
      };
    }[];
    vectors: {
      id: string;
      requestJson: string;
      authority: unknown;
      url: string;
    }[];
  };
};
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
    | { scheduleRuntime: unknown }
    | { minimumOutdoorAir: unknown }
    | { chilledWaterLowDelta: unknown }
    | { condenserWaterPrimary: unknown }
    | { utilitySIAggregate: unknown }
    | { terminalSetback: unknown }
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
    !("scheduleRuntime" in rule.pipeline) &&
    !("resetTrim" in rule.pipeline) &&
    !("minimumOutdoorAir" in rule.pipeline) &&
    !("chilledWaterLowDelta" in rule.pipeline) &&
    !("condenserWaterPrimary" in rule.pipeline) &&
    !("utilitySIAggregate" in rule.pipeline) &&
    !("terminalSetback" in rule.pipeline)
  );
}
