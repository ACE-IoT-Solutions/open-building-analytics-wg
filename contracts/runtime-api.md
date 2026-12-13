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
