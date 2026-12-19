# Monthly energy agreement

Original OBA teaching source · CC BY 4.0 · named profile `oba-utility-si-pg17.12-v1`

## 1. Plain description

Compare the sum of BAS energy assigned to each starting UTC month with each supplied monthly utility bill. Each bill whose positive energy differs by more than the percentage limit contributes 720 to an aggregate proxy. The result is a count-weighted source proxy, not measured fault duration. [S2]

## 2. Why it matters

The comparison can reveal a meter boundary, unit, billing label or allocation problem worth investigating. It does not calculate savings or establish a control fault. Multiplying a number of flagged bills by 720 does not measure the hours in those months; duplicate bills can increase the proxy beyond 720. [S2] (lines 40–59)

## 3. Applicability

Use a single commissioned scope with known history and bill temporal meaning. BAS rows are grouped by `TO_CHAR(timestamp AT TIME ZONE 'UTC','YYYY-MM')`; supplied billing period text matches that group exactly. A qualifying power interval belongs wholly to its starting row's UTC month, even if it crosses the month boundary. It is not split or prorated. Every non-NULL energy bill remains a separate comparison, including duplicate periods. A positive bill with no matching BAS month compares against 0. [S2] (lines 16–52)

There is no fan-running, occupancy or inferred operating-state gate. Nonpositive bill energy takes the source zero-decision branch before percentage division. NULL bill energy is filtered out; an empty bill relation produces NULL SUM and therefore NULL proxy, not 0. [S2] (lines 33–58)

## 4. Inputs and temporal support

| Input | Unit | Temporal meaning |
|---|---|---|
| `utility_si_provided_energy` / bound `electric_energy` | J | An amount consumed directly at this history row's timestamp. It is never differenced as a cumulative counter. |
| `utility_si_forward_power` / bound `electric_power` | W | An alternative current power, held only to the next retained timestamp when the positive gap is at most 3600 s. |
| Scope and row equipment identity | text | Every submitted relation belongs to the one declared equipment scope. Header names alone do not establish this. |

Both history roles are optional. Present energy takes precedence over power, including at a final row, duplicate clock or overgap. A row with both values NULL is removed **before** finding the next timestamp. No final power hold is invented. Nonpositive/overlong gaps use the source fallback 0; this does not invalidate a present energy amount. The Source operating-status exemption is preserved: fan-off metadata does not add a gate. [S1][S2][S3]

The named SI boundary is Policy A: selected J/3600000 becomes kWh; selected W/1000 becomes kW **before** `power_kW * elapsed_seconds /3600`. The interval limit in J is divided by 3600000 before comparison. These are ordered checked PostgreSQL float8 operations, not an algebraic promise that rounding/underflow equals a direct J-domain calculation. The historical source-unit kWh/kW profile remains distinct. [S3][S4]

Utility monthly energy is a J amount for its supplied billing period label. It has a different temporal scope from a history row amount or a timestamp-matched utility interval amount. The label does not prove a complete calendar's coverage. No cumulative counter, unique period or completeness gate is inferred from a role's energy quantity. [S2][S3]

## 5. Math and operation order

Let b_i be the same selected kWh amount shown in the interval page: provided `E_J/3600000` first, otherwise `(P_W/1000)*d/3600` for `0<d<=3600`, otherwise 0. Monthly BAS group B_m is the source SUM of `COALESCE(b_i,0)` for rows starting in UTC month m. For each remaining bill j, let `U_j=bill_J/3600000` and use its exact label m(j):

First set the bill's BAS comparison amount to `C_j=COALESCE(B_m(j),0)`. For a nonpositive bill, r_j is 0 without division. Otherwise compute the percentage difference:

$a_j=|C_j-U_j|/U_j\cdot 100.$

For this positive-bill branch, r_j is 1 when `a_j > p`, otherwise 0. Reduce all per-bill decisions using the source SUM:

$s=\operatorname{SUM}_j r_j.$

The aggregate proxy is

$q=\operatorname{float8}(s)\cdot 720.$

The division precedes multiplication by 100, matching SQL. The nonpositive guard precedes that division. Empty SUM is NULL, so q is NULL for no bills. All provided amount, conversion, grouping and reduction operations retain their actual source/backend error semantics. The formula is an explanation of the defined numeric branches, not a nonfinite/error fallback. [S2][S4]

| Symbol | Meaning | Unit |
|---|---|---|
| E,P,d | Direct row amount, fallback power and next retained gap | J,W,s |
| B | BAS energy allocated to its starting UTC month | kWh |
| U | Converted provided bill amount | kWh |
| p | Percentage limit, not a fraction | percent |
| q | Fixed 720 source proxy | source-fixed-720-proxy |

