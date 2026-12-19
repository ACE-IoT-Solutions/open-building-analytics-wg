"""Original teaching manuscript and SVG source authoring; no rendering or evaluation."""
from pathlib import Path
from html import escape

OUT = Path(__file__).parent
COMMON_INPUTS = r'''| Input | Unit | Temporal meaning |
|---|---|---|
| `utility_si_provided_energy` / bound `electric_energy` | J | An amount consumed directly at this history row's timestamp. It is never differenced as a cumulative counter. |
| `utility_si_forward_power` / bound `electric_power` | W | An alternative current power, held only to the next retained timestamp when the positive gap is at most3600s. |
| Scope and row equipment identity | text | Every submitted relation belongs to the one declared equipment scope. Header names alone do not establish this. |

Both history roles are optional. Present energy takes precedence over power, including at a final row, duplicate clock or overgap. A row with both valuesNULL is removed **before** finding the next timestamp. No final power hold is invented. Nonpositive/overlong gaps use the source fallback0; this does not invalidate a present energy amount. The Source operating-status exemption is preserved: fan-off metadata does not add a gate. [S1][S2][S3]

The named SI boundary is PolicyA: selectedJ/3600000 becomeskWh; selectedW/1000 becomeskW **before** `power_kW * elapsed_seconds /3600`. The interval limit inJ is divided by3600000 before comparison. These are ordered checked PostgreSQL float8 operations, not an algebraic promise that rounding/underflow equals a directJ-domain calculation. The historical source-unitkWh/kW profile remains distinct. [S3][S4]
'''
COMMON_LIMITS = '''Exact timestamp ties have no secondary sort key. Duplicate rows are not collapsed; floating reductions retain PostgreSQL's ordering/planner obligations rather than a newly imposed deterministic reduction. A scope/unit/temporal-support mismatch can therefore dominate the result. No time completeness, sensor accuracy, billing completeness or acceptable control operation follows from a zero orNULL proxy. Special timestamps, nonfinite values, wide values and backend errors require their actual PostgreSQL semantics; this page does not add finite/year/magnitude caps or replace failures with a numeric verdict. Broader domain, DuckDB and additional carrier qualification remain separate from the fourteen public vectors. [S1][S2][S3][S6]'''
COMMON_IMPLEMENTATIONS = '''The pinned public named profile `oba-utility-si-pg17.12-v1` is implemented forSQL and has seven passing public cases for this rule. It is Level1 aggregate conformance with additional **whole typed aggregate and rawSQL** comparisons. The saved checks include full nine-field returns, fetchedSQL columnOIDs, NUMERIC tuples/scale or float8 bits, andNULLs. The public report is evidence for its exact membership, not a universal-domain proof. [S6]

PostgreSQL owns the scientific arithmetic. The installed `open_building_analytics.utility_si` Python API supplies transport and physical resource/card gates; it is not nativePython arithmetic. Global/default capabilities and the other named language capabilities remain `not_implemented` withnull paths. There is no admitted streaming state, browser evaluator or generic seriesLevel2 claim. Earlier private proofs and the old renderer-hostAPI are separate epochs/interfaces. Existing source-pinned card proposal phrases are not rewritten by this teaching update. [S5][S6]'''
COMMON_PROVENANCE = '''The governing original Open-FDD snapshot is Git`16b34032255f76fc4ff527c094c1b63f6f7085bd`; exact file hashes are in [source-authority.json](../../../spec/utility-si/v1/source-authority.json). Its code witnesses retainMIT. These pages and all sixSVGs are original OBA teaching work licensed **CC BY4.0**; no standards clause, licensedPDF or third-party diagram/style was copied.

- [S1] [OriginalUTIL-INTERVAL SQL](../../../docs/evidence/openfdd-utility-source-review-20261218/_generated/upstream/sql/fdd/postgres/rules/util_interval_fault.sql), lines5–57; open-source-code basis. SHA256`7fe9b17ad4b648a9a0a81ccaec697b376e9ea91bd2d29556eb19b407f073a2da`.
- [S2] [OriginalUTIL-MONTHLY SQL](../../../docs/evidence/openfdd-utility-source-review-20261218/_generated/upstream/sql/fdd/postgres/rules/util_monthly_fault.sql), lines5–59; open-source-code basis. SHA256`4001a8d11307669cdf14221a479e4260b05e7dbeb39fe6087bbf5bd744e759f7`.
- [S3] [Retained history fold](../../../packages/sql/utility_si/fold/eligible-history.sql), lines3–12, and [local temporal roles](../../../spec/utility-si/v1/role-bindings.json); authored implementation/contract basis. Energy quantity identity alone does not make these inputs cumulative meter observations.
- [S4] Maintained SI kernels: [interval](../../../packages/sql/utility_si/rules/util-interval.sql), lines4–44; [monthly](../../../packages/sql/utility_si/rules/util-monthly.sql), lines4–43. PolicyA is an explicitly distinct authored SI boundary.
- [S5] Currentcard parameters and capabilities, the [response contract](../../../spec/utility-si/v1/response.schema.json), and [coverage distinction](../../../spec/utility-si/v1/coverage.json). Default/range lineage is the pinned originaltuning_catalog/runtime_defaults plus explicit SI conversion; coverage's older pending prose is not a replacement for the later actual report.
- [S6] [Actual publicSQL profile report](../../../conformance/profile-results/utility-si-sql.json), exact14-case membership/digest. The source packet's `BASIS.json` pins this report, all56 vector files and the other cited inputs. No new execution is claimed here.
'''
COMMON_VECTORS = '''Each rule has the seven minimum kinds, with actual typedJSONdownloads rather than dummyCSV: [healthy](vectors/healthy/request.json), [fault](vectors/fault/request.json), [boundary](vectors/boundary/request.json), [missing](vectors/missing/request.json), [gap](vectors/gap/request.json), [gate_off](vectors/gate_off/request.json), [irregular](vectors/irregular/request.json). Each directory also contains `case.json`, `expected.json` and `expected-sql.json`. Those independent expectedbytes remain unchanged. Names such ashealthy orfault are vector categories, not new returned states. [S6]

The gate_off vector retains fan-status/command0 while the utility calculation proceeds, documenting the operating-status exemption. Gap andirregular exercise actual forward-powerfallback alongside directenergy. A downstream application should retain the complete returnedNULL fields and inspect input coverage separately; it must not manufacture raw/confirmed masks from these aggregates.'''

