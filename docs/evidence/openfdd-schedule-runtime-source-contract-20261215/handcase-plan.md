# Independent hand cases and remaining boundary controls

The four files linked by hand-freeze.json each freeze the seven required kinds: healthy,
fault, boundary, missing, gap, gate_off, irregular. Their relative UTC times, full columns,
empty overrides, exact rational summaries and worked arithmetic were authored before any
candidate or source SELECT execution. A future vector author must materialize those times
without changing their meaning, use registry default params, and copy the rational values
through an explicit output tolerance. No implementation output may generate expectations.

A second person must independently check the arithmetic and source interpretation. These
28 small controls are not the entire required boundary corpus. Freeze every control below
as exact input/expected bytes before comparing a future candidate. Table entries describe
specific expected distinctions to derive by hand, not an invitation to accept source output.

| Rule | Additional independent controls required before candidate admission |
|---|---|
| SCHED-1 | At low and high, below/exact/above by1e-6 °C; additionally20.5555556 vs20.555556 and midpoint20.5555558 to expose default-digit routes. Fan .049999/.05/.050001. Occupancy .049999/.05/.050001, each recognized label with case/space variants, numeric text, unknown non-null label and NULL. Each required role absent/all-null/one-null separately; optional zone absent/all-null/one-null explicitly falls back and does not suppress raw. Default confirm1800, overrides0/600/3600, exact threshold and a 1µs side of threshold. Inverted comfort band remains empty except NULL fallback. |
| MOTOR | All nine proof roles independently usable; higher-ranked known OFF versus lower ON, NULL higher proof permits lower role, no proof excludes coverage. Each occupancy/satisfied/proof null separately and all-null versus absent. Percent share49.999999/50/50.000001 at default fraction.5; isolate -1e-9 guard at decimal threshold using PG float8 input representation. Overrides fraction.1/.3/1, supplied.5 percent must stay.5 percent. Default/0/600/3600 confirmation and masking-streak reset cases. Unknown occupancy string is assessed occupied. No chiller current or feeder proof accepted as this rule's proof. |
| SCHED-247 | All nine proofs plus conflicts in exact priority. Current .049999/.05/.050001 A distinguishes its threshold from SC's5 A. Commands tower/CHW .499999/.5/.500001; fan .049999/.05/.050001. Known exactly77760s in a21.6h window reaches completeness; one microsecond less fails. Completeness around .9*max(window,24h), including >24h observed windows and unknown islands. Runtime share below/equal/above80,95,100 percent using full elapsed arithmetic and overrides. No proof, short known proof and all OFF are three distinct outcomes. Confirm0/3600 and exactly3600 interval; end-row confirmed=true contributes0. Unknown proof must break a true streak and reduce proven denominator. |
| SHORT-CYCLE | Each whole-window proof candidate usable; high-priority all OFF versus lower ever ON selects lower, then if none ever ON first bound OFF selected; a later ever-ON changes the chosen role for earlier rows. Current4.999999/5/5.000001 A; power999.999/1000/1000.001 W through explicit kW ingest. Duty-.1,0,.049999,.05,.050001,.949999,.95,.950001,1,1.1 preserves clipping/classes. Chains of1/2/3/4 partials at run start and after full samples; weighted partial on-time599.999999/600/600.000001 s. Starts5/6/7, shorts2/3/4 at defaults; override each tuner separately at range endpoints and a fractional count. Truncated initial/final cycles lack seen start/stop; a stop is timestamped at last non-off sample. Chosen proof null island bridges cycle neighbors but its all-history row counts0. Events of ages3599.998999,3599.999,3599.999001,3599.999999,3600 s distinguish SQL from pandas. Coarse interval899.999999/900/900.000001; coarse rawfalse excludes time, coarserawtrue counts a floor; exactly3600 versus3600.000001 gap. No coverage with proof gives insufficient_trend, no proof gives no_run_status. |

Every consumed parameter needs default/override and threshold triplets; every supplied
unused column must leave the SELECT unchanged. No invented global tuning key is accepted.
For all rules, add final-only raw fault, single row, all missing, uneven deltas, gaps exactly
3600 and one microsecond above, absent vs present-null columns, and two-equipment/two-site
source comparison isolation (using separate closed requests; never concatenating histories).
SCHED-247's whole-window qualifier and SC's whole-window proof selection make their results
batch-window dependent; do not assert streaming prefix equivalence.

Ingress failure controls must pin the error phase/path for unknown keys/profile/rule,
wrong equipment kind, missing binding witness, empty history, unequal column lengths,
unknown column, bool numeric values, nonfinite/out-of-float8 numbers, malformed/offset/leap
second/nonzero-sub-microsecond/per-equipment-duplicate/reversed timestamps, unknown/out-of-range/bool parameter,
and invalid pollSeconds. Extra zero fractional tails and equal timestamps in separate
equipment requests must be accepted. Source-execution controls must preserve actual PG17.12 failures
without fabricating a native overflow result in advance. Treat source refusal as evidence,
not a zero-fault expected value. Freeze error identity before querying candidates.

The seven `gate_off` cases use known OFF signals because all four source rules are exempt
from the global operational gate. They do not claim physical commissioning applicability.
No upstream expected values or generated regressions can replace this independent review.
