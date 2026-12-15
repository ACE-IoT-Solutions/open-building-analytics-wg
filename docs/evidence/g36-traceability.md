# G36 source traceability

Source inspection: 2026-12-13–14. Public addenda, accepted representative Open-FDD code and LBNL
Buildings structure are the evidence path. The user explicitly accepts Open-FDD as faithful and
representative. A licensed guideline copy is not a prerequisite to continuing this implementation;
no general compliance claim follows from passing educational screening vectors.

## Public witnesses

The SHA256-pinned `g36-2018-u` public addendum supplies multi-zone AFDD amendments in §5.16.14.
Its §5.16.14.6 defines rolling input averages and a previous-60-minute state-change window;
Table 5.16.14.7 supplies tuning defaults; Table 5.16.14.8 identifies fault-condition applicability.
These locators refer to amended numbering, not struck-out text. No table or clause text is copied.

Open-FDD is pinned at `16b34032255f76fc4ff527c094c1b63f6f7085bd`, distinct from its v 5.1.0 tag's
commit. Its `docs/rules/defaults-g36.md`, registry and math tables provide a public representative
cross-check, including an explicit distinction between shipped defaults and published G36 values.

LBNL Buildings is pinned at 13.0.1, commit `3a4069890867437c9d23780f289de1d01d68d442`.
Twelve inspected source files and their hashes are in `spec/upstream/lbnl-buildings.lock.json`.
`lbnl-buildings-g36-audit.md` records exact locators, operator differences and the fact that this
release's inspected multi-zone VAV package does not supply FC1/FC4 AFDD predicates.

