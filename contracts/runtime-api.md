# Browser runtime API 0.1

The main thread sends requests to `engine.worker.ts`; all evaluation happens in Rust/WASM.
Every message has an integer `requestId`, a `type` (`list`, `describe`, `run`), and optionally
`ruleId`. Run requests carry UTC epoch-second `Float64Array` timestamps, one `Float64Array`
per role, and numerical parameter overrides. Missing scalar inputs are NaN. No unit conversion
happens in the engine. The UI converts uploaded data to SI before sending it.

Responses echo `requestId` with either `result` or `error`. Run results contain `raw` and
`confirmed` Int8Arrays: -1 unknown, 0 false, 1 true, plus a JSON summary with status, reason,
faultSeconds, coveredSeconds and activeSeconds. Arrays are transferred, not JSON encoded.
The last sample has no held interval. Invalid input rejects the request without killing the worker.
`diagnostics` maps processed-operand names to Float64Arrays (NaN means unknown).
`timeline` contains Float64Array timestamps and Int8Array raw/confirmed outputs for original
observations plus known control-timer events. Charts use this timeline for fault bands, because
test-mode expiry can change an output between observed rows. Ordinary series and diagnostics
retain exactly one value per original observation. Timeline arrays are also transferred.
Requests may overlap; the client resolves them by id. Termination rejects outstanding requests.

The generated WASM package is built with `scripts/build-wasm.sh` into `web/pkg/` before the
web build. No TypeScript rule implementation or fallback engine is permitted.

## Pinned Source batch profile (schema 0.3)

Source requests may supply `timestampsUtc: string[]` instead of pre-parsed
numeric coordinates. The native UTC parser rejects invalid calendars, non-UTC
zones and nonzero sub-microsecond digits before any floating timestamp parse.
The browser accepts only unique binary64 projections of exact microsecond ticks;
full UTC text/exact-microsecond input remains available in native APIs. This is
transport validation, not TypeScript fault math.

Source results additionally contain `profileId`, exact nullable decimal
`sourceSummary` strings and versioned `sourceExecution` evidence. Numeric diagnostic
series remain Float64Arrays; literal text/types, override keysets, exact integer
ticks and source provenance stay separate typed data. These fields cross WASM as
native JSON text parsed by JavaScript, avoiding serde's private arbitrary-number
objects. All 31 definitions use the same safe metadata bridge.

The Source profile is retrospective and batch-only. Its plotting timeline contains
only original observation rows, with no synthetic canonical control events. Source
CSV export includes exact original microsecond tick strings. A false Source result
may arise from a documented CASE/fallback; it does not establish healthy equipment.
Canonical result JSON, event timelines and typed-array ABI remain unchanged.

Source-only WASM `run_source` also accepts optional equipment label strings,
forwarded to the native one-equipment shape guard. The playground preserves a
reserved `equipment_id` CSV column before numeric role conversion, including
numeric-looking labels such as `01` and `1`. These labels are never inferred,
merged, or converted to numbers. Canonical `run` keeps its four-argument ABI.
