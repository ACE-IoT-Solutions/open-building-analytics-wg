# FC02/FC03 native integration receipt

Python, Rust and native SQL implement the two mixed-air conditions using independent measurement
windows and the reviewed startup/mode/commissioning contract. There are52 independently hand-derived
cases per new rule,104 new cases and175 total rule cases including the unchanged71-case slice.
This brings native G36 multi-zone coverage to four of fifteen conditions. M2 is incomplete.

The [machine receipt](fc02-fc03-native.json) records frozen source hashes, corpus identity, report
hashes, parity, packaging and mutation evidence. The prior stage-only PR8 merged as `778c3ae` after
all seven CI jobs passed in run49193117580. Its primitive-only receipt is historical evidence;
this new receipt adds the explicit timer/card integration without rewriting the earlier claim.

## Native behavior and evidence

For averaged mixed/return/outdoor readings M/R/O, FC2 tests
`M + eM < min(R - eR, O - eO)`; FC3 tests `M - eM > max(R + eR, O + eO)`.
The adjusted bounds are compared directly. Unequal-error cases distinguish this from selecting a
raw reference first; exact equality is healthy. Both handwritten predicates use card defaults and
overrides. The three sensor windows are independently configured. No operating-state, valve or
damper input is introduced for these all-state conditions.

Run proof, startup holdoff, mode suppression, bounded test mode and elapsed confirmation are native
in each language. Future mode timestamps become missing on the original observation before values
hold across synthetic events. Only eligible original intervals receive test-start, test-expiry or
mode-expiry events; none bridge oversized gaps. Current missing inputs still withhold output while
valid measurements continue accumulating independently. Test mode bypasses only mode suppression
and confirmation; its expiry preserves an uninterrupted true streak. Public series and diagnostics
contain original observations; full timelines and duration summaries include control events.

Observed focused evidence:

- Python:214 focused checks; Python plus conformance suite498 passes and1 preserved legacy skip.
- Rust: the native report passes175 total cases. The mixed-air tests compare complete batch and
  streaming outputs for all104 cases at every original-row chunk boundary, including owned
  snapshots, all diagnostics and expanded timelines.
- SQL:104 new hand cases pass independently on DuckDB and PostgreSQL. The full SQL suite passes422
  checks, including prior stages/classifier/fragments and new timeline/diagnostic/isolation checks.
- Exact SQL-versus-Python comparison passes104 cases on each SQL engine for raw, confirmed, summary,
  all five diagnostic series and the entire expanded timeline. Diagnostic names are
  averagedMixedAirTemperature, averagedReturnAirTemperature, averagedOutdoorAirTemperature,
  modeSuppressed and testModeActive.
- Eleven configured predicate mutants are killed, including four new mixed-air mutations testing
  raw-first bound selection and inclusive comparison. This is not exhaustive mutation coverage.

SQL predicates and every timer/window/summary calculation execute in SQL. Its adapter only binds
metadata/observations, selects handwritten kernels and transports results. Immutable expanded rows,
observations and stage results are materialized natively once per invocation to avoid repeated view
expansion. The old three-rule SQL files and their tuple layout remain unchanged.

## Review, packaging and limits

The [source/card audit](fc02-fc03-draft-review.md) and its JSON retain public-source locators,
independent equation/default review and the hand derivations. Named agent reviews cover the Python
timer/card path and SQL event/history/summary path. They are agent reviews, not invented human or
licensed-full-guideline sign-off. Exact independent native outputs corroborate those reviews.

After the final reviewed-metadata freeze, a rebuilt/reinstalled Python wheel runs all104 new cases
from `/private/tmp`, outside a source checkout, using its five bundled cards. The current artifact
SHA256 is `0c51ab3f1c879c1395f7bd4500f1c50fd45a10ee47f54694c22d8987bbe971d5`;
it supersedes the earlier build. The external receipt hash is preserved in the JSON. This verifies
the tested artifact's installed behavior; publication is not claimed.

The outdoor reference remains an explicit binding choice. The numerical API cannot infer location,
AHU association, time alignment or representativeness, and the shared-reference allowance must be
selected explicitly. The [LBNL single-duct source audit](lbnl-sdahu-source-integrity.md) records an
unresolved scenario-identity issue: downloaded −4°C/+4°C files are byte-identical. They are not used
as independently verified equation oracles or published fault illustrations. The separate
[LBNL control-source audit](lbnl-buildings-g36-audit.md) supplies pinned operator context.

The previously documented PostgreSQL underflow limitation for heterogeneous extreme values is
carried forward; this batch adds no arbitrary clipping and claims no complete finite-IEEE domain.
Remaining G36 rules, classifier-dependent applicability, lessons, sourced illustrations, other
languages and release work remain separate acceptance obligations.

The parent reports final local `make lint cards test` passing920 pytest tests with1 preserved
legacy skip in94.87s,30 Rust tests,69 utility schema fixtures,5 cards/175 rule vectors,10 roles,
21 registered sources,12 verified LBNL source hashes and11 killed mutants; lint/types are clean.
Final canonical conformance passes175 cases per runner in Python, Rust, DuckDB and PostgreSQL;
the fresh five-rule matrix has15 green native cells. The final production-browser gate passes
21 tests, including175 native-worker cases and keyboard-scrollable mobile diagrams. Worker
median/p95 is0.20/0.40ms against5ms. Constant and alternating full-chart median/p95 values are
2.00/2.30ms and1.90/2.20ms against16.7ms; both retain6 paths/3998 exact segments. Cohorts and
budgets are unchanged. Mobile pages fit390px before/after notes expansion, with12px diagram
labels in an860px native-scroll region; desktop/mobile light/dark screenshots were inspected.
Corrected CI and [actual public acceptance](fc02-fc03-live-acceptance.md) subsequently passed.
These results do not accept the entire milestone or workplan.

## Remote mobile correction

The [first PR9 CI run](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49196067964)
passed six native/metadata jobs and20 browser tests; FC03 mobile width was395px rather than390.
The worker/chart gates passed at p950.90ms and8.90/7.60ms. An isolated wider Arial18px
regression reproduced the overflowing source-locator path. Allowing article text to wrap anywhere
fixes the layout without hiding overflow or relaxing the390px assertion.

The corrected isolated production build passes all21 browser checks, including the wider-font
mobile checks. Worker p95 is0.40ms; constant/alternating chart p95 values are3.40/2.10ms within
unchanged cohorts/budgets. The privacy test now checks the exact configured origin, allowing a
private preview port while still rejecting third-party requests. The [corrected remote CI run](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49197080687)
passes all seven jobs. PR9 merged as94d85335baf2dc5e817690b64dadb0756370b794. Deployment
49197471742 and [actual public acceptance](fc02-fc03-live-acceptance.md) subsequently passed.
