# RESET/TRIM Python native production port

This is a native production API port awaiting separate source-card review and
capability admission. The base commit `59a1723b6695a0e624a785bd3e0caf503ea39dc4`
has generated RESET/TRIM drafts, but no canonical cards. No card, catalog,
capability, registry or profile-admission claim changes in this work.
These rules are educational reference screening logic, not commissioned controls.

The frozen independent Python candidate is commit
`ea234ff9fa429064bcc951e49abbb0df3ab39128` at
`/tmp/oba-reset-trim-python-blind-20261215`; its FREEZE.json SHA256 is
`d513fd634605d5a9648cd0978fec419bcb22ae3b8fd8cce8e0a7e6a2840f04ff`.
All five scientific/admission/transport modules were copied byte for byte.
`_generated/source-parity.json` records every frozen/private/production hash.
No import, arithmetic, guard, clock, fold, scale or error-path change was needed.
The JSONL entry module is also preserved byte for byte; its package-relative
import now resolves the availability-gated production API.

The source authority is the execution packet inventory SHA256
`5d19a667dd6f2d7c489f473282f735c944ee7497ddf55e9586f9031b034048a8`,
OpenFDD commit `e75c9d7be19bb030a7c84059e1121e35b52fe198`, and PostgreSQL
commit `702b3dc86d35bcc08c8e23cffa3c4d9fe9d32c85`. Source clarification overlays
cover trace numbers, PostgreSQL copyright, execution citation filenames, and
post-freeze key-set shape paths. The latter is SHAPE-PATHS.md SHA256
`994cfbff16fd999789967c6f69c91b73170f70faec25584dec74164f8700d367`.
Python already used containing-object paths, so this needs no scientific patch.
OpenFDD MIT and PostgreSQL copyright terms are retained beside the ported modules.
Package SPDX metadata now reads `MIT AND CC-BY-4.0 AND PostgreSQL`, with both
upstream notices explicitly listed as distribution license files. Package NOTICE
records exact commits, PostgreSQL COPYRIGHT blob/hash, source packet inventory,
and the source-derived primitive scope. Existing codecs already cite PostgreSQL
behavioral witnesses but shipped no PostgreSQL COPYRIGHT file. This change adds
and declares the newly shipped terms without relabeling PostgreSQL source MIT.
Original package metadata and NOTICE preimages are preserved under
`_generated/package-preimage`. The first 2,737/2,737 conformance pass is retained
as `first-conformance.json`; the final report is recut after the metadata change.

## API and availability

`from open_building_analytics import evaluate_reset_trim, ResetTrimError` exposes
one exact request argument. It returns `timeline` and `source_summary`, or raises
`ResetTrimError` with `code`, `path`, and optional `sqlstate`. The dedicated
`open_building_analytics.reset_trim.evaluate_request` returns the corresponding
complete JSON envelope. Run JSONL via
`python -m open_building_analytics.reset_trim`.

Exact request shape, profile ID and source rule ID select the boundary. The
availability gate then requires an implemented/verified Python capability from
`openfdd.reset-1` or `openfdd.trim-1`, and matching canonical ID/family. Missing
cards and unavailable capabilities return `not_implemented` at `/rule_id`.
Availability precedes poll, parameters, history or source execution. The fixed
profile and source ID checks remain immutable in native admission. Metadata
roles, steps and pipeline admission remain Root's separate source review; this
port deliberately invents no pipeline contract. Generic `run` refuses these
batch IDs after its existing capability gate and before reading observations.

## Frozen evidence and regression checks

`packages/python/tests/reset_trim/_generated/fixtures` preserves original bytes from the
70-case replay and the independent peer's 160 native API and 14 JSONL controls.
The original expectation freeze files and replay index are included. The first
70 replay input freeze SHA256 is
`110fbb8e70163f4b39b3992bcdb64e7220029c1c717b5d6906c2dbc92e062ba0`.
No expected result was calculated from this production implementation.
`_generated/fixture-hashes.json` pins these copies. The test suite additionally
checks 12 native nonfinite/huge-value controls, repeated calls, caller immutability,
builtin JSON scalars, availability ordering, typed exceptions, generic-run refusal
and the four post-freeze shape paths.