INTERVAL = r'''# Interval energy agreement

Original OBA teaching source · CC BY4.0 · named profile `oba-utility-si-pg17.12-v1`

## 1. Plain description

Compare BAS energy with utility interval amounts at exactly matching timestamps. The rule averages every matched absolute difference across the submitted query, then returns a fixed sourceproxy if that mean is strictly above its limit. It does not estimate hours of faulty operation. [S1]

## 2. Why it matters

A disagreement can prompt a check of meter mapping, scale and measurement boundary before control settings are changed. This screen supplies no energy-savings estimate or commissioned control action. Its number720 comes from the source output expression, not a measured month's length. [S1:48–56]

## 3. Applicability

Use one explicitly commissioned meter/equipment scope with independently understood energy observations. The public boundary accepts the card's meter,AHU andheatpump contexts without inferring that they measure the same physical boundary. Same-scope utility rows withNULL energy are removed. Every BAS-to-utility exact-timestamp match participates, including the Cartesian product of duplicates. There is no nearest-time join, fixed15-minute resampling or operating-status gate. [S1:29–46][S3]

## 4. Inputs and temporal support

''' + COMMON_INPUTS + r'''
Utility interval energy is a J amount associated with its supplied exact timestamp. The source does not establish whether that timestamp labels a binstart, binend or complete interval. A cumulative counter requires a separately justified transformation before using this direct-amount role. [S1:29–34][S3]

## 5. Math and operation order

For retained BAS rowi, letj(i) be its next retained row and letd_i be their elapsedseconds. The source-selectedkWh quantity is

\[
b_i=\operatorname{COALESCE}\left(E_{i,J}/3600000,\;\begin{cases}(P_{i,W}/1000)d_i/3600&0<d_i\le3600\\0&\text{otherwise.}\end{cases}\right).
\]

Thedivision, multiplication anddivision order shown is material forfloat8. For all exact-timestamp joinedpairsM, let`u=utility_J/3600000` and

\[
\mu=\operatorname{AVG}_{(i,k)\in M}|\operatorname{COALESCE}(b_i,0)-\operatorname{COALESCE}(u_k,0)|.
\]

The proxy is720 if the utility-energy table is nonempty and`mu > maeJ/3600000`; otherwise0. An emptymatch set givesNULLAVG, whose comparison is nottrue, so the source branch also returns0. This is not evidence of agreement. [S1:36–57][S4]

| Symbol | Meaning | Unit |
|---|---|---|
| E | Provided row energy, not a counterdifference | J |
| P | Forward fallback power | W |
| d | Next retained timestamp minus currenttimestamp | s |
| b,u,mu | Convertedenergy and whole-queryMAE | kWh |
| maeJ | Public threshold before conversion | J |

## 6. Original diagrams

![Scope and optional direct energy/power inputs](figures/equipment.svg)

![Filter, convert, match, average and strict comparison](figures/logic.svg)

![Irregular completed holds and exact-timestamp error aggregation](figures/aggregation.svg)

These are original explanatory schematics. The third figure shows arithmetic and forwardholds, not fabricatedraw/confirmedseries, holdoff or elapsedfaulttime. The finalprovidedamount is retained while its power has no finalhold. [S1][S3][S4]

## 7. Parameters

| Parameter | Unit | Default | Allowed source-derived range | Basis |
|---|---|---|---|---|
| maeJ | J | 18000000 | 1800000 through360000000 | SourceMAE5kWh, range0.5–100kWh, converted toJ; currentcard/pinnedtuning catalog. |
| Forward gap | s | 3600 | Fixed by this version, not a new tuning field | OriginalMAX_GAP_HOURS1; source/runtime defaults. |

The inequality is strict; equality to the threshold does notselect720. Do not move arithmetic to directJ comparisons and call it bit-equivalent to this PolicyA. No additional value/year bound is introduced. [S1:22,52][S5]

## 8. Worked fault example

The unchanged [fault request](vectors/fault/request.json) has oneBAS amount72000000J and oneutility amount36000000J at`2026-01-01T00:00:00Z`, both in`building-A`. No powerfallback is needed. Ordered conversion givesBAS20kWh andutility10kWh; the sole absoluteerror is10kWh andAVGis10kWh. The default18000000J limit converts to5kWh. Since10>5, the sourceproxy is720.0. [S4][S6]

TheSQL row's proxy is NUMERIC`720.0` with scaleone (OID1700), whereas the public nine-field aggregate contains numeric`sourceProxy.value=720.0`. Measured duration, covered duration, faultpercentage andseverity are allNULL. The independently pinned [whole expected](vectors/fault/expected.json) and [typedSQL expected](vectors/fault/expected-sql.json) retain those distinctions; no healthy/faultstate is added.

For contrast, theboundaryvector uses54000000J:15−10=5kWh equals the limit andreturns0. In theirregularvector,36kW over600s and1200s yields6 and12kWh, followed by a finalprovided10kWh. Againstutility10 at eachclock, errors4,2,0 average2kWh andreturn0. These are existing independentvectors, not new generatedgoldens. [S6]

## 9. False positives and limits

''' + COMMON_LIMITS + r'''
A timestamp convention mismatch can remove allmatches while the source returns0. More duplicates can change the average by adding morepairweights. The word"interval" does not supply a completeness test or a rollingwindow; the actualAVGcovers the whole submittedmatchrelation. [S1:36–46]

## 10. Likely causes and next checks

Confirm that both relations describe the same equipment boundary and timebasis. Check timestamp labels, clock shifts, duplicatecounts, J/Wscale and whether energy amounts were accidentally supplied as cumulativecounter readings. Review which rows useddirectenergy versuspowerfallback and which were removed beforeLEAD. Compare a small set of independently measured amounts; do not change controls solely from theproxy.

## 11. Variants and related screens

[Monthly agreement](../util-monthly/notes.md) groups BAS amounts by their startingUTCmonth and compares each supplied billlabel; it does not use the interval rule's exact-timestampMAE. The qualified historicalsource-unit privateprofile and oldrendererhostAPI remain separate from the namedSI boundary. The unadmitted nativePython directSI draft is not this PostgreSQL implementation and supplies no current publiccapability. [S2][S4][S5]

## 12. Provenance and licence

''' + COMMON_PROVENANCE + r'''
## 13. Implementations and verified scope

''' + COMMON_IMPLEMENTATIONS + r'''
## 14. Independent downloadable vectors

''' + COMMON_VECTORS

