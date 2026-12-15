# Raw capture location correction

The first cards CI job rejected the generated 9,434-line actual native replay capture because it was outside `_generated`. Its complete log is preserved in [_generated/ci-first/cards-job-152794973461.log](_generated/ci-first/cards-job-152794973461.log).

The capture moved byte-for-byte from `final-functional/actual355.json` to [_generated/final-functional/actual355.json](_generated/final-functional/actual355.json). Its SHA256 remains `c51390b2e6f7c9613db26953d95e19255ae5088f14eb4f6c450ce9c5e51513f3`. The [original manifest](manifest.json) remains byte-exact, recording the original commit's paths. The separate [location overlay](capture-location-overlay.json) maps that original path to the current one and records the CI failure. Every original receipt hash was verified using this mapping; no capture was regenerated or trimmed.

The first web CI job succeeded: 211 full-browser tests plus one mounted test passed. Its [complete log](_generated/ci-first/web-job-152795183394.log), [job snapshot](_generated/ci-first/jobs-snapshot.json), and [artifact metadata](_generated/ci-first/artifacts-snapshot.json) are preserved. No manual unchanged timing retry ran. The cards placement failure is independent of that successful browser result.

The actual global file-length and Markdown-link checks pass; their outputs are under `_generated/ci-first`. Both staged and unstaged whitespace diff checks pass. This correction changes only generated-evidence placement and appends provenance. Production files, tests, budgets, scientific records, the original manifest, and original receipts remain unchanged.
