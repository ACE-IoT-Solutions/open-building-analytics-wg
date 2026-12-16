# Proposed opaque complete FCU result owner

Status: design for parent review; no owner implementation or admission is authorized by this document. Baseline is owned-wire candidate `6921d47277a521df99b8494fee51bb26310b7cfe190b0f3dce8b5c776d12c619`, following source `55157d79`. Its full scientific evaluation remains unchanged. Previous failures, raw-byte comparisons and profiles remain authoritative.

## Scope and expected effect

Evaluate every original row and permitted control cut into exactly the same complete `serde_json::Value` using the current moved-graph kernel. Retain that immutable value in Rust. Transfer only the existing initial 200 observations, 200 segments, metadata and summary to JavaScript. Construct later bounded views on demand and serialize the complete native response only when export is requested.

This removes eager complete-result string serialization, bridge copying and full JavaScript parsing from the normal initial view. It does not remove scientific evaluation, truncate history, omit fields, cache results across inputs or promise the 5 ms budget. Actual profiles attribute remaining cost to evaluation/construction as well as full serialization; fresh measurements must establish any improvement.

The existing raw Rust and WASM APIs remain unchanged, including complete output bytes and refusal envelopes. No schema, scientific policy, diagnostic profile, dependency feature or global capability changes.

## Additive core API

Proposed public names, finalized only after review:

- `evaluate_owned_result(id: &str, raw: &str) -> Result<FcuResultOwner, Value>` calls the existing availability-first `evaluate_request` exactly once. An error envelope becomes `Err` unchanged; success becomes a private immutable owner. No alternate evaluator or partial result is introduced.
- `FcuResultOwner::snapshot_json(&self) -> String` serializes the existing snapshot payload except its worker-generated token: metadata, summary, complete counts and field lists, and both initial pages.
- `FcuResultOwner::window_json(&self, section: &str, requested_start: f64) -> Result<String, FcuViewError>` returns the old `Page` shape and its transport errors. Integer/range checks are repeated here for native callers.
- `FcuResultOwner::export_json(&self) -> String` uses the same serializer on the owned complete `Value` as the old raw API. There is no full-string cache. Repeated exports must be byte-identical.

The complete value is private; callers cannot mutate or substitute a graph. No public constructor accepts arbitrary values. The owner holds no caller request or cross-evaluation registry. Evaluation errors retain native JSON; view errors are transport errors, not new scientific refusal categories.

The implementation should split owner, borrowed view serialization and index checking by responsibility, each authored module below 500 lines. Do not move or rewrite predicates, bank arithmetic, event timing, state or summary decision logic to implement these APIs.

## Additive WASM API and input guards

A proposed `evaluate_unitary_fcu_owned(id: &str, request: JsValue) -> Result<UnitaryFcuResult, JsValue>` returns a wasm-bindgen-owned class on success and throws the exact native error JSON string on refusal. `UnitaryFcuResult` exposes snapshot, window and full-export JSON methods plus its generated explicit `free()` lifecycle.

Order is fixed: native availability and exact card binding, JavaScript string kind/well-formedness check, conversion to Rust text, existing complete evaluation. Reuse the already tested native-JavaScript well-formedness implementation, including builtin and fallback modes. Do not inspect properties or invoke conversion hooks on wrong kinds or Proxy payloads. Non-string and literal unpaired UTF-16 inputs receive the same native refusals as the existing raw API. ASCII escaped surrogate sequences remain literal text for the strict Rust parser.

The public window method accepts `JsValue` section and index so generated bindings cannot coerce arbitrary objects. Section must be the literal string `rows` or `segments`; validate it before index. Index must be a JavaScript number, finite, integral, nonnegative and at most 9,007,199,254,740,991. Strings, booleans, null, undefined, BigInt, boxed numbers, NaN, infinity, fractions and Proxy objects fail without property access. This validation occurs before any `usize` conversion.

Negative zero is accepted, matching `Number.isSafeInteger(-0)` and the existing worker. Preserve its sign in `Page.start`. Preserve every valid caller index, including MAX_SAFE_INTEGER and values beyond the result length, in `Page.start`; never replace that metadata with a clamped index. Clamp a separate floating-point slicing index to the section length **before** converting to `usize`; use a saturating bounded end for the 200-record slice. Thus large safe numbers produce an empty page without wrapping on wasm32, while metadata retains the original number. JSON serialization of requested negative zero must parse back to negative zero.

Freed direct-WASM owners are unusable through normal generated class guards. Direct owner window errors do not mutate the immutable result; the worker deliberately applies the stronger historical RPC invalidation policy below.

## Preserve the complete observable snapshot and page shapes

Keep the existing `Snapshot`, `Page`, metadata, summary, counts and field names. The worker continues generating its session UUID and monotonic token, and adds that token to the parsed bounded snapshot. It retains only `{owner, token, originalRequestJson}`. It retains neither the complete parsed JavaScript graph nor a complete result string. A transient full export string is allowed while replying to an explicit export request and must not be stored afterward.

