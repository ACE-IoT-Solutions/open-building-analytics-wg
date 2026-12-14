import assert from "node:assert/strict";
import test from "node:test";
import { glossaryRuns } from "../src/lib/glossary";
import { glossary } from "../src/data/glossary";

test("first narrative uses preserve exact text and resolve plural aliases", () => {
  const text =
    "A Rule has parameters; rules retain a binding. A parameter is not that binding.";
  const runs = glossaryRuns(text, new Set());
  assert.equal(runs.map((run) => run.text).join(""), text);
  assert.deepEqual(
    runs.filter((run) => run.term).map((run) => run.term),
    ["rule", "parameter", "binding"],
  );
});

test("seen terms persist across paragraphs without mutating glossary data", () => {
  const before = JSON.stringify(glossary);
  const seen = new Set<string>();
  glossaryRuns("Raw fault and confirmed fault are different.", seen);
  const second = glossaryRuns("A confirmed fault still has a raw fault.", seen);
  assert.equal(second.filter((run) => run.term).length, 0);
  assert.equal(JSON.stringify(glossary), before);
});

test("matching is whole-word text segmentation, never markup interpretation", () => {
  const text =
    "gatekeeper role_model parameterized <script>rules & roles</script>";
  const runs = glossaryRuns(text, new Set());
  assert.equal(runs.map((run) => run.text).join(""), text);
  assert.deepEqual(
    runs.filter((run) => run.term).map((run) => run.term),
    ["rule", "role"],
  );
  assert.equal(
    glossaryRuns("Nothing matches.", new Set())[0].text,
    "Nothing matches.",
  );
});
