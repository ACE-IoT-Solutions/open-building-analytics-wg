# Condenser-water source intake: CW-APR-1, CW-FAN-1, CW-OPT-1

This packet advances Open-FDD catalog work and the cooling-tower diagram. It does
not register cards, roles, schemas, profiles or a native implementation. Fourteen
unchanged source files are pinned to commit
`16b34032255f76fc4ff527c094c1b63f6f7085bd`, including the original MIT license.
The 68 hand cases were frozen before importing the renderer or executing SQL.

APR tests `(water - wetBulb) > approach_max` while fan command is at least 0.5.
FAN tests `water > ((wetBulb + approach) + excess)` with the same fan gate.
OPT tests `water < ((wetBulb + approach) - slack)`, without a fan input.
The order of these binary64 operations matters; algebraic rearrangement is not
assumed equivalent. Equality is false for each strict temperature comparison.
The source's numeric fan gate does not establish full fan speed or measure energy.

APR and FAN have no startup window. OPT overrides the runtime startup default to
**10 minutes**, so a 300-second declared cadence requires two consecutive on rows.
It is not CHW-1's 15-minute startup. The source row window is not an elapsed-time
qualification and does not itself reset because an observation gap is long.
All three use forward holds through 3,600 seconds, omit longer holds, reset
confirmation after a long gap, and give the final observation zero held time.
Confirmation includes the current held interval before testing the threshold.

Physical proof selects the first non-null pump status, chiller status, volume flow
or pump command. Thresholds are strict >0.05, >0.05, >0.0630902 L/s and >0.5.
Known off stops that search. No physical proof leaves NULL, which does not suppress
APR/FAN. OPT startup instead falls back to resolved status when physical proof is
NULL. The separately selected resolved-status gate and the group-level absent-proof
override are distinct. A NULL source key retains the original SQL correlation quirk.

The hand packet covers all seven minimum kinds per rule, exact integer threshold
controls, both sides of every physical-proof threshold, known-off priority, absent
proof, disabled gates, empty input and two reversed/interleaved groups. APR also
has eligible overflow22003 and a gate that prevents that arithmetic. Expectations
are exact rational aggregate values derived from stated holds, not detector output.
For example, six observations 300 seconds apart cover 1,500 seconds. With default
900-second confirmation, APR/FAN count 900 fault seconds; OPT's two-row startup
leaves 600. This is an educational screen, not a commissioned control sequence.

The future source probe will execute only the pinned original renderer and
PostgreSQL SELECTs in a new owned database with TEMP tables and rollback. Binary
float8 storage and exact UTC microsecond clocks will be checked before each query.
Original NUMERIC text and SQLSTATE will be retained; rational checks use the known
PostgreSQL significant-digit division policy, not a native detector or float
reconstruction. No pandas twin is declared by these three registry records.

The FIRST original probe is complete: all 68 queries agree with the frozen hand
arithmetic, producing 67 complete aggregate groups and the expected APR22003 error.
Every stored float8 byte and input clock was checked before evaluation. All fourteen
source files and the hand packet remain unchanged. The original renderer loaded only
its three pinned modules; no installed upstream package, OBA candidate or pandas
evaluator ran. The new owned database was rolled back, closed and dropped.

The [source proof receipt](_generated/original-source-proof/receipt.json), member
ledger and archive retain the driver, rendered queries, binary/clock checks,
full raw responses and source/hand snapshots. Exact response copies under
`_generated/source-observations/` are the independent original oracle for subsequent
native work. The source SELECT does not specify group order; comparisons retain
complete keyed groups and every field and decimal string.
