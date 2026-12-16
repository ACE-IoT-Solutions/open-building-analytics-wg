/** Exercise profile-selector RPC failures on the actual shipped worker. */
import { expect, test } from "@playwright/test";
import { szvavCases } from "./unitary-szvav-native-fixtures";
import {
  observeUnitarySZVAVWorker,
  observedSZVAVWorkerUrl,
} from "./unitary-szvav-preview-client";
const witness = szvavCases.find((c) => c.id === "fc02-healthy")!;
test("unknown RPC selectors stay separate from native diagnostics and release current handles", async ({
  page,
}) => {
  observeUnitarySZVAVWorker(page);
  await page.goto("./#rules/" + witness.ruleId);
  await page
    .getByRole("radio", { name: "Derived raw profile v1", exact: true })
    .check();
  await page
    .getByLabel("Original SZVAV request JSON", { exact: true })
    .fill(witness.request);
  await page
    .getByRole("button", { name: "Evaluate native SZVAV", exact: true })
    .click();
  await expect(
    page.getByRole("region", {
      name: "Complete native SZVAV result",
      exact: true,
    }),
  ).toBeVisible();
  const url = await observedSZVAVWorkerUrl(page);
  const replies = await page.evaluate(
    async ({ url, witness }) => {
      const worker = new Worker(url, { type: "module" });
      let sequence = 0;
      const call = (body: object) =>
        new Promise<Record<string, unknown>>((resolve) => {
          worker.onmessage = (event) => resolve(event.data);
          worker.postMessage({ id: ++sequence, ...body });
        });
      const request = {
        type: "evaluate",
        profileId: "oba-unitary-szvav-json-v1",
        ruleId: witness.ruleId,
        requestJson: witness.request,
      };
      const results: Record<string, unknown>[] = [];
      try {
        let reply = await call(request);
        let token = (reply.result as { token: string }).token;
        results.push(
          await call({
            ...request,
            profileId: "other",
            requestJson: { nativeWouldRefuse: "wrong kind" },
          }),
        );
        results.push(await call({ type: "export", token }));
        reply = await call(request);
        token = (reply.result as { token: string }).token;
        results.push(
          await call({
            type: "boot",
            profileId: "other",
            ruleId: witness.ruleId,
          }),
        );
        results.push(await call({ type: "export", token }));
        reply = await call(request);
        token = (reply.result as { token: string }).token;
        results.push(await call({ type: "unrecognized", token }));
        results.push(await call({ type: "export", token }));
      } finally {
        worker.terminate();
      }
      return results.map((reply) => reply.error);
    },
    { url, witness },
  );
  expect(replies).toEqual([
    {
      code: "rpc_profile",
      path: "/profileId",
      message: "Unknown worker profile selector.",
    },
    {
      code: "stale_snapshot",
      path: "/token",
      message: "Snapshot has been released.",
    },
    {
      code: "rpc_profile",
      path: "/profileId",
      message: "Unknown worker profile selector.",
    },
    {
      code: "stale_snapshot",
      path: "/token",
      message: "Snapshot has been released.",
    },
    {
      code: "worker_transport",
      path: "/type",
      message: "Unknown worker command.",
    },
    {
      code: "stale_snapshot",
      path: "/token",
      message: "Snapshot has been released.",
    },
  ]);
});
test("literal example picker changes the actual request and clears old views", async ({
  page,
}) => {
  await page.goto("./#rules/" + witness.ruleId);
  await page
    .getByRole("radio", { name: "Derived raw profile v1", exact: true })
    .check();
  const picker = page.getByLabel("Complete native example", { exact: true });
  const options = szvavCases
    .filter((c) => c.ruleId === witness.ruleId)
    .sort((a, b) => a.id.localeCompare(b.id));
  // Presentation orders this card's literal source directories lexically.
  await picker.selectOption("0");
  await expect(
    page.getByLabel("Original SZVAV request JSON", { exact: true }),
  ).toHaveValue(options[0].request);
  await page
    .getByRole("button", { name: "Evaluate native SZVAV", exact: true })
    .click();
  const result = page.getByRole("region", {
    name: "Complete native SZVAV result",
    exact: true,
  });
  await expect(result).toBeVisible();
  await picker.selectOption("1");
  await expect(
    page.getByLabel("Original SZVAV request JSON", { exact: true }),
  ).toHaveValue(options[1].request);
  await expect(result).toHaveCount(0);
  await expect(
    page.getByRole("button", {
      name: "Download original request and exact native response",
      exact: true,
    }),
  ).toBeDisabled();
});
