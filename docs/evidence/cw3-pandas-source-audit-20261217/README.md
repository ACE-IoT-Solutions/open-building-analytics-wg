# CW3 pandas source audit: a separate policy epoch

This is source intake, not an executed pandas oracle, native qualification or catalog
admission. All source witnesses are pinned to Open-FDD
`16b34032255f76fc4ff527c094c1b63f6f7085bd`. The earlier SQL 68 + 4 + 1 observations,
their decimal texts, and the 73 proposed wire wrappers remain unchanged.

## Why the proposed identities must change

`docs/plans/README.md` D5 requires one exact semantics per card, with linked variants.
C3 requires both the SQL predicate and actual cookbook entry to be considered. PY3
requires 83 actual pandas twins to match or have explained differences; the six
SQL-only summaries are a different obligation. Registry `pandas_function: null`
does not establish that a twin is absent. The pinned cookbook registers all three
CW rules, and the actual parity dispatcher finds them in `RULES_BY_ID`.

The new identity proposal is in `IDENTITIES.md`. Neither the existing SQL proof nor
this source audit closes the pandas differential obligation. The unmaterialized
`metadata-proposal/` draft in the earlier proposal directory predates this discovery;
it is held, and its reserved primary IDs cannot establish a mixed-policy card.

## Source closure and its limits

`collect.py` reads exact Git blobs and parses their ASTs; it imports no upstream
Python. `_generated/source-pins.json` contains 108 blob object IDs, SHA256 digests,
sizes and Git modes. `_generated/static-imports.json` follows conservative static
imports, including conditional/lazy imports and parent package initializers.
There are 79 Python source modules and no missing Git blobs in this closure.
Shipped JSON, role vocabulary, SQL catalog, parity contracts and historical baseline
are retained alongside the source. Total source size is approximately 4 MB.

The Git symlink `open_fdd/data/openfdd-roles.json` is preserved as its literal blob,
with its target separately pinned. This evidence tree is not an executable source
installation. A future original oracle must restore that loader relationship and
install the exact source in an isolated environment, without an installed fallback.
External dependencies, optional `app` hooks, plugin registrations, environment and
warning configuration have not been qualified. The collector does not establish
the closure of arbitrary user plugins or dynamic runtime behavior.
The preserved source is attributed to Open-FDD contributors under its pinned MIT
LICENSE; the prose, hand controls and collector in this namespace are original.

AST counting finds 83 unique builtin cookbook registrations and 89 SQL IDs, with
`FC13-SAT-HIGH` resolving to `FC13`. The six SQL-only IDs are enumerated in
`_generated/summary.json`. Historical baseline totals (83 compared, 78/79 matched)
contain no per-CW verdict and are not new CW conformance evidence.

A broad Git search previously encountered an unrelated unavailable promisor blob.
The bounded source collection above subsequently verified every relevant blob;
no claim of a complete repository-wide search follows from that failed search.

## Computation and gate findings

All paths below refer to `_generated/upstream/` and the pinned revision.

| Stage | Pinned pandas behavior | PostgreSQL aggregate variant |
|---|---|---|
| Tower fan | cookbook 1972–1978: first whole column with any value, cooling-tower then supply-fan command; missing rows become zero; fraction path, strict `> 0.5` | Cooling-tower command only; `>= 0.5` |
| APR | `_cw_approach` numeric-coerces both temperatures; subtraction computed eagerly before fan mask | Lazy CASE/AND source evaluation, including separately probed overflow guards |
| FAN | `(water - wet_bulb) > (approach + excess)` | `water > ((wet_bulb + approach) + excess)`; binary64 association matters |
| OPT | Numeric-coerces water, but adds constants to the raw wet-bulb Series | Explicit SQL column type and arithmetic |
| Physical proof | `operational_gate.py`: first whole nonempty proof column; gaps become OFF; hydronic threshold 0.05, including flow; broader fallback vocabulary | Rowwise first non-NULL source proof; flow 0.0630902, pump command 0.5 |
| Startup | `RULE_GATES`: all three hydronic rules use 600 s, consecutive ON row count `ceil(delay/max(poll,1))` | APR/FAN none; OPT 600 s row startup |
| Gate override | Old `require_operational_gate` can disable physical and run-proof gates; new `require_run_proof` disables only resolved proof | Old alias maps into source run-proof parameter; does not disable physical predicate |
| Coverage | Minimum active coverage can skip before compute; default 5% | Retired renderer setting, not an aggregate source gate |
| Confirmation | Datetime following holds; over-3600 s gap breaks streak; final hold zero; non-datetime fallback is a distinct row policy | Timestamp forward holds with source NUMERIC aggregation |
| Summary | RuleResult hours/pct rounded to 2 decimals; parity adapter recomputes full-precision confirmed hours | Exact PostgreSQL decimal strings in five aggregate fields |

