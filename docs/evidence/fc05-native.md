# FC05 native integration receipt

FC05 now has native Python, Rust and SQL implementations against65 hand-derived cases authored
and independently reviewed before native code. The complete rule inventory is240 cases:175 previous
cases plus65 new cases. Native MZVAV coverage is five of fifteen conditions, plus the separate flatline
rule: six cards total. M2 and the full workplan remain incomplete.

The [machine receipt](fc05-native.json) binds frozen code, native reports, exact parity and mutation
evidence. Its pre-native draft digest is
`320bb72fbe813330b4965417b2c26f59addb7ce1f104ac3bcc7f14bab01f1779` across199 FC05 draft files.
All195 current case/input/expected files were compared byte-for-byte with that reviewed draft;
none of the65 expected results were generated or rewritten by a native evaluator.

## Predicate, applicability and timers

Using independently averaged supply/mixed temperatures S/M, the handwritten predicate is
`S + eS <= M - eM + fanRise`. Equality is a fault. Defaults are supply error1K, mixed error3K,
positive supply-fan rise1K and separate300-second windows. Card-defined parameters and bounds are
used directly. The exact pinned supply role is discharge_air_temperature.

The optional state gate permits supplied diagnostic state1 only. Unsupported states withhold
predicate output and do not contribute active time; unknown states remain active and uncovered.
Neither state exclusion nor missing nonsmoothed inputs erase valid temperature history. Current
required nulls still withhold output even when a past-window mean is known. Confirmation resets
on unsupported/unknown state, while fan activation and measurement windows retain their distinct
reset policies. These behaviors reuse the previously verified generic stage/timer path.

Mode suppression, fan startup holdoff, commissioning limits, original-future normalization and
eligible-only synthetic events remain unchanged. Test mode bypasses mode/confirmation only; it
cannot bypass state applicability, missing inputs, fan proof, full windows or startup holdoff.
Original-only public outputs and full expanded timeline integration retain their prior contracts.

## Observed focused evidence

- Python:279 focused checks pass. The new code consists of the handwritten predicate, registration
  and supply-temperature diagnostic mapping; no generic stage change was needed.
- Rust:32 tests and240 compiled-WASM cases pass. All65 FC05 cases compare complete batch/streaming
  results at every original-row chunk boundary, including owned snapshots, diagnostics and timeline.
- SQL:65 literal cases pass on each of DuckDB and PostgreSQL; the full SQL suite passes558 tests.
  The handwritten kernel and metadata binding reuse existing native controls/windows/summaries.
- SQL-versus-Python exact parity passes65 cases per SQL engine for raw, confirmed, summary, all four
  diagnostic fields and the complete expanded timeline. Fields are averagedSupplyAirTemperature,
  averagedMixedAirTemperature, modeSuppressed and testModeActive.
- Thirteen configured mutants are killed. Two new FC05 mutations change the inclusive comparison
  to strict and reverse the fan-rise sign. This is scoped mutation evidence, not an exhaustive claim.

The [pre-native source/vector review](fc05-draft-review.md) records the source locators and all seven
case kinds. Independent agent reviews of the Python and SQL production diffs found no semantic
defect. The SQL reviewer explicitly checked the inclusive expression, positive fan-rise placement,
state gate, current/window readiness and role-limited diagnostics. These are named agent reviews;
no human/full-guideline sign-off is inferred.

## Limits and pending acceptance

Supply temperature is assumed downstream of the fan for the positive rise correction. Actual
installation provenance must support that placement. An explicit outside-pair fan can use zero;
the implementation does not infer a negative correction, absent hardware or operating state.
The reviewed supplied-state binding must reflect the real installation.

No verified FC05 LBNL illustration is claimed. The existing [single-duct source integrity audit](lbnl-sdahu-source-integrity.md)
records a scenario-identity problem and simulation provenance; it is not an equation oracle. The
previously documented PostgreSQL heterogeneous-extreme underflow limitation remains deferred.
No new arbitrary magnitude clipping or complete finite-IEEE portability claim is introduced.

After final metadata freeze, the wheel rebuilt from its sdist passes all240 cases outside checkout
from `/private/tmp`, with six bundled rule ids. Its SHA256 is
`0f177c289d9ae3def723cc47e0d2ed65270d047b2c14111c6bb680e8597d19a8`;
the external installed-wheel receipt hash is retained in the JSON. Package publication is not claimed.

The parent reports final local `make lint cards test` passing1121 pytest tests and1 preserved
legacy skip in261.05s,32 Rust tests,6 cards/240 vectors,11 roles,21 sources,12 LBNL source hashes,
69 utility fixtures and13 killed mutants; lint/types are clean. Final canonical conformance
passes240 cases per runner (Python, Rust, DuckDB, PostgreSQL), with18 green native matrix cells.
The full production-browser gate passes23 tests, including240 native-worker cases. Worker
median/p95 is0.20/0.40ms against5ms; constant/alternating chart median/p95 values are2.00/2.30ms
and1.90/2.20ms against16.7ms. Both retain6 paths/3998 exact segments; cohorts/budgets are unchanged.

Corrected prior PR9 passed all seven CI jobs in run49197080687 and merged as `94d8533`.
Its deployment run49197471742 succeeded; the actual public-worker check passes175 cases on
the exact94d8533 build. All10 actual public UI checks also pass. FC05 subsequently passed its own seven PR CI jobs, main CI, deployment and actual public checks,
as recorded in [FC05 public acceptance](fc05-live-acceptance.md). Package publication remains unclaimed.
