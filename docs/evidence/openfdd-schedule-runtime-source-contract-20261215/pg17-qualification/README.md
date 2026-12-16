# Original PostgreSQL 17.12 source qualification

**CLEAR for these frozen source controls.** The actual original SELECTs agree with all
395 frozen success summaries and all 367 available traces: 3,205 summary-field/list
comparisons, zero differences. The original 28 controls have frozen summaries only;
no absent original trace is claimed checked. Equipment identity and timestamp order/UTC
microseconds were also checked for all 395 executions.

This is additive source qualification of hand packet
`c36a57b5d282626f3a86e810a8303b87cf8882f4`, following the independent source-hand CLEAR
at `/tmp/oba-schedule-runtime-expanded-independent-peer-20261215/review.md`.
Authority remains Open-FDD `16b34032255f76fc4ff527c094c1b63f6f7085bd` and the profile
`openfdd-schedule-runtime-pg17.12-source-v1`. The scope is SCHED-1, SCHED-247,
SCHED-MOTOR-OFFHRS and SHORT-CYCLE only. No native evaluator, production card, schema,
capability, public admission or upstream communication was used. These rules are educational
reference screening logic, not commissioned controls.

## Preserved observations

`first-pg-observations.tar.gz` contains all first source outputs, original rendered query
bytes, literal/type/binding receipts, separate trace projections, intermediate diagnostics,
actual PostgreSQL error observations, representative EXPLAIN VERBOSE plans, executed
harness snapshots and failure/check logs. Its generated `members-manifest.json` pins
every member. Long generated manifests, captured plans and upstream rendered SQL inside
the archive are evidence artifacts, rather than authored source subject to the 500-line limit.
`receipt.json` pins the archive and current harness files; `comparison.json` and
`integrity.json` expose the result without extraction.

The external proof remains at
`/tmp/oba-schedule-runtime-original-pg-proof-20261215`. Actual first SELECT observations
are under `observations-v2/cases/<rule>/<case>/first-original.json`. Decimal PostgreSQL
NUMERIC results retain exact decimal text with type OIDs; float8 outputs retain their
round-trippable Python binary64 representation. Direct trace duration columns retain
NUMERIC decimal text. JSON-decoded intermediate rows are diagnostic only; they are not
the exact-duration comparison input.

Each original SELECT was saved before execution, then its first actual result was written
with exclusive creation before any instrumented query or answer comparison. No original
SELECT result was overwritten or rerun to obtain a preferred verdict. The initial attempt
failed in the client encoder before its first SELECT reached PostgreSQL: the server's
default client encoding was ASCII and the original SQL comments contain Unicode. That
attempt, prepared query, bootstrap outputs and failure log remain under `observations/`
and `first-run.log`. The successful attempt explicitly sets client encoding UTF8, UTC,
and `extra_float_digits=3`, and uses a separate output directory. Setup and type-check
failures are also retained; final Ruff/format and pyrefly checks pass.

Only task-owned database `oba_sched_pgqual_20261215` was created. The pinned helper file
was installed unchanged into its private `fdd` schema, and input tables were connection-local
TEMP `history` tables. No shared helper or application table was changed. Both observation
connections closed and the owned database was dropped after capture; `database-cleanup.log`
records DROP DATABASE and zero remaining matching database names.

## Literal and operand identity

The original renderer was imported only from an isolated copy of the pinned source tree.
All 108 upstream source files in that copy retain their inherited hashes. There was no
runtime/native candidate import. All 395 queries reconstruct byte-exactly from the pinned
template plus the captured renderer literal mapping. In particular the SCHED-1 default
comfort low remains `20.5555556`. Registry `confirm_seconds` overrides travel through
renderer `confirm_min=seconds/60`; the receipt records the actual resulting SQL digits.
No six-decimal `_num` path was substituted.

History uses the upstream PostgreSQL scratch types: text equipment/occupancy,
timestamp with time zone, and double precision numeric roles. Missing adapter roles are
typed NULL columns. Requests retain original byte hashes and exact decimal-text transport
witnesses, including occupancy numeric-to-text conversion. Missing-column raw source
behavior is probed separately below. The source README's PostgreSQL scratch-type section
and `input_contract.json` are retained in the unchanged inherited packet.

Actual type probes and EXPLAIN VERBOSE show:

- EXTRACT epoch, physical holds, SCHED streak sums and SCHED summary arithmetic are
  NUMERIC. Confirmation compares against the original rendered numeric literal.