Success replay uses an explicitly controlled metadata fixture. It is not proof
that canonical cards are installed or admitted. Exact observed responses and
zero-failure comparisons for 70 hand, 160 API and 14 transport controls are retained
under `_generated`; reproduce using:

```
uv run python docs/evidence/reset-trim-python-production/replay.py
uv run pytest packages/python/tests/reset_trim -q
uv run ruff check packages/python
uv run ruff format --check packages/python
uv run python scripts/check_types.py
uv run pytest packages/python/tests -q
uv run python -m open_building_analytics.conformance --rules '*' --out docs/evidence/reset-trim-python-production/_generated/conformance.json
uv run python scripts/check_file_length.py
uv build --package open-building-analytics --out-dir /tmp/oba-reset-trim-python-production-distributions-20261215
uv run python docs/evidence/reset-trim-python-production/check_distributions.py
```

The first collection log preserves a test-harness error: pytest reserves the
parameter name `request`. The second run preserves three harness errors where
expected source-execution envelopes were compared through the raising API.
Tests now assert both the envelope and typed exception. The later
`first-custody-tests.txt` preserves a custody-test correction: the replay freeze's
membership hash is not its case-index file hash. The custody assertion now
pins the byte-identical original case-index file directly. No frozen expectation
or scientific source changed. `first-types.txt` shows why bare project-mode
pyrefly is insufficient for editable source roots; explicit `scripts/check_types.py`
is the effective check. Logs are preserved without removing the first failures.

Conformance is the existing admitted repository suite only. RESET/TRIM's 70-case
replay remains separately named evidence pending Root's capability admission.
Wheel and source-distribution builds pass. `package-license-proof.json` records
both artifact hashes and confirms the combined SPDX expression and byte-exact
LICENSE, NOTICE, OpenFDD MIT and PostgreSQL COPYRIGHT files in both artifacts.
This is distribution license/content proof. Installed capability/admission proof
and final rule-card metadata qualification remain pending. No pandas, SQL runtime,
WASM, cross-language wrapper or other-family scientific implementation is called by the native RESET/TRIM modules.


The full Python regression run passed 5,708 tests, with five existing skips:
four optional PG17.12 differential checks initially lacked an explicit oracle
DSN, and one preserved legacy stuck-damper test lacks its required variation
data. The four actual optional node IDs were then discovered with pytest
collection and retained in `pg-collected-nodeids.txt`; all four pass using the
authorized local PG17.12 service, as recorded in `pg-focused-closure.txt`. The
fixture uses read-only sessions and creates no database. The original five-skip
full-suite log remains intact. Only the preserved legacy skip remains open. The
final focused production suite passes 260 tests, including three additional
boundary/custody assertions added after full-suite collection. Ruff and format
checks pass, explicit pyrefly reports zero errors (11 preexisting ignored checks),
and all authored files satisfy the 500-line limit. Final conformance is recorded
in `_generated/conformance.json` and its complete command log.

The optional closure command sets both `OBA_POSTGRES_DSN` and
`OBA_CODEC_POSTGRES_DSN` to the authorized local PG17.12 DSN, then executes only
the four collected node IDs with `python -m pytest -q -rs`. It performs primitive
codec checks; no RESET/TRIM SQL template is executed and no new RESET/TRIM
expected output is produced.


An evidence-location closure archives the two raw pytest logs that contain
terminal whitespace as deterministic gzip (`mtime=0`, no embedded filename).
`_generated/receipt-location-overlay.json` maps each original path and raw SHA256
to its archive path and SHA256. Decompression is verified byte for byte against
commit `288d8afa9e9fa5d6ba9bf0009d9d5089a98c5c77`. Historical receipt names above
refer to those original locations through this overlay. No receipt was trimmed
or reexecuted, and no scientific source changed. The temporary whitespace rule
has been removed; `.gitattributes` matches the branch base exactly.

Closure validation passes: `git diff 59a1723b6695a0e624a785bd3e0caf503ea39dc4 --check`,
`uv run python scripts/check_file_length.py`, and
`uv run python scripts/check_links.py`. Complete check output is retained as the
three `_generated/location-closure-*.txt` receipts. No Python source or tests
changed in this closure.
