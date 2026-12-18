/** Wall spans never imply CPU sampling covered cold startup or a complete interval. */
export function assertWallCaptureScope(capture: {
  mode: string;
  cpuAttributionAllowed: boolean;
  targets: { coldCPU: { status: string }; scriptRealm?: unknown }[];
}) {
  if (
    capture.mode !== "wall" ||
    capture.cpuAttributionAllowed !== false ||
    !capture.targets.length ||
    capture.targets.some(
      (t) => t.coldCPU.status !== "UNQUALIFIED" || t.scriptRealm !== undefined,
    )
  )
    throw Error(
      "HOLD: wall diagnostic cannot claim realm/cold/full CPU attribution",
    );
}
export function wallStageCredit(
  proofErrors: readonly string[],
  uiComplete: boolean,
  workerComplete: boolean,
  bootError?: string,
  exportError?: string,
) {
  return (
    proofErrors.length === 0 &&
    uiComplete &&
    workerComplete &&
    !bootError &&
    !exportError
  );
}
