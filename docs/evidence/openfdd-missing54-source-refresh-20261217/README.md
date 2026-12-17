# Open-FDD missing-card source refresh

This source-only checkpoint reconciles the pinned 89-rule registry with the actual
35 Open-FDD cards at e35d96e8: **54 identities still lack cards** (48 pandas
registrations and six SQL-only analytics). The original 33/56 inventory remains
unchanged in its [archive](../openfdd-breadth-inventory-20261216/_generated/original-inventory.tar.gz).
Only OA-1 and CHW-1 account for the difference. The FC13-SAT-HIGH source identity
still maps explicitly to `openfdd.fc13`; slug subtraction must not add a phantom
missing identity. The 35 count means represented cards, not 35 fully verified
six-language sample rules. OA/CHW aggregate-only profiles remain distinct from
canonical sample interfaces and from the six-rule source profile.

The original workplan [C3](../../plans/02-rule-catalog.md#c3--open-fdd-catalog)
still depends on C2 and F5. It requires cards, original teaching content, independent
vectors and per-ID SQL/pandas difference records, rather than a list of source
functions. This packet does not close M4, alter the full-catalog goal or authorize
implementation, oracle execution or generated science expectations. Private CW3
work is separate and does not create three represented cards.

## Exact source scope

The sole upstream identity is Git `16b34032255f76fc4ff527c094c1b63f6f7085bd`,
not the release-tag commit or whichever source is installed. The source inspector
reads Git blobs without checkout, import, pandas execution or database access.
All seven lock-file witnesses match their original pins. It rereads every missing
ID's exact SQL body and original intake contract, validates registry equality and
compute-function line ranges, and retains the original locator, required/optional
roles, units, defaults, output columns and prospective boundary questions.

[missing54.json](_generated/missing54.json) is the per-ID source ledger. Its
`tuningCatalog` carries the actual per-ID controls, bounds, units, defaults,
aliases/retirement metadata and original locator; these are source-unit values,
not new canonical defaults. `sqlInspection` identifies literal placeholders,
registry proof policy, internal constants and selected source review points.
Those text flags are locators, not a proof of execution order or semantic parity.
The prior prospective hand cases remain questions, not golden results.

[common-source-index.json](_generated/common-source-index.json) pins 20 shared
modules and records exact function ranges, same-module calls, imported names and
other named calls using AST inspection only. It includes render/tuner selection,
runner/classifier, elapsed/confirmation primitives, own/feeder proof resolution,
operational startup and mode delays, role normalization, units, quality filtering,
weather/occupancy/band adapters and specialized sensor/cross-sensor helpers.
Dynamic imports, method calls, model hooks and third-party pandas/numpy behavior
are not claimed to be a complete dependency closure. Those require per-batch
source review and independent controls before a candidate or oracle is run.

[represented35.json](_generated/represented35.json) snapshots actual card bytes,
pipelines and global/profile declarations. [consulted-files.json](_generated/consulted-files.json)
pins all 177 consulted local/Git inputs. No card, registry, schema, native source,
old witness or scientific expected value was modified.

## Shared source boundaries that must survive later contracts

The renderer applies runtime defaults and per-rule internal constants before
selected tuner controls. It resolves legacy aliases with the new name winning,
refuses retired/unknown controls, rejects Boolean/nonfinite/out-of-range override
values, and reports controls marked ineffective in SQL. `confirm_min` converts to
seconds; mode/startup selection uses the maximum and ceiling-derived row counts;
hour controls produce seconds/row/window derivatives. These transformations must
be inspected, including expression order, rather than equating registry defaults
with rendered literals. SV-SPIKE's `spike_scale` is explicitly ineffective in its
SQL control catalog. Its UI must not imply that changing it changes that query.

The pandas runner first normalizes role names and equipment stamps. Its classifier
uses explicit recognized equipment types/model metadata; equipment-ID text does
not identify a kind. `UNKNOWN` must not become an AHU, terminal or plant merely
because a source predicate could accept its columns. The registry's
`fdd_app/export_pandas_oracle.py` comment names a path absent from the pinned Git
tree; it is a stale reference, not permission to borrow another revision.

Missing/NULL proof is distinct from known off. The shared proof resolver chooses
own bound status before own command, then an explicit one-hop feeder, and only
under its declared conditions a single-AHU assumption. These model semantics
cannot be recreated by guessing point names. Some literal SQL consumes already
resolved `operating_status` while retaining its own physical-proof priority.
The registry's `gated`/`exempt` flag does not replace full per-rule branch review.
No future physical adapter may silently synthesize a feeder or infer ownership.

The common datetime duration primitive holds forward, gives the last sample zero,
excludes gaps longer than one hour and breaks confirmation across a gap. Its
non-datetime fallback is a distinct source domain. This shared shape does not
prove that all 54 SQL bodies use it identically: sensor windows, utility joins,
filtered timelines, row-startup and specialized assessments need separate cases.
Duplicate clocks, sorting, group keys, NULL correlation and evaluation laziness
must be declared and frozen before deciding a narrower transport domain.

Product pandas defaults to quality/sentinel filtering; its documented SQL parity
route disables that stage. Weather sources can be injected or joined per variable
as-of with bounded age. Neither source may be replaced with a same-named sensor
or a generic timestamp join. For VAV/FCU, role alternatives, terminal-to-AHU links,
occupancy and optional targets are physical context, not parameter guesses.

Source units include Celsius, L/s, kW/kWh, percentages, fractions, Boolean-like
numeric proof and polymorphic sensor units. Existing pinned role vocabulary
already showed numeric-command versus Boolean-name collisions in CHW work; every
future role requires a kind/unit/canonical-name review. Preserve source-unit
interfaces separately from explicit SI conversions. No universal round-trip
claim follows from a conversion formula.

## Output and qualification gaps

The six SQL-only outputs are AVG-ZONE-TEMP, FAN-RUNTIME-HOURS,
FAULT-ELAPSED-HOURS, ZONE-COMFORT-PCT, UTIL-MONTHLY and UTIL-INTERVAL. They are
statistics, runtime/comfort aggregates or utility comparisons, not pandas
fault-mask twins. The utility 720-hour quantity is a source proxy, not observed
fault duration. Sensor sweeps emit equipment/series/role rows; several other
queries include status, assessment or filter-path fields. A fixed five-field
aggregate envelope or per-sample three-state result must not be invented for them.

The original broad 83-compared/78-matched/5-divergent source report is historical
aggregate evidence. This refresh performs no source parity replay and does not
supply the missing per-ID independent vectors. Every implementation batch still
needs original seven-kind cases plus meaningful equality, NULL, proof, startup,
gap, group/isolation, unit and lazy-error controls; full upstream and native wire
bodies; physical input qualification; exact resource/package custody; and honest
language-specific levels. SQL/pandas disagreements must be retained rather than
resolved by choosing whichever matches a candidate.

The [identity table](IDENTITIES.md) and source clusters help choose a review batch. They do not permit a shared
generated kernel or sign-switched implementation without per-ID proof. Follow
M1 dependencies and keep original teaching/math/figures, aggregate-only Level 1,
sample-level Level 2 and unavailable capability declarations separate.

## Reproduction and limits

`inspect.py` reads committed source/card metadata and pinned Git objects only.
`_generated/first.log` preserves the initial 12-module/169-input inspection;
`expanded-common-scope.log` separately records the final 20-module/177-input scope.
The first static check found four semicolon-style violations and one formatting
change in the inspector; the narrow style correction and final Ruff checks are
preserved separately. No upstream executable, database, candidate, test vector generator, worker or
performance harness ran. Generated JSON is a metadata projection, not expected
science output. The current snapshot is local to the recorded card HEAD and must
not be relabeled current after later card changes without another honest audit.

These rules are educational reference screens, not commissioned controls.