`CookbookRule.defaults()` returns registered defaults. The post-registration
`_ensure_confirm_param_defaults` changes each CW confirm default to 15 minutes,
matching its 900 s declaration. The parity wrapper additionally injects its shipped
contract confirm value before explicit overrides. A differential harness must record
that actual value; it must not assume the generic five-minute parameter factory.

`tower_fan_hi` is registered (0.95 default), but unused by these compute functions.
The SQL renderer rejects it as retired. `_f` converts values with `float`, substitutes
defaults on TypeError/ValueError, and has no matching strict SQL finite/range/bool
admission. `_params_for_rule` accepts arbitrary overrides, preserves old/new alias
precedence and introduces operational settings. These differences belong in explicit
adapter and differential controls, not a shared guessed parameter validator.

## Complete runner and transport stages still required

The primary path includes role renaming, equipment kind/type context, weather
selection/merge, required-role detection, quality assessment/normalization,
physical active mask/startup/coverage, resolved run proof, raw computation,
confirmation and summary. Missing/all-NULL wet bulb and missing fan alternatives
can yield SKIPPED_MISSING_ROLES before compute rather than an all-false result.
Resolved `operating_status` and `run_proof_resolved` frame metadata are explicit
inputs to source selection; they cannot be inferred silently from generic columns.

The public product runner defaults to quality normalization ON. The official
`parity/pandas_ref.py::pandas_rule_result` explicitly uses quality OFF, chooses the
first registered equipment kind (`chiller`), stamps CHILLER, and calls the same
runner. Quality still gets assessed in this parity path. This is a source-policy
choice requiring a fixed contract, not a UI mode. `IDENTITIES.md` proposes using
the official parity adapter as the primary reference and separately describing
the product quality difference; Root review remains necessary before a card freeze.

`equip_frame` sorts a copied frame and drops duplicate timestamps keeping last.
Direct runner callers do not generally receive that ingestion sort. The official
reference copies each frame and deep-copies attrs for every rule; runner attrs
can hold evidence. A native implementation must preserve the selected ingestion
and copy/isolation semantics, not mutate a shared frame or assert that all upstream
entrypoints sort identically. Duplicate SQL clocks remain an excluded ambiguous
SQL control, not a deterministic golden or reason to narrow the pandas interface.

No `seterr` call exists in the 79 captured Python files. One unrelated analytics
function uses a local `np.errstate`; it does not establish CW execution policy.
`_generated/static-calls.json` records the source AST scan: 82 sorting calls,
zero literal `inplace=True` calls, and their exact locators. These facts concern
the captured scope, not external methods' implementation or global process state.
Eager pandas overflow therefore requires exact dependency versions, `np.geterr()`
and warning/error capture before any oracle call. Current source pyproject ranges
do not pin an executed NumPy/pandas environment. Numeric string, nullable extension
dtype, non-datetime index and timestamp-range cases need explicit source-interface
coverage rather than a finite-numeric-only shortcut for primary cards.

The dataset adapter explicitly constructs UTC DatetimeIndex values from integer
milliseconds; the frame adapter receives a caller's index. The core hold helper
tests DatetimeIndex type rather than enforcing a four-digit UTC string domain.
Out-of-range, mixed offset, timezone-naive, non-datetime and empty index behavior
depends on the chosen original interface and dependency implementation. The earlier
SQL wire's year-0001..9999 microsecond contract is not evidence for restricting
the primary interface. No shared clock acceptance range is asserted here.
Likewise, absence of an explicit local underflow handler is not a PostgreSQL-like
underflow refusal: native pandas arithmetic/warnings and parameter float conversion
must be observed separately under pinned dependencies before an error ABI is frozen.

## Independent predeclared comparisons

`_generated/HAND-CONTROLS.json` contains new source-reading/hand-arithmetic properties, not
catalog goldens or candidate-derived results. Full input recipes and mask/hold
calculations precede any original or native execution. Expected exception messages,
external warning behavior and unresolved ingestion contexts remain unasserted.
`check_hand.py` validates only literal recipe structure and scalar binary64/rational
arithmetic, without importing upstream or pandas/NumPy. The source-derived and
arithmetic-derived portions are separately labelled in each control.

Next gates are Root source/policy review, independent hand review, then an explicitly
authorized isolated original pandas differential run. All six proposed cards and
all languages remain unregistered/unavailable at this checkpoint. No native source,
schema, card, role, authority or scientific expected file changes here.
