import { readFileSync, readdirSync } from "node:fs";
import { createHash } from "node:crypto";
import type { Rule } from "../../src/lib/content";
import { PROFILE_ID } from "../../src/lib/chilled-water/protocol";
const root = new URL("../../../", import.meta.url);
export function realRule(): Rule {
  const rule = JSON.parse(
    readFileSync(new URL("rules/openfdd/chw-1/card.yaml", root), "utf8"),
  );
  const folder = new URL("rules/openfdd/chw-1/native-vectors/", root);
  rule.chilledWaterPresentation = {
    profileId: PROFILE_ID,
    figures: [],
    examples: readdirSync(folder)
      .sort()
      .map((id) => {
        const source = new URL(id + "/", folder);
        const record = JSON.parse(
          readFileSync(new URL("case.json", source), "utf8"),
        );
        return {
          id,
          kind: record.kind,
          files: ["case.json", "request.json", "expected.json"].map((name) => ({
            name,
            url: `./vectors/openfdd.chw-1/native/${id}/${name}`,
            sha256: createHash("sha256")
              .update(readFileSync(new URL(name, source)))
              .digest("hex"),
          })),
        };
      }),
  };
  return rule as Rule;
}
export function manifest() {
  return JSON.parse(
    readFileSync(
      new URL(
        "spec/evaluation-profiles/_generated/chw1-aggregate-v1.json",
        root,
      ),
      "utf8",
    ),
  );
}
export function unavailableRule(): Rule {
  const bytes = readFileSync(
    new URL(
      "docs/evidence/chw1-profile-admission-20261217/_generated/unavailable-preimages/rules/openfdd/chw-1/card.yaml",
      root,
    ),
  );
  if (
    createHash("sha256").update(bytes).digest("hex") !==
    "ab678d40c82f0a49cea69ab4e05db655516fad646a9d1cf2200d251d99ba8f07"
  )
    throw new Error("Original physical NIM witness differs");
  return JSON.parse(bytes.toString()) as Rule;
}
