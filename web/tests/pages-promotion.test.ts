import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { compileFunction } from "node:vm";

const workflow = readFileSync(
  new URL("../../.github/workflows/deploy.yml", import.meta.url),
  "utf8",
);
const source = workflow
  .split("          script: |\n")[1]
  .split("      - name: Download")[0]
  .split("\n")
  .map((line) => line.slice(12))
  .join("\n");
const selector = compileFunction(`return (async () => {\n${source}\n})();`, [
  "github",
  "context",
  "core",
  "process",
]);
const fullName = "ACE-IoT-Solutions/open-building-analytics-wg";
const baseRun = {
  id: 42,
  workflow_id: 7,
  status: "completed",
  conclusion: "success",
  repository: { full_name: fullName },
  head_repository: { full_name: fullName },
  head_sha: "tested-pr-head",
  event: "pull_request",
};
const pages = { name: "github-pages", expired: false };

async function select(
  run = baseRun,
  artifacts = [pages],
  testedTree = "tree",
  requested = "",
) {
  const outputs: Record<string, string> = {};
  const github = {
    rest: {
      git: {
        getCommit: async ({ commit_sha }: { commit_sha: string }) => ({
          data: {
            tree: { sha: commit_sha === "squash-merge" ? "tree" : testedTree },
          },
        }),
      },
      actions: {
        getWorkflow: async () => ({ data: { id: 7 } }),
        getWorkflowRun: async () => ({ data: run }),
        listWorkflowRuns: async () => ({ data: { workflow_runs: [run] } }),
        listWorkflowRunArtifacts: async () => ({ data: { artifacts } }),
      },
    },
    paginate: async () => artifacts,
  };
  await selector(
    github,
    {
      repo: { owner: "ACE-IoT-Solutions", repo: "open-building-analytics-wg" },
      sha: "squash-merge",
    },
    {
      setOutput: (key: string, value: string) => {
        outputs[key] = value;
      },
      info: () => {},
    },
    { env: { REQUESTED_RUN: requested } },
  );
  return outputs;
}

test("promotion reuses passing PR CI after an identical-tree squash merge", async () => {
  assert.deepEqual(await select(), {
    run: "42",
    head: "tested-pr-head",
    tree: "tree",
  });
  assert.deepEqual(await select(baseRun, [pages], "tree", "42"), {
    run: "42",
    head: "tested-pr-head",
    tree: "tree",
  });
});

test("promotion refuses unqualified CI runs even with a matching source tree", async (t) => {
  const mutations: Partial<typeof baseRun>[] = [
    { workflow_id: 99 },
    { status: "in_progress" },
    { conclusion: "failure" },
    { conclusion: "cancelled" },
    { event: "schedule" },
    { event: "pull_request_target" },
    { repository: { full_name: "another/repository" } },
    { head_repository: { full_name: "fork/repository" } },
  ];
  for (const mutation of mutations) {
    await t.test(JSON.stringify(mutation), async () => {
      await assert.rejects(
        select({ ...baseRun, ...mutation }, [pages], "tree", "42"),
        /No successful trusted CI/,
      );
    });
  }
});

test("promotion refuses different sources, absent, expired or ambiguous artifacts", async () => {
  await assert.rejects(
    select(baseRun, [pages], "changed-tree"),
    /No successful/,
  );
  for (const artifacts of [
    [],
    [{ ...pages, expired: true }],
    [{ ...pages, name: "other" }],
    [pages, pages],
  ]) {
    await assert.rejects(select(baseRun, artifacts), /No successful/);
  }
  await assert.rejects(
    select(baseRun, [pages], "tree", "not-a-run"),
    /Invalid CI run ID/,
  );
});
