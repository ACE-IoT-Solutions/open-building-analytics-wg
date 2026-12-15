import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const read = (relative: string) =>
  JSON.parse(readFileSync(new URL(relative, import.meta.url), "utf8"));

test("VPACC typed input download retains string zero and explicit format", () => {
  const vectors = read("../public/rule-vectors/vpacc.reheat-differential.json");
  const item = vectors.vectors.find(
    (entry: { id: string }) => entry.id === "invalid-command-0",
  );
  assert.equal(item.inputFormat, "vpacc-typed-rows-v1");
  assert.ok(item.links.input.endsWith("/input.typed.json"));
  const frame = read(
    "../public/vectors/vpacc.reheat-differential/invalid-command-0/input.typed.json",
  );
  const values = frame.columns.terminal_reheat_position_command;
  assert.equal(values.length, 67);
  assert.ok(values.every((value: unknown) => value === "0"));
  const caseData = read(
    "../public/vectors/vpacc.reheat-differential/invalid-command-0/case.json",
  );
  assert.deepEqual(caseData.typedInput, {
    format: "vpacc-typed-rows-v1",
    path: "input.typed.json",
  });
  const csv = readFileSync(
    new URL(
      "../public/vectors/vpacc.reheat-differential/sustained-fault/input.csv",
      import.meta.url,
    ),
    "utf8",
  );
  assert.ok(csv.includes(",20,25,0,true"));
});
