/** Same boot-ready evaluate->bounded-snapshot boundary; no discarded warmup calls. */
import type { UnitarySZVAVEngine } from "../../src/lib/unitary-szvav/runtime";
import type { Fixture } from "./fixtures";
import type { Sample } from "./types";
export async function measureWorker(
  Engine: typeof UnitarySZVAVEngine,
  fixtures: Pick<
    Fixture,
    "sample" | "ruleId" | "requestJson" | "presentation"
  >[],
) {
  const engine = new Engine(),
    samples: Sample[] = [];
  const same = (a: unknown, b: unknown): boolean => {
    if (typeof a === "number" && typeof b === "number") return Object.is(a, b);
    if (
      a === null ||
      b === null ||
      typeof a !== "object" ||
      typeof b !== "object"
    )
      return a === b;
    const x = a as Record<string, unknown>,
      y = b as Record<string, unknown>;
    return (
      Object.keys(x).length === Object.keys(y).length &&
      Object.keys(x).every((k) => k in y && same(x[k], y[k]))
    );
  };
  let lastToken: string | undefined;
  let bootError: string | undefined;
  try {
    await engine.boot(fixtures[0].ruleId);
  } catch (e) {
    bootError = String(e);
  }
  try {
    for (const fixture of fixtures) {
      const began = performance.now();
      let elapsedMs: number | undefined,
        complete = false,
        error: string | undefined,
        token: string | undefined;
      let nativeError: { nativeJson?: string; code?: string; path?: string } =
        {};
      try {
        const s = await engine.evaluate(fixture.ruleId, fixture.requestJson);
        elapsedMs = performance.now() - began;
        token = s.token;
        lastToken = s.token;
        const { token: ignored, ...body } = s;
        void ignored;
        if (!same(body, fixture.presentation))
          throw Error(
            "Complete initial native snapshot differs from hand expectation",
          );
        complete = true;
      } catch (e) {
        elapsedMs ??= performance.now() - began;
        error = String(e);
        if (e && typeof e === "object") {
          const detail = e as {
            nativeJson?: string;
            code?: string;
            path?: string;
          };
          nativeError = {
            ...(detail.nativeJson ? { nativeJson: detail.nativeJson } : {}),
            ...(detail.code ? { code: detail.code } : {}),
            ...(detail.path !== undefined ? { path: detail.path } : {}),
          };
        }
      }
      const record: Sample = {
        phase: "worker",
        sample: fixture.sample,
        elapsedMs: elapsedMs ?? performance.now() - began,
        complete,
        ...(error ? { error } : {}),
        ...nativeError,
        ...(token ? { token } : {}),
        coldScope:
          samples.length === 0
            ? "first scientific call in fresh boot-ready worker"
            : "fresh translated complete evaluation including prior owner release",
      };
      samples.push(record);
      await window.__retainSZVAVSample(record);
    }
    let full: { requestJson: string; resultJson: string } | undefined,
      exportError: string | undefined;
    try {
      if (lastToken) full = await engine.export(lastToken);
      else throw Error("No current native owner");
    } catch (e) {
      exportError = String(e);
    }
    return { samples, full, exportError, bootError };
  } finally {
    await engine.clear().catch(() => {});
    engine.close();
  }
}
