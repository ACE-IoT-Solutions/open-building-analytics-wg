# Python VPACC production integration receipt

This production overlay starts from private candidate commit
`c34f9d82e3780c99a86354203f11839abf74e4cf`, frozen before any held replay.
Its original `FREEZE.json` SHA256 is
`bc7d4b16889db48c592418def9cfca028458484f0f1f9b0ed4bdac5b38ff1dc3`.
The original private project remains unchanged. Its source-only packet and three
clarifications remain pinned by that manifest.

The independently handwritten `admission.py`, `evaluate.py`, `frames.py` and
`primitives/{clock,errors,finite}.py` move from private `vpacc_candidate/` into
`open_building_analytics/vpacc/`; relative scientific-module imports remain the
same. `evaluate.py` is byte-identical, including all binary64 operation ordering,
errors, warmup, reset, strict threshold, peaks, crossings and held-summary logic.
All three approved primitives and their empty package initializer are verbatim.
`migration-comparison.json` records the individual original/production hashes.

The production-only changes are explicit:

- Rename the private typed `Refusal` carrier to public `VPACCError`; code/path
  values and the exception's message construction remain unchanged.
- Require a string before every metadata equality/membership comparison. An
  independent API peer found pandas NA ambiguity and NumPy array truth/accidental
  acceptance in the frozen candidate. The preserved `type-first-*` artifacts
  are the actual first six failures, not replaced by corrected results. This
  correction changes malformed typed input admission, never chart mathematics.
- Add precise `Never` typing for the raising helper. The repository's older
  pyrefly still did not propagate it into dependent flow inference; use an
  equivalent local coverage-floor narrowing and direct typed clock-error raise.
  These retain the same numerical domain checks, error code and owned path.
  Both complete module diffs are preserved here.
- Add public card availability before accessing frame, params or binding. Add
  exact request parsing with lazy JSON number tokens, and a public JSONL adapter.
  The one-argument `evaluate_request(request)` accepts raw JSON or a decoded
  mapping. Native public unavailability remains outside its result ABI.
- Export `evaluate_vpacc` and `VPACCError`; generic `run` sends admitted VPACC
  callers to the dedicated batch API before frame access.
- Relocate the private 13 source-derived experiments with import-only changes,
  and add public availability/type regressions and 85 frozen hand replays.
  Their copied-card sandbox is explicit and grants no catalog capability.

First runs and corrections are retained. The first new-tests run passed all 287
controls, including all 85 rich hand histories. Ruff passed first. Initial
pyrefly had four flow-inference errors; the corrected owned scope passes. The
first full Python-suite collection found a filename collision with another
profile's `test_public.py`; the new file was renamed `test_vpacc_public.py`.

The actual public JSONL adapter, after Root's separate card admission, produced
all 85 correct full-rich results without mocks. An early comparison was started
while that yielded CLI process was still writing; its row-count assertion failed
on partial output before comparison. After waiting for successful CLI completion,
the complete first output compared 85/85 with zero differences. The empty initial
comparison artifact is retained; this was a harness ordering error, not an output
mismatch. No arithmetic or expected evidence changed in response.

The independent API peer then replayed the actual public production API without
card mocks: all 183 metadata controls and all 48 primary controls passed. Its
original controls, frozen failures and corrected production outputs are preserved
as deterministic gzip artifacts; no hand arithmetic was changed. The final owned
287-test run passed after the integration corrections, and owned Ruff/type checks
remain clear. The full-suite collection was left to Root until its separate
capability expectation updates complete.

All recorded tests are regression/contract evidence. These educational reference
screening rules are not commissioned controls or certification. Root owns final
cross-language conformance, capability publication and the shared commit window.