| Card or behavior | Direct witness | OBA interpretation and exact limit |
|---|---|---|
| FC1 pressure predicate | `g36-2018-u` §5.16.14.6, Tables 5.16.14.7–8; Open-FDD G36 default audit | Averaged pressure below current setpoint minus 25 Pa; measured pressure uses a full five-minute mean by default. |
| FC1 full-load predicate | Same addendum/default audit | Command at least 99% minus 5 percentage points =94%. Open-FDD FC1's shipped rule instead uses 100−13=87%; they are variants. |
| FC1 physical input roles | LBNL `MultiZone/VAV/SetPoints/SupplyFan.mo` lines 97–118; controller input declarations | Pressure inPa, fan-speed command distinct from run proof. LBNL command fraction converts to OBA percent at binding boundary. |
| FC2 low mixed-air bound | `g36-2018-u` Tables 5.16.14.7–8; pinned Open-FDD SQL/Pandas | Apply each allowance before min: M+eM < min(R−eR,O−eO). Independent means default300s; all states, no state input. |
| FC3 high mixed-air bound | Same witnesses | Apply allowances before max: M−eM > max(R+eR,O+eO). Strict comparison; equality is healthy. |
| FC2/FC3 temperature reference | Addendum SI allowance distinction; explicit OBA role extension | MAT3K/RAT1K/local OAT1K; shared outdoor reference requires explicit3K and external binding provenance. The upstream intake role remains local. |
| FC4 count | `g36-2018-u` §5.16.14.6, Tables 5.16.14.7–8 | More than 7 transitions in a trailing hour; initial observation is not a transition. Window endpoints and missing/gap resets are made explicit in the OBA contract. |
| FC4 applicability | Addendum u diagnostic-state table | Preclassified AHU operating states 1–5; invalid codes, including fractions, are missing evidence. The rule consumes supplied states; the separately tested classifier/binding utility remains outside its numeric predicate. |
| FC5 supply/mixed-air consistency | `g36-2018-u` Table 5.16.14.8; `g36-2021-p` PDFpage11 corroborates the inclusive glyph | SATmean+1K <= MATmean−3K+fanRise, state1 only; both means default300s, confirmation1800s. Equality is a fault. |
| FC5 fan placement | Public addendum placement note and explicit OBA commissioning interpretation | Positive RHS fan rise defaults1K for the assumed sensor pair. A zero setting when the fan lies outside that pair requires documented placement; it is not a replacement published default. |
| FC6 thermal fraction and target | `g36-2018-u` §5.16.14.6(b/c), Tables5.16.14.7–8; `g36-2021-p` PDFpages9/12 | Current M/R/O thermal percentage versus current active minimum divided by actual total flow; strict mismatch above30 percentage points. Independent R/O means supply only the separation guard, default at least6K; states1/4. |
| FC6 unavailable evidence | Explicit OBA staged-operands/context policy | Failed eligibility is unassessed, preserving banks/activation/active time while clearing confirmation. Exactly zero denominator, nonpositive total or negative minimum fail eligibility; finite fractions outside0–100 and minimum above total remain unclamped. |
| FC7 full heating | Addendum u/p Table5.16.14.8 FC7 and HC input definition | SATmean < current own-AHU SATSP−SAT error, with current heating command at least99%, state1. Command domain0–100%; no inferred fraction or feedback fallback. Omit if the heating coil is structurally absent. |
| FC8 free-cooling consistency | Same table FC8 and placement note | Absolute SATmean−fanRise−MATmean exceeds RSS of SAT/MAT allowances; strict both directions, state2, omit if MAT structurally absent. Default errors1K/3K and fan rise1K; independent300s means. |
| FC9 free-cooling target | Same table FC9 and SI reference defaults | OATmean−OAT error > current SATSP−fanRise+SAT error, state2. No measured SAT/MAT or heating-command input; SAT error remains a parameter. Explicit local1K/shared3K outdoor allowance. |
| State versus zone-group mode | LBNL `Types/OperationModes/package.mo`, plus addendum's separate state and mode concepts | The seven zone-group modes are distinct from FC4's five diagnostic states. FC4 must not receive `uOpeMod` directly. |
| Time-weighted averaging | LBNL `CDL/Reals/MovingAverage.mo` | Complete-window integral semantics agree with OBA held-forward means. LBNL partial startup differs; OBA warmup is unknown. |
| Alarm persistence | Public addendum; Open-FDD default audit; LBNL `CDL/Logical/TrueDelay.mo` | OBA1800 s confirmation counts only subsequent confirmed intervals; startuptrue is delayed explicitly. Default LBNL `delayOnInit=false` differs. |
| Mode-change suppression | Addendum/Open-FDD default audit | Distinct 1800 s zone-group suppression uses latest actual change across all served groups, with exact expiry events between observations. Startup holdoff remains independently 0. |
| Commissioning expiry | Addendum/Open-FDD default audit | Bounded 7200 s override zeros mode and alarm delays only, then restores them exactly at the timer event; warmup, proof, missing and gaps remain in force. |
| `oba.sensor.flatline` | `oba-original` | Original normalized trailing-range teaching example; not an ASHRAE condition or a universal sensor-health test. |

## Variant distinctions

At the exact Open-FDD pin, generated FC1 registry data specifies pressure allowance 29.8608 Pa,
fan error 13 percentage points, confirmation 300 s and instantaneous input comparisons. Its math
uses `100−eps_vfd_spd`. These values do not replace the public G36-derived defaults above.

At that pin, FC4 uses clock-hour entries into individual derived states, a maximum-per-state
criterion, shipped limit 5 and confirmation 3600 s. This differs from OBA's trailing elapsed-hour
total-transition count. Its registry marks the case SQL screening; no pandas twin is promised
for this exact snapshot. Treating the representative source as trusted does not erase these
published and version-specific differences.

The other public witnesses (`g36-2021-p`, `g36-2024-e`, `g36-2024-h`, `g36-2024-k`) are retrieved
and hashed. Their application to later catalog families still needs per-rule review, as does the
single-zone inventory. Broader content must cite the witness actually inspected rather than
assuming one equipment sequence establishes every G36 condition.

The timing implementation is independently exercised by mode-boundary, prior-observation change,
missing/future aggregate, startup-holdoff non-bypass, sparse event and default two-hour expiry
vectors. Sparse control events integrate summaries while original-only series remain faithful
to the observed timestamps. See spec/semantics.md for explicit OBA resolutions of restoration
and sparse-sampling edges not fully specified by source prose.

