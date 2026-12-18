import test from "node:test";
import assert from "node:assert/strict";
import { awaitCleanupThenStop } from "../performance/szvav-diagnostic/quiescence";
const entry = { rpcId: 1, stage: "handler-entry" };
const end = { rpcId: 1, stage: "cleanup-local:end" };
test("CPU stop acknowledgement follows observed final cleanup, never earlier", async () => {
  const order: string[] = [];
  let count = 0;
  const result = await awaitCleanupThenStop(
    async () => {
      order.push("read");
      count++;
      return { events: count === 3 ? [entry, end] : [entry] };
    },
    async () => {
      order.push("pause");
    },
    async (reached) => {
      assert.equal(reached, true);
      order.push("stop-ack");
    },
  );
  assert.deepEqual(result.events, [entry, end]);
  assert.deepEqual(order, [
    "read",
    "pause",
    "read",
    "pause",
    "read",
    "stop-ack",
  ]);
});
for (const events of [
  [],
  [entry],
  [entry, { ...end, rpcId: 2 }],
  [entry, end, { ...entry, rpcId: 2 }],
])
  test(
    "missing final cleanup times out with failed-proof stop and no credit: " +
      JSON.stringify(events),
    async () => {
      let reads = 0,
        stops = 0;
      await assert.rejects(
        awaitCleanupThenStop(
          async () => {
            reads++;
            return { events };
          },
          async () => {},
          async (reached) => {
            stops++;
            assert.equal(reached, false);
            assert.equal(reads, 20);
          },
        ),
        /HOLD: final handler cleanup/,
      );
      assert.equal(stops, 1);
    },
  );
test("metadata read failure still stops once with explicit failed proof", async () => {
  let stopped = false;
  await assert.rejects(
    awaitCleanupThenStop(
      async () => {
        throw Error("read-refused");
      },
      async () => {},
      async (reached) => {
        assert.equal(reached, false);
        stopped = true;
      },
    ),
    /read-refused/,
  );
  assert.equal(stopped, true);
});
