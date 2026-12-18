import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";
export const SOURCE_PINS: Record<string, string> = {
  "web/performance/szvav/ui.ts":
    "15e0f3c052915af38c09d53483a0b55d4f44d23109296ea56f2f557d79ab17c8",
  "web/performance/szvav/worker.ts":
    "b62107b0435137bbd00ce424783354c79d9d557961e5001f657ecb9e05845fde",
  "web/src/components/UnitarySZVAVRunner.vue":
    "e0afa154cb7fc8c4c63d995c8960fd8592394590ef131749309751e01613de34",
  "web/src/components/UnitarySZVAVTable.vue":
    "1f7e064375b57b93e030c7e0cdd1704adee55889b49b5539a40f0c530bb87c1b",
  "web/src/lib/unitary-szvav/runtime.ts":
    "5868c6516e2112f356683330c33f7595005217378fdab9ff6b5a6be3b12c37a4",
};
export function checkSourcePins(root: string) {
  for (const [path, sha] of Object.entries(SOURCE_PINS))
    if (
      createHash("sha256")
        .update(readFileSync(join(root, path)))
        .digest("hex") !== sha
    )
      throw Error("HOLD: original endpoint/capacity source drift: " + path);
}
