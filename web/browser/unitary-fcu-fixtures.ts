/** Pinned independent full FCU responses; no evaluator or legacy-answer projection. */
import { execFileSync } from "node:child_process";
export interface FCUCase {
  ruleId: string;
  id: string;
  request: string;
  expected: Record<string, unknown>;
}
export const fcuCases = JSON.parse(
  execFileSync(
    "uv",
    [
      "run",
      "python",
      "-c",
      `
import json
from pathlib import Path
from conformance.unitary_fcu import cases
print(json.dumps(list(cases(Path.cwd()))))
`,
    ],
    { cwd: new URL("../../", import.meta.url), maxBuffer: 64 * 1024 * 1024 },
  ).toString(),
) as FCUCase[];
export const fcuIds = [1, 2, 3, 4, 5].map((n) => `g36.fcu.fc0${n}`);
