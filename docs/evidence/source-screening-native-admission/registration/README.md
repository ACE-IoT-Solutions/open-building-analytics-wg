# Native six-screen admission

This batch adds Python and Rust implementations of the separately named fixed profile
`openfdd-ahu-screening-postgres-16b34032-v1`. The six cards remain draft; implementation
conformance and independent source/content review have separate scopes. SQL, R, Axon and
CDL remain unavailable for these six conditions. Canonical 0.2 and 15-rule Source profile 0.3 behavior,
APAR, VPACC and unitary definitions are preserved.

The public Python keyword is `screening_binding`, distinct from `apar_binding`. The exact
Python module API and Rust `screening_profile::evaluate_exact` retain the approved original
UTC-microsecond domain. Standard plotting adapters evaluate native configuration/input/math
first, then refuse `unsupported_clock` at `/timeline/timestamps` if absolute binary64 plotting
cannot preserve the original points. The exact one-rule CLI does not impose that plotting
restriction. No empty or partial timeline is fabricated for a nonempty evaluated input.

Parameters precede binding validation, which precedes input/clock validation; unavailable
capabilities precede all caller data. Binding maps use canonical role names, explicit equipment
identity and qualified proof provenance. Omitted optional mappings remain null even when extra
columns exist. Native five-field comparison preserves exact Boolean/null/string types,
member sets and binary64 common seconds. Source summaries retain their nullable exact decimal
strings and original three- or four-member shapes. No Source execution trace is invented.

## Independent checkpoints

Original candidate freezes, narrow configuration/pointer overlays and source/oracle custody
remain unchanged in their original isolated trees. Root independently reviewed the API core
(`48aa08`) and CSV/interface (`d5a82f`) after candidate/source peers cleared the mathematical
implementations. Their exact receipts are in the sibling `independent-peers` directory.
The original 6e12 API freeze and 71f740 strict-comparison overlay remain historical; final
composition additionally adopts the merged F7 crate-local metadata provider and prepared APAR
implementation from the reviewed parent base.

The original NIM WASM hash `5f5b` was independently verified and exercised before its local output
path was reused. Its binary bytes were not archived before overwrite; that explicit limitation
is retained in `artifact-custody.json`, without pretending a rebuild is the original. Eleven of
twelve original artifact pins still match. The positive-core and current registered packages
now have separate, unreused archives under `/tmp/oba-screening-api-artifacts-archive-20261215`.
Current product guarantees are additionally checked by 44 actual unavailable-export controls
across the remaining 22 known unavailable IDs, with zero poisoned callback touches.

## Local acceptance

- Full backend collection: 7,750 passed, one existing legacy stuck-damper fixture skipped.
  Explicit PostgreSQL/codec DSNs and the current Axon repository root were supplied.
- Rust workspace: 115 passed, automatically summed from every successful suite. MSRV 1.85,
  all-target Clippy with denied warnings, formatting and WASM compilation pass.
- All seven fresh normal reports pass: Python/Rust 1,928 each; PostgreSQL/R/Axon 1,418 each;
  DuckDB/CDL 1,005 each. Matrix 87 has 239 verified cells, 240 not implemented and 43 not expressible.
- Current actual WASM: 183 source cases/refusals and 65 admission controls pass; all 44 current
  unavailable-export priority controls pass. No JavaScript fault evaluation was introduced.
- Both pinned R 4.6.2 and 4.5.3 wrappers finish `Status: OK` and 1,418 cases. Their 1,865,195-byte
  full native captures have the identical SHA-256 2190a88ed85983a720cb8a6357a8e161fea31c5ca21b2a9ffcc2450e9b544cb7.
- A fresh noneditable wheel built through an sdist passes 1,928 cases through two loaders,
  full-output bit exact, plus 22 unavailable IDs with six foreign-keyword variants each.
  The final sdist's wheel is byte-identical to the tested `90869c` artifact.
- An extracted standalone Rust crate, outside the checkout, passes four public Source6 tests
  including all 179 successful fields, four arithmetic refusals and plotting/configuration
  controls on Rust 1.85. It reads the crate-local 87-card bundle and included bindings.
- All 50 Node tests, card/schema validation, type checks, lint, formatting and source length
  checks pass. Every original input/case/expected file remains byte-exact.

The first complete browser run passed 153 of 162 checks: all actual native evaluation,
original worker/chart latency budgets, APAR 351 outcomes, original Source 413 outcomes,
100,000-row capacity workloads and the new Source6 CSV/interactive checks passed. Nine old
metadata-only tests still expected Source6 to be unavailable. Updating those assumptions exposed
one real light-mode syntax-token contrast defect; the preserved axe receipt identifies it.
A narrow SCSS override uses the existing accessible light theme orange without modifying any
source/code asset. The final affected 13-test run passes, including all nine former failures,
Source6 CSV/export/privacy, all six authored examples and mobile light/dark accessibility.
The mounted-base test separately passes. This is explicitly a complete first run plus scoped
corrections, not a claim that one final unchanged whole-suite invocation was uniformly green.
The color-only followup does not claim a new performance run.

The first whole backend invocation also retained obsolete golden-helper/catalog assumptions
and omitted optional PostgreSQL environment variables. Its raw failures/skips are preserved;
the corrected complete run above supplies the current acceptance. No production fault math
was changed to correct those test adapters.

## Reproduction and limits

Use the standard Makefile/conformance commands. The maintained `make web` gate additionally
runs `web/tests/source-screening-unavailable-proof.mjs` against its newly compiled asset.
Full browser/mounted runs used owned ports 54343/54344, with otherwise unchanged tests and
budgets; the temporary mounted server changed only its listening port. Raw outputs are under
`_generated`, outside Playwright cleanup. Owned R wrappers used only their new capped `oba-r-*`
resources. No unrelated resources, frozen sibling trees, expectations or external publishers
were modified.

Registration changes only the six cards' revisions and Python/Rust implementation entries.
A separate six-note overlay retains every original paragraph verbatim under an explicit
historical heading and adds current availability prose. `rule-preservation.json` and its
ledger account for all 8,299 baseline rule files. Original pre-native/source freezes remain
unchanged. The accidentally tracked absolute dependency symlink is removed; dependencies now
live in an owned ignored directory installed by `npm ci`.

These are local source, package and functional acceptance results. Publication, current Linux
whole-suite acceptance and public-site acceptance remain Root's separate gates. In particular,
this batch makes no claim to close Root's pending APAR deployment-performance investigation.
