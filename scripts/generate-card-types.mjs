#!/usr/bin/env node
/** Generate card/vector types from canonical JSON Schemas. --check never writes files. */
import { readFile, writeFile, mkdir } from "node:fs/promises";
import { createHash } from "node:crypto";
import { createRequire } from "node:module";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(resolve(root, "web/package.json"));
const { compile } = require("json-schema-to-typescript");
const prettier = require("prettier");
const schemas = [
  ["minimum-oa/v1/request.schema.json", "MinimumOaRequest"],
  ["minimum-oa/v1/binding.schema.json", "MinimumOaBinding"],
  ["minimum-oa/v1/columns.schema.json", "MinimumOaColumns"],
  ["minimum-oa/v1/parameterization.schema.json", "MinimumOaParameterization"],
  ["minimum-oa/v1/response.schema.json", "MinimumOaResponse"],
  ["minimum-oa/v1/diagnostic.schema.json", "MinimumOaDiagnostic"],
  ["minimum-oa/v1/case.schema.json", "MinimumOaCase"],

  ["aircx-vector-case.schema.json", "AircxVectorCase"],
  ["aircx-vector-expected.schema.json", "AircxVectorExpected"],
  ["aircx-completed-output.schema.json", "AircxCompletedOutput"],
  ["rule-card.schema.json", "RuleCard"],
  ["economizer-case.schema.json", "EconomizerCase"],
  ["economizer-expected.schema.json", "EconomizerExpected"],
  ["vector-case.schema.json", "VectorCase"],
  ["vector-expected.schema.json", "VectorExpected"],
  ["vpacc-vector-case.schema.json", "VpaccVectorCase"],
  ["source-screening-case.schema.json", "SourceScreeningCase"],
  ["source-screening-expected.schema.json", "SourceScreeningExpected"],
  ["vpacc-vector-expected.schema.json", "VpaccVectorExpected"],
  ["vpacc-native-result.schema.json", "VpaccNativeResult"],
  [
    "../docs/evidence/openfdd-reset-trim-authority-20261215/_generated/source-only-packet-execution/response.schema.json",
    "ResetTrimNativeResult",
  ],
  ["unitary-binding.schema.json", "UnitaryBinding"],
  ["unitary-clock-case.schema.json", "UnitaryClockCase"],
  ["unitary-vector-case.schema.json", "UnitaryVectorCase"],
  ["unitary-vector-expected.schema.json", "UnitaryVectorExpected"],
];
const digest = createHash("sha256");
for (const path of [
  ...schemas.map(([path]) => path),
  "logic.schema.json",
  "vpacc-binding.schema.json",
  "unitary-logic.schema.json",
])
  digest.update(await readFile(resolve(root, "spec", path)));
