# C3 first AHU batch: source contract, not delivered cards

This read-only proposal covers 15 Open-FDD AHU variants at commit `16b34032255f76fc4ff527c094c1b63f6f7085bd`. It does not author cards, native predicates or golden outputs. The registry has 89 records; static inspection finds 83 `CookbookRule` declarations. `FC13-SAT-HIGH` maps to cookbook `FC13`; six other registry summaries lack cookbook declarations. Only 41 registry records name `pandas_function`, so a null field does not establish absence of a cookbook implementation.

Primary numerical authority is the pinned PostgreSQL template rendered using `tuning_catalog.json`, `runtime_defaults.json` and `render_rule.py`. Registry metadata, notebook display math, direct cookbook fallback constants and full cookbook-runner defaults are distinct witnesses. All 15 cookbook functions exist. Proposed stable page IDs are `openfdd.fc1` through `openfdd.fc15`, matching existing G36 cross-links; retain exact upstream ID `FC13-SAT-HIGH` and its declared alias `FC13` in provenance.

Source objects were extracted from the already pinned Git object database to `/tmp/oba-c3-ahu-source-20261214`. `source-pins.json` pins the original bytes. Static declaration/metadata inspection is not an upstream oracle execution. No numerical AST was evaluated.

## Coordinates and notation

Temperatures are current provided history values in °C: M=MAT, R=RAT, O=own intake OAT, S=SAT, SP=current own-AHU SAT setpoint. There is no trailing temperature mean in these templates, despite some upstream descriptions saying "avg". P=duct pressure Pa, PSP=its setpoint, V=fan-speed command percent. D=OA damper command percent, C=cooling command percent, H=heating command percent. Fan start/stop command and status are numeric 0/1 signals, separate from V. EC/LC are dedicated cooling-coil entering/leaving air temperatures; EH/LH are dedicated heating-coil entering/leaving temperatures.

Let eX be the source sensor allowances; f is the positive supply-fan rise. `RSS(a,b)=sqrt(a*a+b*b)`. Let E=5% economizer minimum, U=90% economizer-full threshold, C_on=1%, C_inactive=10%, H_on=1%, full heating/cooling=90%, unless overridden by the pinned tuner. These are threshold proxies, not canonical G36 topology/endpoints or measured damper positions.

## Per-condition stateless predicate and explicit gate differences

All predicates are additionally wrapped by their source run-proof/operational logic and source confirmation/summary stages. Comparisons below preserve the literal operator and side grouping.

| Page | Primary SQL file under `sql/fdd/postgres/rules/` | Hand-read predicate after source preprocessing | G36 comparison / notable counterpart difference |
|---|---|---|---|
| fc1 | fc1_duct_static_low.sql | P < PSP−eP AND V >= 100−eV | Current pressure, not a mean. Defaults eP=29.8608Pa, eV=13pp, confirmation 300s; G36 uses25Pa/5pp and separate averaging. Inline SQL comment about status for full-fan is stale: executable code uses fan-speed command. |
| fc2 | fc2_mat_low.sql | M+eM < min(R−eR,O−eO) | Both SQL and pandas choose the error-adjusted minimum. Notebook raw-first branch is a different interpretation. No actual temperature averaging. |
| fc3 | fc3_mat_high.sql | M−eM > max(R+eR,O+eO) | Adjusted maximum, current inputs; additional full startup row window in SQL. |
| fc4 | fc4_os_hunting.sql | max(entries into each source state in the UTC clock hour) > delta_os_max | Retrospective clock-hour per-destination counts, not G36 trailing total transitions. Source states and SQL/pandas construction differ; see below. |
| fc5 | fc5_sat_cold_heating.sql | H>H_on AND S+eS <= M−eM+f | Actual heating command proxy, not supplied canonical state 1. Current S/M, inclusive equality. |
| fc6 | fc6_oa_frac_mismatch.sql | abs(R−O)>=guard AND abs((M−R)/NULLIF(O−R,0)−design/total)*100 > airflow_error | Current temperatures, fixed design minimum and aggregate VAV total flow. SQL does not clamp estimated fraction; pandas clips it below at 0. SQL requires a nonnull fan command even if status proves running. |
| fc7 | fc7_sat_low_heating.sql | S < SP−eS AND H>=full_heating | H defaults90%, not99%; no 0–100 eligibility filter. SQL uses full startup row window and no mode_stable CTE. |
| fc8 | fc8_sat_mat_econ.sql | D>E AND C<C_inactive AND abs((S−f)−M)>RSS(eS,eM) | Instantaneous actuator proxies, not exact OS2; current S/M. |
| fc9 | fc9_oa_sat_sp_econ.sql | D>E AND C<C_inactive AND O−eO > SP−f+eS | No measured SAT/MAT; proxies and current O. |
| fc10 | fc10_mat_oa_clg.sql | C>C_on AND D>U AND abs(M−O)>RSS(eM,eO) | Full OA is strict >90%, not exact canonical full endpoint. |
| fc11 | fc11_oa_sat_sp_clg.sql | C>C_on AND D>U AND O+eO < SP−f−eS | Strict source proxy for mechanical/full-OA region. |
| fc12 | fc12_sat_mat_clg.sql | C>C_on AND (S−eS)−f > M+eM AND (D<=E OR D>U) | Strict >, unlike later-public G36 inclusive >=; excludes the intermediate damper region. |
| fc13 | sat_high_fault.sql | C>=full_cooling AND S>SP+eS AND (D<=E OR D>U) | Source ID FC13-SAT-HIGH, alias FC13; full cooling90%, no canonical command-domain eligibility. |
| fc14 | fc14_chw_coil_dt_inactive.sql | C<C_inactive AND (D>E OR H>H_on) AND EC−LC >= RSS(eEC,eLC)+f | Dedicated coil ports only; source PLUS differs from later public p/G36 canonical MINUS. Global own-fan check applies in SQL. Cookbook heating branch additionally tests fan > 0 internally. |
| fc15 | fc15_hw_coil_dt_inactive.sql | H<=H_on AND (((D>E) AND C<C_inactive) OR (C>C_on AND D<=E) OR (C>C_on AND D>U)) AND LH−EH >= RSS(eEH,eLH)+f | Dedicated heating-coil ports, positive rise. Unknown H stays unknown in preprocessing and makes CASE raw 0, never silently closed. |

