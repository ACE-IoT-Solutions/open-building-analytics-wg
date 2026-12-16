# Complete current Rust output: reviewed local acceptance

The worker now keeps the complete freshly evaluated current output in Rust.
Every native row is evaluated before the first bounded view or its index guard.
Initial and later pages borrow original output fields; full JSON export is
serialized on demand and remains byte-identical to existing raw APIs. Tokens,
negative-zero/MAX_SAFE_INTEGER page metadata, refusal priority and current-result
lifecycle are preserved. Read-only window/token errors retain the valid result;
evaluation failures, invalidate and Clear discard it. There is no partial native
evaluation, old-answer reuse, field removal or changed scientific formula.
Bounded clock arithmetic and owned UTF-8 encoding storage are separately tested.

Independent peer review of source c6575c2b and actual HTTP-served production WASM
e41dc123 passed all 270 frozen controls, exact exports, window concatenation,
Unicode/ownership and lifecycle checks. Both rules' complete 2000- and 100000-row
native results match byte-for-byte; every original field remains reachable.
Author checks include 36 Rust tests, 84 web tests, 17 browser functionals,
1005 canonical vectors, 112 exact definitions, full capacity, types, lint,
production build, source lengths and links. All seven conformance reports are
current with zero failures; Rust and Python each pass 2880 cases. Strict Rust1.85
Clippy retains only the two inherited warning classes; scoped class allowances
pass without source suppression.

After explicit Root quiet authorization and independent clearance, the FIRST
owner-candidate campaign passed all three unchanged original tests: RESET/TRIM
worker p95 2.8/2.6 ms against 5 ms; full 200-row by nine-cell DOM p95 8.6 ms
against 16.7 ms; complete 100000-row export with last row reachable and zero
outbound requests. Every raw sample is retained: five worker warmups then 25
samples per rule, and all 20 UI samples. There were no retries, exclusions or
changed endpoints. All 44605 frozen source/package/build/report hashes match
afterward. Hardware was Mac16,8, 14 logical CPUs, 48 GiB, default macOS scheduling
without CPU pinning. Unrelated system/user activity was untouched.

This is local acceptance, not hosted acceptance. Three earlier hosted failures
remain failures: run49704465481 RESET/DOM p95 10.4/42.6 ms; run49708294579
RESET/TRIM/DOM 6.5/6.3/19.3 ms; run49712374285 6.2/6.1/21.3 ms. Their original
logs and available raw samples are retained. A fresh changed-source CI run is
required before merge. No registry publication or public deployment is claimed.

Current extracted Rust1.85 core-package tests and external consumer pass 2880
full cases, 112 exact cards, 70 RESET/TRIM literals, typed guards and tamper
checks. All 157 packaged source members match current source. A separately
extracted WASM crate built against that extracted core passes 355 economizer,
42 parameter, 54 priority/112-card checks plus the new 270-view/export/Unicode
suite. Minimum-version package WASM1f311b5a is distinct from production e41;
receipt hashes retain that distinction. Binary artifacts remain at the recorded
local proof paths; the archive contains receipts, raw outputs and build logs.

The data archive includes the complete first campaign/config/freeze, independent
review/checks, author diagnostics and package evidence. First harness failures
are retained: an uncaptured expected unknown-rule refusal in an ad hoc script,
a relative-URL assumption in the independent HTTP harness, and a missing parent
for the package receipt copy after native checks had already completed. Fixes
changed only harness handling. No licensed guideline PDF is included. These
rules are educational reference screening logic, not commissioned controls.
