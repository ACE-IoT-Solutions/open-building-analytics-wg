import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

export function pythonDiagnostics(pattern: string): {
  ruleId: string;
  caseId: string;
  diagnostics: Record<string, (number | null)[]>;
}[] {
  const directory = mkdtempSync(join(tmpdir(), "oba-browser-diagnostics-"));
  try {
    execFileSync(
      "uv",
      [
        "run",
        "python",
        "-m",
        "open_building_analytics.conformance",
        "--rules",
        pattern,
        "--out",
        join(directory, "python.json"),
        "--diagnostics-out",
        join(directory, "diagnostics.json"),
      ],
      { cwd: resolve(".."), stdio: "pipe" },
    );
    return JSON.parse(
      readFileSync(join(directory, "diagnostics.json"), "utf8"),
    );
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
}
