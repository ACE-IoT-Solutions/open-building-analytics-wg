/** Held protocol mechanics only. Fake engine never evaluates scientific input. */
import assert from "node:assert/strict";
import { test } from "node:test";
import { effectScope, shallowRef } from "vue";
import {
  useChilledWaterWorkspace,
  type Engine,
} from "../src/lib/chilled-water/useWorkspace";
import type {
  Group,
  Snapshot,
  Window,
} from "../src/lib/chilled-water/protocol";
import { ChilledWaterError } from "../src/lib/chilled-water/runtime";
import {
  realRule,
  manifest,
  unavailableRule,
} from "./fixtures/chilled-water-workspace-rule";
function deferred<T>() {
  let resolve!: (value: T) => void;
  const promise = new Promise<T>((done) => {
    resolve = done;
  });
  return { promise, resolve };
}
const tick = async () => {
  for (let i = 0; i < 8; i++) await Promise.resolve();
};
function group(id = "physical"): Group {
  return {
    equipmentId: id,
    sourceEquipmentId: null,
    aggregate: {
      equipment_id: null,
      fault_hours: null,
      covered_hours: "0.00000000000000000000",
      active_hours: "1.00000000000000000000",
      fault_pct: null,
    },
  };
}
class Protocol implements Engine {
  requests: (string | Uint8Array)[] = [];
  clears = 0;
  closes = 0;
  boots = 0;
  result: Snapshot = { token: "mechanics-1", mode: "batch", total: 1 };
  groups = [group()];
  windowCalls: number[] = [];
  windowHolds: Promise<Window>[] = [];
  exported: { request: string | Uint8Array; resultJson: string } = {
    request: '{\r\n"numeric":-1e-400,"unicode":"🚀"\r\n}',
    resultJson: '{"mechanics":"full-original-wire"}',
  };
  async boot(): Promise<unknown> {
    this.boots++;
    return { ready: true };
  }
  async evaluate(_id: string, raw: string | Uint8Array) {
    this.requests.push(raw);
    return { ...this.result };
  }
  async window(_token: string, start: number) {
    this.windowCalls.push(start);
    return (
      this.windowHolds.shift() ?? {
        ...this.result,
        start,
        groups: this.groups.slice(start, start + 200),
      }
    );
  }
  async export() {
    return this.exported;
  }
  async clear() {
    this.clears++;
  }
  close() {
    this.closes++;
  }
}
function context(protocol = new Protocol()) {
  const rule = shallowRef(realRule()),
    scope = effectScope();
  let invalidated!: (error: Error) => void;
  const saves: { name: string; value: string | Uint8Array }[] = [];
  let factories = 0,
    loads = 0;
  const state = scope.run(() =>
    useChilledWaterWorkspace(() => rule.value, {
      engine(callback) {
        factories++;
        invalidated = callback;
        return protocol;
      },
      async bytes() {
        loads++;
        return new TextEncoder().encode(JSON.stringify(manifest()));
      },
      save(name, value) {
        saves.push({ name, value });
      },
    }),
  )!;
  return {
    state,
    scope,
    rule,
    protocol,
    saves,
    invalidate: (error: Error) => invalidated(error),
    get factories() {
      return factories;
    },
    get loads() {
      return loads;
    },
  };
}
test("unavailable real card creates no worker and reads no file or asset", async () => {
  const ctx = context();
  ctx.rule.value = unavailableRule();
  let reads = 0;
  const file = {
    async arrayBuffer() {
      reads++;
      throw new Error("must not read");
    },
  };
  await ctx.state.upload(file);
  await ctx.state.loadExamples();
  await ctx.state.evaluate();
  assert.equal(reads, 0);
  assert.equal(ctx.factories, 0);
  assert.equal(ctx.loads, 0);
  ctx.scope.stop();
});
test("boot refusal prevents file and asset reads (protocol fixture)", async () => {
  const ctx = context();
  let reads = 0;
  ctx.protocol.boot = async () => {
    throw new Error("compiled unavailable fixture");
  };
  await ctx.state.upload({
    async arrayBuffer() {
      reads++;
      return new ArrayBuffer(0);
    },
  });
  await ctx.state.loadExamples();
  assert.equal(reads, 0);
  assert.equal(ctx.loads, 0);
  assert.equal(ctx.state.snapshot.value, undefined);
  ctx.scope.stop();
});
test("atomic fresh page and older held replies cannot replace newer edits or reset busy", async () => {
  const ctx = context(),
    first = deferred<Window>(),
    next = deferred<Window>();
  ctx.protocol.windowHolds = [first.promise, next.promise];
  ctx.state.edit("first");
  const a = ctx.state.evaluate();
  await tick();
  assert.equal(ctx.state.snapshot.value, undefined);
  ctx.state.edit("second");
  ctx.protocol.result = { token: "mechanics-2", mode: "batch", total: 1 };
  const b = ctx.state.evaluate();
  await tick();
  first.resolve({
    token: "mechanics-1",
    mode: "batch",
    total: 1,
    start: 0,
    groups: [group("old")],
  });
  await a;
  assert.equal(ctx.state.busy.value, true);
  assert.equal(ctx.state.view.value, undefined);
  next.resolve({
    token: "mechanics-2",
    mode: "batch",
    total: 1,
    start: 0,
    groups: [group("fresh")],
  });
  await b;
  assert.equal(ctx.state.snapshot.value?.token, "mechanics-2");
  assert.equal(ctx.state.view.value?.groups[0]?.equipmentId, "fresh");
  assert.deepEqual(ctx.protocol.requests, ["first", "second"]);
  ctx.scope.stop();
});
test("invalid UTF8 stays exact and Clear blocks a held file from publishing", async () => {
  const ctx = context();
  const raw = Uint8Array.of(0xff, 0x00, 0x7b);
  await ctx.state.upload({
    async arrayBuffer() {
      return raw.buffer;
    },
  });
  assert(ctx.state.invalidBytes.value);
  assert.equal(ctx.state.text.value, "");
  await ctx.state.evaluate();
  assert.deepEqual(ctx.protocol.requests[0], raw);
  const held = deferred<ArrayBuffer>();
  const file = ctx.state.upload({ arrayBuffer: () => held.promise });
  await tick();
  ctx.state.clear();
  held.resolve(new TextEncoder().encode("must-not-publish").buffer);
  await file;
  assert.equal(ctx.state.text.value, "");
  assert.equal(ctx.state.snapshot.value, undefined);
  assert.equal(ctx.state.originalBytes.value, false);
  ctx.scope.stop();
});
test("all401 groups reachable in bounded pages and export is full original bytes/wire", async () => {
  const ctx = context();
  ctx.protocol.groups = Array.from({ length: 401 }, (_, i) =>
    group("physical-" + i),
  );
  ctx.protocol.result = { token: "many-groups", mode: "batch", total: 401 };
  ctx.state.edit(ctx.protocol.exported.request);
  await ctx.state.evaluate();
  assert.equal(ctx.state.view.value?.groups.length, 200);
  await ctx.state.page(200);
  assert.equal(ctx.state.view.value?.groups.length, 200);
  await ctx.state.page(400);
  assert.equal(ctx.state.view.value?.groups.length, 1);
  assert.equal(ctx.state.view.value?.groups[0]?.equipmentId, "physical-400");
  await ctx.state.exportResult("request");
  await ctx.state.exportResult("response");
  assert.deepEqual(
    ctx.saves.map((row) => row.value),
    [ctx.protocol.exported.request, ctx.protocol.exported.resultJson],
  );
  ctx.scope.stop();
});
test("stale RPC invalidation clears newer result; card changes and unmount release owner", async () => {
  const ctx = context();
  ctx.state.edit("fixture");
  await ctx.state.evaluate();
  assert(ctx.state.snapshot.value);
  ctx.invalidate(
    new ChilledWaterError(
      "stale_snapshot",
      "older RPC invalidated newest result",
    ),
  );
  assert.equal(ctx.state.snapshot.value, undefined);
  assert.equal(ctx.state.view.value, undefined);
  assert.match(ctx.state.error.value, /stale_snapshot/);
  ctx.state.edit("new fixture");
  await ctx.state.evaluate();
  ctx.rule.value = structuredClone(ctx.rule.value);
  assert.equal(ctx.state.snapshot.value, undefined);
  assert(ctx.protocol.closes > 0);
  ctx.scope.stop();
  assert.equal(ctx.state.text.value, "");
});
test("native refusal keeps every field and publishes no partial group table", async () => {
  const ctx = context();
  ctx.protocol.result = {
    token: "refusal",
    mode: "refusal",
    total: 0,
    error: {
      code: "source_execution_error",
      path: "",
      message: "mechanics-only",
      sqlState: "22003",
    },
  };
  ctx.protocol.groups = [];
  await ctx.state.evaluate();
  assert.deepEqual(ctx.state.refusal.value, ctx.protocol.result.error);
  assert.equal(ctx.state.view.value?.groups.length, 0);
  assert.equal(ctx.state.snapshot.value?.mode, "refusal");
  ctx.scope.stop();
});

