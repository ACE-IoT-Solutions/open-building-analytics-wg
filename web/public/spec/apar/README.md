# APAR table policy, specification 0.4

`pipeline.apar` selects `oba-apar-table-v1` and one rule number1–28. It is a
separate additive family: existing canonical 0.2 and faithful Source 0.3 pipelines
retain their own meanings and bytes. APAR is batch-only and requires an explicit
qualified hardware/context binding. Python and Rust expose handwritten native
batch entrypoints; the corpus-bound conformance matrix determines verification.
Other unavailable targets are refused before canonical preprocessing. The
specification is declarative metadata, not an executable numerical AST.

## Source decisions

NISTIR 6964 Table 3.1 (printed25/PDF30) supplies numbering and inequalities; its
Table 3.2 supplies signal/applicability context. Defaults follow section3.2.3:
temperature allowance1.7 K, normalized command allowances0.02, fraction
allowance0.3, fan corrections1.1 K, temperature separation5.6 K, required minimum
outdoor fraction0.1 and maximum transitions 6. Fan terms require qualified physical
placement. Explicit return-fan correction0 represents a declared absent fan.

The later TN 1924 Table2 completes Rule 18's otherwise incomplete6964 row with the
fraction comparison, and corroborates all occupied modes1–5 for Rules 25–28.
The draft does not quietly substitute7365's2K/7 defaults, swapped26/27 code,
capacity suppression, enthalpy branches or command-derived minimum ventilation.
`minimumOutdoorFraction` is an independently qualified ventilation requirement;
`effective_minimum_mixing_command_position` is a controller endpoint.

NISTIR 7365 Table 4.1/Appendix 1 supplies EWMA and timing context. The temporal policy
below is explicitly OBA. Literal Appendix 1 starts its mode sequence after occupied
warm-up; that sequential alternative is not this concurrent-clock policy.

## Context and hardware binding

Use [the typed binding schema](../apar-binding.schema.json). The classifier is
`oba-apar-context-v1`; assessment policy is `oba-apar-table-v1`. Supplied provenance
declares both identities and the exact three resolved classification tolerances.
They compare by finite binary64 numeric equality, not approximate decimal equality.
Unknown IDs, mismatched tolerances and invalid static endpoints are configuration
errors before input. Raw Boolean/text/nonfinite typed cells are missing evidence.
Finite out-of-range commands/occupancy are invalid current evidence. CSV parsing
must explicitly use ASCII numeric grammar.

One batch identifies one nonempty stable AHU hardware ID. Preserve reserved
`equipment_id` labels as strings; every supplied label must exactly equal the
declared ID. No aliases, prefix grouping or numeric coercion exists in version 1.
The hydronic single-duct topology requires both coils when deriving context;
feedback cannot replace command. Controller occupied proof0/1 is independent of
people presence and fan proof. Known unoccupied overrides missing commands.

Raw heating/cooling commands use canonical percentages0–100. Normalize each by 100;
normalize current mixing as `(command-minimum)/(100-minimum)`, with0≤minimum<100.
A minimum may be a configured constant or an explicitly bound current column.
The binding boundary materializes that qualified value under the semantic minimum
role; a constant is not a claim that a physical point exists. Fixture CSVs record
the materialized semantic value while their binding records its source.
Below-minimum normalized mixing is allowed, without clamping. Normalize before
EWMA. Classify current commands, with strict tolerance boundaries: heating,
economizing, combined cooling and mechanical cooling are modes1–4; complete valid
commands matching none are residual5. Unknown context is never residual5.

Supplied context may omit unused physical actuator inputs for a temperature-only
rule. It cannot supply a missing h/c/d predicate operand. Such rules still require
explicit command/minimum bindings. APAR mode identities never reuse G36 states.

## Measurement, clocks and arithmetic

Timestamps are finite strictly increasing UTC Unix seconds. No hidden PG clock
codec applies. Only exact 60-second adjacent observations form an admitted interval;
other spacings reset the whole sequence and contribute no held duration.
No interpolation or synthetic deadline observations are introduced.

