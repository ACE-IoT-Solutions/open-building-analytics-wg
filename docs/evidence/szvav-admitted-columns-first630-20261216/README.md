# First admitted-column campaign: budget failure retained

The single authorized run completed all 630 samples across 14 rules, with zero
scientific proof errors. RUN exited 1 for budget failures; POST exited 0 with all
101,665 frozen inventory entries unchanged and identical HTTP assets. Twelve
worker groups and thirteen UI groups passed; eleven rules passed both budgets.

The failures use the exact original nearest-rank statistics, without rounding:

- fc02 UI p95 is 23.899999856948853ms (worker 4 ms passes).
- fc03 worker p95 is exactly 5 ms; strict `<5` fails (UI 15.5 ms passes).
- fc06 worker p95 is exactly 5 ms; strict `<5` fails (UI 15.900000095367432 ms passes).

All raw/cold samples and maxima remain in the archive. UI 20 cold-first then a fresh
boot-ready worker 25, original endpoints, zero warmups, unchanged 5/16.7 ms limits and
exact frozen c5 input order were retained. No retry, calibration, subset, source edit
or performance acceptance occurred. This is the only timing attempt for 961b.

The saved-only audit independently recomputed every statistic from raw samples,
checked 45 RPC/request hashes and snapshots per rule, exact global attempt IDs 1..45,
all c5 compressed/raw hashes, 28 complete hand envelopes with binary64/signed-zero
checks and exact original f8 export bytes. It rehashed the entire frozen inventory
and fetched actual HTTP bytes. It did not rerun kernels, browsers or timings.
Root independently recomputed the statistics and custody too. Its verifier initially
expected worker-local IDs; the corrected expectation is21..45 after UI 1..20. That
review setup correction is retained verbatim, not presented as a candidate rerun.

Shipping build source is 3138eafb35fab732c962a0de718c593e8d8c831b. Evidence/frozen source
is ee85dd58359d2d72ece6a9eb87eef88985e99954; actual HTTP4354 WASM is
961b17e37d67cd2ec22381d446011fb50a452846c9b395597319610734aedc51.
Root's GO preserves the actual residual system/user load observations. No user VM,
service or app was stopped. Comparisons to earlier campaigns concern different
artifacts and times and cannot isolate a causal effect or justify acceptance.

`_generated/first-attempt.tar.gz` was created exactly once: 4,774,037 bytes, 120 members
including its embedded manifest, SHA256
`616bb2aa5e7a4100dba0b1b5959b4bf8739349343774926aed81c462ad41a3f6`.
Every member was reread with exact paths, sizes and hashes. It retains the complete
original attempt, all 28 full exports/requests, cold/raw sample ledgers, RootGO,
freeze/run/post logs, phase exits, Rootreview and offline audit. Machine-written
inventories are preserved under `_generated`; authored source/prose keep the normal
500-line cap. Originals remain untouched externally.

All five failed campaigns remain separate and immutable: f8, typed owner, input map,
shared scratch/capture and admitted columns. No unchanged961b rerun or new profiling
is authorized. Future source-only hypotheses need separate review. These rules are
educational screening logic, not commissioned controls.