## FC02/FC03 batch review

The [draft source receipt](fc02-fc03-draft-review.md) records pinned artifact hashes and scoped
independent arithmetic reviews. Open-FDD notebook math chooses a raw source first; its actual
SQL and Pandas choose adjusted bounds. Only the notebook interpretation is contradicted by
the unequal-error counterexamples. No blanket native-upstream discrepancy is claimed.

Each card has52 independently authored vectors before native implementation, including
raw-versus-mean discrimination, independent sensor holes, strict boundaries, default300/1800s
timing,7200s commissioning expiry, future mode evidence and sparse control events. The original
three cards retain their earlier behavior. That batch increased the locally implemented
multi-zone set to four of15; subsequent batches below extend it without completing the catalog.

The additional LBNL illustration remains open: the
[single-duct archive audit](lbnl-sdahu-source-integrity.md) found byte-identical positive/negative
outdoor-bias scenario files. That simulation artifact is not used as a fault-verdict oracle.

## FC05 batch review

The [FC05 draft review](fc05-draft-review.md) records65 hand-derived cases and independent
source/arithmetic review before native implementation. The [native receipt](fc05-native.md)
records state1 applicability, independent SAT/MAT means, positive fan rise, strict current-evidence
validity and full timer integration in all three native languages. Known unsupported states
exclude active time; unknown state remains active and uncovered. Both preserve measurements.
These are explicit OBA assessment semantics, not a copied standard coverage protocol.

The [FC05 public acceptance](fc05-live-acceptance.md) now verifies six public pages,
FC01–FC05 plus flatline, at `3bc43e5`:240 exact worker cases and twelve public UI checks.
That historical public scope remains distinct from the subsequent FC06 and FC07–FC09 evidence.

## FC06 batch and staged-context review

The [FC06 pre-native review](fc06-draft-review.md) covers all87 literal cases, including
current-versus-mean operands, live flow targets, retained banks, confirmation reset after failed
eligibility and the exact nonzero-denominator boundary. Both flow roles are explicit OBA
extensions: active minimum after controller arbitration, and actual own-AHU total from a
station or complete qualified terminal sum. No fixed design-flow or physical setpoint-limit
role is silently substituted. Canonical flow units are m³/s.

The additive staged contract merged in PR11 as `3f81d97`, with all seven CI jobs passing
run49201321849 ([contract receipt](staged-operands-contract.md)). The
[FC06 native receipt](fc06-native.md) records handwritten current/processed and eligibility
support in Python, Rust and both SQL engines:327 cases across seven local cards,13 roles,
19 killed configured mutants and87-case exact SQL/Python parity for all eight diagnostics
and the full timeline. Known guard truth can coexist with unavailable fraction arithmetic;
that arithmetic leaves the corresponding fraction and raw predicate unknown.

The [FC06 public acceptance](fc06-live-acceptance.md) now verifies seven actual HTTPS pages,
327 exact worker cases and16 public UI checks at `14edf96`, after corrected PR12/main CI
and deployment49208922567. Its fixed worker/chart cohorts remain scoped to their recorded
fixtures; it is not publication evidence for the later batch.

## FC07–FC09 local native batch

