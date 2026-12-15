# RESET/TRIM input and output transport investigation

Status: **functional and independent transport review passed; performance remains unaccepted**.
The last acceptance cohort failed at worker p95 5.8 ms and UI p95 23.6 ms.
The final UTF-8/single-object transport changes have not had an acceptance timing run.
All existing limits, endpoints, warmups, sample counts and full-history evaluations are unchanged.
These rules provide educational reference screening logic, not commissioned controls.

## Source and executable boundaries

The isolated branch starts at `5d33924a1f02aa6ba05c28d1a7dd29150760af79`.
The reviewed standalone Rust bundle correction `1b462cd3` was cherry-picked as `01bb0730`.
Before that correction, 27 focused tests included a genuine public availability failure;
its logs are preserved. The correction restores the bundle already used by the original
first browser executable; it does not introduce new timing behavior.
The frontend layout/page-adoption change `dfee07a9` was composed as `1f83b9cd`.

The [final nine-file source freeze](_generated/utf8-source-freeze.json) pins the native
transport and worker scope. `admission.rs`, `clock.rs`, `float.rs` and `numeric.rs`
remain byte-identical to `8763423`. Kernel grouping, gates, sort, clock, float and
Decimal fold regions and ordered numeric output expressions remain identical.
The generated source-spine comparison and two independent peer receipts document this
boundary; a mechanical region comparison is not a new arithmetic oracle.

| Executable | WASM SHA256 |
| --- | --- |
| Original first browser baseline | `4c1e48de7f8d61f74e561e405a9a6f7e4928ad553d36ac61c47c378125d7bb4b` |
| Controlled Rust 1.85 baseline | `6c83c9f101114e48de24abb3555614d1a6af304dd84bd341689a1c07ce2c058c` |
| Borrowed projection only | `329e835026156edaa8434ebf935f2cac01f4c19719dc5b2750f677dad3fbe2db` |
| Typed output and owned history | `d8b4b798007fe6ceaed71f7e47d3cf73ff76a09285a2bc1b7b79b000d3ccf2a3` |
| Final UTF-8/single-object transport | `d7c7986401380d2e130be0b7dd6388734f81d562d96bfd8bca36e0975c99681d` |
| Extracted final WASM package | `1b914407aaaead5b65d803f41843407a2a4e44b176e108a5c80b7156286abfdf` |

## Changes and ownership

Borrowed `RawValue` tokens replace repeated owned copies while projecting ordinary JSON.
One traversal captures parameter/role key order. Literal objects never pass through
serde's private arbitrary-precision number object decoder. Numeric scalar lexemes,
first key position, last duplicate value, discarded duplicate validation, nesting limits
and source error priorities remain intact.

Typed owned output fields replace per-row JSON maps. Field declarations reproduce the
original sorted JSON wire order, while field expressions preserve their original execution
order. The public Value API still performs its single conversion. Raw WASM serializes the
typed fields directly; it does not cache a result.

An explicit caller-owned `ResetTrimBatch` retains only the exact last history lexical token,
its ordinary JSON tree and role-key order. Earlier duplicate histories are still projected.
Every call reparses current metadata/parameters and performs full admission, clock conversion,
all rows, grouping, sorting and the native fold afresh. Failed replacement, unavailable rule,
wrong transport kind, explicit clear and worker teardown release the handle. Handles do not
share history. The original `run_reset_trim` endpoint remains stateless.

The final transport selects a direct full-text object decoder after skipping only JSON's
four ASCII whitespace bytes. Nonobject roots retain the original parser. Explicit
`run_utf8` checks availability, Uint8Array kind and strict UTF-8 before the same fresh
retained evaluator; it copies the exact byte view and retains no caller buffer.
The worker encodes only runtime strings. Other runtime kinds go unchanged to the original
string endpoint, preserving native refusal precedence. This guard resolves an independently
found coercion regression: TextEncoder alone accepted singleton arrays containing valid JSON.
The peer's initial reproduction and corrected actual-worker replay are both preserved.
Unpaired JavaScript UTF-16 surrogates receive the same U+FFFD replacement as the old
wasm-bindgen string bridge; escaped JSON surrogate lexemes retain their original behavior.

## First measured cohorts

All measurements below preserve first results, including failures. Worker cohorts use
2000 rows, five warmups and 25 measured samples per rule, with 30 complete fresh evaluations.
The UI cohort verifies all 200 displayed rows and nine fields over 20 measured edits.
The original limits remain strictly below 5 ms for workers and 16.7 ms for UI.