MONTHLY = r'''# Monthly energy agreement

Original OBA teaching source · CC BY4.0 · named profile `oba-utility-si-pg17.12-v1`

## 1. Plain description

Compare the sum of BAS energy assigned to each startingUTCmonth with each supplied monthlyutilitybill. Each bill whose positiveenergy differs by more than the percentage limit contributes720 to an aggregateproxy. The result is a count-weighted sourceproxy, not measuredfaultduration. [S2]

## 2. Why it matters

The comparison can reveal a meterboundary, unit, billinglabel or allocation problem worth investigating. It does not calculate savings or establish a control fault. Multiplying a number of flaggedbills by720 does not measure the hours in those months; duplicatebills can increase theproxy beyond720. [S2:40–59]

## 3. Applicability

Use a single commissioned scope with known history and billtemporalmeaning. BAS rows are grouped by`TO_CHAR(timestamp AT TIME ZONE 'UTC','YYYY-MM')`; supplied billingperiodtext matches that group exactly. A qualifying powerinterval belongs wholly to its startingrow'sUTCmonth, even if it crosses the monthboundary. It is not split or prorated. Every nonNULLenergybill remains a separatecomparison, includingduplicateperiods. A positivebill with no matchingBASmonth compares against0. [S2:16–52]

There is no fan-running, occupancy or inferredoperatingstate gate. Nonpositivebillenergy takes the source0decision branch beforepercentage division. NULLbillenergy is filteredout; an empty billrelation producesNULLSUM and thereforeNULLproxy, not0. [S2:33–58]

## 4. Inputs and temporal support

''' + COMMON_INPUTS + r'''
Utility monthlyenergy is a J amount for its suppliedbillingperiodlabel. It has a different temporal scope from a historyrow amount or a timestamp-matched utilityinterval amount. The label does not prove a complete calendar's coverage. No cumulativecounter, uniqueperiod or completeness gate is inferred from a role'senergyquantity. [S2][S3]

## 5. Math and operation order

Letb_i be the same selectedkWh amount shown in the intervalpage: provided`E_J/3600000` first, otherwise`(P_W/1000)*d/3600` for`0<d<=3600`, otherwise0. MonthlyBASgroupB_m is the sourceSUMof`COALESCE(b_i,0)` for rows startinginUTCmonthm. For each remainingbillj, let`U_j=bill_J/3600000` and use its exactlabelm(j):

\[
r_j=\begin{cases}0&U_j\le0\\1&|\operatorname{COALESCE}(B_{m(j)},0)-U_j|/U_j\cdot100>p\\0&\text{otherwise,}\end{cases}\qquad
q=\operatorname{float8}(\operatorname{SUM}_j r_j)\cdot720.
\]

The division precedes multiplicationby100, matchingSQL. The nonpositive guard precedes that division. EmptySUMisNULL, so q isNULLfor nobills. Allprovidedamount, conversion, grouping and reduction operations retain their actualsource/backenderrorsemantics. The formula is an explanation of the definednumericbranches, not a nonfinite/errorfallback. [S2][S4]

| Symbol | Meaning | Unit |
|---|---|---|
| E,P,d | Direct rowamount, fallbackpower and nextretainedgap | J,W,s |
| B | BASenergy allocated to its startingUTCmonth | kWh |
| U | Convertedprovidedbillamount | kWh |
| p | Percentage limit, not a fraction | percent |
| q | Fixed720sourceproxy | source-fixed-720-proxy |

## 6. Original diagrams

![Separate history amounts, forward power and monthly billlabels](figures/equipment.svg)

![StartingUTCmonth sum, perbill comparison and aggregateproxy](figures/logic.svg)

![Irregular holds sum to28kWh and match the existing28kWhbill](figures/aggregation.svg)

The aggregationdiagram replaces a conventionalraw/confirmedtimingplot because these are not outputs of this rule. It shows actualcompletedholds and the finalprovidedamount. No confirmationtimer, mask, faultstate or measuredcoverage is invented. [S2][S3][S6]

## 7. Parameters

| Parameter | Unit | Default | Allowed source-derived range | Basis |
|---|---|---|---|---|
| deviationPercent | percent | 10 | 2 through50 | SourceUTIL_PCT_ERR/currentcard and pinnedtuningcatalog. |
| Forward gap | s | 3600 | Fixed by this version, not a new tuning field | SourceMAX_GAP_HOURS1/runtime defaults. |

Equality to10percent does notselect a badbill. The percentage parameter remainspercent through theSI boundary; it is not divided by100 before the sourcecomparison. Preserve the actualdefault10, not an assumed25. [S2:23,47][S5]

## 8. Worked fault example

The unchanged [fault request](vectors/fault/request.json) has oneBASamount72000000J on`2026-01-01T00:00:00Z` and onebill36000000J labeled`2026-01`, both in`building-A`. OrderedSIconversion yields20kWh forBAS and10kWh for thebill. That BASrow starts inJanuaryUTC, soJanuaryB=20. The bill ispositive: `abs(20-10)/10*100=100`percent. Since100>10, itsrawaggregate decision is1 and the sourceproxy is`float8(1)*720=720.0`. [S2][S4][S6]

TheSQLproxy isfloat8 (OID701; bits`4086800000000000`). This perbillinternaldecision does not create a publicrawfaultseries. The [completeexpectedaggregate](vectors/fault/expected.json) has ninefields andNULL measured duration, covered duration, faultpercentage andseverity; [expectedSQL](vectors/fault/expected-sql.json) pins itsrowtypes. [S6]

Theboundaryvector uses39600000J=11kWhagainst10kWh:10percent exactly, henceproxy0. Themissingvector has noeligibleBASrow but apositive10kWhbill: the matchedBASamount is0 anddeviation100percent, henceproxy720; it is not measuredmissingdata duration. Theirregularvector's6+12+10=28kWhmatches thebill100800000J=28kWh andreturns0. [S6]

## 9. False positives and limits

''' + COMMON_LIMITS + r'''
Billingperiodlabels may describe commercial periods that differ fromUTCcalendarmonths. Wholeallocation to the startingmonth can move crossboundaryenergy away from a proratedbill. Duplicatebills eachcontribute; neither deduplication nor a monthcompleteness rule is hidden in thisscreen. A nonpositivebill orNULLproxy does not establish healthyoperation. [S2]

## 10. Likely causes and next checks

Check the commissionedmeterboundary, timezoneconvention, billlabel and amountunits. Inspect crossmonthpowerholds, missinghistory, directamountpriority andduplicatebills. Compare monthlytotals with an independentexport beforechangingthresholds. Ask whether the providedenergy is a rowamount ratherthan a counterreading and whetherbillingperiods really align withUTCmonths.

## 11. Variants and related screens

[Interval agreement](../util-interval/notes.md) performs an exacttimestampCartesianjoin andwholequeryMAE; it neither sums bills nor normalizes bybillenergy. Historicalsource-unitkWh/kW qualification does not alone qualify thisSIroundingpolicy. The currentnamedSQLprofile is distinct from the unadmittednativePython arithmeticdraft and from the originalrendererhostAPI. [S1][S4][S5]

## 12. Provenance and licence

''' + COMMON_PROVENANCE + r'''
## 13. Implementations and verified scope

''' + COMMON_IMPLEMENTATIONS + r'''
## 14. Independent downloadable vectors

''' + COMMON_VECTORS

