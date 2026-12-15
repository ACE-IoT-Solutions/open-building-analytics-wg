# Exact-source Linux acceptance

PR40 at `ba95c1b7` passed all 13 checks, including both supported R versions, the combined conformance gate, Modelica and Fantom. Linux Chromium passed all 149 browser tests and the mounted-path check. All 28 APAR workers met the unchanged 5 ms p95 budget; the maximum was 4.3 ms. The complete seven-report artifact is retained with the original browser artifact and web log.

The implementation was squash-merged as `5b651910`. The earlier pending receipts remain historical checkpoints. This acceptance closes their CI requirement. Public native acceptance is separate and remains pending.
