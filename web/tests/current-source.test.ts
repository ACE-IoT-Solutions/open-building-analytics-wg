import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { compileFunction } from "node:vm";

const action = readFileSync(
  new URL("../../.github/actions/current-source/action.yml", import.meta.url),
  "utf8",
);
const source = action
  .split("        script: |\n")[1]
  .split("\n")
  .map((line) => line.slice(10))
  .join("\n");
const check = compileFunction(`return (async () => {\n${source}\n})();`, [
  "github",
  "context",
  "core",
]);

async function current(eventName: string, expected: string, actual: string) {
  const outputs: Record<string, string> = {};
  const notices: string[] = [];
  await check(
    {
      rest: {
        pulls: { get: async () => ({ data: { head: { sha: actual } } }) },
        repos: { getCommit: async () => ({ data: { sha: actual } }) },
      },
    },
    {
      sha: eventName === "pull_request" ? "temporary-merge" : expected,
      eventName,
      repo: { owner: "owner", repo: "repository" },
      issue: { number: 62 },
      ref: "refs/heads/main",
      payload: { pull_request: { head: { sha: expected } } },
    },
    {
      setOutput: (name: string, value: string) => {
        outputs[name] = value;
      },
      notice: (message: string) => notices.push(message),
    },
  );
  return { outputs, notices };
}

test("current PR uses its source head, not its temporary merge commit", async () => {
  const result = await current("pull_request", "head", "head");
  assert.deepEqual(result.outputs, { current: "true" });
  assert.deepEqual(result.notices, []);
});

test("a retried superseded PR run exits without restarting validation", async () => {
  const result = await current("pull_request", "old-head", "new-head");
  assert.deepEqual(result.outputs, { current: "false" });
  assert.equal(result.notices.length, 1);
});

test("branch runs must still match the current branch commit", async () => {
  assert.equal((await current("push", "head", "head")).outputs.current, "true");
  assert.equal((await current("push", "old", "new")).outputs.current, "false");
});

test("manual ref checks use resolved commits, supporting annotated tags", async () => {
  assert.equal(
    (await current("workflow_dispatch", "resolved-commit", "resolved-commit"))
      .outputs.current,
    "true",
  );
});
