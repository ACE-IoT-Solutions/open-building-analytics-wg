import { writeFileSync } from "node:fs";
import type { TestInfo } from "@playwright/test";

export async function retainWorkerBenchmark(
  info: TestInfo,
  evidence: { measured: number[]; median: number; p95: number },
) {
  const path = info.outputPath("worker-latency.json");
  writeFileSync(
    path,
    JSON.stringify(
      {
        scope: "2000-sample worker round trip",
        warmups: 5,
        budgetMs: 5,
        ...evidence,
      },
      null,
      2,
    ),
  );
  await info.attach("worker-latency.json", {
    path,
    contentType: "application/json",
  });
}