- Role threshold comparisons coerce their constants to float8. MOTOR's default guard
  is evaluated as NUMERIC `100.0 * 0.5 - 1e-9`, then compared as float8
  `49.999999999`; it was not rewritten as host binary64 multiply/subtract.
- SHORT-CYCLE `u` is float8 while `held_s` and epoch/RANGE values are NUMERIC.
  `u * held_s` and its SUM are float8. The trailing RANGE remains original NUMERIC
  `3599.999`, and final summary float8 casts remain unchanged.

The trace query replaces only the outer summary projection. All original CTE bytes,
windows, defaults and scientific expressions are retained, and every CTE prefix is checked.
The SCHED-1/MOTOR confirmation projection copies the rendered original CASE expression;
the other rules read their original final confirmation field. Extra physical hold
projections distinguish all-history holds from source counted holds. SHORT-CYCLE's
valid-proof neighbor hold remains a separate original intermediate.

## Observed errors and special values

All 130 adapter refusal fixtures are listed as `executedSql:false` and have no case
execution directory. Their proposed adapter policy is independently reviewed upstream
in this packet; this qualification does not claim they are PostgreSQL verdicts.
Separate deliberate raw-source/platform probes actually observed:

| Probe | PostgreSQL observation |
|---|---|
| Raw `1e309` float8 cast and typed proof-role INSERT | `NumericValueOutOfRange`, SQLSTATE `22003`, out of range for double precision |
| Raw `not-a-number` float8 cast and typed proof-role INSERT | `InvalidTextRepresentation`, `22P02`, invalid input syntax for double precision |
| Unchanged SCHED-1 SELECT with missing fixed fan column | `UndefinedColumn`, `42703`, column does not exist |
| float8 `1e308 * 1e308` | `NumericValueOutOfRange`, `22003`, `value out of range: overflow` |
| NUMERIC `power(10,131072)` | `NumericValueOutOfRange`, `22003`, `value overflows numeric format` |
| NUMERIC `1e309` cast to float8 | `NumericValueOutOfRange`, `22003`, out of range for double precision |

Full actual SQL, exception class, SQLSTATE, primary message and diagnostic text are
preserved. Generic overflow probes establish platform behavior, not a claim that an
admitted frozen request causes that error: all 395 admitted SELECTs succeeded.

Actual float8 and NUMERIC NaN comparisons are false for `<=.05`, true for `>.05`.
NUMERIC NaN equals itself. Positive float8 Infinity fails `<=.05`; negative Infinity
satisfies it. The exact helper returns NaN for text `NaN` and NULL for `1e99999` and
`not-a-number`, as observed. This confirms occupancy string source behavior; nonfinite
numeric cells remain adapter refusals. No synthetic error expectation was substituted.

## Unchanged freeze and review limits

Integrity checks cover 17 original packet members, 27 source witnesses, 240 inherited
packet members, 29 expanded metadata pins, all 1,050 request/answer pins, original query
identities, CTE prefixes and all executed request equipment/timestamps. No discrepancy
requires an erratum. Original expected files, historical pending-status documents, pins
and the blind bundle remain unchanged. The source-only blind archive still has SHA256
`473a775c7252de5090f10894323559901ce7b9cb8c74ce34536c63292c0f599b`.
This answer-bearing qualification archive must not be given to future blind authors.

The comparison uses the frozen absolute tolerance `1e-9` for hours/percent and exact
Boolean/microsecond-rational trace comparison. It is evidence for the supplied controls,
not exhaustive proof over all legal inputs. Future native authors still need isolated
blind implementations, first-output freezes, separate unblinding and review before any
admission. No production language checks were run because this change adds source evidence
and standalone observation tools only. The source comparison itself is the relevant
execution/conformance check; Ruff, formatting, pyrefly and offline integrity checks pass.

To reproduce offline, extract the archive to a fresh directory and run `adjudicate.py`
with `--expanded ../expanded-freeze`, `--observations <extract>/observations-v2`, and a
new `--output` path. Run `verify.py` with `--packet ..`, the same observations,
`--blind-archive <unchanged standalone blind archive>`, and another new output path.
Fresh database observations require Python 3.13, psycopg/psycopg-binary 3.3.10, a distinct
owned PG17.12 database, the unchanged inherited upstream tree copied into isolation,
and `observe.py --packet .. --source <isolated upstream> --output <fresh directory>
--dsn <owned database DSN>`. The renderer and helper never run against shared production
resources or in a native candidate environment.