const generated = [];
for (const [path, name] of schemas) {
  const schema = JSON.parse(
    await readFile(resolve(root, "spec", path), "utf8"),
  );
  // The source title is presentation metadata. A stable export name is part of the TS contract.
  const compiled = await compile({ ...schema, title: name }, name, {
    cwd: path.startsWith("minimum-oa/") ? dirname(resolve(root, "spec", path)) : resolve(root, "spec"),
    bannerComment: "",
    unreachableDefinitions: true,
    additionalProperties: false,
    unknownAny: true,
  });
  // Scope C6's schema-local declarations without TS namespaces or global Record/Tick aliases.
  // Preserve root export names; old schema output is unchanged.
  let scoped = compiled;
  if (path.startsWith("aircx-") || path.startsWith("minimum-oa/") || name === "ResetTrimNativeResult") {
    const declarations = [
      ...compiled.matchAll(
        /export (?:type|interface) ([A-Za-z_][A-Za-z_0-9]*)/g,
      ),
    ]
      .map((match) => match[1])
      .filter((identifier) => identifier !== name);
    for (const identifier of new Set(declarations)) {
      scoped = scoped.replace(
        new RegExp(`\\b${identifier}\\b`, "g"),
        `${name}_${identifier}`,
      );
    }
  }
  generated.push(scoped);
}
const enriched = `
/** The portal index is a projection of the canonical card, never a second card model. */
export type RuleIndex = Pick<RuleCard, "id" | "title" | "family" | "status" | "revision" | "equipment" | "category" | "summary">;
export type RuleVector = { case: VectorCase | VpaccVectorCase | SourceScreeningCase; input: Record<string, string>[]; expected: VectorExpected | VpaccVectorExpected | SourceScreeningExpected; typedInputFrame?: { timestamps: string[]; columns: Record<string, (string | number | boolean | null)[]>; equipment_ids: string[] } };
/** Read-only metadata controls include typed refusal envelopes, never native RuleOutput coercion. */
export type UnitaryVector = { case: UnitaryVectorCase; input: Record<string, string>[]; expected: UnitaryVectorExpected };
/** Integrity reference for a deferred, build-generated implementation source payload. */
export interface CodeAssetReference {
  schemaVersion: 1; language: "cdl"; path: string; sha256: string; bytes: number;
  sourcePath: string; sourceBytes: number; lineCount: number; previewLineCount: number;
}
export interface CodeAsset {
  schemaVersion: 1; language: "cdl"; syntax: "json"; sourcePath: string; source: string;
  previewHtml: string; sourceBytes: number; lineCount: number; previewLineCount: number;
}
/** Presentation artifacts are added by build_content.py and enrich-content.mjs. */
export interface SourceProfilePresentation {
  id: string; sourceRuleId: string; sourceCommit: string; sqlFile: string; sqlSha256: string;
  clock: string; streaming: boolean; policyDetails: string; bindingDetails: string;
  operands: { id: string; unit: string; kind: string; details: string }[];
  parameters: { name: string; wireKey: string; adapter: string; canonicalUnit: string; sourceDefaultLiteral: string; sourceUnit: string; details: string }[];
}
export interface AircxVector { case: AircxVectorCase; expected: AircxVectorExpected; editorialAnnotation?: Record<string, unknown>; inputCorrection?: { originalCaseSha256: string; inputCorrectionManifestSha256: string }; }
export interface AircxPresentation { policyId: string; condition: Record<string, unknown>; bindingSchema: string; outputSchema: string; parameterContract: string; sourceScope: string; conversion: string[]; }
export type EconomizerVector = { case: EconomizerCase; input: Record<string, string>[]; weather?: Record<string, string>[]; expected: EconomizerExpected };
export interface ResetTrimVector { case: { case_id: string; kind: string; request: unknown; expected: ResetTrimNativeResult; authority: Record<string, unknown> }; requestJson: string; expectedJson: string; caseJson: string; }
export interface Rule extends RuleCard {
  resetTrimVectors?: ResetTrimVector[];
  resetTrimFigures?: { id: string; title: string; source: string; graph: { nodes: { id: string; label: string }[]; edges: { from: string; to: string }[] } }[];
  economizerVectors?: EconomizerVector[];
  economizerFigures?: { id: string; title: string; source: string; graph: { nodes: { id: string; label: string }[]; edges: { from: string; to: string }[] } }[];
  aircxVectors?: AircxVector[];
  aircxPresentation?: AircxPresentation;
  sourceProfile?: SourceProfilePresentation;
  code: Record<string, string>;
  notes: string;
  notesSourcePath: string;
  mathHtml: string;
  eligibilityMathHtml?: string;
  symbolHtml: Record<string, string>;
  notesHtml: string;
  codeHtml: Record<string, string>;
  codeAssets?: Partial<Record<keyof RuleCard["implementations"], CodeAssetReference>>;
  figureData: {
    equipment: { highlightRoles: string[]; textAlternative?: string };
    logic: { graph: { nodes: { id: string; label: string }[]; edges: { from: string; to: string }[] }; eligibility?: { latex: string; graph: { nodes: { id: string; label: string }[]; edges: { from: string; to: string }[] } } };
    [kind: string]: unknown;
  };
  vectors: RuleVector[];
  unitaryVectors?: UnitaryVector[];
  unitaryFigures?: { id: string; title: string; source: string; graph: { nodes: { id: string; label: string }[]; edges: { from: string; to: string }[] } }[];
}
`;
const body = `// Generated by scripts/generate-card-types.mjs; do not edit.\n// Schema SHA256: ${digest.digest("hex")}\n\n${generated.join("\n")}\n${enriched}`;
const expected = await prettier.format(body, { parser: "typescript" });
const outputIndex = process.argv.indexOf("--out");
if (outputIndex >= 0 && !process.argv[outputIndex + 1])
  throw new Error("--out requires a path");
const destination =
  outputIndex >= 0
    ? resolve(process.argv[outputIndex + 1])
    : resolve(root, "web/src/lib/generated/cards.ts");
if (process.argv.includes("--check")) {
  const actual = await readFile(destination, "utf8").catch(() => "");
  if (actual !== expected)
    throw new Error(
      "Generated card types are stale; run node scripts/generate-card-types.mjs",
    );
  console.log("Schema-generated card types are current.");
} else {
  await mkdir(dirname(destination), { recursive: true });
  await writeFile(destination, expected);
  console.log(
    "Generated web/src/lib/generated/cards.ts from canonical schemas.",
  );
}