# Editorial spacing only; mathematical literals and frozen vectors are not rewritten.
WORDS = {
    "namedSQL":"named SQL", "sourceproxy":"source proxy", "fixed720":"fixed 720",
    "measuredfaultduration":"measured fault duration", "same-scope":"same-scope",
    "utilitybill":"utility bill", "startingUTCmonth":"starting UTC month",
    "startingrow":"starting row", "billtemporalmeaning":"bill temporal meaning",
    "NULLenergy":"NULL energy", "NULLbillenergy":"NULL bill energy",
    "NULLSUM":"NULL SUM", "NULLproxy":"NULL proxy", "NULLAVG":"NULL AVG",
    "allmatches":"all matches", "emptymatch":"empty match", "billrelation":"bill relation",
    "nonNULLenergybill":"non-NULL energy bill", "duplicateperiods":"duplicate periods",
    "positivebill":"positive bill", "matchingBASmonth":"matching BAS month",
    "source0decision":"source zero-decision", "powerinterval":"power interval",
    "timestamp-matched":"timestamp-matched", "billingperiod":"billing period",
    "startinginUTCmonth":"starting in UTC month", "startingin":"starting in",
    "Powerfallback":"Power fallback", "powerfallback":"power fallback",
    "directenergy":"direct energy", "directamountpriority":"direct amount priority",
    "providedamount":"provided amount", "rowamount":"row amount", "counterreading":"counter reading",
    "counterdifference":"counter difference", "nextretainedgap":"next retained gap",
    "nextretainedrow":"next retained row", "currenttimestamp":"current timestamp",
    "Power":"Power", "sourceSUMof":"source SUM of", "remainingbill":"remaining bill",
    "percentage division":"percentage division", "actualsource/backenderrorsemantics":"actual source/backend error semantics",
    "definednumericbranches":"defined numeric branches", "nonfinite/errorfallback":"nonfinite/error fallback",
    "Thedivision":"The division", "material forfloat8":"material for float8",
    "exact-timestamp joinedpairs":"exact-timestamp joined pairs", "utility-energy table":"utility-energy table",
    "orderedSIconversion":"ordered SI conversion", "OrderedSIconversion":"Ordered SI conversion",
    "divisionthen":"division then", "multiplicationby100":"multiplication by 100",
    "nobills":"no bills", "sourcecomparison":"source comparison", "strictcomparison":"strict comparison",
    "positiveenergy":"positive energy", "percentage limit":"percentage limit",
    "faultstate":"fault state", "fault-hand":"fault-hand", "raw/confirmedseries":"raw/confirmed series",
    "raw/confirmedtimingplot":"raw/confirmed timing plot", "actualcompletedholds":"actual completed holds",
    "confirmationtimer":"confirmation timer", "measuredcoverage":"measured coverage",
    "SQLproxy":"SQL proxy", "SQL row":"SQL row", "SQL columnOIDs":"SQL column OIDs",
    "completeexpectedaggregate":"complete expected aggregate", "expectedSQL":"expected SQL",
    "rawfaultseries":"raw fault series", "ninefields":"nine fields", "onebill":"one bill",
    "oneBASamount":"one BAS amount", "oneBAS":"one BAS", "oneutility":"one utility",
    "thebill":"the bill", "forBAS":"for BAS", "BASrow":"BAS row", "JanuaryB":"January B",
    "BAS20kWh":"BAS 20 kWh", "utility10kWh":"utility 10 kWh", "limit converts to5kWh":"limit converts to 5 kWh",
    "absoluteerror":"absolute error", "AVGis10kWh":"AVG is 10 kWh", "default18000000J":"default 18000000 J",
    "sole absolute":"sole absolute", "SQLprofile":"SQL profile", "nativePython":"native Python",
    "publiccapability":"public capability", "public named profile":"public named profile",
    "globalcapability":"global capability", "global/default":"global/default",
    "profile-v3":"profile-v3", "card/pinnedtuning":"card/pinned tuning",
    "currentcard/pinnedtuning":"current card/pinned tuning", "currentcard":"current card",
    "pinnedtuningcatalog":"pinned tuning catalog", "originaltuning_catalog":"original tuning_catalog",
    "percentage parameter remainspercent":"percentage parameter remains percent", "source/runtime":"source/runtime",
    "default10":"default 10", "assumed25":"assumed 25", "to10percent":"to 10 percent",
    "badbill":"bad bill", "basicalgebra":"basic algebra", "workedenvelope":"worked envelope",
    "wholequeryMAE":"whole-query MAE", "rollingwindow":"rolling window",
    "inputcoverage":"input coverage", "queryMAE":"query MAE", "pairweights":"pair weights",
    "state is":"state is", "a zero/nullproxy":"a zero/NULL proxy", "orNULL":"or NULL",
    "nonpositivebill":"nonpositive bill", "nonpositive-bill":"nonpositive-bill",
    "meterboundary":"meter boundary", "amountunits":"amount units", "timezoneconvention":"timezone convention",
    "billlabel":"bill label", "billscope":"bill scope", "clock shifts":"clock shifts",
    "billinglabel":"billing label", "duplicatecounts":"duplicate counts", "crossmonthpowerholds":"cross-month power holds",
    "missinghistory":"missing history", "duplicatebills":"duplicate bills", "monthlytotals":"monthly totals",
    "independentexport":"independent export", "beforechangingthresholds":"before changing thresholds",
    "whetherbillingperiods":"whether billing periods", "UTCmonths":"UTC months",
    "UTCcalendarmonths":"UTC calendar months", "Wholeallocation":"Whole allocation",
    "crossboundaryenergy":"cross-boundary energy", "proratedbill":"prorated bill",
    "eachcontribute":"each contribute", "monthcompleteness":"month completeness",
    "thisscreen":"this screen", "healthyoperation":"healthy operation",
    "exacttimestampCartesianjoin":"exact-timestamp Cartesian join", "billenergy":"bill energy",
    "Historicalsource-unit":"Historical source-unit", "historicalsource-unit":"historical source-unit",
    "namedSI":"named SI", "SIroundingpolicy":"SI rounding policy", "SI boundary":"SI boundary",
    "unadmittednativePython":"unadmitted native Python", "arithmeticdraft":"arithmetic draft",
    "originalrendererhostAPI":"original renderer-host API", "oldrendererhostAPI":"old renderer-host API",
    "wholetyped":"whole typed", "publicreport":"public report", "publiccase":"public case",
    "fourteen public vectors":"fourteen public vectors", "nine-field":"nine-field",
    "downloadablefault":"downloadable fault", "samephysical":"same physical",
    "NULL fields":"NULL fields", "allNULL":"all NULL", "rootcard":"root card",
    "Exacttimestamp":"Exact timestamp", "bytimestamp":"by timestamp", "fan-off":"fan-off",
    "fixed15-minute":"fixed 15-minute", "timers":"timers", "single commissioned":"single commissioned",
    "power_kW":"power_kW", "electricenergy":"electric energy", "sampleby":"sample by",
    "scopedBAS":"scoped BAS", "wholeaggregate":"whole aggregate", "reductionorder":"reduction order",
    "newlyimposed":"newly imposed", "currentSQL":"current SQL", "thresholdJ":"threshold J",
    "forwardholds":"forward holds", "completedholds":"completed holds", "directJ":"direct J",
    "same timebasis":"same time basis", "timebasis":"time basis", "J/Wscale":"J/W scale",
    "NULLSUM":"NULL SUM", "Emptysum":"Empty sum", "EmptySUM":"Empty SUM",
    "TheSQL":"The SQL", "Thebill":"The bill", "Theboundaryvector":"The boundary vector",
    "theboundaryvector":"the boundary vector", "Themissingvector":"The missing vector",
    "themissingvector":"the missing vector", "theirregularvector":"the irregular vector",
    "Theirregularvector":"The irregular vector", "against10kWh":"against 10 kWh",
    "proxy720":"proxy 720", "proxy0":"proxy 0", "andreturns0":"and returns 0",
    "andreturn0":"and return 0", "anddeviation":"and deviation", "BASamount":"BAS amount",
    "measuredmissingdata":"measured missing-data", "new generatedgoldens":"new generated goldens",
    "minimumkinds":"minimum kinds", "typedJSONdownloads":"typed JSON downloads",
    "dummyCSV":"dummy CSV", "expectedbytes":"expected bytes", "sourceproxy":"source proxy",
    "healthy orfault":"healthy or fault", "vectorcategories":"vector categories",
    "fan-status/command0":"fan-status/command 0", "forward-powerfallback":"forward-power fallback",
    "alongside directenergy":"alongside direct energy", "downstream application":"downstream application",
    "retain the complete returnedNULL":"retain the complete returned NULL", "inputcoverage":"input coverage",
    "commissionedcontrol":"commissioned control", "faultduration":"fault duration",
    "canonicalSI":"canonical SI", "source-unitkWh/kW":"source-unit kWh/kW",
    "rawSQL":"raw SQL", "Level1":"Level 1", "seriesLevel2":"series Level 2", "NUMERIC tuples":"NUMERIC tuples",
    "profile `":"profile `", "andNULLs":"and NULLs", "new tuning field":"new tuning field",
    "inJ":"in J", "tokWh":"to kWh", "becomeskWh":"becomes kWh", "becomeskW":"becomes kW",
    "selectedJ":"selected J", "selectedW":"selected W", "amount72000000J":"amount 72000000 J",
    "amount36000000J":"amount 36000000 J", "54000000J":"54000000 J", "39600000J":"39600000 J",
    "100800000J":"100800000 J", "afterLEAD":"after LEAD", "beforeLEAD":"before LEAD",
}
import re

