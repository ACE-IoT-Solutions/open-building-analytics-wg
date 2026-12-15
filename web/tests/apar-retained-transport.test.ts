import assert from "node:assert/strict";
import { test } from "node:test";
import { AparRetainedTransport } from "../src/lib/apar-retained-transport";
import {
  sameAparInput,
  snapshotAparInput,
} from "../src/lib/apar-input-snapshot";
import type {
  AparBinding,
  EngineRequest,
  EngineResponse,
  RuleInput,
} from "../src/lib/runtime";

type Request = Omit<EngineRequest, "requestId">;
function input(): RuleInput {
  return {
    timestamps: new Float64Array([0, 60]),
    columns: { x: new Float64Array([NaN, 0]) },
    equipmentIds: ["01", "01"],
    timestampsUtc: ["a", "b"],
  };
}
function fixture() {
  const calls: Request[] = [];
  let reply: (request: Request) => Promise<EngineResponse> = async () => ({
    requestId: 1,
    result: {},
    inputToken: "worker-session:1",
  });
  const transport = new AparRetainedTransport(async (request) => {
    calls.push(request);
    return reply(request);
  });
  return {
    transport,
    calls,
    setReply: (next: typeof reply) => {
      reply = next;
    },
  };
}

test("full registration followed by retained requests forwards current arguments", async () => {
  const f = fixture();
  const data = input();
  await f.transport.run("apar.r1", data, {});
  const params = { newValue: 2 };
  const binding = { current: true } as unknown as AparBinding;
  await f.transport.run("apar.r2", data, params, binding);
  assert.equal(f.calls[0]!.type, "run");
  assert.equal(f.calls[1]!.type, "run-retained");
  assert.equal(f.calls[1]!.input, undefined);
  assert.equal(f.calls[1]!.ruleId, "apar.r2");
  assert.deepEqual(f.calls[1]!.params, params);
  assert.deepEqual(f.calls[1]!.aparBinding, binding);
});

test("snapshot ownership and all typed fields govern retention", () => {
  const data = input();
  const snapshot = snapshotAparInput(data)!;
  assert.ok(sameAparInput(data, snapshot));
  for (const mutate of [
    (x: RuleInput) => {
      x.timestamps[1] = 120;
    },
    (x: RuleInput) => {
      x.timestampsUtc![1] = "different-100ns-token";
    },
    (x: RuleInput) => {
      x.columns.x![1] = -0;
    },
    (x: RuleInput) => {
      x.columns.extra = new Float64Array(2);
    },
    (x: RuleInput) => {
      x.equipmentIds![0] = "1";
    },
    (x: RuleInput) => {
      delete x.equipmentIds;
    },
    (x: RuleInput) => {
      x.columns.x = new Float64Array(1);
    },
  ]) {
    const changed = input();
    mutate(changed);
    assert.equal(sameAparInput(changed, snapshot), false);
  }
  data.columns.x![0] = 20;
  data.equipmentIds![0] = "other";
  assert.ok(Number.isNaN(snapshot.columns.x![0]));
  assert.equal(snapshot.equipmentIds![0], "01");
  assert.ok(sameAparInput(input(), snapshot));
});

test("invalid containers and sparse strings cannot borrow tokens", async () => {
  const f = fixture();
  await f.transport.run("apar.r1", input(), {});
  for (const invalid of [
    { ...input(), timestamps: new Float32Array(2) },
    { ...input(), timestamps: [false, 60] },
    { ...input(), columns: { x: [0, 1] } },
    { ...input(), equipmentIds: new Array<string>(2) },
    { ...input(), timestampsUtc: new Array<string>(2) },
  ]) {
    const data = invalid as unknown as RuleInput;
    assert.equal(snapshotAparInput(data), undefined);
    await f.transport.run("apar.r1", data, {});
    assert.equal(f.calls.at(-1)!.type, "run");
  }
});

