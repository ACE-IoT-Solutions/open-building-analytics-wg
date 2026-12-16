/** Actual shipping-worker large complete-hand coverage, distinct from timing. */
import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { szvavCases } from "./unitary-szvav-native-fixtures";
import {
  observeUnitarySZVAVWorker,
  unitarySZVAVTransport,
} from "./unitary-szvav-preview-client";
const root = process.env.SZVAV_LARGE_INPUTS;
if (!root)
  throw Error(
    "SZVAV_LARGE_INPUTS must name independently checked installed36 proof bodies",
  );
const cases = JSON.parse(readFileSync(root + "/receipt.json", "utf8"))
  .records as { recipe: string; ruleId: string; rows: number }[];
const native = JSON.parse(readFileSync(process.env.SZVAV_LARGE_NATIVE!, "utf8"))
  .records as { recipe: string; rows: number; rawSha256: string }[];
const read = (path: string) => gunzipSync(readFileSync(path)).toString("utf8");
const witness = szvavCases.find((c) => c.id === "fc02-healthy")!;
for (const c of cases)
  test(`${c.recipe} ${c.rows} complete native observations and real cuts`, async ({
    page,
  }) => {
    test.setTimeout(120000);
    const folder = root + "/" + c.recipe + "-" + c.rows;
    const request = read(folder + "/request.json.gz"),
      expected = JSON.parse(read(folder + "/expected.json.gz"));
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
    const result = await unitarySZVAVTransport(
      page,
      async (Engine, arg) => {
        const engine = new Engine();
        const equal = (a: unknown, b: unknown): boolean => {
          if (typeof a === "number" && typeof b === "number")
            return Object.is(a, b);
          if (
            a === null ||
            b === null ||
            typeof a !== "object" ||
            typeof b !== "object"
          )
            return a === b;
          const left = a as Record<string, unknown>,
            right = b as Record<string, unknown>;
          return (
            Object.keys(left).length === Object.keys(right).length &&
            Object.keys(left).every(
              (k) => k in right && equal(left[k], right[k]),
            )
          );
        };
        try {
          const s = await engine.evaluate(arg.id, arg.request),
            full = await engine.export(s.token);
          if (
            full.requestJson !== arg.request ||
            !equal(JSON.parse(full.resultJson), arg.expected)
          )
            throw Error("complete wire mismatch");
          const digest = await crypto.subtle.digest(
            "SHA-256",
            new TextEncoder().encode(full.resultJson),
          );
          const hash = Array.from(new Uint8Array(digest), (v) =>
            v.toString(16).padStart(2, "0"),
          ).join("");
          if (hash !== arg.nativeSha)
            throw Error(
              "full bytes differ from independently handchecked raw WASM export",
            );
          const t = arg.expected.trace,
            r = arg.expected.result;
          if (
            !equal(s.summary, r.summary) ||
            !equal(s.metadata, {
              transportId: arg.expected.transportId,
              policyId: arg.expected.policyId,
              ruleId: arg.expected.ruleId,
              equipmentId: arg.expected.equipmentId,
              "result.policyId": r.policyId,
            })
          )
            throw Error("summary/metadata");
          const fields = [
            "timestampUtc",
            "state",
            "transitionCount",
            "rawReason",
            "operatorSuppression",
            "heldSeconds",
          ] as const;
          const truths = ["raw", "unsuppressedConfirmed", "confirmed"] as const;
          const means = Object.keys(t.processedMeans).sort();
          if (
            !equal(s.rowFields, [
              ...fields,
              ...truths,
              ...means.map((k) => "processedMeans." + k),
            ]) ||
            !equal(
              s.segmentFields,
              [
                ...new Set(t.segments.flatMap((v: object) => Object.keys(v))),
              ].sort(),
            )
          )
            throw Error("fields");
          const counts: Record<string, number> = {};
          for (const section of ["rows", "segments"] as const) {
            const n =
              section === "rows" ? t.timestampUtc.length : t.segments.length;
            if ((section === "rows" ? s.rowCount : s.segmentCount) !== n)
              throw Error("count");
            let total = 0;
            for (let start = 0; start < n; start += 200) {
              const p = await engine.read(s.token, section, start);
              const wanted =
                section === "segments"
                  ? t.segments.slice(start, start + 200)
                  : t.timestampUtc
                      .slice(start, start + 200)
                      .map((_: unknown, offset: number) => {
                        const i = start + offset;
                        return Object.fromEntries([
                          ...fields.map((k) => [k, t[k][i]]),
                          ...truths.map((k) => [k, r[k][i]]),
                          ...means.map((k) => [
                            "processedMeans." + k,
                            t.processedMeans[k][i],
                          ]),
                        ]);
                      });
              if (
                p.start !== start ||
                p.rows.length > 200 ||
                !equal(p.rows, wanted)
              )
                throw Error("window:" + section + ":" + start);
              if (start === 0 && !equal(s[section], p))
                throw Error("initial page");
              total += p.rows.length;
            }
            if (total !== n) throw Error("unreachable record");
            counts[section] = total;
          }
          return { counts, hash };
        } finally {
          engine.close();
        }
      },
      {
        id: c.ruleId,
        request,
        expected,
        nativeSha: native.find(
          (x) => x.recipe === c.recipe && x.rows === c.rows,
        )!.rawSha256,
      },
    );
    expect(result.counts.rows).toBe(c.rows);
    expect(result.counts.segments).toBe(expected.trace.segments.length);
  });