def polish(text):
    for before, after in WORDS.items():
        text=text.replace(before,after)
    text=re.sub(r'(?<![\w/])(\d+(?:\.\d+)?)(kWh|kW|percent)(?![\w])',r'\1 \2',text)
    text=re.sub(r'\[S([12]):([^]]+)\]',r'[S\1] (lines \2)',text)
    text += "\n\n[S1]: ../../../docs/evidence/openfdd-utility-source-review-20261218/_generated/upstream/sql/fdd/postgres/rules/util_interval_fault.sql\n[S2]: ../../../docs/evidence/openfdd-utility-source-review-20261218/_generated/upstream/sql/fdd/postgres/rules/util_monthly_fault.sql\n[S3]: ../../../spec/utility-si/v1/role-bindings.json\n[S4]: ../../../packages/sql/utility_si/rules/\n[S5]: card.yaml\n[S6]: ../../../conformance/profile-results/utility-si-sql.json\n"
    extra = {
        "andheatpump":"and heat-pump", "withNULL":"with NULL", "valuesNULL":"values NULL",
        "at most3600s":"at most 3600 s", "fallback0":"fallback 0", "divided by3600000":"divided by 3600000",
        "binstart":"bin start", "binend":"bin end", "rowi":"row i", "letj(i)":"let j(i)",
        "letd_i":"let d_i", "elapsedseconds":"elapsed seconds", "anddivision":"and division",
        "pairsM":"pairs M", "and`":"and `", "is720":"is 720", "otherwise0":"otherwise 0",
        "givesNULL":"gives NULL", "nottrue":"not true", "returns0":"returns 0", "Convertedenergy":"Converted energy",
        "fabricatedraw":"fabricated raw", "elapsedfaulttime":"elapsed fault time", "finalprovided":"final provided",
        "finalhold":"final hold", "doesnotselect720":"does not select 720", "at`":"at `", "in`":"in `",
        "givesBAS":"gives BAS", "andutility":"and utility", "is10":"is 10", "Since10":"Since 10",
        "scaleone":"scale one", "faultpercentage":"fault percentage", "andseverity":"and severity",
        "uses54000000":"uses 54000000", "over600s":"over 600 s", "and1200s":"and 1200 s",
        "yields6":"yields 6", "and12kWh":"and 12 kWh", "Againstutility10":"Against utility 10",
        "eachclock":"each clock", "errors4,2,0":"errors 4, 2, 0", "average2kWh":"average 2 kWh",
        "independentvectors":"independent vectors", "morepair":"more pair", "word\"interval\"":"word \"interval\"",
        "actualAVGcovers":"actual AVG covers", "submittedmatchrelation":"submitted match relation",
        "cumulativecounter":"cumulative counter", "useddirect":"used direct", "versuspower":"versus power",
        "theproxy":"the proxy", "exact-timestampMAE":"exact-timestamp MAE", "privateprofile":"private profile",
        "directSI":"direct SI", "retainMIT":"retain MIT", "sixSVGs":"six SVGs", "licensedPDF":"licensed PDF",
        "Currentcard":"Current card", "publicSQL":"public SQL", "fetchedSQL":"fetched SQL", "withnull":"with null",
        "hostAPI":"host API", "kind":"kind", "such ashealthy":"such as healthy",
        "fan-status/command0":"fan-status/command 0", "allreturned":"all returned",
        "monthboundary":"month boundary", "suppliedbillingperiodlabel":"supplied billing-period label",
        "UTCmonthm":"UTC month m", "eachbill":"each bill", "exactlabelm(j)":"exact label m(j)",
        "isNULLfor":"is NULL for", "heldpower":"held power", "shown in the intervalpage":"shown in the interval page",
        "a nonfinite/error fallback":"a nonfinite/error fallback", "beforepercentage":"before percentage",
        "computedproxy":"computed proxy", "rawaggregate":"raw aggregate", "perbillinternaldecision":"per-bill internal decision",
        "maskseries":"mask series", "anddeviation100":"and deviation 100", "bill100800000":"bill 100800000",
        "source-unitkWh":"source-unit kWh", "public named":"public named", "one commissioned":"one commissioned",
        "finite/year":"finite/year", "filterbefore":"filter before", "NULL energybill":"NULL energy bill",
        "wholetyped":"whole typed", "equalsto":"equals to", "bill ispositive":"bill is positive",
        "BASamount is0":"BAS amount is 0", "andreturns":"and returns", "also0":"also 0",
    }
    for a,b in extra.items():
        text=text.replace(a,b)
    parts=re.split(r'(`[^`]*`|\]\([^)]*\))',text)
    for i,part in enumerate(parts):
        if part.startswith('`') or part.startswith(']('):
            continue
        part=re.sub(r'([a-z])([A-Z])',r'\1 \2',part)
        part=re.sub(r'(?<=[a-zA-Z])(?=\d)', ' ', part)
        part=re.sub(r'(?<=\d)(?=[A-Za-z])', ' ', part)
        part=part.replace('[S 1]','[S1]').replace('[S 2]','[S2]').replace('[S 3]','[S3]').replace('[S 4]','[S4]').replace('[S 5]','[S5]').replace('[S 6]','[S6]')
        parts[i]=part
    result=''.join(parts)
    final_words={
        'Postgre SQL':'PostgreSQL','Duck DB':'DuckDB','k Wh':'kWh','k W':'kW','float 8':'float8',
        'mae J':'maeJ','deviation Percent':'deviationPercent','SHA 256':'SHA256',
        'monthlyutility':'monthly utility','aggregateproxy':'aggregate proxy','flaggedbills':'flagged bills',
        'by`':'by `','periodtext':'period text','UTCmonth':'UTC month','non NULL':'non-NULL',
        'separatecomparison':'separate comparison','includingduplicate':'including duplicate',
        'inferredoperatingstate':'inferred operating-state','filteredout':'filtered out',
        'monthlyenergy':'monthly energy','suppliedbilling':'supplied billing','periodlabel':'period label',
        'historyrow':'history row','utilityinterval':'utility interval','uniqueperiod':'unique period',
        "role'senergyquantity":"role's energy quantity",'Letb_i':'Let b_i','selectedkWh':'selected kWh',
        'provided`':'provided `','otherwise`':'otherwise `','for`':'for `','BASgroup':'BAS group',
        'monthm':'month m','billj':'bill j','let`':'let `','of`':'of `','SUMis':'SUM is','Allprovided':'All provided',
        'fallbackpower':'fallback power','BASenergy':'BAS energy','Convertedprovidedbillamount':'Converted provided bill amount',
        'perbill':'per-bill','kWhbill':'kWh bill','aggregationdiagram':'aggregation diagram',
        'conventionalraw':'conventional raw','doesnotselect':'does not select','actualdefault':'actual default',
        'on`':'on `','labeled`':'labeled `','`percent':'` percent','itsraw':'its raw','is`':'is `',
        'isfloat8':'is float8','bits`':'bits `','publicraw':'public raw','itsrowtypes':'its row types',
        'kWhagainst':'kWh against','henceproxy':'hence proxy','noeligible':'no eligible',
        'apositive':'a positive','kWhmatches':'kWh matches','Billingperiodlabels':'Billing-period labels',
        'startingmonth':'starting month','Duplicatebills':'Duplicate bills','commissionedmeter':'commissioned meter',
        'andduplicate':'and duplicate','providedenergy':'provided energy','ratherthan':'rather than',
        'whetherbilling':'whether billing','andwhole-query':'and whole-query','bybill':'by bill',
        'currentnamed':'current named','unadmittednative':'unadmitted native','exact 14-case':'exact 14-case',
        'all 56':'all 56','meter,AHU':'meter, AHU','numbe r':'number','number720':'number 720',
        'to J':'to J','through 360000000':'through 360000000','convertedenergy':'converted energy',
        'and elapsed':'and elapsed','rows withNULL':'rows with NULL','NUMERIC`':'NUMERIC `',
        'numeric`':'numeric `','vector,36':'vector, 36','billenergy':'bill energy',
    }
    for a,b in final_words.items(): result=result.replace(a,b)
    result=result.replace('/v 1/','/v1/').replace('Git`','Git `').replace('SHA256`','SHA256 `')
    result=result.replace('andirregular','and irregular').replace('through360000000','through 360000000')
    result=re.sub(r'`([^`]*)`',lambda m:'`'+m.group(1).strip()+'`',result)
    result=result.replace('doesnotselect','does not select').replace('[S6]\n## 14.', '[S6]\n\n## 14.')
    result=re.sub(r'!\[([^]]+)\]\(([^)]+)\)',r'[\1 (SVG source)](\2)',result)
    result=re.sub(r'\\\[\n(.*?)\n\\\]',lambda m:'$'+m.group(1).replace('\n',' ')+'$',result,flags=re.S)
    for a,b in {'doesnotselect': 'does not select', 'Billingperiod': 'Billing period', 'rather than dummy CSV': '', 'typed JSON downloads :': 'typed JSON downloads:', "The SQL row's proxy is NUMERIC `720.0` with scale one (OID 1700), whereas the public nine-field aggregate contains numeric `sourceProxy.value=720.0`.": 'The public nine-field aggregate records `sourceProxy.value=720.0`; the linked typed SQL expectation separately pins its database representation.', 'The saved checks include full nine-field returns, fetched SQL column OIDs, NUMERIC tuples/scale or float8 bits, and NULLs.': 'The saved checks compare full nine-field returns and complete typed SQL rows, including NULLs; each vector links its exact database expectation.'}.items(): result=result.replace(a,b)
    result=re.sub(r'The SQL proxy is\s*float8 \(OID 701; bits\s*`4086800000000000`\)\.', 'The linked typed SQL expectation separately pins the database representation of 720.0.',result)
    result=result.replace('PostgreSQL owns the scientific arithmetic.','| Language | Current native status | Scope |\n|---|---|---|\n| SQL | Implemented in the named PostgreSQL profile | Seven public cases pass for this rule. |\n| Python | Not implemented | Installed transport wrapper only; not native Python arithmetic. |\n| Rust | Not implemented | No admitted native implementation. |\n| R | Not implemented | No admitted native implementation. |\n| Axon | Not implemented | No admitted native implementation. |\n| CDL | Not implemented | No admitted native implementation. |\n\n'+'PostgreSQL owns the scientific arithmetic.')
    return result

