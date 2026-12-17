# OA aggregate browser functional qualification

The actual production build at source `f95a754c` used the immutable
`81709ceab5aad0693de8b9113735236ca583bf66e6d0bbe44eda58cb027004fe`
WASM package. Types, content generation, boundary checks and Vite passed.
The [producer receipt](_generated/frontend-receipt.json) records the isolated source copy,
HTTP4362 assets and preserved first attempts. Primary package/dist files and
existing servers were untouched. All nine original conformance reports were
preserved; their stale cells correctly remain failing.

The first full frontend run passed 112 tests and failed two existing assertions
that required verified evidence even after the corpus changed. The test-only
repair checks truthful catalog-status propagation and explicitly distinguishes
verified from stale/failing evidence. It retains all 17 draft AIRCx cards,
language declarations, source limitations and damper coverage gaps. The corrected
full frontend run passed 115 tests; lint and formatting also passed.

Five actual browser checks passed after two separately preserved harness fixes:
an ambiguous select-label locator and an observer that counted an unrelated AHU
worker. The application, WASM, dist, original inputs and expected bodies did not
change between attempts. A separately executed sixth check clicked the healthy
case/request/expected download links and verified all three original bodies.
Its initial empty-test grep setup is retained. The original five were not replayed
to count the new download check.

The [Root saved-output review](_generated/root-worker-review.json) independently compares
all 212 worker responses and 212 owned exports: 101 original aggregate cases plus
five public NUL controls, each through byte and string ingress. Complete bodies
match the frozen expectations and direct SDK responses; requests and native
responses export verbatim. Clear and RPC errors invalidate retained tokens.
UI evidence covers preflight before index access, edit/clear, unmount, explicit
recovery after an injected host error, malformed UTF8, raw NUL and lone UTF16.
The injected error tests lifecycle mechanics, not scientific behavior.

Root independently checked all 185 receipt-member hashes, the separate three
clicked downloads, and four live main/worker/WASM/index asset hashes against
their unchanged before/after pins. A further [HTTP review](_generated/root-http-originals-review.json)
compares every one of the 303 published case/request/expected resources against
the original source bytes and verifies all 101 index identities and URLs.

The browser scope is desktop, with zero axe violations in the OA workspace and
a file-input-to-textarea Tab check. It does not establish mobile/theme, complete
keyboard, 200% zoom, screen-reader, performance or final broader-source acceptance.
The subsequent physical-negative lane completed twelve real negative packages,
each with 212 unavailable responses and sixteen native guards, plus two actual
build refusals. Root checked all 2,544 complete negative bodies, 192 native guard
bodies, exact metadata mutations and both build-failure causes.

Existing SZVAV compatibility passed 277 raw comparisons, 258 snapshots and 1,533
pages plus invalid reads. That driver retained an aggregate comparison receipt;
it did **not** retain 277 new individual response bodies. Frozen original inputs
remain retained, as the [storage supplement](_generated/sz277-storage-scope-supplement.json)
explains. A separate large-history lane retained all 36 new compressed bodies,
which Root compared against the original CLI output and hand expectations.
No new performance campaign was run.

The [portable review](_generated/root-portable-review.json) records Root's full
independent reread of 47,277 payload members, 641,952,697 uncompressed bytes,
inside the external 202,533,938-byte archive. Its SHA-256 is
`914041701cc4a47482ac2ddd36d986097d0a7d9f0e138e74ef1600225dcc1f7a`;
the compressed member ledger and archive receipt are retained here. The archive
remains at `/tmp/oba-oa1-browser-portable-proof-20261216/proof.tar.gz`.
The retained working proof is `/tmp/oba-oa1-browser-first-qualification-20261216`.
Two exclusively owned Cargo targets were reclaimed after ownership, process,
evidence and archived-binary checks, freeing 428,428,869 file bytes. Shared
caches and source/package/dist/proof files were preserved. No deployment or publication
is claimed. Aggregate-only Level 1 remains separate from global capabilities.

The checked-in `web/playwright.minimum-oa-first.config.ts` runs the six checks
against an isolated server on 4362. Run it from `web/` with `OA_BROWSER_PROOF`
set to a fresh absolute output directory and the qualified built site already
served there. Fixtures hash original membership, requests, cases and expected
bodies before execution. No JavaScript implementation generates scientific
expectations. These are educational screening references requiring independent
commissioning and field validation.