test("stale token retries once with captured input, params and binding", async () => {
  const f = fixture();
  const data = input();
  await f.transport.run("apar.r1", data, {});
  let release!: (reply: EngineResponse) => void;
  f.setReply(
    () =>
      new Promise((resolve) => {
        release = resolve;
      }),
  );
  const params = { threshold: 2 };
  const binding = { current: 1 } as unknown as AparBinding;
  const pending = f.transport.run("apar.r2", data, params, binding);
  data.timestamps[1] = 120;
  params.threshold = 9;
  (binding as unknown as { current: number }).current = 9;
  f.setReply(async () => ({
    requestId: 2,
    result: {},
    inputToken: "worker-session:2",
  }));
  release({ requestId: 1, error: "stale", errorCode: "stale_apar_input" });
  await pending;
  const retry = f.calls.at(-1)!;
  assert.equal(retry.type, "run");
  assert.equal(retry.input!.timestamps[1], 60);
  assert.equal(retry.params!.threshold, 2);
  assert.equal(
    (retry.aparBinding as unknown as { current: number }).current,
    1,
  );
  f.setReply(async () => ({
    requestId: 3,
    error: "still stale",
    errorCode: "stale_apar_input",
  }));
  const before = f.calls.length;
  await assert.rejects(f.transport.run("apar.r2", input(), {}), /still stale/);
  assert.equal(f.calls.length - before, 2);
});

test("ordinary native errors do not retry", async () => {
  const f = fixture();
  await f.transport.run("apar.r1", input(), {});
  f.setReply(async () => ({ requestId: 2, error: "invalid parameter" }));
  await assert.rejects(
    f.transport.run("apar.r1", input(), {}),
    /invalid parameter/,
  );
  assert.equal(f.calls.length, 2);
});

test("older acknowledgments cannot overwrite newer dataset or disposal", async () => {
  const f = fixture();
  const completions: ((reply: EngineResponse) => void)[] = [];
  f.setReply(
    () =>
      new Promise((resolve) => {
        completions.push(resolve);
      }),
  );
  const first = f.transport.run("apar.r1", input(), {});
  const changed = input();
  changed.timestamps[1] = 120;
  const second = f.transport.run("apar.r1", changed, {});
  completions[1]!({ requestId: 2, result: {}, inputToken: "new" });
  await second;
  completions[0]!({ requestId: 1, result: {}, inputToken: "old" });
  await first;
  f.setReply(async () => ({ requestId: 3, result: {}, inputToken: "new" }));
  await f.transport.run("apar.r1", changed, {});
  assert.equal(f.calls.at(-1)!.inputToken, "new");
  f.transport.clear();
  await f.transport.run("apar.r1", changed, {});
  assert.equal(f.calls.at(-1)!.type, "run");
});

test("failed full calls never install their snapshot", async () => {
  const f = fixture();
  f.setReply(async () => ({ requestId: 1, error: "invalid clock" }));
  await assert.rejects(
    f.transport.run("apar.r1", input(), {}),
    /invalid clock/,
  );
  f.setReply(async () => ({ requestId: 2, result: {}, inputToken: "success" }));
  await f.transport.run("apar.r1", input(), {});
  assert.equal(f.calls.at(-1)!.type, "run");
});

test("clear during admission prevents a late token from reinstalling", async () => {
  const f = fixture();
  let release!: (reply: EngineResponse) => void;
  f.setReply(
    () =>
      new Promise((resolve) => {
        release = resolve;
      }),
  );
  const pending = f.transport.run("apar.r1", input(), {});
  f.transport.clear();
  release({ requestId: 1, result: {}, inputToken: "old-worker" });
  await pending;
  f.setReply(async () => ({
    requestId: 2,
    result: {},
    inputToken: "new-worker",
  }));
  await f.transport.run("apar.r1", input(), {});
  assert.equal(f.calls.at(-1)!.type, "run");
});

test("disposal prevents stale retries and subsequent sends", async () => {
  const f = fixture();
  await f.transport.run("apar.r1", input(), {});
  let release!: (reply: EngineResponse) => void;
  f.setReply(
    () =>
      new Promise((resolve) => {
        release = resolve;
      }),
  );
  const pending = f.transport.run("apar.r1", input(), {});
  f.transport.dispose();
  release({ requestId: 2, error: "stale", errorCode: "stale_apar_input" });
  await assert.rejects(pending, /Engine closed/);
  assert.equal(f.calls.length, 2);
  await assert.rejects(
    f.transport.run("apar.r1", input(), {}),
    /Engine closed/,
  );
  assert.equal(f.calls.length, 2);
});
