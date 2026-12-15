# C6 CSV configuration priority correction

This new isolated layer starts at Root `7b2aa93a` and applies only the three reviewed
frontend commits. Original source, frontend and peer freezes remain unchanged.
All 17 maintained conditions remain unavailable across six targets. No report,
capability, detector, clock, collector or default is promoted or changed.

## Configuration before transport

`aircx::validate_configuration` and `validate_configuration_json` reuse the actual
boundary validator without a frame. `preflight_aircx_configuration` is the explicit
WASM JSON-string API. Availability is first; configuration admits binding before
parameters and returns only the validated identity column. It never evaluates an
empty/fabricated frame. Full evaluation still validates the actual configuration
and actual observation table afresh.

The worker first checks availability, then standalone JSON framing (syntax only,
parsed values discarded), then native configuration, then explicit clock selection
and CSV decoding. Original parameter/binding text retains signed zero and overflow
tokens. CSV row-width/UTF-8/header failures become `invalid_shape /input/csv` with a
useful message. Missing/invalid clock selection becomes `invalid_shape /input/clock`.
Native semantic failures retain their exact code/path and precede either CSV error.

The first eight-pin correction is preserved at `5cdd992a`. Independent review found
that concatenating unvalidated standalone fragments could introduce duplicate object
keys. Its before-hand control/probe are preserved. The separate `ce3f7728` overlay
checks syntax without normalizing lexical numeric input; the native validator still
owns all binding and parameter semantics. Nine joint controls cover both findings.

## Mechanical and numerical preservation

`mechanical-extraction.json` proves the old configuration body is text-exact, and
input/parameter code is exact apart from a direct owned-String assignment. Twelve
sibling private Rust files and six runtime-data files are byte-exact. No predicate,
numerical operation, clock or window body changed. All 454 ten-field outputs match
both the independent literals and preserved pre-extraction WASM outputs with exact
finite binary64 bits, primitive types, member sets, array order, nulls and strings.

Actual checks: 135 Rust workspace tests, 33 Rust 1.85.0 library tests, stable Clippy,
formatting; 86 unavailable/137 temporary-positive configuration ABI controls; nine
positive browsers including all 454 cases and exact export/signed-zero/privacy/axe;
five maintained unavailable-path browsers; 55 Node tests, Vue types, ESLint,
Prettier and normal production build. Raw receipts and temporary capability overlay
are pinned. No performance, full browser suite or mounted-path acceptance is claimed.

The full workspace exposed two inherited test assumptions: generic C6 `evaluate`
now returns the documented typed preflight display, while `require_native` and
`RuleState` retain their existing messages; a Source test hardcoded the old 87-card
catalog. Only the precise obsolete assertion and exact maintained-ID set comparison
were corrected. Source six native-positive checks remain intact. Both original
failures are retained compressed. No runtime change was made for those tests.

`source-manifest.json` and `framing-source-manifest.json` preserve the successive
source freezes. The final artifact manifest binds their operative composition plus
these two test-only corrections. Old reports remain unchanged/stale pending Root's
combined admission. No PR, publication or deployment occurs in this worktree.