for name, text in [('util-interval', INTERVAL), ('util-monthly', MONTHLY)]:
    p = OUT / 'pages' / name
    (p / 'figures').mkdir(parents=True, exist_ok=True)
    (p / 'notes.md').write_text(polish(text))


def svg(name, kind, title, description, shapes):
    body = f'''<svg xmlns="http://www.w3.org/2000/svg" width="940" height="340" viewBox="0 0 940 340" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>
<metadata>Original OBA teaching source. CC BY 4.0. No evaluator or renderer used.</metadata>
<style>text{{font-family:system-ui,sans-serif;fill:#18384a;font-size:16px}}.title{{font-size:23px;font-weight:650}}.small{{font-size:14px}}.box{{fill:#edf5f5;stroke:#246574;stroke-width:2}}.note{{fill:#fff7dc;stroke:#9b7425;stroke-width:2}}.line{{stroke:#246574;stroke-width:2;fill:none}}</style>
<defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0 0L9 4.5L0 9" fill="#246574"/></marker></defs>
<rect width="940" height="340" fill="white"/><text x="26" y="33" class="title">{escape(title)}</text>
{shapes}
<text x="26" y="321" class="small">Educational screening aggregate · no control command · no measured fault duration · CC BY 4.0</text>
</svg>\n'''
    (OUT / 'pages' / name / 'figures' / (kind + '.svg')).write_text(body)