| Cohort | RESET worker p95 | TRIM worker p95 | UI p95 |
| --- | ---: | ---: | ---: |
| Original first baseline | 12.1 ms | 11.7 ms | 26.8 ms |
| Controlled baseline, first pair | 12.6 ms | 12.5 ms | 28.9 ms |
| Borrowed projection, first pair | 10.7 ms | 10.8 ms | 26.3 ms |
| Controlled baseline, combined first pair | 12.8 ms | 12.5 ms | 32.3 ms |
| Typed/history plus frontend change, combined first pair | 5.8 ms | 5.8 ms | 23.6 ms |

No unchanged retry supersedes these results. The final UTF-8 candidate has no acceptance
cohort. Original baseline capacity at 100,000 rows and the borrowed candidate capacity
passed; these are functional capacity observations, not final candidate latency acceptance.

Separate external diagnostic builds left production assets untouched. Borrowed-only phase
medians were ingress 2.4–2.5 ms, admission 2.0 ms, Value kernel 4.0–4.1 ms and trailing
serialization/input drop 0.7 ms. Those intervals include the documented ownership drops.
Current typed/history retained diagnostics measured input string 0.4 ms, ingress 0.5 ms,
fresh admission 2.0 ms, adoption/drop approximately zero, typed kernel 1.8–1.9 ms,
serialization 0.3 ms and complete WASM call 5.2 ms. JavaScript output parsing took 0.2 ms.
The [attribution receipt](_generated/current-attribution-receipt.json) separates these
instrumented observations from acceptance. Instrumented setup compilation errors are retained.

The combined main-thread trace found input-to-post 3.6–5.3 ms, post-to-reply 17.3–17.8 ms
and reply-to-complete 1.4–2.1 ms. Twelve layouts consumed 91.7 ms over six edits, with
10.7 ms of style recalculation. This supports further layout investigation; it does not
establish GC as the cause or constitute a passing UI budget.

## Functional and artifact evidence

- All 270 frozen source-authority API controls have exact output/error string parity against
  both original and controlled baselines. Stateless, retained string and retained byte APIs,
  repeated calls and independent handles are covered. Original arithmetic authority is unchanged.
- Independent typed/history review passed 270 controls plus 24 transport controls.
  Fresh UTF-8 review authored 47 controls before executable queries and checked 270 existing
  controls, totaling 1632 assertions. Corrected actual worker source passed 22 runtime-kind/
  availability combinations and lifecycle checks, totaling 89 assertions.
- Final focused Rust guards: 31 pass. Extracted core unit tests: 82 pass.
  Normal Rust conformance: 2880/2880 pass. Extracted installed public consumer output for
  2880 cases plus 112 catalog objects is byte-identical to the prior installed artifact,
  SHA256 `0d64da48788246f851a4c20b208b4dee70ccb53c97cf882a87a6d21ad08e07be`.
- Extracted core archive SHA256 is
  `07bb920a1bacea1e26259701135ebd725dbafe6924874df72be4406e38cf4e23`.
  Extracted WASM archive SHA256 is
  `d0a6cb4d39d7102fd984c3ee39ce3d3adc14133178266da107ac60fa6cff0f48`.
  The standalone WASM validation overlay pins the exact extracted local core and provides
  package notices/license metadata; it does not modify repository manifests or claim release.
  Its actual byte API passes the same 270 controls and additional transport/ownership checks.
- Corrected browser functional suite: 6 pass, including 70 literal cases, six ordinary JSON
  sentinel refusals, mobile/axe and full 2000-row indexed field equality. Frontend lint,
  typecheck, domain boundary and 78 unit tests pass. Rust formatting passes.
- Rust 1.85 Clippy passes with only documented baseline `precedence` and `nonminimal_bool`
  allowances. An initial invocation accidentally selected a newer Clippy driver and failed
  compiler compatibility; that log is retained. No source warning suppression was added.
  The earlier full workspace test attempt retains the known stale catalog metadata fixture
  failure, owned by the parent integration; it is not represented as a workspace pass.

The external Rust report corpus digest is
`70ec22875cd7a37010a01773c05a66da7a21cadc150fbff3af89c6c2d6bba93a`;
it matches the frozen Rust source. Report SHA256 is
`6d0b813c37caba1b54f9996e79602c79bd5e1155c283d561863db7e70583ad86`.
Checked-in reports are not refreshed here. The parent must regenerate source-bound reports
and final package proofs after integration. No remote CI, publication or acceptance is claimed.

## Preserved generated records

The [manifest](_generated/manifest.json) pins lossless archives containing full raw first
samples/logs, CPU profiles, external diagnostic source, source-operation comparisons,
independent prefreeze controls/replays/reports, extracted package receipts and public
consumer output. Executable boundary archives contain original/controlled/borrowed packages,
controlled frontend assets and final candidate assets. The original first baseline's complete
browser artifacts remain in the separate native-browser evidence packet. The combined d8b4
cohort is pinned by its source freeze, WASM hash, raw samples and independent runtime proof;
its distinct executable is not represented by the later UTF-8 candidate archive.
