# Native SQL rules (SQL0 / SQL1)

The three slice rules are original OBA educational implementations under MIT. Their source witnesses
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

## Catalog compatibility

Schema 0.3 metadata includes the separate pinned Open-FDD PostgreSQL source
profile. Catalog/list/describe operations expose its definitions alongside the
canonical 0.2 cards; a definition is not a native implementation claim. Native
execution in this package remains the canonical 16-rule set. Source-profile
execution fails explicitly until a handwritten kernel and its evidence are
admitted. Declared unavailable cards are excluded from native conformance; a
claimed capability without a kernel must fail.
