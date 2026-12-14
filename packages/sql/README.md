# Native SQL rules (SQL0 / SQL1)

The 16 canonical rules are original OBA educational implementations under MIT. Their source witnesses
and limitations live in the corresponding cards. These SQL files do not call Python rule logic.

## Input and output

Each invocation evaluates one equipment's strictly increasing UTC history, in canonical SI units.
Create `history(equipment_id VARCHAR, timestamp_utc TIMESTAMP WITH TIME ZONE, <roles DOUBLE
PRECISION>)` with the role columns named in harness/run.py. Unused role columns may be null;
required columns must be present. Nonfinite observations are normalized to null by transport.
Reject duplicate/out-of-order/non-UTC timestamps before executing SQL.

Supply a one-row `params` relation with the quoted, case-sensitive parameter columns listed in
harness/run.py. Defaults and bounds come from the card; case overrides are bound SQL values. No rule
file is rendered using a string template. Extra irrelevant parameter columns have zero placeholders
and are never read by that rule. Validate parameter names, numeric types and bounds before execution.

Execute these plain SQL files in order:

1. `rules/<family>/<rule>.inputs.sql` declares role completeness, measured signal and control-event applicability.
2. `lib/timebase.sql` expands timer control events inside eligible held-forward intervals.
3. `lib/history.sql` partitions valid history at off/missing/gap resets.
4. `rules/<family>/<rule>.sql` creates native rule predicates.
5. `lib/confirmation.sql` identifies uninterrupted elapsed-time streaks.
6. `lib/summary.sql` creates coverage and fault totals with explicit not-assessed reasons.

`SELECT * FROM series ORDER BY sample_index` returns every sample's tri-state `raw` and `confirmed`.
`SELECT * FROM summary` returns status, reason, faultSeconds, coveredSeconds and activeSeconds.
The internal timeline view includes synthetic control events; public series retains original rows.
Coverage floors suppress reported fault time while preserving series. A last sample holds no time.

## Verification

```sh
uv run python packages/sql/harness/run.py --rules '*' --out conformance/results/sql-duckdb.json
OBA_POSTGRES_DSN=postgresql://user@localhost/database \
  uv run python packages/sql/harness/run.py --engine postgres --out conformance/results/sql-postgres.json
uv run python scripts/check_sql_portability.py --dsn postgresql://user@localhost/database
```

The harness transports CSV data, binds parameters and compares exact series / stated duration
tolerances. All smoothing, transitions, reset segmentation, confirmation and summary behavior is SQL.
The shared vectors exercise these fragments as part of each rule. Fragment-specific tests are in
packages/sql/tests. Both engines execute the same SQL files. CI includes a PostgreSQL17 service.

G36 mode-change and commissioning stages use the required Unix UTC seconds role
`zone_group_mode_last_changed_at`, supplied as the latest actual change across all served groups.
Missing/nonfinite/future changes are missing evidence. A recent change suppresses raw output while
preserving otherwise complete window history. The half-open commissioning interval
`[testModeStartedAt, testModeStartedAt + testModeDurationSeconds)` temporarily makes mode delay and
confirmation zero; it does not bypass missing inputs, fan proof, gaps, smoothing or startup holdoff.
At expiry normal delays resume with any uninterrupted raw-true streak preserved. Original flatline
semantics do not use these G36-only stages. No internal zone-group classifier is inferred by SQL.

Control-event expansion is native SQL. Test start/end and known mode-suppression expiry split only
original intervals whose full duration is no greater than maxGapSeconds. Event times are unioned
and deduplicated, role observations hold forward, and full-timeline integration accounts for partial
intervals. Ordinary confirmation deadlines are not independently synthesized. No events bridge a
missing-time gap.

## Separate pinned Source profile

Schema 0.3 catalogs expose 31 definitions. The 15 `openfdd.*` source-profile
rules execute only on PostgreSQL 17; DuckDB's all-selector run executes the
16 canonical rules, and a direct Source request on DuckDB is refused. Canonical
SQL conformance still requires both engines; only the exact pinned Source
profile accepts PostgreSQL-only evidence.

`openfdd_profile` preserves the 38 original pinned upstream members byte-for-byte
under their MIT license. The internal package combines those members with OBA
CC-BY-4.0 documentation/metadata and declares `MIT AND CC-BY-4.0`; see its NOTICE.
No new public package release is implied. The reviewed source renderer binds
canonical SI parameters through the explicit adapter and retains original
literal text/type, wire defaults and override keysets. This namespace is
separate from the canonical plain-SQL pipeline above.

Source dispatch precedes canonical preprocessing. It preserves UTC microsecond
text, retrospective row windows, source CASE fallbacks and exact nullable decimal
`sourceSummary` strings. `sourceExecution` captures actual PostgreSQL projections,
wire operands, parameter literals, exact clocks/totals and suppression counters.
The `postgres-cte-projection-v1` policy evaluates independent projections; it is
not an optimizer short-circuit trace or a claim that engine-local capture
availability matches Python/Rust. Original FDD/confirmation/summary CTE expressions
remain pinned. No Python FDD predicate or summary arithmetic implements this API.

Source rules are batch-only. Their common counters/status and CASE false results
must not be interpreted as canonical evidence of healthy equipment. An unavailable
or unknown claimed kernel fails explicitly; missing evidence never verifies it.