Observation `rowFields` remain, in this exact order: timestampUtc, state, transitionCount, rawReason, operatorSuppression, heldSeconds, raw, unsuppressedConfirmed, confirmed, then every dynamic `processedMeans.<role>` in the current native role order. All nested values, nulls, reasons and numeric signs remain present. Segments retain every original native field; an empty segment sequence has an empty field list, as before. Counts always describe complete original sequences.

Object property order is an observable JavaScript compatibility surface. A default Rust `Value::Object` would alphabetize flattened row keys and therefore change `Object.keys(row)`. Avoid that change: use a narrowly scoped borrowed serde `SerializeMap` view which writes entries in the old worker's insertion order. Do not enable global `preserve_order`. Serialize page fields in old `start, rows` order, metadata in old transportId/policyId/ruleId/equipmentId/result.policyId order, and snapshot fields in the old order. Borrow the existing summary and segment values so their current native BTree ordering remains unchanged. Full response export remains the original owned BTree graph and its original serializer.

These are presentation projections only. No field is derived by recomputing science, no mean is recalculated and no user number is reformatted before evaluation.

## Worker state and cleanup contract

Preserve old FCU RPC ordering and errors. Its behavior differs from RESET: **any error invalidates the currently stored result**, including an invalid read-only window or a stale token supplied while another owner is active.

- `boot`: release the prior owner first, then native preflight; never touch a caller payload.
- `evaluate`: release prior state before preflight or payload access. Fully evaluate into a local owner. Serialize/parse its bounded snapshot, then publish a fresh token and store ownership. A local owner must be freed in `finally` if evaluation setup fails before ownership transfers to stored state.
- `window`/`export`: check stored token before reading window arguments. A stale token releases the currently stored owner, even when it belongs to a newer token. Export does not inspect irrelevant window arguments. Preserve the existing unknown-command fallback/error ordering rather than silently introducing a different RPC contract.
- `window`: return the same bounded record object and original requested-start metadata. On bad section/index, clear ownership and return the existing worker_transport path/message.
- `clear`: detach stored state before freeing, so cleanup is idempotent; return the old null result.
- any caught exception, malformed request, serialization failure or postMessage clone failure: detach/free stored ownership before replying. Preserve exact native refusal JSON when it exists.
- route change/unmount: existing engine close terminates the worker, rejects all pending calls and makes old tokens unusable. No owner or WASM instance is held outside that worker. Termination releases its isolate/instance; do not claim heap high-water page count falls immediately.

Keep current revision checks for late snapshot, window, export and file-read replies. Independent owners in a direct WASM client remain isolated; freeing owner A cannot affect B. No opaque class object crosses the worker RPC boundary. Memory ownership and worker tokens are separate layers.

## Proof sequence before another performance campaign

1. Verify module/package source custody and minimum Rust toolchain; keep old raw API byte comparisons and every prior failure intact. Verify that all immutable scientific expressions and per-row/event operations remain unchanged.
2. For each 272 existing full/scoped case, compare old raw output, new owner full export and prior 5fc/23db/6921 outputs byte for byte; also retain independent expectation comparisons and all thirteen historical full-projection failures. Add all 47 full native hand cases, both translated clocks and independently reviewed five 2,000-row cohorts.
3. Concatenate owner windows for every field and every original observation/segment at multiple aligned and unaligned starts. Compare to the complete native graph, including processed mean objects, signed zero, maximum/subnormal values, null/unknown states, structural omissions and control cuts. Compare `Object.keys` order to the old worker separately.
4. At 100,000 rows, compare the complete hand-expected response and byte-exact exports, all original rows and segments, bounded initial views, last indices and unchanged raw request. Preserve the approved complete hand arithmetic, not just counts.
5. Exercise every safe-index edge before wasm32 casts: -0, 0, last, length, beyond length, 2^32, MAX_SAFE_INTEGER, unsafe rounded integers, fractions, infinities, NaN and every wrong JS kind/Proxy. Assert original start metadata and zero unwanted getters. Bad read/stale token must invalidate the active worker result exactly as before; direct owners remain independently usable after a read refusal.
6. Repeat three physical card variants and 36 Unicode builtin/fallback cases on the additive and unchanged APIs. Actual unavailable UI still creates no worker or payload controls. Validate source file UTF-8 fidelity and all native literal/schema downloads.
7. Actual browser lifecycle tests cover successive evaluations, multiple outstanding reads, delayed export, Clear, malformed input, failed setup, stale tokens, route change and termination. Validate every visible observation and segment field, keyboard/mobile/200-percent accessibility, source units and zero external data receiver.
8. Only after functional and independent peer clearance: freeze exact source, package and served artifact; run one unchanged strict five-rule campaign with five worker warmups/25 samples below 5 ms and 20 source-to-complete-200-observation-AND-200-segment DOM samples below 16.7 ms. Keep all fields, source shifts, original histories, raw samples and failures. Profile actual owner evaluation, bounded serialization, full export and release separately; verify name-only executable/data identity again before symbol attribution.

## Teaching formula correction

The typed full-command threshold for FCU02/03 is **at least 99 percent**, not at least 100. The existing projection already implements `>= 99`; SZ07/13 use the same typed threshold. The hand performance requests retain H or C equal to 100, so their inputs, expected arrays and arithmetic do not change. This new record corrects teaching language without rewriting any older immutable proof or claiming it originally used different wording.