## 6. Original diagrams

[Separate history amounts, forward power and monthly bill labels (SVG source)](figures/equipment.svg)

[Starting UTC month sum, per-bill comparison and aggregate proxy (SVG source)](figures/logic.svg)

[Irregular holds sum to 28 kWh and match the existing 28 kWh bill (SVG source)](figures/aggregation.svg)

The aggregation diagram replaces a conventional raw/confirmed timing plot because these are not outputs of this rule. It shows actual completed holds and the final provided amount. No confirmation timer, mask, fault state or measured coverage is invented. [S2][S3][S6]

## 7. Parameters

| Parameter | Unit | Default | Allowed source-derived range | Basis |
|---|---|---|---|---|
| deviationPercent | percent | 10 | 2 through 50 | Source UTIL_PCT_ERR/current card and pinned tuning catalog. |
| Forward gap | s | 3600 | Fixed by this version, not a new tuning field | Source MAX_GAP_HOURS 1/runtime defaults. |

Equality to 10 percent does notselect a bad bill. The percentage parameter remains percent through the SI boundary; it is not divided by 100 before the source comparison. Preserve the actual default 10, not an assumed 25. [S2] (lines 23,47)[S5]

## 8. Worked fault example

The unchanged [fault request](vectors/fault/request.json) has one BAS amount 72000000 J on `2026-01-01T00:00:00Z` and one bill 36000000 J labeled `2026-01`, both in `building-A`. Ordered SI conversion yields 20 kWh for BAS and 10 kWh for the bill. That BAS row starts in January UTC, so January B=20. The bill is positive: `abs(20-10)/10*100=100` percent. Since 100>10, its raw aggregate decision is 1 and the source proxy is `float8(1)*720=720.0`. [S2][S4][S6]

The linked typed SQL expectation separately pins the database representation of 720.0. This per-bill internal decision does not create a public raw fault series. The [complete expected aggregate](vectors/fault/expected.json) has nine fields and NULL measured duration, covered duration, fault percentage and severity; [expected SQL](vectors/fault/expected-sql.json) pins its row types. [S6]

The boundary vector uses 39600000 J=11 kWh against 10 kWh:10 percent exactly, hence proxy 0. The missing vector has no eligible BAS row but a positive 10 kWh bill: the matched BAS amount is 0 and deviation 100 percent, hence proxy 720; it is not measured missing-data duration. The irregular vector's 6+12+10=28 kWh matches the bill 100800000 J=28 kWh and returns 0. [S6]

## 9. False positives and limits

Exact timestamp ties have no secondary sort key. Duplicate rows are not collapsed; floating reductions retain PostgreSQL's ordering/planner obligations rather than a newly imposed deterministic reduction. A scope/unit/temporal-support mismatch can therefore dominate the result. No time completeness, sensor accuracy, billing completeness or acceptable control operation follows from a zero or NULL proxy. Special timestamps, nonfinite values, wide values and backend errors require their actual PostgreSQL semantics; this page does not add finite/year/magnitude caps or replace failures with a numeric verdict. Broader domain, DuckDB and additional carrier qualification remain separate from the fourteen public vectors. [S1][S2][S3][S6]
Billing period labels may describe commercial periods that differ from UTC calendar months. Whole allocation to the starting month can move cross-boundary energy away from a prorated bill. Duplicate bills each contribute; neither deduplication nor a month completeness rule is hidden in this screen. A nonpositive bill or NULL proxy does not establish healthy operation. [S2]

## 10. Likely causes and next checks

Check the commissioned meter boundary, timezone convention, bill label and amount units. Inspect cross-month power holds, missing history, direct amount priority and duplicate bills. Compare monthly totals with an independent export before changing thresholds. Ask whether the provided energy is a row amount rather than a counter reading and whether billing periods really align with UTC months.

## 11. Variants and related screens

[Interval agreement](../util-interval/notes.md) performs an exact-timestamp Cartesian join and whole-query MAE; it neither sums bills nor normalizes by bill energy. Historical source-unit kWh/kW qualification does not alone qualify this SI rounding policy. The current named SQL profile is distinct from the unadmitted native Python arithmetic draft and from the original renderer-host API. [S1][S4][S5]

## 12. Provenance and licence

The governing original Open-FDD snapshot is Git `16b34032255f76fc4ff527c094c1b63f6f7085bd`; exact file hashes are in [source-authority.json](../../../spec/utility-si/v1/source-authority.json). Its code witnesses retain MIT. These pages and all six SVGs are original OBA teaching work licensed **CC BY 4.0**; no standards clause, licensed PDF or third-party diagram/style was copied.

