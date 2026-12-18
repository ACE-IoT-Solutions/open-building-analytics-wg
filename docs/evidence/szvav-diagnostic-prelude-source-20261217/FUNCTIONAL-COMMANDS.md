# Existing frozen functional fixture environment and proposed commands

Source-only preparation: commands below have NOT been run for the diagnostic artifact.
No generator or upstream oracle invocation is needed. Prefer the already-prepared CURRENT final
portal fixtures, whose path is preserved in
`/tmp/oba-joint-final-web-first-20261217/fixture-path.txt`:

```
/var/folders/pw/ms0yjfhd5ns58xt3d9fk_67r0000gn/T/oba-szvav-browser-inputs-23flaipb
```

That existing directory contains inputs253.json, diagnostics.json, large-native.json and
large-hand/ with all36 frozen hand requests/expectations. Its playwright-environment.json names
the exact existing files. The first portal proof retains the usedCLI and its SHA
b4452e657a4073d509d1f78700703676d7c50d83d5cddcea42591f51f30dcfcb.
`nativeRaw` is a regression byte witness; original expected remains independent authority.
Do NOT rerun browser_inputs.py or browser_support.prepare just to reconstruct these fixtures.
Pin their source/membership/raw bytes against the retained final-portal proof before execution.

After parent source review/functional GO, set ROOT to the explicitly composed Root checkout,
PKG to the recursively copied unchanged current production package, OUT to a new exclusive
non-timing evidence root, and SZVAV_BASE_URL to the newly built diagnostic artifact's private
readonly HTTP server. Verify production/pkg/actualHTTP WASM equality before any native call.
The currently proposed fixture paths are literal; if moved, restore exact archived bytes with a
path/hash ledger, never regenerate or silently select another epoch.

```sh
export SZVAV_INPUTS=/var/folders/pw/ms0yjfhd5ns58xt3d9fk_67r0000gn/T/oba-szvav-browser-inputs-23flaipb/inputs253.json
export SZVAV_DIAGNOSTICS=/var/folders/pw/ms0yjfhd5ns58xt3d9fk_67r0000gn/T/oba-szvav-browser-inputs-23flaipb/diagnostics.json
export SZVAV_LARGE_INPUTS=/var/folders/pw/ms0yjfhd5ns58xt3d9fk_67r0000gn/T/oba-szvav-browser-inputs-23flaipb/large-hand
export SZVAV_LARGE_NATIVE=/var/folders/pw/ms0yjfhd5ns58xt3d9fk_67r0000gn/T/oba-szvav-browser-inputs-23flaipb/large-native.json
```

Direct current-production pkg proof (actual native execution, only AFTER GO):

```sh
node "$ROOT/scripts/szvav_wasm/consumer.mjs" "$PKG" "$SZVAV_INPUTS" "$OUT/direct253.json" positive
node "$ROOT/scripts/szvav_wasm/diagnostic_consumer.mjs" "$PKG" "$SZVAV_DIAGNOSTICS" "$OUT/direct-diagnostics.json"
node --expose-gc "$ROOT/scripts/szvav_wasm/large.mjs" "$PKG" /tmp/oba-szvav-installed-sdk-independent-review-20261216/portable/large36 "$OUT/direct36"
```

The direct36 script requires the installed proof's receipt.json and
compressed-body-custody.json and checks every compressed member before calls. It compares every
full independent envelope and installed original raw response, initial snapshot, full row/segment
windows and export. The current generic fixture large-hand serves browser expectations; it lacks
that installed compressed-custody ledger and is NOT a drop-in direct36 input.

From ROOT/web, actual browser output/owner/lifecycle proof, each config workers1/retries0:

```sh
node_modules/.bin/playwright test -c playwright.unitary-szvav-native.config.ts
node_modules/.bin/playwright test -c playwright.unitary-szvav-diagnostics.config.ts
node_modules/.bin/playwright test -c playwright.unitary-szvav-rpc.config.ts
node_modules/.bin/playwright test -c playwright.unitary-szvav-large.config.ts
node_modules/.bin/playwright test -c playwright.unitary-szvav-capacity-ui.config.ts
node_modules/.bin/playwright test -c playwright.unitary-szvav-assets.config.ts
```

Capture distinct logs/reporters/output directories per command. No630spec, CPU profile or elapsed
budget acceptance is part of these commands. The old raw request/numeric diagnostic supplements
are separate from253science. Existing scripts have historical witness labels in receipts; new
command/source/package provenance must explicitly identify the actual current artifact and not
claim the old0381/source epoch was rerun.

## Exact all-window recorder bound

Saved-only inspection of ALL36 independent expected arrays is recorded in
_generated/functional-capacity.json. Maximum is fc06-real-test-cuts100k:
100000observations,100001segments,501segment+500observation windows=1001windowRPCs.
Each successful window requires11events (handler-entry plus five paired stages), not9.
One evaluate+allwindows+export+clear+startup requires11053worker events and3012main events.
The first offline arithmetic ledger used9/window and is retained separately; correction follows
required-stages.ts, no expected/native data or observation changed.

Choice for current functional qualification: retain diagnostic default4096 unchanged and run
existing full-output/all-window suites with overflow explicitly UNQUALIFIED for prefix/capture
credit. Full scientific/byte/window assertions remain active. Separately prove complete prefix
on the unchanged bounded630endpoint (only after later quiet GO). Thus no functional capacity
source/config change is needed. If parent wants complete prefix for each all-window36 test too,
a distinct explicitly selected functional-only16384-worker-event configuration covers11053
with bounded headroom; derive per-command error additions and main call limits before its
separate source diff/review. Do not apply that larger value to the sealed630default or trim
windows to avoid overflow. Direct36 does not use the diagnostic JS recorder.

## Review correction: reused worker asset identity

The existing preview client reused the complete UI worker URL, including its diagnostic UUID;
new worker construction would refuse that stale identity. The shared test-only
freshSZVAVWorkerAssetUrl now removes only the exact decoded diagnostic query key before both
transpiled Engine and raw-RPC reuse. It preserves the actual asset/path, every unrelated query
component's raw spelling/order and fragment; ordinary URLs return byte-for-byte unchanged.
The new constructor assigns a fresh UUID. The diagnostic transport uses the same helper.
Seven URL controls (ordinary, encoded/repeated key, unrelated/malformed key, escape/space bytes,
fragment) plus existing metadata checks give50synthetic PASS; strict types/ESLint PASS. No
actual Worker/browser/native/build calls occurred. Root helper beforeimage hash is recorded.

Unchanged direct-WASM replay adds no instrumented-JS coverage: its exact current production
WASM hash and already-qualified direct253/36 proof can instead be reused with explicit custody.
Actual instrumented worker253/36/allwindows/fullraw/RPC/ownership/UI assertions remain required;
that reuse does not waive or rename them. No timing campaign is implied.
