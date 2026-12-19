# Interval energy agreement

Original OBA teaching source · CC BY 4.0 · named profile `oba-utility-si-pg17.12-v1`

## 1. Plain description

Compare BAS energy with utility interval amounts at exactly matching timestamps. The rule averages every matched absolute difference across the submitted query, then returns a fixed source proxy if that mean is strictly above its limit. It does not estimate hours of faulty operation. [S1]

## 2. Why it matters

A disagreement can prompt a check of meter mapping, scale and measurement boundary before control settings are changed. This screen supplies no energy-savings estimate or commissioned control action. Its number 720 comes from the source output expression, not a measured month's length. [S1] (lines 48–56)

## 3. Applicability

Use one explicitly commissioned meter/equipment scope with independently understood energy observations. The public boundary accepts the card's meter, AHU and heat-pump contexts without inferring that they measure the same physical boundary. Same-scope utility rows with NULL energy are removed. Every BAS-to-utility exact-timestamp match participates, including the Cartesian product of duplicates. There is no nearest-time join, fixed 15-minute resampling or operating-status gate. [S1] (lines 29–46)[S3]

## 4. Inputs and temporal support

| Input | Unit | Temporal meaning |
|---|---|---|
| `utility_si_provided_energy` / bound `electric_energy` | J | An amount consumed directly at this history row's timestamp. It is never differenced as a cumulative counter. |
| `utility_si_forward_power` / bound `electric_power` | W | An alternative current power, held only to the next retained timestamp when the positive gap is at most 3600 s. |
| Scope and row equipment identity | text | Every submitted relation belongs to the one declared equipment scope. Header names alone do not establish this. |

Both history roles are optional. Present energy takes precedence over power, including at a final row, duplicate clock or overgap. A row with both values NULL is removed **before** finding the next timestamp. No final power hold is invented. Nonpositive/overlong gaps use the source fallback 0; this does not invalidate a present energy amount. The Source operating-status exemption is preserved: fan-off metadata does not add a gate. [S1][S2][S3]

The named SI boundary is Policy A: selected J/3600000 becomes kWh; selected W/1000 becomes kW **before** `power_kW * elapsed_seconds /3600`. The interval limit in J is divided by 3600000 before comparison. These are ordered checked PostgreSQL float8 operations, not an algebraic promise that rounding/underflow equals a direct J-domain calculation. The historical source-unit kWh/kW profile remains distinct. [S3][S4]

Utility interval energy is a J amount associated with its supplied exact timestamp. The source does not establish whether that timestamp labels a bin start, bin end or complete interval. A cumulative counter requires a separately justified transformation before using this direct-amount role. [S1] (lines 29–34)[S3]

## 5. Math and operation order

For retained BAS row i, let j(i) be its next retained row and let d_i be their elapsed seconds. Select the provided energy first:

$b_i=E_{i,J}/3600000.$

When energy is NULL, use the forward power fallback only for a positive gap of at most 3600 s:

$b_i=(P_{i,W}/1000)d_i/3600.$

For any other gap, the fallback is 0. These are the source COALESCE and CASE branches; the division, multiplication and division order is material for float8. For each exact-timestamp joined pair (i,k), set `b'_i=COALESCE(b_i,0)` and `u'_k=COALESCE(utility_J/3600000,0)`. Its absolute error is

$e_{ik}=|b'_i-u'_k|.$

Over all joined pairs M, the whole-query mean is

$\mu=\operatorname{AVG}_{(i,k)\in M} e_{ik}.$

The proxy is 720 if the utility-energy table is nonempty and `mu > maeJ/3600000`; otherwise 0. An empty match set gives NULL AVG, whose comparison is not true, so the source branch also returns 0. This is not evidence of agreement. [S1] (lines 36–57)[S4]

| Symbol | Meaning | Unit |
|---|---|---|
| E | Provided row energy, not a counter difference | J |
| P | Forward fallback power | W |
| d | Next retained timestamp minus current timestamp | s |
| b,u,mu | Converted energy and whole-query MAE | kWh |
| maeJ | Public threshold before conversion | J |