svg('util-interval', 'equipment', 'Interval agreement: one commissioned boundary',
    'Optional direct energy J or forward power W from BAS, and utility interval energy J, remain separate observations. Exact matching timestamps connect the datasets. No actuator is controlled.', '''
<rect class="box" x="28" y="68" width="270" height="144" rx="8"/>
<text x="48" y="99">BAS history · one scope</text><text x="48" y="132">Provided row amount [J]</text><text x="48" y="162">or forward fallback [W]</text><text x="48" y="192" class="small">Both roles optional; never counter deltas</text>
<rect class="box" x="643" y="68" width="270" height="144" rx="8"/>
<text x="663" y="99">Utility interval records</text><text x="663" y="132">Provided amount [J]</text><text x="663" y="162">Supplied timestamp</text><text x="663" y="192" class="small">No bin duration inferred</text>
<path class="line" d="M298 137H365M643 137H578" marker-end="url(#arrow)"/>
<rect class="note" x="365" y="98" width="213" height="90" rx="8"/><text x="385" y="128">Exact timestamp join</text><text x="385" y="156" class="small">Every duplicate pair counts</text>
<text x="46" y="258">Scope, temporal support and units require commissioning; headers alone are insufficient.</text>
''')
svg('util-interval', 'logic', 'Whole-query MAE: ordered stages',
    'Filter both-null history before LEAD. Select direct energy or qualifying positive forward hold, apply SI conversion, match non-null utility amounts, average absolute errors and compare strictly to threshold. Fixed proxy is 720 or zero.', '''
<rect class="box" x="25" y="65" width="275" height="70" rx="7"/><text x="42" y="93">1 Filter both-null history</text><text x="42" y="118" class="small">Then LEAD ordered only by timestamp</text>
<rect class="box" x="330" y="65" width="275" height="70" rx="7"/><text x="347" y="93">2 Provided J / 3600000 first</text><text x="347" y="118" class="small">Else (W / 1000) × d / 3600; 0 &lt; d ≤ 3600</text>
<rect class="box" x="635" y="65" width="280" height="70" rx="7"/><text x="651" y="93">3 Exact timestamp matches</text><text x="651" y="118" class="small">Keep Cartesian duplicate multiplicity</text>
<path class="line" d="M300 100H325M605 100H630M776 135V169" marker-end="url(#arrow)"/>
<rect class="box" x="635" y="175" width="280" height="70" rx="7"/><text x="651" y="204">4 AVG absolute error</text><text x="651" y="229" class="small">All matches in this query; not a timer</text>
<rect class="note" x="25" y="175" width="580" height="70" rx="7"/><text x="43" y="204">5 Strict MAE &gt; maeJ / 3600000 → source proxy 720</text><text x="43" y="229" class="small">Otherwise 0, including no matches; never infer healthy or covered time</text>
<path class="line" d="M635 210H610" marker-end="url(#arrow)"/>
<text x="42" y="282">NUMERIC scale-one SQL proxy; duration, coverage and percentage remain NULL.</text>
''')
svg('util-interval', 'aggregation', 'Existing irregular vector: holds and pair errors',
    'At 00:00 and 00:10, 36 kW is held for 600 and 1200 seconds, producing 6 and 12 kWh. At 00:30 direct energy gives 10 kWh and no final power hold. Utility 10 kWh at each timestamp produces errors 4, 2, 0 and mean 2, below default 5.', '''
<path class="line" d="M90 93H850"/>
<path class="line" d="M90 80V106M360 80V106M850 80V106"/>
<text x="58" y="68">00:00</text><text x="328" y="68">00:10</text><text x="818" y="68">00:30 UTC</text>
<text x="130" y="130">36 kW × 600 s / 3600 = 6 kWh</text><text x="444" y="130">36 kW × 1200 s / 3600 = 12 kWh</text>
<text x="52" y="170">BAS at start:</text><text x="192" y="170">6 kWh</text><text x="453" y="170">12 kWh</text><text x="742" y="170">10 kWh direct</text>
<text x="52" y="200">Utility:</text><text x="192" y="200">10 kWh</text><text x="453" y="200">10 kWh</text><text x="742" y="200">10 kWh</text>
<text x="52" y="230">Absolute error:</text><text x="192" y="230">4 kWh</text><text x="453" y="230">2 kWh</text><text x="742" y="230">0 kWh</text>
<rect class="note" x="45" y="249" width="850" height="45" rx="7"/><text x="62" y="277">AVG(4, 2, 0) = 2 kWh ≤ 5 kWh → proxy 0. Final power has no forward hold.</text>
''')
svg('util-monthly', 'equipment', 'Monthly agreement: two temporal supports',
    'History amounts or forward power belong to their starting UTC month. Supplied monthly bill amounts belong to exact billing labels. Both must refer to the same commissioned equipment boundary, with no assumed cumulative meter ontology.', '''
<rect class="box" x="28" y="67" width="335" height="145" rx="8"/>
<text x="47" y="99">BAS history · one scope</text><text x="47" y="131">Direct row energy [J] has priority</text><text x="47" y="162">Forward fallback power [W]</text><text x="47" y="191" class="small">Whole hold allocated to starting UTC month</text>
<rect class="box" x="578" y="67" width="335" height="145" rx="8"/>
<text x="597" y="99">Utility monthly bill records</text><text x="597" y="131">Provided energy amount [J]</text><text x="597" y="162">Exact supplied billingPeriod label</text><text x="597" y="191" class="small">Duplicate bills remain separate records</text>
<path class="line" d="M363 136H573" marker-end="url(#arrow)"/>
<text x="388" y="116" class="small">UTC month total</text>
<rect class="note" x="58" y="242" width="825" height="49" rx="7"/><text x="76" y="272">Meter identity and J units do not establish period completeness or counter semantics.</text>
''')
svg('util-monthly', 'logic', 'Per-bill decisions become a fixed source proxy',
    'Filter before LEAD, select direct energy or valid forward hold, sum by starting UTC month, keep non-null energy bills, left join labels. Nonpositive bills contribute zero before division. Each remaining deviation strictly above the percentage limit contributes one. Sum times 720 has no duration meaning.', '''
<rect class="box" x="26" y="65" width="418" height="74" rx="7"/><text x="43" y="94">BAS: filter → LEAD → energy or power</text><text x="43" y="121" class="small">Ordered SI conversion; SUM by starting UTC YYYY-MM</text>
<rect class="box" x="493" y="65" width="420" height="74" rx="7"/><text x="511" y="94">Bills: remove NULL energy only</text><text x="511" y="121" class="small">Keep duplicates and exact supplied period labels</text>
<path class="line" d="M235 139V169M704 139V169" marker-end="url(#arrow)"/>
<rect class="note" x="95" y="175" width="752" height="79" rx="7"/><text x="112" y="202">Bill LEFT JOIN month total; missing BAS uses 0</text><text x="112" y="229" class="small">Nonpositive bill → 0 first; else abs(BAS − bill) / bill × 100 &gt; limit → 1</text>
<path class="line" d="M470 254V269" marker-end="url(#arrow)"/>
<text x="162" y="291">float8(SUM decisions) × 720 · empty bills → NULL · not elapsed hours</text>
''')
svg('util-monthly', 'aggregation', 'Existing irregular vector: January total 28 kWh',
    'Within January UTC, 36 kW forward holds yield 6 and 12 kWh, followed by direct 10 kWh at the final row. All 28 kWh belongs to January, matching the 100800000 J bill. No interval is split or extended after the final row.', '''
<path class="line" d="M90 91H850"/><path class="line" d="M90 78V104M360 78V104M850 78V104"/>
<text x="53" y="65">00:00</text><text x="326" y="65">00:10</text><text x="809" y="65">00:30 UTC</text>
<text x="124" y="130">600 s → 6 kWh</text><text x="493" y="130">1200 s → 12 kWh</text>
<text x="54" y="171">January BAS: 6 + 12 + final direct 10 = 28 kWh</text>
<text x="54" y="202">January bill: 100800000 J / 3600000 = 28 kWh</text>
<rect class="note" x="47" y="226" width="850" height="60" rx="7"/><text x="64" y="252">abs(28 − 28) / 28 × 100 = 0% ≤ default 10% → proxy 0</text><text x="64" y="275" class="small">All allocation uses the starting UTC month. Final power has no forward hold.</text>
''')