UTC-text transports validate original precision/order before projecting to this
numeric API. The CSV/browser subset uses ASCII RFC3339 T with Z or+00:00 and at
most nine fractional digits, rejects ambiguous offsets/leap seconds, and refuses
a projection that changes exact60-second classification. Native raw numeric
seconds retain their declared contract; no Source microsecond codec is implied.

On known occupied rows, occupancy/mode clocks and role-local EWMAs start
immediately. Seed a newly valid bank with its current value, then use
`lambda*current+(1-lambda)*previous`,0<lambda≤1. Update valid banks during warm-up
and known unsupported modes. Normalize command operands before this recurrence.
Temperature and supply-target operands have independent banks. The changeover
setting and numerical allowances are current configuration, not sensor means.

Known mode change resets mode clock, all banks and streaks, including a switch
between two supported modes. It preserves the occupancy clock and known-hour
history. Unknown mode resets mode/banks/streaks/hour history but preserves occupied
elapsed time. Missing occupancy and cadence discontinuities reset occupancy too.
Missing predicate-only input clears only its bank and affected rule streak; valid
other banks/clocks continue. A required current input cannot be replaced by an old
bank value. Return reseeds that bank.

Rules 1–27 require occupied elapsed≥5400s, unchanged mode≥3600s, applicable mode and
complete current inputs. A true predicate persists≥3600s before confirmation.
With defaults an initial stable mode first assesses at 90 minutes and confirms at 150 minutes.
False is confirmed false; pending true is confirmed false; unassessed is null.
Rule 28 instead requires occupied delay and a continuous known hour, counts real
changes in `(t-3600,t]`, excludes initial entry and bypasses mode/persistence delay.

Use displayed binary64 operand order, including `abs(h-1)<=epsilon`, without
algebraic rewrites or hidden tolerances. In particular stored0.98/0.02 do not make
that displayed comparison true; exact0.875/0.125 do. See the independently
reviewed [boundary note](../../docs/evidence/apar-intake/boundary-addendum/README.md).
Fraction separation below its allowance and zero denominator are unassessed.
Unbounded fractions remain unclamped. Arithmetic overflow makes the affected row
unassessed with a diagnostic, never an infinite healthy/fault comparison. Valid
banks and clocks survive comparison overflow; a failed filter bank must reseed.

## Summary and review status

Only admitted 60-second forward intervals contribute; the final row adds no duration.
Occupied supported or unknown context is active. Known unsupported context is
inactive. Unknown occupancy contributes no proven active time. Covered requires
known raw/confirmed; fault requires confirmed true. No coverage floor applies.

Precedence is empty→no_data; no positive admitted duration→no_active_time;
positive fault→fault; otherwise positive covered→pass. Active uncovered time uses
unrepresentable_arithmetic, unknown_context, missing_required_input,
input_ineligible, occupancy_delay, mode_delay, transition_window_warmup then
no_coverage. With zero active duration, unknown occupancy precedes known
unsupported context, then unoccupied. Final zero-duration evidence cannot erase
already covered status. These counters/reasons are OBA, not NIST source outputs.

The [read-only registry](registry.json) binds dimensions and original symbolic
expressions. `aparOperand` and math symbol bindings are exclusive to this family;
a canonical or Source card cannot borrow their normalization semantics. Native
implementations must be handwritten and reviewed separately. Current cards remain
draft with target-specific capabilities. Hand vectors demonstrate expected
behavior; verified execution remains separate from commissioned field accuracy.

## Configuration representation bounds

Nonnegative thermal/fan/separation allowances, delays, transition thresholds and
fraction-error allowances accept finite binary64 through its largest finite value.
These are machine/API bounds, not NIST tuning recommendations. Oversized delays
may never expire on a bounded history. Classification tolerances remain [0,0.5),
and EWMA weight (0,1]. The commissioned nominal minimum outdoor flow fraction is
physically [0,1]; the estimated thermal fraction remains unbounded and unclamped.
A future UI can choose finite authored display windows without changing these
scientific/API domains. Arithmetic overflow is explicitly unassessed with a
diagnostic; permissive finite configuration does not authorize infinite results.

When context is derived, each command/endpoint also used by the predicate must
have the same explicit source binding in both declarations. Two differently named
columns or constant/column endpoints are not silently assumed equivalent. The
current classifier and normalized predicate bank describe the same APAR operand.