SQL h-CTE coalesces D/C to 0 for fc8–13; fc14 coalesces C/D/H to 0; fc15 coalesces D/C but preserves nullable H; fc7 coalesces H to0. FC4 does not coalesce these commands before its CASE classifier. FC5 preserves nullable H. Preserve these literal differences instead of imposing canonical current-required/unknown eligibility.

## Defaults and controls

The SQL tuning catalog's independent sensor errors are 0.638888889K; fan rise 0.305555556K; FC6 guard 2.777777778K, mismatch 15 percentage points, design 2359.735L/s. FC4 delta_os_max=5, not7. Confirmation is 300s for FC1, 3600s for FC4, 600s otherwise. All 15 use fixed sample-based coverage floor 5%; max forward gap 3600s and fan-on threshold 0.05 come from runtime defaults. Fixed per-rule mode/startup constants are source data, not additional user tuners under the source one-timer contract.

`controls.json` records the exact tuners, defaults, limits, source units, placeholders, aliases and internal constants. It is metadata extracted from the pinned catalog, not an authored card. Actual rendering overlays runtime defaults with internal constants and tuners, then applies explicit legacy master precedence: explicit mix_tol updates unsupplied per-sensor eps values; explicit supply_tol updates eps_sat unless eps_sat was explicitly supplied. Defaults alone do not trigger the masters.

Do not equate SQL defaults with cookbook fallback/runner literals. Cookbook EPS_TEMP_PARAM uses 0.638889; direct-function MIX_TOL/SUPPLY_TOL use 0.6388888889; fan fallback is 0.3055555556. Cookbook FC6 guard fallback/default is 2.777778. Cooker normalization converts percent actuator controls to fractions, except RAW_PERCENT_KEYS such as eps_airflow. The full runner adds operational gates and parameter alias resolution; calling fcN directly is not the complete pandas rule.

## FC4 exact SQL construction

For each row: fan not proven on =>state 0; else C>0.1 =>state 3; else D>0.5 =>state 2; else H>0 =>state 4; else state 1. Constants0.1 and 0.5 are literal SQL values on percent-wire commands, not the E/U tuners and not silently scaled to10/50%. Priority is C, then D, then H. Missing commands fall through the CASE. These labels mean source minOA/economizer/mechanical/heating and must not be passed to the canonical five-state classifier.

Count entries only in the sequence filtered to resolved run-proof-on rows when that gate is enabled. The first proven row is not an entry; later nonzero states count when different from the previous proven state. LAG is not partitioned by hour and does not reset on gaps. Attribute each entry to its destination row's clock hour, then join completed hour counts back to every row of that hour. Thus raw flags can depend on later observations. State 0 is not counted as a destination. A transition across skipped unproven rows can still count once if the last and next proven states differ.

Pandas constructs four overlapping indicator columns with H/C zero predicates and a5% damper threshold, counts indicator entries including an initial true indicator, then flags whole clock hours. It has no equivalent minOA indicator for H=C=0,D<=5%. Simultaneous heating/cooling and small damper commands can therefore diverge. These are counterpart differences to preserve/report, not silently repair.

## Source prerequisites and remaining proposal gates

New role bindings need explicit own fan start/stop command, resolved operating_status, optional operating_mode_status, own intake OAT and OA damper command, aggregate terminal-unit total flow, and four dedicated coil-port temperature roles. Do not alias coil ports to MAT/SAT or to the broader G36 reference-station extensions. The pinned total-flow role explicitly has aggregate scope and L/s source-wire units. Its OBA canonical role is m³/s; the explicit one-way SI→wire adapter supplies identical admitted wire values to native and oracle, with f64 strict-boundary effects recorded.

`profile-proposal.md` proposes the versioned pipeline/result contract; `hand-arithmetic.md` supplies independently written source-stage arithmetic before any new native implementation. Root/peer approval is needed before cards, normative vectors or schema/runtime edits. No Open-FDD page is delivered by these source files, and no maintainer outreach occurred.