Independent pre-native reviews cover [FC07's76 cases](fc07-draft-review.md),
[FC08's original76](fc08-draft-review.md) and [FC09's75](fc09-draft-review.md).
FC08 additionally has two explicitly post-initial-native overflow hand cases, authored
without evaluator-generated expectations before the corrective Rust edit. Finite sensor
inputs whose literal left-associated residual is unrepresentable yield unknown assessment;
no clipping, reassociation or infinite fault supplies evidence. Original source identities
and input/expected bytes remain separate from the later metadata and supplemental record.

The [batch receipt](fc07-fc09-native.md) records556 cases across ten reviewed cards,15 roles,
37 killed configured mutants,2174 pytest passes/one preserved skip and44 final Rust tests.
Four final native reports each pass556 cases and the matrix has30 green native cells.
The fresh final wheel rebuilt from sdist also passes all556 using both round-trip CSV and
builtin-float loading from an external working directory; descriptions match all ten
bundled cards. These are local verification results, not package publication.

The independently reviewed [dimensional typing helper](logic-dimensional-typing.md) merged
in PR13 as `c37ddee`, CI49208951188 six passes/Rust skipped. It tracks squared dimensions
and square roots for RSS presentation without numerical AST execution; the seven earlier
analysis dictionaries remain identical. A procedural card and full catalog remain pending.

The final local production-browser suite passes37 checks in31.4s and matches all556 worker
cases. Fixed FC1 cohorts retain five warmups/25 timed worker calls and five warmups/15 timed
chart changes: worker median/p95 .20/.20ms, constant chart1.90/2.20ms and alternating
1.90/2.30ms, with six paths/3998 exact intervals and unchanged5ms/16.7ms budgets. These
regression fixtures do not establish a separate2000-sample benchmark for FC07–FC09.

The FC07–FC09 publication is now accepted at `037ecdb`, deployment49213096508: ten actual
HTTPS pages,556 exact worker cases,30 green native cells, ten downloads and26 public UI
checks pass. This extends the earlier FC06 public record without rewriting its scope.

## FC10–FC12 local native batch

Independent pre-native reviews cover [FC10's72 cases](fc10-draft-review.md),
[FC11's71](fc11-draft-review.md) and [FC12's70](fc12-draft-review.md). FC10 compares the
absolute difference of MAT/OAT means strictly with RSS allowances in state3; its pre-native
overflow cases assess unknown while measurement banks survive. FC11 compares OATmean plus
its allowance strictly below the current own-AHU setpoint minus fan rise and SAT allowance
in state3. It requires no measured SAT/MAT. FC12 compares separately corrected SAT/MAT means
inclusively in states2/3/4; supported-state changes preserve the confirmation streak.
Finite separately corrected sides remain assessed in FC11/FC12, without a difference rewrite.

The [local batch receipt](fc10-fc12-native.md) records769 cases across thirteen reviewed
cards,15 roles,55 killed configured mutants,2836 pytest passes/one preserved skip and48 Rust
tests. All four native reports pass769 cases and the matrix has39 green cells. The fresh
wheel rebuilt from sdist passes769 cases with both CSV loaders outside the checkout, with
full-output/diagnostic/timeline parity and thirteen exact bundled card descriptions.
The final49-browser suite passes in49.4s, matching all769 worker outputs and diagnostics.
The new checks exercise RSS/strict/inclusive state boundaries, retained histories and
current-versus-processed operands; mobile logic pans at readable native12px within390px.
Two presentation regressions also cover finite extreme chart ranges and empty input without
invented observations. Fixed FC1 worker median/p95 is .20/.20ms; constant chart is2.00/2.10ms and alternating
chart1.90/2.30ms with six paths/3998 exact intervals. Existing cohorts and budgets are unchanged;
these are not separate2000-sample performance claims for every new rule.
FC10–FC12 PR15 CI49217755599 passes all seven jobs; deployment49218914517 succeeds.
The [public acceptance](fc10-fc12-live-acceptance.md) verifies thirteen actual HTTPS pages,
769 exact worker cases,39 green cells, thirteen byte-exact downloads and38 UI checks at
10b1dac. This publication scope remains separate from the following local batch.

## FC13–FC15 local native batch

Pre-native independent reviews cover [FC13's82 cases](fc13-draft-review.md),
[FC14's78](fc14-draft-review.md) and [FC15's76](fc15-draft-review.md).
FC13 uses independently averaged SAT, the current own-AHU setpoint and current cooling-valve
command: strict temperature comparison, inclusive99% full command, supplied states3/4.
Separate0..100% eligibility makes invalid evidence unknown; valid lower commands are healthy.
No fractional-command inference, measured-feedback fallback or fan/valve-error subtraction is added.

FC14 selects later Addendum p's signed entering-minus-leaving comparison against RSS minus
included fan rise, inclusively in states1/2. Earlier u and pinned Open-FDD retain plus and are
named variants. FC15 retains signed leaving-minus-entering against RSS plus included rise,
inclusively in states2/3/4. Negative FC14 thresholds are not floored, and unrepresentable
literal residuals are unknown while valid measurement banks survive. Independently reviewed
hand cases establish these distinctions before native kernels.

The four new AIR reference-station roles are explicit OBA extensions, not asserted S223 exact
coil ports, water-temperature classes or automatic MAT/SAT aliases. Station locations,
intervening components and fan inclusion require external qualification. Dedicated allowances
1K/1K and included fan0 are explicitly original commissioning examples; source nominal
physical fan1K does not prove inclusion. All prior15 role objects remain unchanged within the
20-role registry. Registry defaults, cookbook fallbacks and symbolic notebooks remain scoped
separately in each source crosswalk.

The completed local native batch has sixteen reviewed cards,1005 canonical cases and48 green
Python/Rust/SQL matrix cells (four actual runners including both SQL engines). Global checks
pass3567 pytest tests/one preserved skip in252.42s and51 Rust tests. All77 configured mutants
are killed:55 within the global run, plus22 focused coil/command additions with separate
Ruff/type checks. The fresh wheel rebuilt from sdist passes1005 cases with both CSV loaders
outside checkout, complete-output/diagnostic/timeline parity, sixteen exact descriptions and
raw bundled card-byte equality, with LICENSE/NOTICE included. The final60-browser suite
passes (CLI reports1.1m), matching all1005 worker outputs/diagnostics. It checks current
cooling commands, signed/inclusive coil comparisons, edition-specific fan correction,
qualified station badges, independent native means and mobile390px keyboard panning.
Fixed FC1 worker median/p95 is .10/.30ms; constant chart1.90/2.20ms and alternating
1.80/2.00ms, six paths/3998 intervals. The established cohorts and5ms/16.7ms budgets
remain unchanged. A later presentation-only reference-panel adjustment prevents its border
crossing the operating-state label: a frontend rebuild and all eleven focused coil browser
tests pass, including explicit bounding-box non-overlap, mobile panning and accessibility.
This does not claim a second full60-test/performance or Python run. Subsequent FC13–FC15
remote/public acceptance is recorded below.

All fifteen multi-zone conditions are now implemented and native-verified locally. C2 and M2
remain incomplete: source-verified LBNL illustrations, shared lesson publication and other
milestone artifacts retain their own gates. Playground is a later M3 requirement. Additional languages and
releases remain open. [Owner-pending actions and decisions](owner-decisions.md) are not
implementation approvals. No general guideline-compliance or full finite-IEEE portability
claim follows from these educational checks.

The [fifteen-condition public acceptance](fc13-fc15-live-acceptance.md) now passes at08d1adc:
1,005 exact worker cases, sixteen HTTPS pages/downloads,48 green cells and49 UI checks.
PR16 CI49222466920 and mainCI49223404420 pass; deployment49223443817 succeeds.
This establishes public native/page regression evidence, not dataset, lesson or full-workplan closure.

The later current-base C6 admission preserves all87 prior card bytes and all8,541 vector
files. Its seven actual reports cover2,382 Python/Rust cases,1,418 PostgreSQL/R/Axon
cases and1,005 DuckDB/CDL cases:104 definitions and273 verified cells. These include
17 draft C6 conditions with separate completed-window outputs, not a G36 alarm-series
projection. The [current admission](aircx-final-admission/README.md) retains the first
193-browser run (189 passes/four fixture failures),44 corrected focused checks and
mounted acceptance. The [15×14 canonical page ledger](canonical-page-acceptance/README.md)
adds required controller/proof anchors and worked examples without changing predicates.
[Public87 acceptance](public87-acceptance/receipt.json) remains the deployed D1 scope;
C6 public104 acceptance and final exact-head CI are separate pending gates.