test("held export cannot download after a new edit", async () => {
  const ctx = context();
  await ctx.state.evaluate();
  const held = deferred<{ request: string | Uint8Array; resultJson: string }>();
  ctx.protocol.export = () => held.promise;
  const exported = ctx.state.exportResult("response");
  await tick();
  ctx.state.edit("newer text");
  held.resolve(ctx.protocol.exported);
  await exported;
  assert.equal(ctx.saves.length, 0);
  assert.equal(ctx.state.snapshot.value, undefined);
  assert.equal(ctx.state.text.value, "newer text");
  ctx.scope.stop();
});
test("malformed boot acknowledgement reads no assets and releases owner", async () => {
  const ctx = context();
  ctx.protocol.boot = async () => ({ ready: false });
  await ctx.state.loadExamples();
  assert.equal(ctx.loads, 0);
  assert.equal(ctx.protocol.closes, 1);
  assert.match(ctx.state.error.value, /did not acknowledge/);
  ctx.scope.stop();
});
test("valid multibyte/CRLF file stays immutable through evaluation and export", async () => {
  const ctx = context();
  const raw = new TextEncoder().encode(
    '{\r\n"x":-0,"y":-1e-400,"name":"🚀"\r\n}',
  );
  const expected = raw.slice();
  await ctx.state.upload({
    async arrayBuffer() {
      return raw.buffer;
    },
  });
  assert.equal(ctx.state.text.value, new TextDecoder().decode(expected));
  assert.equal(ctx.state.invalidBytes.value, false);
  raw.fill(0);
  await ctx.state.evaluate();
  assert.deepEqual(ctx.protocol.requests[0], expected);
  ctx.protocol.exported.request = expected;
  await ctx.state.exportResult("request");
  assert.deepEqual(ctx.saves[0]?.value, expected);
  ctx.scope.stop();
});
test("case bytes follow boot and a held case cannot overwrite edited text", async () => {
  const protocol = new Protocol(),
    rule = realRule(),
    scope = effectScope();
  const held = deferred<Uint8Array>(),
    order: string[] = [];
  protocol.boot = async () => {
    order.push("boot");
    return { ready: true };
  };
  const state = scope.run(() =>
    useChilledWaterWorkspace(() => rule, {
      engine: () => protocol,
      bytes: async (asset) => {
        order.push(
          asset.url.includes("evaluation-profiles") ? "manifest" : "case",
        );
        return asset.url.includes("evaluation-profiles")
          ? new TextEncoder().encode(JSON.stringify(manifest()))
          : held.promise;
      },
    }),
  )!;
  await state.loadExamples();
  assert.deepEqual(order, ["boot", "manifest"]);
  state.selected.value = "healthy";
  const chosen = state.choose();
  await tick();
  assert.deepEqual(order, ["boot", "manifest", "boot", "case"]);
  state.edit("new explicit text");
  held.resolve(new TextEncoder().encode("old case"));
  await chosen;
  assert.equal(state.text.value, "new explicit text");
  assert.equal(state.originalBytes.value, false);
  scope.stop();
});
