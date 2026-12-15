# Exact successful result

Return an object with exactly profileId, raw, confirmed, summary and sourceSummary.
profileId is openfdd-economizer-postgres-16b34032-v1. raw and confirmed are ordered
Boolean-only arrays with one point per original history row, including the endpoint.
SQL CASE missing-as-false remains false; do not replace points with null or remove rows.

summary has exactly status, reason, faultSeconds, coveredSeconds and activeSeconds.
The three counters are correctly rounded binary64 SI seconds projected once from exact
suppressed held totals. Do not reconstruct them from rounded source hours. Pass is a
source-screening outcome, not evidence of complete measurements or healthy equipment.

sourceSummary is null for empty history. Otherwise it has exactly faultHours,
coveredHours, activeHours and faultPercent. Values are PostgreSQL NUMERIC decimal text
with exact display scale, not JSON numbers or float-to-text approximations. faultHours
and faultPercent are nullable under global no-proof; covered/active hours are nonnull
strings, including the original literal no-proof zeros. Do not strip trailing zeros.

Global no-proof is true when proof is required and COUNT(operating_status)=0. For the
five fan-gated rules it is also true if COUNT(own status)+COUNT(own command)=0, even if
resolved proof is disabled. Known zero is bound evidence. ECON-2 has no own-fan check.

For ECON-2, proof_active is one when proof is disabled, otherwise one only when resolved
status>0.05. For the other five, unknown own fan first yields zero; with fan known,
proof-active is one when proof is disabled or resolved status>0.05. Known fan off and
startup warmup can remain active. Active is not fan-on, ready or valid-sensor time.

Without suppression, covered is SUM(held), active is SUM of proof-active held and fault
is SUM of confirmed held. Global no-proof suppresses all three common totals to zero.
Source summary operations remain the original SQL expressions, including multiplication
before division and nullable/COALESCE behavior. There is no added floor or clipping.

Common assessment precedence is:

1. Empty: not_assessed/no_data, all counters zero.
2. Global no-proof: not_assessed/source_no_run_proof, all counters zero.
3. Active<=0: not_assessed/no_active_time.
4. Fault>0: fault, reason null.
5. Otherwise: pass, reason null.

The empty source grouping has no row, so its whole sourceSummary is null. A zero-hold
confirmed endpoint cannot alone create fault duration. Normal divided zero sums and
literal suppressed zeros may have different source display scales; preserve both.

Failure is a typed exception/Err with stable code, JSON pointer where relevant and
SQLSTATE22003 for source arithmetic overflow. It is not a successful result with partial
arrays. Error messages may be language-specific; code/state must not be replaced by prose.
