/** Fault injection checks ownership only; actual WASM correctness is checked separately. */
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";
import ts from "typescript";
const source = readFileSync(
  new URL("../src/workers/unitaryFCU.worker.ts", import.meta.url),
  "utf8",
);
function fixture() {
  let setupFailure = false,
    cloneFailure = false,
    preflightFailure = false;
  const freed: number[] = [],
    replies: {
      result?: { token: string };
      error?: { code: string; nativeJson?: string };
    }[] = [];
  let count = 0;
  const nativeError =
    '{"error":{"code":"request_shape","message":"Native refusal.","path":""}}';
  const worker = {
    onmessage: undefined as unknown as (event: {
      data: object;
    }) => Promise<void>,
    postMessage(reply: (typeof replies)[number]) {
      if (cloneFailure && !reply.error)
        throw new Error("injected clone failure");
      replies.push(reply);
    },
  };
  runInNewContext(
    ts.transpileModule(source, {
      compilerOptions: {
        module: ts.ModuleKind.CommonJS,
        target: ts.ScriptTarget.ES2022,
      },
    }).outputText,
    {
      exports: {},
      self: worker,
      crypto: { randomUUID: () => "session" },
      require: () => ({
        __esModule: true,
        default: async () => {},
        preflight_unitary_fcu: () => (preflightFailure ? nativeError : "{}"),
        evaluate_unitary_fcu_owned: () => {
          const id = ++count;
          return {
            free: () => freed.push(id),
            snapshot_json: () => {
              if (setupFailure) throw new Error("injected setup failure");
              return "{}";
            },
            export_json: () => "{}",
            window_json: () => {
              throw nativeError;
            },
          };
        },
      }),
    },
  );
  return {
    freed,
    replies,
    nativeError,
    receive: (data: object) => worker.onmessage({ data }),
    send: (data: object) => worker.onmessage({ data: { id: 1, ...data } }),
    setup: () => {
      setupFailure = true;
    },
    clone: () => {
      cloneFailure = true;
    },
    unavailable: () => {
      preflightFailure = true;
    },
  };
}
test("FCU setup failure frees local owner and repeated Clear does not double-free", async () => {
  const f = fixture();
  f.setup();
  await f.send({ type: "evaluate", ruleId: "fc02", requestJson: "{}" });
  assert.deepEqual(f.freed, [1]);
  await f.send({ type: "clear" });
  await f.send({ type: "clear" });
  assert.deepEqual(f.freed, [1]);
});
test("FCU postMessage failure frees transferred owner before reporting transport error", async () => {
  const f = fixture();
  f.clone();
  await f.send({ type: "evaluate", ruleId: "fc02", requestJson: "{}" });
  assert.deepEqual(f.freed, [1]);
  assert.equal(f.replies.at(-1)?.error?.code, "worker_transport");
});
test("FCU native string read refusal retains bytes and releases current owner", async () => {
  const f = fixture();
  await f.send({ type: "evaluate", ruleId: "fc02", requestJson: "{}" });
  await f.send({
    type: "window",
    token: f.replies[0].result!.token,
    section: "rows",
    start: 0,
  });
  assert.deepEqual(f.freed, [1]);
  assert.equal(f.replies.at(-1)?.error?.nativeJson, f.nativeError);
});
test("FCU unavailable preflight precedes payload getter and frees prior owner", async () => {
  const f = fixture();
  await f.send({ type: "evaluate", ruleId: "fc02", requestJson: "{}" });
  f.unavailable();
  let reads = 0;
  // Define on the actual received object: object spreading would itself read this getter.
  const data = { id: 2, type: "evaluate", ruleId: "fc02" };
  Object.defineProperty(data, "requestJson", {
    get() {
      reads++;
      throw Error("payload read");
    },
  });
  await f.receive(data);
  assert.equal(reads, 0);
  assert.deepEqual(f.freed, [1]);
  assert.equal(f.replies.at(-1)?.error?.nativeJson, f.nativeError);
});
