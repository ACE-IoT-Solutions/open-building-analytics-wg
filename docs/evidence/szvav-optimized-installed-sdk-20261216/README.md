# Optimized SZVAV installed SDK verification — 2026-12-16

Actual source: `0381e98afec72362f100ed7eff01268275e19f75`.
Reusable consumer/preparation source: `7362245c9a8cc2d0f8b9f42ea1016e0325468370`.
This is a fresh installed-artifact correctness receipt, not a timing or browser receipt.
Global SZVAV and FCU capabilities remain `not_implemented`; only the explicit SZVAV
profile is available in the positive fixture. No global admission follows from these checks.
The existing 363 legacy and 155 shared-policy obligations are unchanged.

## Results

- Positive: all 253 frozen requests and complete expected envelopes passed
  installed Python API and JSONL, and extracted Rust core and installed CLI. Direct
  APIs receive original literal text; JSONL uses quote-aware whitespace compaction
  that preserves all string contents and numeric lexemes. Python
  was built with Python 3.13 from sdist to wheel, then installed noneditably in a
  private environment. Rust packages were extracted and built with Rust 1.85.
- Unavailable and corrected malformed physical fixtures: all fourteen per-card
  availability/refusal guards passed both installed implementations, including
  poison payload / nonexistent request-file ordering and alias refusal. Negative
  fixtures are guard-only, not scientific-corpus runs. Five FCU global NIM guards
  also passed for every variant.
- Separately, all 18 frozen independent recipes at both 2,000 and 100,000 source
  rows passed complete-envelope comparison through all four installed routes:
  **36 cases, 144 route comparisons**. All native rows and actual control cuts were
  retained, including the 100,001-segment case. These are correctness checks with
  no latency claim. All keys and nonnumeric scalar/container kinds are compared, with JSON numbers
  compared as exact binary64 including signed zero;
  Rust core also echoes the original request and its full native JSON bytes match
  CLI output after removing the CLI newline.
- Core package source membership: 339 exact members. CLI: 24 exact members.
  Installed Python module/card bytes and registry lock identities were checked.
  Local external-consumer lock entries are explicitly distinguished from registry
  dependencies. No older 7b25 package result is carried forward as current.

## First outcomes retained

The first optimized setup ran out of disk while copying a private dependency
cache, before any variant build. Its setup receipt and source-archive digest are
retained. Only its incomplete reproducible dependency cache was removed. After
headroom was restored, a fresh attempt used a new private cache.

The first malformed-fixture campaign failed at fc12: Python dictionary equality
considered condition `12` equal to `12.0`, so the intended malformed card was not
written. The valid runtime correctly returned a request-shape refusal for the
poison payload. This was a fixture-construction defect. Its original card, wheel,
logs and partial receipts remain archived. The helper now compares serialized
JSON kinds; three regression tests pass. A fresh malformed-only physical recut
then passed all fourteen guards, using only the same campaign's dependency cache.
It has new source extraction, build targets, installed environments and artifacts.

Initial lint/type-check outcomes and final successful Ruff, pyrefly and three
helper-regression results are retained. No runtime or expected-output edit was
made to resolve any of these harness failures.

## Portable evidence

- `combined-receipt.json`: source, three final variant results and artifact hashes.
- `_generated/installed-large36-receipt.json`: all large cases and native stdout hashes.
- `receipts.tar.gz`: 659 entries containing build/consumer logs, package artifacts,
  first-failure receipts, final receipts, helper snapshots, and all 36 compressed
  request/expected/Python API/Python JSONL/Rust core/Rust CLI bodies. No full result
  was replaced by a summary. `_generated/archive-manifest.json` hashes every entry; all 659
  were reread and verified after archival.
- `custody.tar.gz`: exact physical cards, used extracted-core consumer and installed
  CLI executables, consumer locks/manifests, and immutable large hand recipes,
  expansion source and pin ledgers. Original hand documents retain their original
  draft/review wording; this receipt does not rewrite their status.
- `_generated/source-artifact-custody.json`: exact source-archive, executable, card, authority
  and archive hashes. Native sources are also contained in the actual sdist/core
  packages. Full git source archives and live isolated installs remain locally
  available at the paths below; reproducible compilation caches are not archived.

The large replay validates every entry in the frozen `freeze.json` and
`source-pins.json`, then uses its pure independent expansion. Expected values never
come from the installed candidate. Requests and expected values are preserved
alongside actual complete bodies. Consumer scripts are under
`scripts/szvav_package/`; all authored modules remain below 500 lines.

Local campaign roots:

- `/tmp/oba-szvav-optimized-installed-proof-attempt2-20261216`
- `/tmp/oba-szvav-optimized-malformed-corrected-20261216`
- `/tmp/oba-szvav-optimized-installed-large-20261216`
- `/tmp/oba-szvav-sdk-runlogs-20261216`
- Initial setup failure: `/tmp/oba-szvav-optimized-installed-proof-20261216`

Every fixture uv operation used a unique explicit environment, and Rust targets
and dependency caches were isolated. Headroom checks precede expensive stages.
WASM/browser compilation, strict performance, global matrix/report promotion,
and other-language implementation admission remain outside this receipt.
