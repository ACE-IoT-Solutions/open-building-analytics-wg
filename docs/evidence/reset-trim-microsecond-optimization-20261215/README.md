# Exact integer hot paths: failure and acceptance evidence

Both hosted failures remain failures. Run 49704465481 measured RESET worker
p95 10.4 ms and DOM p95 42.6 ms. Run 49708294579 measured RESET/TRIM worker
p95 6.5/6.3 ms and DOM p95 19.3 ms. Original budgets were 5 ms and 16.7 ms.
The second run passed 240 other browser checks, including full 100000-row
capacity/export and zero outbound requests. Logs and raw samples are retained.

A native Rust CPU diagnostic identified repeated BigInt decimal rendering and
comparison powers as substantial kernel costs. It is not a hosted WASM profile
or acceptance result. The isolated integer renderer preserves exactly six decimal
places using unsigned magnitude, including i128::MIN. The separate comparison
change cancels a common strictly positive decimal factor; signs, scales and
integer inequality are preserved. There is no float conversion or result cache.
1037 render cases compare original Values and exact lexemes; 819 comparisons
check the original integer expression across signs, huge units, scale boundaries
and i128 extremes. All 34 RESET/TRIM Rust tests pass, including 70 full literals.

Twelve-second diagnostic native means were approximately 2.067 ms before,
1.768 ms after rendering, and 1.768 ms after both changes. Baseline sampling and
concurrent matrix work limit causal inference; no extra measured gain is claimed
for cancellation. These diagnostics did not change acceptance budgets or samples.

Independent review of source b705205e and actual standard shipping WASM 7325774b
passed exact mathematical review, 270 transport cases across APIs, UTF-8 and
ownership/availability controls, and 1005 canonical vectors. Author browser
functionals passed all 16 checks, including every full native field and lifecycle.
Current actual Rust 1.85 package extraction passed 2880 full cases, 112 exact
cards, 70 RESET/TRIM literals, typed guards and artifact tamper checks. Every
packaged src file matches current source; the crate hash is in the receipt.
All seven conformance reports match current inputs and have zero failures.

After independent clearance and explicit Root quiet authorization, the FIRST
new-artifact local campaign passed all three original tests: worker p95 3.8/3.7
ms, DOM p95 8.7 ms, full 100000-row export with last row reachable and zero
outbound requests. All 25 worker samples per rule and 20 DOM samples remain,
without retries or outlier removal. 44596 source/report/package/build hashes
matched before and after. Mac16,8 had 14 logical CPUs and 48 GiB RAM; scheduling
was the macOS default without affinity pinning.

Read-only custody verification followed the HTTP HTML, main bundle, worker and
served WASM to the actual 7325774b bytes. New timing file hashes, timestamps and
raw arrays differ from the prior artifact's campaign, despite coincident rounded
p95 values. Both arrays are retained. No acceptance rerun occurred. The local
result does not establish hosted acceptance; fresh hosted CI remains pending.

The archive includes both hosted failures, diagnostic sources and logs, frozen
inventories, raw samples, HTTP custody, independent review and current installed
package proof. These are educational reference screening rules, not commissioned
controls. Earlier package and artifact receipts retain their historical scopes.
