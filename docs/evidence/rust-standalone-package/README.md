# Standalone Rust package dry run

The core crate now packages its own exact metadata, APAR registry, notices and unit-test
hand controls. The original artifact failed verification because its build script searched
outside the archive for `rules/`. That failure is retained unchanged.

The corrected archive built and ran `cargo test` on Rust 1.85 outside the checkout: 17 unit
tests passed. A separate external consumer matched all 1,769 frozen native cases and all
81 catalog objects. It also checked 22 unavailable definitions before malformed input, two
typed Source parameter refusals, exact Float64 JSON transport, and real modified/missing
registry build refusals. The final consumer uses only the extracted archive and prepared
fixture requests at build/runtime; its full output is preserved as compressed raw evidence.

Repository validation passed 105 Rust workspace tests, Clippy, formatting, MSRV 1.85
all-target checks, the WASM target check and normal 1,769-case Rust conformance. Seven
focused Python controls check stale/missing/additional bundle inputs and runtime provenance;
types report zero errors. No numerical kernel or public evaluation contract changed.

The CLI declares the exact core version. Its ordinary package attempt correctly refused the
not-yet-published dependency; that log remains. A labeled local Cargo patch to the extracted
core then enabled actual package/install verification on Rust 1.85. The installed binary
matched all 81 descriptions, an explicit APAR golden and an early unavailable-rule refusal.
Its developer `conformance` command still requires repository fixture/provenance inputs.

These are dry-run artifacts built with `--allow-dirty`, pinned to the maintained delta and
base commit in the receipt. No registry release, name reservation, browser/performance
acceptance or whole-workplan completion is claimed. Repository integration harnesses are
excluded from the archive; their full frozen corpus is exercised by the external consumer.
The packaged library retains self-contained unit tests with exact source hand controls.