- [S1] [Original UTIL-INTERVAL SQL](../../../docs/evidence/openfdd-utility-source-review-20261218/_generated/upstream/sql/fdd/postgres/rules/util_interval_fault.sql), lines 5–57; open-source-code basis. SHA256 `7fe9b17ad4b648a9a0a81ccaec697b376e9ea91bd2d29556eb19b407f073a2da`.
- [S2] [Original UTIL-MONTHLY SQL](../../../docs/evidence/openfdd-utility-source-review-20261218/_generated/upstream/sql/fdd/postgres/rules/util_monthly_fault.sql), lines 5–59; open-source-code basis. SHA256 `4001a8d11307669cdf14221a479e4260b05e7dbeb39fe6087bbf5bd744e759f7`.
- [S3] [Retained history fold](../../../packages/sql/utility_si/fold/eligible-history.sql), lines 3–12, and [local temporal roles](../../../spec/utility-si/v1/role-bindings.json); authored implementation/contract basis. Energy quantity identity alone does not make these inputs cumulative meter observations.
- [S4] Maintained SI kernels: [interval](../../../packages/sql/utility_si/rules/util-interval.sql), lines 4–44; [monthly](../../../packages/sql/utility_si/rules/util-monthly.sql), lines 4–43. Policy A is an explicitly distinct authored SI boundary.
- [S5] Current card parameters and capabilities, the [response contract](../../../spec/utility-si/v1/response.schema.json), and [coverage distinction](../../../spec/utility-si/v1/coverage.json). Default/range lineage is the pinned original tuning_catalog/runtime_defaults plus explicit SI conversion; coverage's older pending prose is not a replacement for the later actual report.
- [S6] [Actual public SQL profile report](../../../conformance/profile-results/utility-si-sql.json), exact 14-case membership/digest. The source packet's `BASIS.json` pins this report, all 56 vector files and the other cited inputs. No new execution is claimed here.

## 13. Implementations and verified scope

The pinned public named profile `oba-utility-si-pg17.12-v1` is implemented for SQL and has seven passing public cases for this rule. It is Level 1 aggregate conformance with additional **whole typed aggregate and raw SQL** comparisons. The saved checks compare full nine-field returns and complete typed SQL rows, including NULLs; each vector links its exact database expectation. The public report is evidence for its exact membership, not a universal-domain proof. [S6]

| Language | Current native status | Scope |
|---|---|---|
| SQL | Implemented in the named PostgreSQL profile | Seven public cases pass for this rule. |
| Python | Not implemented | Installed transport wrapper only; not native Python arithmetic. |
| Rust | Not implemented | No admitted native implementation. |
| R | Not implemented | No admitted native implementation. |
| Axon | Not implemented | No admitted native implementation. |
| CDL | Not implemented | No admitted native implementation. |

PostgreSQL owns the scientific arithmetic. The installed `open_building_analytics.utility_si` Python API supplies transport and physical resource/card gates; it is not native Python arithmetic. Global/default capabilities and the other named language capabilities remain `not_implemented` with null paths. There is no admitted streaming state, browser evaluator or generic series Level 2 claim. Earlier private proofs and the old renderer-host API are separate epochs/interfaces. Existing source-pinned card proposal phrases are not rewritten by this teaching update. [S5][S6]

## 14. Independent downloadable vectors

Each rule has the seven minimum kinds, with actual typed JSON downloads: [healthy](vectors/healthy/request.json), [fault](vectors/fault/request.json), [boundary](vectors/boundary/request.json), [missing](vectors/missing/request.json), [gap](vectors/gap/request.json), [gate_off](vectors/gate_off/request.json), [irregular](vectors/irregular/request.json). Each directory also contains `case.json`, `expected.json` and `expected-sql.json`. Those independent expected bytes remain unchanged. Names such as healthy or fault are vector categories, not new returned states. [S6]

The gate_off vector retains fan-status/command 0 while the utility calculation proceeds, documenting the operating-status exemption. Gap and irregular exercise actual forward-power fallback alongside direct energy. A downstream application should retain the complete returned NULL fields and inspect input coverage separately; it must not manufacture raw/confirmed masks from these aggregates.

[S1]: ../../../docs/evidence/openfdd-utility-source-review-20261218/_generated/upstream/sql/fdd/postgres/rules/util_interval_fault.sql
[S2]: ../../../docs/evidence/openfdd-utility-source-review-20261218/_generated/upstream/sql/fdd/postgres/rules/util_monthly_fault.sql
[S3]: ../../../spec/utility-si/v1/role-bindings.json
[S4]: ../../../packages/sql/utility_si/rules/
[S5]: card.yaml
[S6]: ../../../conformance/profile-results/utility-si-sql.json
