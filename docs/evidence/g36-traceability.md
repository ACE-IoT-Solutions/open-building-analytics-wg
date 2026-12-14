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
| FC4 applicability | Addendum u diagnostic-state table | Preclassified AHU operating states 1–5; invalid codes, including fractions, are missing evidence. State classifier is outside this slice. |
| FC5 supply/mixed-air consistency | `g36-2018-u` Table 5.16.14.8; `g36-2021-p` PDFpage11 corroborates the inclusive glyph | SATmean+1K <= MATmean−3K+fanRise, state1 only; both means default300s, confirmation1800s. Equality is a fault. |
| FC5 fan placement | Public addendum placement note and explicit OBA commissioning interpretation | Positive RHS fan rise defaults1K for the assumed sensor pair. A zero setting when the fan lies outside that pair requires documented placement; it is not a replacement published default. |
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
three cards retain their earlier behavior. These two conditions increase the implemented
multi-zone set to four of15; they do not establish the rest of the catalog.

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

Five of15 conditions are now locally implemented; public acceptance currently coversFC01–FC04.
The remaining conditions and illustration requirements retain their separate gates.
