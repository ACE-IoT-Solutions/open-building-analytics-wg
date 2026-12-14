import assert from "node:assert/strict";
import { test } from "node:test";
import { clock, parseCsv, scalar, cell } from "../src/lib/playground/csv";
import { toSi, unitsFor } from "../src/lib/playground/units";
const bytes = (text: string) => new TextEncoder().encode(text).buffer;
test("quoted UTF-8 CSV preserves headers including prototype and internal-looking names", () => {
  const csv = parseCsv(
    bytes(
      '\ufeffts,epoch,__proto__,"quoted,header",comment\r\n1,2,3,4,"é\nsaid ""yes"""\r\n',
    ),
  );
  assert.deepEqual(csv.headers, [
    "ts",
    "epoch",
    "__proto__",
    "quoted,header",
    "comment",
  ]);
  assert.deepEqual(csv.rows, [["1", "2", "3", "4", 'é\nsaid "yes"']]);
});
test("CSV refuses ambiguous structure and invalid UTF-8", () => {
  for (const text of [
    "x,x\n1,2",
    "x,\n1,2",
    "x,y\n1",
    'x\n"unterminated',
    'x\n"a"b',
    'x\na"b',
  ])
    assert.throws(() => parseCsv(bytes(text)));
  assert.throws(() => parseCsv(Uint8Array.of(255).buffer));
});
test("numeric ingress is decimal only; holes, booleans, text, nonfinite remain unknown", () => {
  for (const text of [
    "",
    " ",
    "NaN",
    "Infinity",
    "-Infinity",
    "1e999",
    "true",
    "0x10",
    "1,2",
    "1_000",
  ])
    assert.ok(Number.isNaN(scalar(text)), text);
  for (const [text, value] of [
    [".5", 0.5],
    ["-1.25e+2", -125],
    [" +3. ", 3],
  ] as const)
    assert.equal(scalar(text), value);
});
test("clock requires explicit meaning and valid calendar; fractional precision is not truncated to milliseconds", () => {
  assert.equal(
    clock("2026-01-01T01:00:00+01:00", "iso"),
    clock("2026-01-01T00:00:00Z", "iso"),
  );
  assert.equal(clock("1970-01-01T00:00:00.000000001Z", "iso"), 1e-9);
  assert.equal(clock("0.001", "unix"), 0.001);
  for (const text of [
    "2018-07-05 06:01:00",
    "2026-01-01T00:00:00",
    "2026-02-30T00:00:00Z",
    "2026-01-01T24:00:00Z",
    "2026-01-01T00:00:00+24:00",
  ])
    assert.throws(() => clock(text, "iso"), text);
  assert.throws(() => clock("true", "unix"));
});
test("unit conversion distinguishes absolute temperatures from differences", () => {
  const absolute = {
      name: "temperature",
      unit: "°C",
      quantityKind: "temperature",
    },
    difference = {
      name: "error",
      unit: "K",
      quantityKind: "temperatureDifference",
    };
  assert.equal(toSi(32, "°F", absolute), 0);
  assert.equal(toSi(273.15, "K (absolute)", absolute), 0);
  assert.equal(toSi(9, "°F difference", difference), 5);
  assert.throws(() => toSi(32, "°F", difference));
  assert.throws(() => toSi(9, "°F difference", absolute));
  assert.deepEqual(
    unitsFor({ name: "proof", unit: "1", quantityKind: "status" }),
    ["1"],
  );
  assert.equal(
    toSi(50, "fraction", {
      name: "command",
      unit: "%",
      quantityKind: "dimensionless",
    }),
    5000,
  );
});
test("CSV export escapes strings without changing numeric precision", () => {
  assert.equal(cell('a,"b'), '"a,""b"');
  assert.equal(cell(1.0000000000000002), "1.0000000000000002");
});

test("offset normalization avoids fractional double rounding across f64 exponent boundaries", () => {
  assert.equal(
    clock("2004-01-10T14:37:03.0000001+01:00", "iso"),
    clock("2004-01-10T13:37:03.0000001Z", "iso"),
  );
  assert.equal(
    clock("2004-01-10T12:37:04.0000003-01:00", "iso"),
    clock("2004-01-10T13:37:04.0000003Z", "iso"),
  );
});

test("native metadata admission retains implemented and verified, excludes absent implementations", async () => {
  const { nativeProfiles } = await import("../src/lib/playground/profiles");
  const { readFileSync } = await import("node:fs");
  const card = JSON.parse(
    readFileSync("src/data/generated/rule-g36.mzvav.fc01.json", "utf8"),
  );
  for (const status of ["implemented", "verified"]) {
    card.implementations.rust.status = status;
    assert.equal(nativeProfiles([card]).length, 1);
  }
  card.implementations.rust.status = "not_implemented";
  assert.deepEqual(nativeProfiles([card]), []);
});

test("structural CSV limits fail during parsing, before unbounded row/column accumulation", () => {
  assert.throws(
    () =>
      parseCsv(
        bytes(Array.from({ length: 257 }, (_, i) => `h${i}`).join(",") + "\n"),
      ),
    /256 columns/,
  );
  assert.throws(
    () => parseCsv(bytes("x\n" + "1\n".repeat(250001))),
    /250,000 rows/,
  );
});
