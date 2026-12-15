# SQL-primary condition and temporal contracts

The exact six SQL templates are primary. Notebook formulas, registry prose and cookbook
computations are explanatory variants. References below are paths under the pinned
source root; exact member hashes and complete tuner objects accompany this proposal.

| Rule | Literal SQL comparison after its gates | Default confirmation |
| --- | --- | --- |
| ECON-1 | damper < 5 and BAS OAT > 12.777778 °C | 600 s |
| ECON-2 | BAS OAT > 17.222222 °C and damper > 42 | 300 s |
| ECON-3 | web DB >= 15.555556 and DB < 22.222222 and web DP < 15.555556 and cooling command > 1 and damper < 90 | 300 s |
| ECON-4 | abs(RAT−BAS OAT) > 1.222222 K and ((MAT−RAT)/(OAT−RAT))*100 < per-row threshold | 600 s |
| ECON-5 | heating command > 1 and ((OAT > SAT SP and preheat−OAT > 1.222222 K) or (OAT < SAT SP and preheat−SAT SP > 1.222222 K)) | 600 s |
| ECON-6 | web DB < −3.888889 °C and damper > 25 | 600 s |

All damper/valve comparisons above are in source percent units, not fractions. Fan
start/stop and resolved operating status use source numeric 0/1 conventions. Source
ECON-2's header still says fraction 0–1, but the actual SQL compares the unchanged
input with rendered 42. The input contract and tuning catalog require percent. Retain
that stale comment as source history; do not divide by 100 in SQL or change the cutoff.

ECON-5 deliberately has no equal-target branch: OAT == SAT SP makes both comparisons
false even when the preheat temperature is very high. Do not replace its expression
with preheat > max(OAT, SAT SP) + tolerance. Missing heating command is explicitly
COALESCE0; missing required temperatures yields raw false. ECON-1/2 require nonnull
comparison operands; ECON-3/6 explicitly reject missing effective weather/commands by
CASE false. ECON-4 NULL ratio/threshold, zero separation or failed separation yields
false, not a canonical unknown assessment. No source input-eligibility/physical-health
claim follows from a raw false.

ECON-4 minimum threshold is exactly: absent/NULL/<0/>100 minimum => default21;
minimum0 => NULL (no fault comparison); positive minimum => max(minimum−margin5,0).
The fallback default is not reduced by the margin. Estimated fraction is not clamped.
All temperatures are current values; there is no independent 300-second mean bank.

## Gate ordering and held time

ECON-2 has only the optional resolved operating-status gate. It has no own-fan check
or startup window in SQL, despite the pandas operational gate. The other five have
status-first fan proof: nonnull own status > 0.05, otherwise nonnull own command >0.05,
otherwise fan unknown. Known status0 overrides command1. There is no current/power
or airflow proxy in these SQL h CTEs.

For those five, fixed STARTUP_DELAY_MIN10 is converted by the original renderer into
N=max(1,ceil(600/pollSeconds)); the current row counts toward the N-row all-on window.
At poll300, the second consecutive fan-on sample passes. Timestamp gaps do not reset
this ROWS bank; off/missing fan rows do. Resolved operating_status does not drive the
startup bank. ECON-1 additionally requires the fan command COLUMN by registry, even
when own status supplies each actual fan operand.

Raw CASE first returns0 if require_run_proof>=0.5 and COALESCE(resolved status,0)<=.05.
Rows then pass the rule-specific fan/startup checks and current comparison. Status is
not implicitly forward-filled. proof_active for ECON-2 is1 when proof disabled, else
status>.05. For the other five, fan unknown forces0; with fan known (even off), proof
active is1 if proof disabled or status>.05. Thus active time is not startup-ready or
fan-on assessment time. Covered time is all eligible forward intervals, even missing
measurements/off/warmup rows. These are source denominators, not sensor coverage.

All six use exact PostgreSQL interval EXTRACT(EPOCH) forward holds. Delta<=0, delta>3600
or last row => held0; exactly3600 remains eligible. A long preceding gap starts a new
confirmation streak. Same raw value otherwise retains its streak; prefix SUM includes
the CURRENT row's forward hold, and confirmed=raw1 AND elapsed>=confirmation. A row
may be marked confirmed using its future interval; this batch API cannot be streamed
with immediate final output. There is no invented trailing interval or EOF completion.

The global rp flag suppresses all summaries if require_proof>=.5 and the entire window
has zero nonnull resolved statuses. For the five fan-gated rules, globally zero nonnull
fan status+command samples also suppresses, even when proof is disabled. Known zeros
are bound evidence, not missing evidence. ECON-2 has no extra global fan suppression.
Internal raw/confirmed diagnostics remain distinguishable from suppressed summary.

## Result proposal

Preserve original nullable sourceSummary fields fault_hours, covered_hours, active_hours,
fault_pct as exact PostgreSQL NUMERIC decimal strings or NULL; no hours-to-seconds
round trip. Instrument exact suppressed held totals before division for common numeric
seconds, with correctly rounded exact-rational projection. NoProof yields null fault
hours/pct and zero covered/active; empty source grouping yields sourceSummary:null.

Propose the same explicitly source-screening status adapter as the reviewed first six:
empty => no_data; global noProof => source_no_run_proof; active<=0 => no_active_time;
otherwise fault iff suppressed fault-held>0 else pass. No 5% sample floor, measurement
quality filter, clipping or canonical coverage threshold. A zero-hold confirmed last
row does not itself make summary fault. Covered can exceed active. This requires policy
approval; it does not imply healthy equipment or full physical assessment.