## 6. Original diagrams

[Scope and optional direct energy/power inputs (SVG source)](figures/equipment.svg)

[Filter, convert, match, average and strict comparison (SVG source)](figures/logic.svg)

[Irregular completed holds and exact-timestamp error aggregation (SVG source)](figures/aggregation.svg)

These are original explanatory schematics. The third figure shows arithmetic and forward holds, not fabricated raw/confirmed series, holdoff or elapsed fault time. The final provided amount is retained while its power has no final hold. [S1][S3][S4]

## 7. Parameters

| Parameter | Unit | Default | Allowed source-derived range | Basis |
|---|---|---|---|---|
| maeJ | J | 18000000 | 1800000 through 360000000 | Source MAE 5 kWh, range 0.5–100 kWh, converted to J; current card/pinned tuning catalog. |
| Forward gap | s | 3600 | Fixed by this version, not a new tuning field | Original MAX_GAP_HOURS 1; source/runtime defaults. |

The inequality is strict; equality to the threshold does not select 720. Do not move arithmetic to direct J comparisons and call it bit-equivalent to this Policy A. No additional value/year bound is introduced. [S1] (lines 22,52)[S5]

## 8. Worked fault example

The unchanged [fault request](vectors/fault/request.json) has one BAS amount 72000000 J and one utility amount 36000000 J at `2026-01-01T00:00:00Z`, both in `building-A`. No power fallback is needed. Ordered conversion gives BAS 20 kWh and utility 10 kWh; the sole absolute error is 10 kWh and AVG is 10 kWh. The default 18000000 J limit converts to 5 kWh. Since 10>5, the source proxy is 720.0. [S4][S6]

The public nine-field aggregate records `sourceProxy.value=720.0`; the linked typed SQL expectation separately pins its database representation. Measured duration, covered duration, fault percentage and severity are all NULL. The independently pinned [whole expected](vectors/fault/expected.json) and [typed SQL expected](vectors/fault/expected-sql.json) retain those distinctions; no healthy/fault state is added.

For contrast, the boundary vector uses 54000000 J:15−10=5 kWh equals the limit and returns 0. In the irregular vector, 36 kW over 600 s and 1200 s yields 6 and 12 kWh, followed by a final provided 10 kWh. Against utility 10 at each clock, errors 4, 2, 0 average 2 kWh and return 0. These are existing independent vectors, not new generated goldens. [S6]

## 9. False positives and limits

Exact timestamp ties have no secondary sort key. Duplicate rows are not collapsed; floating reductions retain PostgreSQL's ordering/planner obligations rather than a newly imposed deterministic reduction. A scope/unit/temporal-support mismatch can therefore dominate the result. No time completeness, sensor accuracy, billing completeness or acceptable control operation follows from a zero or NULL proxy. Special timestamps, nonfinite values, wide values and backend errors require their actual PostgreSQL semantics; this page does not add finite/year/magnitude caps or replace failures with a numeric verdict. Broader domain, DuckDB and additional carrier qualification remain separate from the fourteen public vectors. [S1][S2][S3][S6]
A timestamp convention mismatch can remove all matches while the source returns 0. More duplicates can change the average by adding more pair weights. The word "interval" does not supply a completeness test or a rolling window; the actual AVG covers the whole submitted match relation. [S1] (lines 36–46)

## 10. Likely causes and next checks

Confirm that both relations describe the same equipment boundary and time basis. Check timestamp labels, clock shifts, duplicate counts, J/W scale and whether energy amounts were accidentally supplied as cumulative counter readings. Review which rows used direct energy versus power fallback and which were removed before LEAD. Compare a small set of independently measured amounts; do not change controls solely from the proxy.

## 11. Variants and related screens

[Monthly agreement](../util-monthly/notes.md) groups BAS amounts by their starting UTC month and compares each supplied bill label; it does not use the interval rule's exact-timestamp MAE. The qualified historical source-unit private profile and old renderer-host API remain separate from the named SI boundary. The unadmitted native Python direct SI draft is not this PostgreSQL implementation and supplies no current public capability. [S2][S4][S5]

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
