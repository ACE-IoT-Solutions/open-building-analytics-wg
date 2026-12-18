/** Explicit offline CLI. It never launches a campaign or changes saved input. */
import { writeSavedWallAnalysis } from "./wall-analysis-io";
const [freezeRoot, cohorts, output, wasmSha256] = process.argv.slice(2);
if (!freezeRoot || !cohorts || !output || !wasmSha256)
  throw Error(
    "Require frozen campaign root, exact cohorts, NEW report path and approved WASM SHA",
  );
const status = writeSavedWallAnalysis(freezeRoot, cohorts, output, wasmSha256);
if (status !== "PASS") process.exitCode = 1;
