# Final schema, browser boundary and rule-page verification

Measured 2026-12-13 against the reviewed three-card, 71-case corpus (revisions 6/6/4), using the
production build, original OBA stylesheet, optimized Rust/WASM and actual Chromium.

Schema-generated RuleCard, recursive logic, VectorCase and VectorExpected declarations come from
canonical JSON Schemas through the pinned json-schema-to-typescript package. The portal derives its
types from these declarations. An isolated stale-output experiment proved `--check` rejects drift
without changing the stale bytes. Type-generation and domain-boundary checks precede every build.

The TypeScript AST boundary guard rejects native predicate/window declarations, fabricated or
mutated rule outcomes, dynamic evaluation and WASM imports outside the worker. Rejection fixtures
and permitted plot/display/unit arithmetic are checked on every invocation. This detects common
architectural violations; it is not a formal proof against deliberately obfuscated evaluation.

`cd web && npx playwright test --workers=1` passed **10 of 10 tests**:

- Actual worker outputs and summaries match all 71 independently derived vectors exactly.
- Processed operands match a freshly executed Python diagnostic corpus for every vector; a stale
  checked-in report cannot establish parity. Python-to-Rust diagnostics are parity evidence; the
  independent vectors remain the fault-output conformance witness.
- All three actual numeric scrubbers match Python at the first, third and last fault-vector sample.
- Every sparse timer example's visible confirmed-band width integrates to its independent expected
  faultSeconds, including a case with no true original-sample confirmed outputs.
- Keyboard tab navigation, missing-language explanations and nine exact Python/Rust/SQL clipboard
  copies work across all three pages.
- CSV/case/expected downloads match original source bytes. This test found and fixed CSV newline
  normalization: public exports now use byte-preserving reads/writes and drift checks.
- Pointer/focus symbol interactions select the matching schematic point and parameter row.
- The conformance page shows the actual spec version, build identity, upstream pin and all 18
  language-cell statuses/reasons.
- Both themes have no serious/critical axe violations; deep links work and examples make no
  third-party requests.

The 2,000-sample warm worker benchmark includes round-trip transfer: median 1.80 ms, p95 2.20 ms,
below the unchanged 5 ms gate. A previous allocation-heavy implementation produced a borderline
5.00 ms p95. Compact scalar history and required-column handling removed unnecessary per-row map
allocations; the full 71-case native/WASM corpus still passes. Timing runs after compilation with
one browser worker, rather than concurrently with native builds or axe workers.

Actual 1440×1000 captures for visual inspection are in /tmp/oba-screenshots: rule-library.png,
fc01-top.png, fc01-schematic-equation.png, fc01-schematic-equation-light.png and fc04-timer-demo.png.
These checks do not establish remote deployment, later catalog coverage or general-playground
performance acceptance.
