# Current local build recheck

Source base d1a15ac4, in the retained integration checkout. Fresh local Rust/WASM
compilation, Vue type checking, all 237 web tests, ESLint, formatting and production
build passed. The native unavailable-boundary proof and current CLI build passed.
The first full browser run passed 343 of 347, with four stale metadata assumptions.
The four corrected tests all passed on the same built artifact; the mounted-base
check passed separately. This is composite coverage, not one all-green invocation.

The first `make web` stopped at a stale presentation assertion that required every
C6 saved report to say verified. The regenerated catalog correctly reports stale
source/corpus digests as failing. The corrected test checks verified-language
membership against actual catalog evidence and preserves its displayed status;
implementation availability alone cannot verify an old report. One intermediate
test edit referenced an absent catalog field; it failed before the final correction.
Neither saved reports nor scientific expected values were altered.

The built site and regenerated metadata are retained externally at
`/tmp/oba-local-build-current-20261217/local-built-site.tar.gz`, SHA256
`d5d95e3f75f85a5ddf1eedcfec7035569f40e8d2fe7f9df708dedd6d3a254852`.
All 14104 payloads (81874057 bytes) were reread against their size/hash manifest.
The source repository retains its prior generated assets until the separate
current-report refresh; the external artifact records the exact site tested here.
This local build does not establish all-language current conformance or complete
the six workplans.

An early dependent browser chain was stopped before browser execution because
production rebuilding was still active. The final browser command uses the
completed production artifact. No worktrees or branches were deleted during this
check. Cleanup remains 72 removed of 224, with 152 retained; current detailed ownership
and merge audit is `/tmp/oba-integrated-worktree-cleanup-20261216/REPORT.md`.

APAR language filters, economizer evidence rows and language-tab badges now use
the served catalog evidence. Keyboard, accessibility, clipboard byte comparisons
and source/scientific fixtures are unchanged. The browser proof archive retains
the first failures, screenshots, captures and all reference fixture files; its
exact external path is `/tmp/oba-local-build-current-20261217/browser-proof.tar.gz`
and `_generated/browser-archive-receipt.json` pins its digest.
