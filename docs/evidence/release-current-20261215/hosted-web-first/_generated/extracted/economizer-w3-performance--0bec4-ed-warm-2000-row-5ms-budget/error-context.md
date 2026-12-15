# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: economizer-w3-performance.spec.ts >> six native economizer workers meet unchanged warm 2000-row 5ms budget
- Location: browser/economizer-w3-performance.spec.ts:12:1

# Error details

```
Error: openfdd.econ-3

expect(received).toBeLessThan(expected)

Expected: < 5
Received:   5.899999999906868
```

# Page snapshot

```yaml
- generic [ref=e2]:
  - link "Skip to content" [ref=e3] [cursor=pointer]:
    - /url: /#main
  - banner [ref=e4]:
    - link "Open Building Analytics" [ref=e5] [cursor=pointer]:
      - /url: /#rules
    - paragraph [ref=e6]: Understand the rule. Inspect the evidence. Investigate the building.
    - navigation "Main" [ref=e7]:
      - link "Learn" [ref=e8] [cursor=pointer]:
        - /url: /#learn
      - link "Rule library" [ref=e9] [cursor=pointer]:
        - /url: /#rules
      - link "Playground" [ref=e10] [cursor=pointer]:
        - /url: /#playground
      - link "Conformance" [ref=e11] [cursor=pointer]:
        - /url: /#conformance
      - link "Glossary" [ref=e12] [cursor=pointer]:
        - /url: /#glossary
      - link "About" [ref=e13] [cursor=pointer]:
        - /url: /#about
    - generic [ref=e14]:
      - generic [ref=e15]:
        - text: Theme
        - combobox "Theme" [ref=e16]:
          - option "Dark" [selected]
          - option "Light"
      - generic [ref=e17]:
        - text: Units
        - combobox "Units" [ref=e18]:
          - option "SI" [selected]
          - option "Imperial"
  - main [ref=e19]:
    - article [ref=e20]:
      - paragraph [ref=e21]: openfdd · air-handling-unit
      - 'heading "Open-FDD SQL screen: Economizer closed during warm outdoor conditions" [level=1] [ref=e22]'
      - code [ref=e23]: openfdd.econ-1
      - generic [ref=e24]: draft · revision 1
      - list [ref=e25]:
        - listitem [ref=e26]:
          - generic [ref=e27]: open-source-code
          - link "Open-FDD roadmap snapshot; app5.1.0 / PyPI4.6.0" [ref=e28] [cursor=pointer]:
            - /url: https://github.com/bbartling/open-fdd/tree/16b34032255f76fc4ff527c094c1b63f6f7085bd
          - text: "· 16b34032255f76fc4ff527c094c1b63f6f7085bd: sql/fdd/postgres/rules/econ1_stuck_closed.sql"
        - listitem [ref=e29]:
          - generic [ref=e30]: oba-original
          - link "Open Building Analytics original educational semantics and synthetic examples" [ref=e31] [cursor=pointer]:
            - /url: https://github.com/ACE-IoT-Solutions/open-building-analytics-wg
          - text: · docs/evidence/openfdd-economizer-metadata-20261215/input-custody.json; independently frozen355 handcases.
      - heading "What it detects" [level=2] [ref=e32]
      - paragraph [ref=e33]: Damper <5 and BAS OAT >12.777778, after proof and own-fan row startup. Educational reference screening logic; not commissioned controls or a healthy-equipment verdict.
      - heading "Why it matters" [level=3] [ref=e34]
      - paragraph [ref=e35]: A source screening result can guide binding checks and an engineering investigation; it does not diagnose a component by itself.
      - heading "When to assess" [level=2] [ref=e36]
      - paragraph [ref=e37]: Draft source screen with native Python and Rust batch APIs and Rust/WASM examples. SQL, R and Axon remain unavailable; the current CDL profile is not expressible. Percent commands remain percent, weather remains passive qualified sidecar data, and preheat roles require same-coil evidence. Completed forward holds label retrospectively; source coverage is not sensor completeness or proof of healthy equipment.
      - paragraph [ref=e38]: "Run proof: Status-first own fan; ceil(600/poll) current-inclusive on-row bank, Explicit resolved-proof provenance; required-column presence differs from nonnull row eligibility."
      - heading "Measurements in context" [level=2] [ref=e39]
      - region "Economizer source context" [ref=e40]:
        - paragraph [ref=e41]: These six draft screens use explicit equipment, passive weather and same-preheat-coil qualifications. Python and Rust provide native batch APIs; the implementation table records availability for each target.
        - figure "Physical scope and measurements · original OBA teaching diagram" [ref=e42]:
          - figure "Inputs → arithmetic and comparisons → raw predicate. Gates, windows and confirmation are separate pipeline stages." [ref=e44]:
            - region "Physical scope and measurements diagram viewer" [ref=e45]:
              - img "Rule expression graph; inputs flow left to right into comparisons and the final predicate" [ref=e46]:
                - generic "supply_fan_command, 1" [ref=e51]
                - generic "Explicit own-AHU physical scope" [ref=e54]:
                  - generic "Explicit own-AHU physical scope" [ref=e56]: Explicit own-AHUphysical scope
                - generic "outdoor_air_intake_damper_position_command, %" [ref=e57]
                - generic "outdoor_air_intake_temperature, °C" [ref=e60]
                - generic "supply_fan_operating_status, 1" [ref=e63]
                - generic "operating_status, 1" [ref=e66]
            - paragraph [ref=e70]: Scroll to inspect the full graph. Focus the diagram and use left/right or up/down arrow keys to pan; labels retain their readable size.
            - group [ref=e71]:
              - generic "Text alternative" [ref=e72]
          - group [ref=e73]:
            - generic "Original Mermaid source" [ref=e74]
        - figure "Literal source comparison · original OBA teaching diagram" [ref=e75]:
          - figure "Inputs → arithmetic and comparisons → raw predicate. Gates, windows and confirmation are separate pipeline stages." [ref=e77]:
            - region "Literal source comparison diagram viewer" [ref=e78]:
              - img "Rule expression graph; inputs flow left to right into comparisons and the final predicate" [ref=e79]:
                - generic "Explicit resolved operating proof" [ref=e80]:
                  - generic "Explicit resolved operating proof" [ref=e82]: Explicit resolvedoperating proof
                - generic "Status-first own fan; ceil(600/poll) current-inclusive on-row bank" [ref=e83]:
                  - generic "Status-first own fan; ceil(600/poll) current-inclusive on-row bank" [ref=e85]: Status-first own fan;ceil(600/poll)current-inclusiveon-row bank
                - generic "Damper <5 and BAS OAT >12.777778, after proof and own-fan row startup." [ref=e86]:
                  - generic "Damper <5 and BAS OAT >12.777778, after proof and own-fan row startup." [ref=e88]: Damper <5 and BAS OAT>12.777778, after proofand own-fan row startup.
                - generic "Literal CASE true or false; missing is not a health verdict" [ref=e89]:
                  - generic "Literal CASE true or false; missing is not a health verdict" [ref=e91]: Literal CASE true orfalse; missing is not ahealth verdict
            - paragraph [ref=e93]: Scroll to inspect the full graph. Focus the diagram and use left/right or up/down arrow keys to pan; labels retain their readable size.
            - group [ref=e94]:
              - generic "Text alternative" [ref=e95]
          - group [ref=e96]:
            - generic "Original Mermaid source" [ref=e97]
        - figure "Completed batch processing · original OBA teaching diagram" [ref=e98]:
          - figure "Inputs → arithmetic and comparisons → raw predicate. Gates, windows and confirmation are separate pipeline stages." [ref=e100]:
            - region "Completed batch processing diagram viewer" [ref=e101]:
              - img "Rule expression graph; inputs flow left to right into comparisons and the final predicate" [ref=e102]:
                - generic "Strictly increasing exact UTC microticks" [ref=e103]:
                  - generic "Strictly increasing exact UTC microticks" [ref=e105]: Strictly increasingexact UTC microticks
                - 'generic "Positive deltas through 3600 seconds: exact duration; greater deltas: zero and confirmation break; EOF: zero" [ref=e106]':
                  - 'generic "Positive deltas through 3600 seconds: exact duration; greater deltas: zero and confirmation break; EOF: zero" [ref=e108]': "Positive deltas through3600 seconds: exactduration; greaterdeltas: zero andconfirmation break;EOF: zero"
                - generic "Literal current-row CASE outcomes" [ref=e109]:
                  - generic "Literal current-row CASE outcomes" [ref=e111]: Literal current-rowCASE outcomes
                - generic "Current-inclusive forward streak; retrospective labels" [ref=e112]:
                  - generic "Current-inclusive forward streak; retrospective labels" [ref=e114]: Current-inclusiveforward streak;retrospective labels
                - generic "Suppression, exact NUMERIC source summaries and SI held totals" [ref=e115]:
                  - generic "Suppression, exact NUMERIC source summaries and SI held totals" [ref=e117]: Suppression, exactNUMERIC sourcesummaries and SI heldtotals
            - paragraph [ref=e119]: Scroll to inspect the full graph. Focus the diagram and use left/right or up/down arrow keys to pan; labels retain their readable size.
            - group [ref=e120]:
              - generic "Text alternative" [ref=e121]
          - group [ref=e122]:
            - generic "Original Mermaid source" [ref=e123]
      - heading "Equation" [level=2] [ref=e124]
      - region "Fault equation" [ref=e125]:
        - generic [ref=e126]:
          - math [ref=e128]:
            - generic [ref=e130]:
              - generic [ref=e131]: "Row predicate after native gates:"
              - generic [ref=e132]: c
              - generic [ref=e133]: (
              - generic [ref=e134]: t
              - generic [ref=e135]: )
              - generic [ref=e136]: =
              - generic [ref=e137]: (
              - generic [ref=e138]:
                - generic [ref=e139]: d
                - generic [ref=e140]:
                  - generic [ref=e141]: o
                  - generic [ref=e142]: a
              - generic [ref=e143]: (
              - generic [ref=e144]: t
              - generic [ref=e145]: )
              - generic [ref=e146]: <
              - generic [ref=e147]:
                - generic [ref=e148]: d
                - generic [ref=e149]:
                  - generic [ref=e150]: m
                  - generic [ref=e151]: a
                  - generic [ref=e152]: x
              - generic [ref=e153]: )
              - generic [ref=e154]: ∧
              - generic [ref=e155]: (
              - generic [ref=e156]:
                - generic [ref=e157]: T
                - generic [ref=e158]:
                  - generic [ref=e159]: o
                  - generic [ref=e160]: a
              - generic [ref=e161]: (
              - generic [ref=e162]: t
              - generic [ref=e163]: )
              - generic [ref=e164]: ">"
              - generic [ref=e165]:
                - generic [ref=e166]: T
                - generic [ref=e167]:
                  - generic [ref=e168]: m
                  - generic [ref=e169]: i
                  - generic [ref=e170]: "n"
              - generic [ref=e171]: )
          - generic [aria-hidden] [ref=e172]:
            - generic [ref=e173]:
              - generic [ref=e174]: "Row predicate after native gates:"
              - text: c(t) =
            - generic [ref=e175]:
              - generic [ref=e176]: (
              - generic [ref=e177]:
                - text: d
                - generic [ref=e178]: oa
              - text: (t) <
            - generic [ref=e187]:
              - generic [ref=e188]:
                - text: d
                - generic [ref=e189]: max
              - generic [ref=e198]: )
              - text: ∧
            - generic [ref=e199]:
              - generic [ref=e200]: (
              - generic [ref=e201]:
                - text: T
                - generic [ref=e202]: oa
              - text: (t) >
            - generic [ref=e211]:
              - generic [ref=e212]:
                - text: T
                - generic [ref=e213]: min
              - generic [ref=e222]: )
      - group [ref=e223]:
        - generic "Copyable LaTeX" [ref=e224]
      - heading "Logic" [level=2] [ref=e225]
      - paragraph [ref=e226]: This draft preserves the literal SQL comparison and numbered screening procedure. It does not substitute a canonical or browser evaluator.
      - list [ref=e227]:
        - listitem [ref=e228]: Bind one explicit equipment scope, required identity role columns and resolved operating-proof provenance. Required roles win dedup; omitted optional bindings remain null.
        - listitem [ref=e229]: Require passive weather association for ECON-3/6 even when weather is None; ECON-5 requires the complete same-preheat-coil assertion. Other conditions forbid those fields.
        - listitem [ref=e230]: Status-first own fan; ceil(600/poll) current-inclusive on-row bank
        - listitem [ref=e231]: Damper <5 and BAS OAT >12.777778, after proof and own-fan row startup.
        - listitem [ref=e232]: Preserve literal source float8 operation order and lazy CASE branches. Eligible arithmetic overflow refuses the whole batch as source_execution_error/SQLSTATE22003.
        - listitem [ref=e233]: Use exact UTC microticks. Positive forward deltas up to and including 3600 seconds contribute their exact duration; deltas greater than 3600 seconds contribute zero and break confirmation. The last row contributes zero. Current-inclusive forward confirmation labels completed batches retrospectively.
        - listitem [ref=e234]: Return exactly profileId, raw, confirmed, summary and sourceSummary. Preserve nullable PostgreSQL NUMERIC decimal text and common counters projected once from pre-hour suppressed held totals.
      - paragraph [ref=e235]: Retrospective whole-batch forward holds, qualified weather association and exact nullable PostgreSQL NUMERIC results have no admitted portable logical CDL representation.
      - region "Symbols and quantities" [ref=e236]:
        - table "Symbols and quantities" [ref=e237]:
          - caption [ref=e238]: Symbols and quantities
          - rowgroup [ref=e239]:
            - row [ref=e240]:
              - columnheader "Symbol" [ref=e241]
              - columnheader "Meaning" [ref=e242]
              - columnheader "Unit" [ref=e243]
          - rowgroup [ref=e244]:
            - row [ref=e245]:
              - cell [ref=e246]:
                - generic [ref=e247]:
                  - math [ref=e249]:
                    - generic [ref=e251]:
                      - generic [ref=e252]: c
                      - generic [ref=e253]: (
                      - generic [ref=e254]: t
                      - generic [ref=e255]: )
                  - generic [ref=e257]: c(t)
              - cell "Current SQL comparison after native gates; SQL TRUE yields raw1, FALSE or NULL yields raw0. This is not confirmation." [ref=e258]
              - cell "1" [ref=e259]
            - row [ref=e260]:
              - cell [ref=e261]:
                - generic [ref=e262]:
                  - math [ref=e264]:
                    - generic [ref=e266]:
                      - generic [ref=e267]:
                        - generic [ref=e268]: d
                        - generic [ref=e269]:
                          - generic [ref=e270]: o
                          - generic [ref=e271]: a
                      - generic [ref=e272]: (
                      - generic [ref=e273]: t
                      - generic [ref=e274]: )
                  - generic [ref=e276]:
                    - generic [ref=e277]:
                      - text: d
                      - generic [ref=e278]: oa
                    - text: (t)
              - cell "Own-AHU outdoor-air damper position command; percent, never inferred fraction." [ref=e287]
              - cell "%" [ref=e288]
            - row [ref=e289]:
              - cell [ref=e290]:
                - generic [ref=e291]:
                  - math [ref=e293]:
                    - generic [ref=e295]:
                      - generic [ref=e296]:
                        - generic [ref=e297]: T
                        - generic [ref=e298]:
                          - generic [ref=e299]: o
                          - generic [ref=e300]: a
                      - generic [ref=e301]: (
                      - generic [ref=e302]: t
                      - generic [ref=e303]: )
                  - generic [ref=e305]:
                    - generic [ref=e306]:
                      - text: T
                      - generic [ref=e307]: oa
                    - text: (t)
              - cell "Current measured BAS outdoor-intake temperature; never passive web weather." [ref=e316]
              - cell "°C" [ref=e317]
            - row [ref=e318]:
              - cell [ref=e319]:
                - generic [ref=e320]:
                  - math [ref=e322]:
                    - generic [ref=e325]:
                      - generic [ref=e326]: d
                      - generic [ref=e327]:
                        - generic [ref=e328]: m
                        - generic [ref=e329]: a
                        - generic [ref=e330]: x
                  - generic [ref=e333]:
                    - text: d
                    - generic [ref=e334]: max
              - cell "Strict closed-damper command threshold." [ref=e343]
              - cell "%" [ref=e344]
            - row [ref=e345]:
              - cell [ref=e346]:
                - generic [ref=e347]:
                  - math [ref=e349]:
                    - generic [ref=e352]:
                      - generic [ref=e353]: T
                      - generic [ref=e354]:
                        - generic [ref=e355]: m
                        - generic [ref=e356]: i
                        - generic [ref=e357]: "n"
                  - generic [ref=e360]:
                    - text: T
                    - generic [ref=e361]: min
              - cell "Strict favorable measured outdoor-temperature threshold; no upper bound in this rule." [ref=e370]
              - cell "°C" [ref=e371]
      - heading "Timing example" [level=2] [ref=e372]
      - paragraph [ref=e373]: Completed forward holds label rows retrospectively. The last hold is zero; gaps over one hour contribute zero and break confirmation. Five conditions use a current-inclusive startup row bank from the fixed 600-second constant and declared poll cadence. ECON-2 has no own-fan or startup stage.
      - paragraph [ref=e374]: Exact source summaries retain nullable PostgreSQL decimal text. Common SI seconds come directly from suppressed held totals before hours division; covered time does not measure sensor completeness. Arithmetic overflow refuses the whole batch as source_execution_error with SQLSTATE22003. There is no timeline or immediate streaming completion.
      - region "Native economizer workspace" [ref=e375]:
        - heading "Qualified economizer source screen" [level=3] [ref=e376]
        - paragraph [ref=e377]: Educational reference screening logic, not commissioned controls or a certificate of healthy equipment. Native capability availability is checked before input inspection. These draft cards have native Python and Rust batch APIs; this workspace runs Rust through WebAssembly.
        - paragraph [ref=e378]:
          - link "Read-only economizer requirements" [ref=e379] [cursor=pointer]:
            - /url: /#requirements/economizer
        - complementary "Economizer CSV privacy" [ref=e380]: History, passive weather, bindings and results stay in browser memory. Compute assets load before file ingress. No evidence locator is fetched, no weather is requested, and no data is uploaded or persisted. Only an explicit download saves a result. Clear or leave this page to release the session.
        - status [ref=e381]: Native assets ready; local ingress enabled.
        - generic [ref=e382]:
          - text: Literal worked example
          - combobox "Literal worked example" [ref=e383]:
            - option "base both own fan sources missing"
            - option "base command fallback equality"
            - option "base command fallback known off"
            - option "base comparison boundary"
            - option "base csv boolean is missing"
            - option "base csv nonfinite is missing"
            - option "base csv underscore is missing"
            - option "base csv unicode is missing"
            - option "base custom damper cutoff"
            - option "base custom oat cutoff"
            - option "base empty"
            - option "base exact hour cap"
            - option "base fan proof equality"
            - option "base fault" [selected]
            - option "base gap resets confirmation"
            - option "base globally missing resolved proof"
            - option "base healthy"
            - option "base irregular forward prefix"
            - option "base legacy proof alias"
            - option "base missing command status on"
            - option "base missing measurement"
            - option "base missing status command on"
            - option "base modern microsecond holds"
            - option "base negative damper not clamped"
            - option "base new proof key wins legacy"
            - option "base no added high limit"
            - option "base nondivisor startup ceiling"
            - option "base null outdoor_air_intake_damper_position_command"
            - option "base null outdoor_air_intake_temperature"
            - option "base oat equality"
            - option "base omitted source default confirmation"
            - option "base one microsecond over cap"
            - option "base one of 21 no running floor"
            - option "base partial resolved proof not global suppression"
            - option "base proof at half"
            - option "base proof below half"
            - option "base proof disabled both fan sources missing"
            - option "base proof disabled null status"
            - option "base raw false reentry"
            - option "base resolved proof equality"
            - option "base resolved proof off"
            - option "base single endpoint"
            - option "base startup bank survives gap"
            - option "base startup three row ceiling"
            - option "base status off overrides command on"
            - option "startup proof startup resolved null"
            - option "startup proof startup resolved off"
            - option "startup startup recovery both null"
            - option "startup startup recovery off"
        - button "Load worked example and evaluate natively" [ref=e384]
        - paragraph [ref=e385]: No input loaded
        - group "Explicit caller-owned input" [ref=e387]:
          - generic [ref=e389]:
            - text: History CSV
            - button "History CSV" [ref=e390]
          - generic [ref=e391]:
            - text: UTC calendar timestamp column
            - textbox "UTC calendar timestamp column" [ref=e392]
          - generic [ref=e393]:
            - text: Equipment identity column (optional)
            - textbox "Equipment identity column (optional)" [ref=e394]
          - paragraph [ref=e395]: Calendar strings pass unchanged to the exact native microtick codec. History must be strictly increasing. Identity labels such as 01 remain exact. Use percent command units and Celsius temperatures; units and role mappings are never guessed. Optional unmapped roles stay NULL; mapped columns must exist.
          - generic [ref=e396]:
            - text: Explicit economizer binding JSON
            - textbox "Explicit economizer binding JSON" [ref=e397]
          - paragraph [ref=e398]: Declare equipmentId, exact identity sourceRoleColumns and resolvedProofProvenance with role operating_status and a meaningful basis. Resolve one equipment explicitly; no topology or proof proxy is inferred.
          - paragraph [ref=e399]: Weather sidecars and weatherAssociation are forbidden for this condition.
          - generic [ref=e400]:
            - text: Parameter overrides JSON
            - textbox "Parameter overrides JSON" [ref=e401]: "{}"
          - paragraph [ref=e402]: Use canonical finite numeric parameters, including confirmationSeconds and pollSeconds. Original JSON numeric text and signed zero are retained. Native parameter and binding errors take priority over malformed CSV.
          - paragraph [ref=e403]: "Local capacity: 64 MiB per CSV, 256 columns and 250,000 rows. Full-match finite ASCII numeric cells are admitted; other measurement cells become NULL. Raw clock and identity text are preserved."
          - button "Evaluate native economizer" [ref=e404]
        - group "Canonical parameter controls" [ref=e405]:
          - paragraph [ref=e407]: Continuous finite overrides in each stated unit. An absent override displays its card default; the native worker validates bounds and resolves parameters. Every edit invalidates the prior result and reevaluates the complete loaded history. Rapid edits are coalesced; no result cache is used.
          - generic [ref=e408]:
            - text: Fault confirm delay (s)
            - 'spinbutton "Fault confirm delay (s) Canonical seconds divided once by60 before original renderer multiplies by60; preserve binary64 order and literal kind. Bounds: 0 to 7200." [ref=e409]': "600"
            - generic [ref=e410]: "Canonical seconds divided once by60 before original renderer multiplies by60; preserve binary64 order and literal kind. Bounds: 0 to 7200."
          - generic [ref=e411]:
            - text: Outdoor damper maximum command (%)
            - 'spinbutton "Outdoor damper maximum command (%) Original source tuning key econ1_damper_max; inclusive finite binary64 bounds; no UI-step quantization. Bounds: 0 to 20." [ref=e412]': "5"
            - generic [ref=e413]: "Original source tuning key econ1_damper_max; inclusive finite binary64 bounds; no UI-step quantization. Bounds: 0 to 20."
          - generic [ref=e414]:
            - text: Favorable OAT (°C)
            - 'spinbutton "Favorable OAT (°C) Original source tuning key econ1_oat_min; inclusive finite binary64 bounds; no UI-step quantization. Bounds: 7.222222 to 21.111111." [ref=e415]': "12.777778"
            - generic [ref=e416]: "Original source tuning key econ1_oat_min; inclusive finite binary64 bounds; no UI-step quantization. Bounds: 7.222222 to 21.111111."
          - generic [ref=e417]:
            - text: Require motor status (1)
            - 'spinbutton "Require motor status (1) Original source tuning key require_run_proof; inclusive finite binary64 bounds; no UI-step quantization. Bounds: 0 to 1." [ref=e418]': "1"
            - generic [ref=e419]: "Original source tuning key require_run_proof; inclusive finite binary64 bounds; no UI-step quantization. Bounds: 0 to 1."
          - generic [ref=e420]:
            - text: Declared poll cadence (s)
            - 'spinbutton "Declared poll cadence (s) OBA API bound1..86400seconds; selects row bank, never resampling. Fixed source startup600seconds; ECON-2 has no startup stage. Bounds: 1 to 86400." [ref=e421]': "300"
            - generic [ref=e422]: "OBA API bound1..86400seconds; selects row bank, never resampling. Fixed source startup600seconds; ECON-2 has no startup stage. Bounds: 1 to 86400."
        - button "Download exact native result JSON" [disabled] [ref=e423]
        - button "Clear economizer session" [ref=e424]
        - status [ref=e425]: No current native result. Every input edit invalidates prior output and download.
      - heading "Parameters" [level=2] [ref=e426]
      - paragraph [ref=e427]: Display units can change. Evaluation always uses canonical SI values.
      - region "Parameter defaults and bounds" [ref=e428]:
        - table [ref=e429]:
          - rowgroup [ref=e430]:
            - row [ref=e431]:
              - columnheader "Parameter" [ref=e432]
              - columnheader "Default" [ref=e433]
              - columnheader "Range (SI)" [ref=e434]
              - columnheader "Source" [ref=e435]
          - rowgroup [ref=e436]:
            - row [ref=e437]:
              - cell [ref=e438]:
                - text: confirmationSeconds
                - paragraph [ref=e439]: Canonical seconds divided once by60 before original renderer multiplies by60; preserve binary64 order and literal kind.
              - cell "600 s" [ref=e440]
              - cell "0–7200" [ref=e441]
              - cell "openfdd-5.1.0" [ref=e442]
            - row [ref=e443]:
              - cell [ref=e444]:
                - text: econ1_damper_max
                - paragraph [ref=e445]: Original source tuning key econ1_damper_max; inclusive finite binary64 bounds; no UI-step quantization.
              - cell "5 %" [ref=e446]
              - cell "0–20" [ref=e447]
              - cell "openfdd-5.1.0" [ref=e448]
            - row [ref=e449]:
              - cell [ref=e450]:
                - text: econ1_oat_min
                - paragraph [ref=e451]: Original source tuning key econ1_oat_min; inclusive finite binary64 bounds; no UI-step quantization.
              - cell "12.777778 °C" [ref=e452]
              - cell "7.222222–21.111111" [ref=e453]
              - cell "openfdd-5.1.0" [ref=e454]
            - row [ref=e455]:
              - cell [ref=e456]:
                - text: require_run_proof
                - paragraph [ref=e457]: Original source tuning key require_run_proof; inclusive finite binary64 bounds; no UI-step quantization.
              - cell "1" [ref=e458]
              - cell "0–1" [ref=e459]
              - cell "openfdd-5.1.0" [ref=e460]
            - row [ref=e461]:
              - cell [ref=e462]:
                - text: pollSeconds
                - paragraph [ref=e463]: OBA API bound1..86400seconds; selects row bank, never resampling. Fixed source startup600seconds; ECON-2 has no startup stage.
              - cell "300 s" [ref=e464]
              - cell "1–86400" [ref=e465]
              - cell "openfdd-5.1.0" [ref=e466]
      - heading "False positives and limits" [level=2] [ref=e467]
      - list [ref=e468]:
        - listitem [ref=e469]: Missing source operands can yield false while held time remains covered; covered time is not sensor completeness.
        - listitem [ref=e470]: Point names and numeric magnitudes cannot establish equipment scope, same-coil binding, weather association or percent/fraction conversion.
      - heading "Likely causes and next checks" [level=2] [ref=e471]
      - list [ref=e472]:
        - listitem [ref=e473]: Control or setpoint behavior, incorrect point binding, or a physical fault requires separate investigation.
      - heading "Next checks" [level=3] [ref=e474]
      - list [ref=e475]:
        - listitem [ref=e476]: Review field applicability and commissioned bindings independently of literal source conformance. Other target implementations require separate admission.
      - heading "Variants" [level=2] [ref=e477]
      - paragraph [ref=e478]: No variant crosswalk has been reviewed yet.
      - heading "Implementations" [level=2] [ref=e479]
      - tablist "Implementation language" [ref=e480]:
        - tab "python" [selected] [ref=e481]
        - tab "rust" [ref=e482]
        - tab "sql" [ref=e483]
        - tab "r" [ref=e484]
        - tab "axon" [ref=e485]
        - tab "cdl" [ref=e486]
      - tabpanel "python" [ref=e487]:
        - paragraph [ref=e488]: verified · Native independently reviewed fixed-profile batch screen. Explicit equipment, weather and same-coil qualifications apply. Exact five-field results preserve UTC microseconds and nullable source NUMERIC summaries; no streaming implementation.
        - paragraph [ref=e489]: Every independent vector passes Level 2.
        - generic [ref=e490]:
          - link "Repository file" [ref=e491] [cursor=pointer]:
            - /url: https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/blob/main/packages/python/src/open_building_analytics/economizer_screening/public.py
          - button "Copy code" [ref=e492]
          - region "Implementation source preview" [ref=e493]:
            - code [ref=e495]:
              - generic [ref=e496]: "\"\"\"Availability and immutable metadata boundary; native scientific code is separate.\"\"\""
              - generic [ref=e497]: from functools import lru_cache
              - generic [ref=e498]: import json
              - generic [ref=e499]: from pathlib import Path
              - generic [ref=e500]: from typing import Any
              - generic [ref=e501]: from ..cards import describe
              - generic [ref=e502]: from .kernel import PROFILE, evaluate_candidate
              - generic [ref=e503]: from .validation import CONFIG, CandidateError
              - generic [ref=e504]: "@lru_cache(maxsize=1)"
              - generic [ref=e505]: "def _registry() -> dict:"
              - generic [ref=e506]: return json.loads(Path(__file__).with_name("_registry.json").read_text())
              - generic [ref=e507]: "def _same(actual: object, expected: object) -> bool:"
              - generic [ref=e508]: "try:"
              - generic [ref=e509]: return json.dumps(actual, sort_keys=True, allow_nan=False) == json.dumps(
              - generic [ref=e510]: expected, sort_keys=True, allow_nan=False
              - generic [ref=e511]: )
              - generic [ref=e512]: "except (TypeError, ValueError):"
              - generic [ref=e513]: return False
              - generic [ref=e514]: "def _card(rule_id: str) -> None:"
              - generic [ref=e515]: "if not isinstance(rule_id, str):"
              - generic [ref=e516]: raise CandidateError("unknown_rule", "Rule ID must be a string", "/ruleId")
              - generic [ref=e517]: "try:"
              - generic [ref=e518]: card = describe(rule_id)
              - generic [ref=e519]: "except KeyError as error:"
              - generic [ref=e520]: raise CandidateError("unknown_rule", "Unknown rule", "/ruleId") from error
              - generic [ref=e521]: "capability = card.get(\"implementations\", {}).get(\"python\", {})"
              - generic [ref=e522]: status = capability.get("status") if isinstance(capability, dict) else None
              - generic [ref=e523]: "if not isinstance(status, str) or status not in {\"implemented\", \"verified\"}:"
              - generic [ref=e524]: "raise NotImplementedError(f\"not_implemented: no native Python kernel for {rule_id}\")"
              - generic [ref=e525]: "if rule_id not in CONFIG:"
              - generic [ref=e526]: raise CandidateError(
              - generic [ref=e527]: "\"unknown_rule\", \"Rule is outside the economizer screening profile\", \"/ruleId\""
              - generic [ref=e528]: )
              - generic [ref=e529]: entry = next(item for item in _registry()["rules"] if item["cardId"] == rule_id)
              - generic [ref=e530]: "pipeline = {"
              - generic [ref=e531]: "\"economizerScreening\": {"
              - generic [ref=e532]: "\"profileId\": PROFILE,"
              - generic [ref=e533]: "\"sourceId\": entry[\"sourceId\"],"
              - generic [ref=e534]: "\"pollSecondsParameter\": \"pollSeconds\","
              - generic [ref=e535]: "}"
              - generic [ref=e536]: "}"
              - generic [ref=e537]: for field, expected in (
              - generic [ref=e538]: ("id", entry["cardId"]),
              - generic [ref=e539]: ("family", "openfdd"),
              - generic [ref=e540]: ("specVersion", "0.4.0"),
              - generic [ref=e541]: ("pipeline", pipeline),
              - generic [ref=e542]: ("roles", entry["roles"]),
              - generic [ref=e543]: ("parameters", entry["parameters"]),
              - generic [ref=e544]: "):"
              - generic [ref=e545]: "if not _same(card.get(field), expected):"
              - generic [ref=e546]: raise CandidateError(
              - generic [ref=e547]: "\"invalid_configuration\", \"Card differs from immutable profile\", \"/card/\" + field"
              - generic [ref=e548]: )
              - generic [ref=e549]: logic = card.get("logic")
              - generic [ref=e550]: if (
              - generic [ref=e551]: not isinstance(logic, dict)
              - generic [ref=e552]: or logic.get("kind") != "procedural"
              - generic [ref=e553]: or not _same(logic.get("steps"), entry["steps"])
              - generic [ref=e554]: "):"
              - generic [ref=e555]: raise CandidateError(
              - generic [ref=e556]: "\"invalid_configuration\", \"Card procedure differs from immutable profile\", \"/card/logic\""
              - generic [ref=e557]: )
              - generic [ref=e558]: def evaluate_exact(
              - generic [ref=e559]: "rule_id: str,"
              - generic [ref=e560]: "frame: object,"
              - generic [ref=e561]: "params: object = None,"
              - generic [ref=e562]: "*,"
              - generic [ref=e563]: "economizer_binding: object = None,"
              - generic [ref=e564]: "weather: object = None,"
              - generic [ref=e565]: ") -> dict[str, Any]:"
              - generic [ref=e566]: "\"\"\"Return the exact five-field batch result; no plotting or trailing hold is invented."
              - generic [ref=e567]: Availability precedes caller parameters, binding and observations. Weather is a
              - generic [ref=e568]: passive caller-owned sidecar, qualified separately for ECON-3 and ECON-6.
              - generic [ref=e569]: "\"\"\""
              - generic [ref=e570]: _card(rule_id)
              - generic [ref=e571]: return evaluate_candidate(
              - generic [ref=e572]: rule_id, frame, params, economizer_binding=economizer_binding, weather=weather
              - generic [ref=e573]: )
      - heading "Hand vectors (native unavailable)" [level=2] [ref=e574]
      - list [ref=e575]:
        - listitem [ref=e576]:
          - text: base both own fan sources missing (missing)
          - button "Download vector" [ref=e577]
          - generic [ref=e578]:
            - text: ·
            - link "input.csv" [ref=e579] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-both-own-fan-sources-missing/input.csv
          - generic [ref=e580]:
            - text: ·
            - link "case.json" [ref=e581] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-both-own-fan-sources-missing/case.json
          - generic [ref=e582]:
            - text: ·
            - link "expected.json" [ref=e583] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-both-own-fan-sources-missing/expected.json
        - listitem [ref=e584]:
          - text: base command fallback equality (boundary)
          - button "Download vector" [ref=e585]
          - generic [ref=e586]:
            - text: ·
            - link "input.csv" [ref=e587] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-command-fallback-equality/input.csv
          - generic [ref=e588]:
            - text: ·
            - link "case.json" [ref=e589] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-command-fallback-equality/case.json
          - generic [ref=e590]:
            - text: ·
            - link "expected.json" [ref=e591] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-command-fallback-equality/expected.json
        - listitem [ref=e592]:
          - text: base command fallback known off (boundary)
          - button "Download vector" [ref=e593]
          - generic [ref=e594]:
            - text: ·
            - link "input.csv" [ref=e595] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-command-fallback-known-off/input.csv
          - generic [ref=e596]:
            - text: ·
            - link "case.json" [ref=e597] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-command-fallback-known-off/case.json
          - generic [ref=e598]:
            - text: ·
            - link "expected.json" [ref=e599] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-command-fallback-known-off/expected.json
        - listitem [ref=e600]:
          - text: base comparison boundary (boundary)
          - button "Download vector" [ref=e601]
          - generic [ref=e602]:
            - text: ·
            - link "input.csv" [ref=e603] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-comparison-boundary/input.csv
          - generic [ref=e604]:
            - text: ·
            - link "case.json" [ref=e605] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-comparison-boundary/case.json
          - generic [ref=e606]:
            - text: ·
            - link "expected.json" [ref=e607] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-comparison-boundary/expected.json
        - listitem [ref=e608]:
          - text: base csv boolean is missing (missing)
          - button "Download vector" [ref=e609]
          - generic [ref=e610]:
            - text: ·
            - link "input.csv" [ref=e611] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-csv-boolean-is-missing/input.csv
          - generic [ref=e612]:
            - text: ·
            - link "case.json" [ref=e613] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-csv-boolean-is-missing/case.json
          - generic [ref=e614]:
            - text: ·
            - link "expected.json" [ref=e615] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-csv-boolean-is-missing/expected.json
        - listitem [ref=e616]:
          - text: base csv nonfinite is missing (missing)
          - button "Download vector" [ref=e617]
          - generic [ref=e618]:
            - text: ·
            - link "input.csv" [ref=e619] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-csv-nonfinite-is-missing/input.csv
          - generic [ref=e620]:
            - text: ·
            - link "case.json" [ref=e621] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-csv-nonfinite-is-missing/case.json
          - generic [ref=e622]:
            - text: ·
            - link "expected.json" [ref=e623] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-csv-nonfinite-is-missing/expected.json
        - listitem [ref=e624]:
          - text: base csv underscore is missing (missing)
          - button "Download vector" [ref=e625]
          - generic [ref=e626]:
            - text: ·
            - link "input.csv" [ref=e627] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-csv-underscore-is-missing/input.csv
          - generic [ref=e628]:
            - text: ·
            - link "case.json" [ref=e629] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-csv-underscore-is-missing/case.json
          - generic [ref=e630]:
            - text: ·
            - link "expected.json" [ref=e631] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-csv-underscore-is-missing/expected.json
        - listitem [ref=e632]:
          - text: base csv unicode is missing (missing)
          - button "Download vector" [ref=e633]
          - generic [ref=e634]:
            - text: ·
            - link "input.csv" [ref=e635] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-csv-unicode-is-missing/input.csv
          - generic [ref=e636]:
            - text: ·
            - link "case.json" [ref=e637] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-csv-unicode-is-missing/case.json
          - generic [ref=e638]:
            - text: ·
            - link "expected.json" [ref=e639] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-csv-unicode-is-missing/expected.json
        - listitem [ref=e640]:
          - text: base custom damper cutoff (boundary)
          - button "Download vector" [ref=e641]
          - generic [ref=e642]:
            - text: ·
            - link "input.csv" [ref=e643] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-custom-damper-cutoff/input.csv
          - generic [ref=e644]:
            - text: ·
            - link "case.json" [ref=e645] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-custom-damper-cutoff/case.json
          - generic [ref=e646]:
            - text: ·
            - link "expected.json" [ref=e647] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-custom-damper-cutoff/expected.json
        - listitem [ref=e648]:
          - text: base custom oat cutoff (boundary)
          - button "Download vector" [ref=e649]
          - generic [ref=e650]:
            - text: ·
            - link "input.csv" [ref=e651] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-custom-oat-cutoff/input.csv
          - generic [ref=e652]:
            - text: ·
            - link "case.json" [ref=e653] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-custom-oat-cutoff/case.json
          - generic [ref=e654]:
            - text: ·
            - link "expected.json" [ref=e655] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-custom-oat-cutoff/expected.json
        - listitem [ref=e656]:
          - text: base empty (missing)
          - button "Download vector" [ref=e657]
          - generic [ref=e658]:
            - text: ·
            - link "input.csv" [ref=e659] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-empty/input.csv
          - generic [ref=e660]:
            - text: ·
            - link "case.json" [ref=e661] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-empty/case.json
          - generic [ref=e662]:
            - text: ·
            - link "expected.json" [ref=e663] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-empty/expected.json
        - listitem [ref=e664]:
          - text: base exact hour cap (boundary)
          - button "Download vector" [ref=e665]
          - generic [ref=e666]:
            - text: ·
            - link "input.csv" [ref=e667] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-exact-hour-cap/input.csv
          - generic [ref=e668]:
            - text: ·
            - link "case.json" [ref=e669] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-exact-hour-cap/case.json
          - generic [ref=e670]:
            - text: ·
            - link "expected.json" [ref=e671] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-exact-hour-cap/expected.json
        - listitem [ref=e672]:
          - text: base fan proof equality (boundary)
          - button "Download vector" [ref=e673]
          - generic [ref=e674]:
            - text: ·
            - link "input.csv" [ref=e675] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-fan-proof-equality/input.csv
          - generic [ref=e676]:
            - text: ·
            - link "case.json" [ref=e677] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-fan-proof-equality/case.json
          - generic [ref=e678]:
            - text: ·
            - link "expected.json" [ref=e679] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-fan-proof-equality/expected.json
        - listitem [ref=e680]:
          - text: base fault (fault)
          - button "Download vector" [ref=e681]
          - generic [ref=e682]:
            - text: ·
            - link "input.csv" [ref=e683] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-fault/input.csv
          - generic [ref=e684]:
            - text: ·
            - link "case.json" [ref=e685] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-fault/case.json
          - generic [ref=e686]:
            - text: ·
            - link "expected.json" [ref=e687] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-fault/expected.json
        - listitem [ref=e688]:
          - text: base gap resets confirmation (gap)
          - button "Download vector" [ref=e689]
          - generic [ref=e690]:
            - text: ·
            - link "input.csv" [ref=e691] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-gap-resets-confirmation/input.csv
          - generic [ref=e692]:
            - text: ·
            - link "case.json" [ref=e693] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-gap-resets-confirmation/case.json
          - generic [ref=e694]:
            - text: ·
            - link "expected.json" [ref=e695] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-gap-resets-confirmation/expected.json
        - listitem [ref=e696]:
          - text: base globally missing resolved proof (missing)
          - button "Download vector" [ref=e697]
          - generic [ref=e698]:
            - text: ·
            - link "input.csv" [ref=e699] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-globally-missing-resolved-proof/input.csv
          - generic [ref=e700]:
            - text: ·
            - link "case.json" [ref=e701] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-globally-missing-resolved-proof/case.json
          - generic [ref=e702]:
            - text: ·
            - link "expected.json" [ref=e703] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-globally-missing-resolved-proof/expected.json
        - listitem [ref=e704]:
          - text: base healthy (healthy)
          - button "Download vector" [ref=e705]
          - generic [ref=e706]:
            - text: ·
            - link "input.csv" [ref=e707] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-healthy/input.csv
          - generic [ref=e708]:
            - text: ·
            - link "case.json" [ref=e709] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-healthy/case.json
          - generic [ref=e710]:
            - text: ·
            - link "expected.json" [ref=e711] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-healthy/expected.json
        - listitem [ref=e712]:
          - text: base irregular forward prefix (irregular)
          - button "Download vector" [ref=e713]
          - generic [ref=e714]:
            - text: ·
            - link "input.csv" [ref=e715] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-irregular-forward-prefix/input.csv
          - generic [ref=e716]:
            - text: ·
            - link "case.json" [ref=e717] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-irregular-forward-prefix/case.json
          - generic [ref=e718]:
            - text: ·
            - link "expected.json" [ref=e719] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-irregular-forward-prefix/expected.json
        - listitem [ref=e720]:
          - text: base legacy proof alias (boundary)
          - button "Download vector" [ref=e721]
          - generic [ref=e722]:
            - text: ·
            - link "input.csv" [ref=e723] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-legacy-proof-alias/input.csv
          - generic [ref=e724]:
            - text: ·
            - link "case.json" [ref=e725] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-legacy-proof-alias/case.json
          - generic [ref=e726]:
            - text: ·
            - link "expected.json" [ref=e727] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-legacy-proof-alias/expected.json
        - listitem [ref=e728]:
          - text: base missing command status on (missing)
          - button "Download vector" [ref=e729]
          - generic [ref=e730]:
            - text: ·
            - link "input.csv" [ref=e731] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-missing-command-status-on/input.csv
          - generic [ref=e732]:
            - text: ·
            - link "case.json" [ref=e733] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-missing-command-status-on/case.json
          - generic [ref=e734]:
            - text: ·
            - link "expected.json" [ref=e735] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-missing-command-status-on/expected.json
        - listitem [ref=e736]:
          - text: base missing measurement (missing)
          - button "Download vector" [ref=e737]
          - generic [ref=e738]:
            - text: ·
            - link "input.csv" [ref=e739] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-missing-measurement/input.csv
          - generic [ref=e740]:
            - text: ·
            - link "case.json" [ref=e741] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-missing-measurement/case.json
          - generic [ref=e742]:
            - text: ·
            - link "expected.json" [ref=e743] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-missing-measurement/expected.json
        - listitem [ref=e744]:
          - text: base missing status command on (missing)
          - button "Download vector" [ref=e745]
          - generic [ref=e746]:
            - text: ·
            - link "input.csv" [ref=e747] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-missing-status-command-on/input.csv
          - generic [ref=e748]:
            - text: ·
            - link "case.json" [ref=e749] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-missing-status-command-on/case.json
          - generic [ref=e750]:
            - text: ·
            - link "expected.json" [ref=e751] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-missing-status-command-on/expected.json
        - listitem [ref=e752]:
          - text: base modern microsecond holds (irregular)
          - button "Download vector" [ref=e753]
          - generic [ref=e754]:
            - text: ·
            - link "input.csv" [ref=e755] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-modern-microsecond-holds/input.csv
          - generic [ref=e756]:
            - text: ·
            - link "case.json" [ref=e757] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-modern-microsecond-holds/case.json
          - generic [ref=e758]:
            - text: ·
            - link "expected.json" [ref=e759] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-modern-microsecond-holds/expected.json
        - listitem [ref=e760]:
          - text: base negative damper not clamped (boundary)
          - button "Download vector" [ref=e761]
          - generic [ref=e762]:
            - text: ·
            - link "input.csv" [ref=e763] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-negative-damper-not-clamped/input.csv
          - generic [ref=e764]:
            - text: ·
            - link "case.json" [ref=e765] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-negative-damper-not-clamped/case.json
          - generic [ref=e766]:
            - text: ·
            - link "expected.json" [ref=e767] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-negative-damper-not-clamped/expected.json
        - listitem [ref=e768]:
          - text: base new proof key wins legacy (boundary)
          - button "Download vector" [ref=e769]
          - generic [ref=e770]:
            - text: ·
            - link "input.csv" [ref=e771] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-new-proof-key-wins-legacy/input.csv
          - generic [ref=e772]:
            - text: ·
            - link "case.json" [ref=e773] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-new-proof-key-wins-legacy/case.json
          - generic [ref=e774]:
            - text: ·
            - link "expected.json" [ref=e775] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-new-proof-key-wins-legacy/expected.json
        - listitem [ref=e776]:
          - text: base no added high limit (boundary)
          - button "Download vector" [ref=e777]
          - generic [ref=e778]:
            - text: ·
            - link "input.csv" [ref=e779] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-no-added-high-limit/input.csv
          - generic [ref=e780]:
            - text: ·
            - link "case.json" [ref=e781] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-no-added-high-limit/case.json
          - generic [ref=e782]:
            - text: ·
            - link "expected.json" [ref=e783] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-no-added-high-limit/expected.json
        - listitem [ref=e784]:
          - text: base nondivisor startup ceiling (boundary)
          - button "Download vector" [ref=e785]
          - generic [ref=e786]:
            - text: ·
            - link "input.csv" [ref=e787] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-nondivisor-startup-ceiling/input.csv
          - generic [ref=e788]:
            - text: ·
            - link "case.json" [ref=e789] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-nondivisor-startup-ceiling/case.json
          - generic [ref=e790]:
            - text: ·
            - link "expected.json" [ref=e791] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-nondivisor-startup-ceiling/expected.json
        - listitem [ref=e792]:
          - text: base null outdoor_air_intake_damper_position_command (missing)
          - button "Download vector" [ref=e793]
          - generic [ref=e794]:
            - text: ·
            - link "input.csv" [ref=e795] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-null-outdoor_air_intake_damper_position_command/input.csv
          - generic [ref=e796]:
            - text: ·
            - link "case.json" [ref=e797] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-null-outdoor_air_intake_damper_position_command/case.json
          - generic [ref=e798]:
            - text: ·
            - link "expected.json" [ref=e799] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-null-outdoor_air_intake_damper_position_command/expected.json
        - listitem [ref=e800]:
          - text: base null outdoor_air_intake_temperature (missing)
          - button "Download vector" [ref=e801]
          - generic [ref=e802]:
            - text: ·
            - link "input.csv" [ref=e803] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-null-outdoor_air_intake_temperature/input.csv
          - generic [ref=e804]:
            - text: ·
            - link "case.json" [ref=e805] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-null-outdoor_air_intake_temperature/case.json
          - generic [ref=e806]:
            - text: ·
            - link "expected.json" [ref=e807] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-null-outdoor_air_intake_temperature/expected.json
        - listitem [ref=e808]:
          - text: base oat equality (boundary)
          - button "Download vector" [ref=e809]
          - generic [ref=e810]:
            - text: ·
            - link "input.csv" [ref=e811] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-oat-equality/input.csv
          - generic [ref=e812]:
            - text: ·
            - link "case.json" [ref=e813] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-oat-equality/case.json
          - generic [ref=e814]:
            - text: ·
            - link "expected.json" [ref=e815] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-oat-equality/expected.json
        - listitem [ref=e816]:
          - text: base omitted source default confirmation (boundary)
          - button "Download vector" [ref=e817]
          - generic [ref=e818]:
            - text: ·
            - link "input.csv" [ref=e819] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-omitted-source-default-confirmation/input.csv
          - generic [ref=e820]:
            - text: ·
            - link "case.json" [ref=e821] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-omitted-source-default-confirmation/case.json
          - generic [ref=e822]:
            - text: ·
            - link "expected.json" [ref=e823] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-omitted-source-default-confirmation/expected.json
        - listitem [ref=e824]:
          - text: base one microsecond over cap (gap)
          - button "Download vector" [ref=e825]
          - generic [ref=e826]:
            - text: ·
            - link "input.csv" [ref=e827] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-one-microsecond-over-cap/input.csv
          - generic [ref=e828]:
            - text: ·
            - link "case.json" [ref=e829] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-one-microsecond-over-cap/case.json
          - generic [ref=e830]:
            - text: ·
            - link "expected.json" [ref=e831] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-one-microsecond-over-cap/expected.json
        - listitem [ref=e832]:
          - text: base one of 21 no running floor (boundary)
          - button "Download vector" [ref=e833]
          - generic [ref=e834]:
            - text: ·
            - link "input.csv" [ref=e835] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-one-of-21-no-running-floor/input.csv
          - generic [ref=e836]:
            - text: ·
            - link "case.json" [ref=e837] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-one-of-21-no-running-floor/case.json
          - generic [ref=e838]:
            - text: ·
            - link "expected.json" [ref=e839] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-one-of-21-no-running-floor/expected.json
        - listitem [ref=e840]:
          - text: base partial resolved proof not global suppression (missing)
          - button "Download vector" [ref=e841]
          - generic [ref=e842]:
            - text: ·
            - link "input.csv" [ref=e843] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-partial-resolved-proof-not-global-suppression/input.csv
          - generic [ref=e844]:
            - text: ·
            - link "case.json" [ref=e845] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-partial-resolved-proof-not-global-suppression/case.json
          - generic [ref=e846]:
            - text: ·
            - link "expected.json" [ref=e847] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-partial-resolved-proof-not-global-suppression/expected.json
        - listitem [ref=e848]:
          - text: base proof at half (boundary)
          - button "Download vector" [ref=e849]
          - generic [ref=e850]:
            - text: ·
            - link "input.csv" [ref=e851] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-proof-at-half/input.csv
          - generic [ref=e852]:
            - text: ·
            - link "case.json" [ref=e853] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-proof-at-half/case.json
          - generic [ref=e854]:
            - text: ·
            - link "expected.json" [ref=e855] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-proof-at-half/expected.json
        - listitem [ref=e856]:
          - text: base proof below half (boundary)
          - button "Download vector" [ref=e857]
          - generic [ref=e858]:
            - text: ·
            - link "input.csv" [ref=e859] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-proof-below-half/input.csv
          - generic [ref=e860]:
            - text: ·
            - link "case.json" [ref=e861] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-proof-below-half/case.json
          - generic [ref=e862]:
            - text: ·
            - link "expected.json" [ref=e863] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-proof-below-half/expected.json
        - listitem [ref=e864]:
          - text: base proof disabled both fan sources missing (missing)
          - button "Download vector" [ref=e865]
          - generic [ref=e866]:
            - text: ·
            - link "input.csv" [ref=e867] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-proof-disabled-both-fan-sources-missing/input.csv
          - generic [ref=e868]:
            - text: ·
            - link "case.json" [ref=e869] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-proof-disabled-both-fan-sources-missing/case.json
          - generic [ref=e870]:
            - text: ·
            - link "expected.json" [ref=e871] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-proof-disabled-both-fan-sources-missing/expected.json
        - listitem [ref=e872]:
          - text: base proof disabled null status (missing)
          - button "Download vector" [ref=e873]
          - generic [ref=e874]:
            - text: ·
            - link "input.csv" [ref=e875] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-proof-disabled-null-status/input.csv
          - generic [ref=e876]:
            - text: ·
            - link "case.json" [ref=e877] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-proof-disabled-null-status/case.json
          - generic [ref=e878]:
            - text: ·
            - link "expected.json" [ref=e879] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-proof-disabled-null-status/expected.json
        - listitem [ref=e880]:
          - text: base raw false reentry (boundary)
          - button "Download vector" [ref=e881]
          - generic [ref=e882]:
            - text: ·
            - link "input.csv" [ref=e883] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-raw-false-reentry/input.csv
          - generic [ref=e884]:
            - text: ·
            - link "case.json" [ref=e885] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-raw-false-reentry/case.json
          - generic [ref=e886]:
            - text: ·
            - link "expected.json" [ref=e887] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-raw-false-reentry/expected.json
        - listitem [ref=e888]:
          - text: base resolved proof equality (boundary)
          - button "Download vector" [ref=e889]
          - generic [ref=e890]:
            - text: ·
            - link "input.csv" [ref=e891] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-resolved-proof-equality/input.csv
          - generic [ref=e892]:
            - text: ·
            - link "case.json" [ref=e893] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-resolved-proof-equality/case.json
          - generic [ref=e894]:
            - text: ·
            - link "expected.json" [ref=e895] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-resolved-proof-equality/expected.json
        - listitem [ref=e896]:
          - text: base resolved proof off (gate_off)
          - button "Download vector" [ref=e897]
          - generic [ref=e898]:
            - text: ·
            - link "input.csv" [ref=e899] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-resolved-proof-off/input.csv
          - generic [ref=e900]:
            - text: ·
            - link "case.json" [ref=e901] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-resolved-proof-off/case.json
          - generic [ref=e902]:
            - text: ·
            - link "expected.json" [ref=e903] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-resolved-proof-off/expected.json
        - listitem [ref=e904]:
          - text: base single endpoint (boundary)
          - button "Download vector" [ref=e905]
          - generic [ref=e906]:
            - text: ·
            - link "input.csv" [ref=e907] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-single-endpoint/input.csv
          - generic [ref=e908]:
            - text: ·
            - link "case.json" [ref=e909] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-single-endpoint/case.json
          - generic [ref=e910]:
            - text: ·
            - link "expected.json" [ref=e911] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-single-endpoint/expected.json
        - listitem [ref=e912]:
          - text: base startup bank survives gap (gap)
          - button "Download vector" [ref=e913]
          - generic [ref=e914]:
            - text: ·
            - link "input.csv" [ref=e915] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-startup-bank-survives-gap/input.csv
          - generic [ref=e916]:
            - text: ·
            - link "case.json" [ref=e917] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-startup-bank-survives-gap/case.json
          - generic [ref=e918]:
            - text: ·
            - link "expected.json" [ref=e919] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-startup-bank-survives-gap/expected.json
        - listitem [ref=e920]:
          - text: base startup three row ceiling (boundary)
          - button "Download vector" [ref=e921]
          - generic [ref=e922]:
            - text: ·
            - link "input.csv" [ref=e923] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-startup-three-row-ceiling/input.csv
          - generic [ref=e924]:
            - text: ·
            - link "case.json" [ref=e925] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-startup-three-row-ceiling/case.json
          - generic [ref=e926]:
            - text: ·
            - link "expected.json" [ref=e927] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-startup-three-row-ceiling/expected.json
        - listitem [ref=e928]:
          - text: base status off overrides command on (gate_off)
          - button "Download vector" [ref=e929]
          - generic [ref=e930]:
            - text: ·
            - link "input.csv" [ref=e931] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-status-off-overrides-command-on/input.csv
          - generic [ref=e932]:
            - text: ·
            - link "case.json" [ref=e933] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-status-off-overrides-command-on/case.json
          - generic [ref=e934]:
            - text: ·
            - link "expected.json" [ref=e935] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/base-status-off-overrides-command-on/expected.json
        - listitem [ref=e936]:
          - text: startup proof startup resolved null (missing)
          - button "Download vector" [ref=e937]
          - generic [ref=e938]:
            - text: ·
            - link "input.csv" [ref=e939] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/startup-proof-startup-resolved-null/input.csv
          - generic [ref=e940]:
            - text: ·
            - link "case.json" [ref=e941] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/startup-proof-startup-resolved-null/case.json
          - generic [ref=e942]:
            - text: ·
            - link "expected.json" [ref=e943] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/startup-proof-startup-resolved-null/expected.json
        - listitem [ref=e944]:
          - text: startup proof startup resolved off (gate_off)
          - button "Download vector" [ref=e945]
          - generic [ref=e946]:
            - text: ·
            - link "input.csv" [ref=e947] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/startup-proof-startup-resolved-off/input.csv
          - generic [ref=e948]:
            - text: ·
            - link "case.json" [ref=e949] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/startup-proof-startup-resolved-off/case.json
          - generic [ref=e950]:
            - text: ·
            - link "expected.json" [ref=e951] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/startup-proof-startup-resolved-off/expected.json
        - listitem [ref=e952]:
          - text: startup startup recovery both null (missing)
          - button "Download vector" [ref=e953]
          - generic [ref=e954]:
            - text: ·
            - link "input.csv" [ref=e955] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/startup-startup-recovery-both-null/input.csv
          - generic [ref=e956]:
            - text: ·
            - link "case.json" [ref=e957] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/startup-startup-recovery-both-null/case.json
          - generic [ref=e958]:
            - text: ·
            - link "expected.json" [ref=e959] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/startup-startup-recovery-both-null/expected.json
        - listitem [ref=e960]:
          - text: startup startup recovery off (gate_off)
          - button "Download vector" [ref=e961]
          - generic [ref=e962]:
            - text: ·
            - link "input.csv" [ref=e963] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/startup-startup-recovery-off/input.csv
          - generic [ref=e964]:
            - text: ·
            - link "case.json" [ref=e965] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/startup-startup-recovery-off/case.json
          - generic [ref=e966]:
            - text: ·
            - link "expected.json" [ref=e967] [cursor=pointer]:
              - /url: /vectors/openfdd.econ-1/startup-startup-recovery-off/expected.json
      - group [ref=e968]:
        - generic "Worked-example derivation and notes" [ref=e969]
      - paragraph [ref=e970]: Original Open-FDD code is MIT-attributed. OBA teaching prose and figures use CC BY 4.0; no licensed guideline text is reproduced.
  - contentinfo [ref=e971]:
    - text: Educational screening output · SI evaluation · Explicit unknowns · Original explanations ·
    - link "Licenses and notices" [ref=e972] [cursor=pointer]:
      - /url: /licenses/THIRD_PARTY_NOTICES.md
```

# Test source

```ts
  1   | import {
  2   |   positive,
  3   |   observeEconomizerWorker,
  4   |   nativeTransport,
  5   |   retainEvidence,
  6   | } from "./economizer-preview-client";
  7   | import { expect, test } from "@playwright/test";
  8   | import { cards, cohort } from "./economizer-w3-fixtures";
  9   | test.beforeEach(({ page }) => {
  10  |   observeEconomizerWorker(page);
  11  | });
  12  | test("six native economizer workers meet unchanged warm 2000-row 5ms budget", async ({
  13  |   page,
  14  | }) => {
  15  |   test.skip(!positive, "Explicit negative artifact mode");
  16  |   test.setTimeout(120000);
  17  |   await page.goto("./#rules/openfdd.econ-1");
  18  |   const evidence = await nativeTransport(
  19  |     page,
  20  |     async (EconomizerEngine, fixtures) => {
  21  |       const rows = [];
  22  |       for (const fixture of fixtures) {
  23  |         const engine = new EconomizerEngine();
  24  |         const initial = await engine.csv({
  25  |           type: "csv",
  26  |           ruleId: fixture.ruleId,
  27  |           bytes: new TextEncoder().encode(fixture.csv).buffer,
  28  |           weatherBytes:
  29  |             fixture.weatherCsv === undefined
  30  |               ? undefined
  31  |               : new TextEncoder().encode(fixture.weatherCsv).buffer,
  32  |           clock: "timestamp_utc",
  33  |           identity: "equipment_id",
  34  |           weatherClock: "timestamp_utc",
  35  |           bindingJson: fixture.bindingJson,
  36  |           paramsJson: fixture.paramsJson,
  37  |         });
  38  |         if (initial.count !== 2000)
  39  |           throw new Error("A full 2000-row cohort is required.");
  40  |         const measured = [];
  41  |         for (let index = 0; index < 30; index++) {
  42  |           const started = performance.now();
  43  |           const snapshot = await engine.parameters(
  44  |             fixture.ruleId,
  45  |             JSON.stringify({
  46  |               ...JSON.parse(fixture.paramsJson),
  47  |               confirmationSeconds: index % 2 ? 0 : 30,
  48  |             }),
  49  |           );
  50  |           const elapsed = performance.now() - started;
  51  |           if (snapshot.count !== 2000)
  52  |             throw new Error("Native evaluation was narrowed.");
  53  |           if (index >= 5) measured.push(elapsed);
  54  |         }
  55  |         engine.close();
  56  |         const sorted = [...measured].sort((a, b) => a - b);
  57  |         rows.push({
  58  |           ruleId: fixture.ruleId,
  59  |           rows: 2000,
  60  |           warmups: 5,
  61  |           measured,
  62  |           median: sorted[12],
  63  |           p95: sorted[23],
  64  |           budgetMs: 5,
  65  |         });
  66  |       }
  67  |       return rows;
  68  |     },
  69  |     cards.map((card) => cohort(card, 2000)),
  70  |   );
  71  |   await retainEvidence("worker-2000", evidence);
> 72  |   for (const row of evidence) expect(row.p95, row.ruleId).toBeLessThan(5);
      |                                                           ^ Error: openfdd.econ-3
  73  | });
  74  | for (const pattern of ["constant", "alternating"])
  75  |   test(`2000-row ${pattern} parameter-to-complete-index-chart stays within 16.7ms`, async ({
  76  |     page,
  77  |   }) => {
  78  |     test.skip(!positive, "Explicit negative artifact mode");
  79  |     test.setTimeout(120000);
  80  |     const fixture = cohort(cards[1], 2000, pattern);
  81  |     await page.goto("./#rules/openfdd.econ-2");
  82  |     await expect(
  83  |       page.getByRole("button", {
  84  |         name: "Evaluate native economizer",
  85  |         exact: true,
  86  |       }),
  87  |     ).toBeEnabled();
  88  |     await page
  89  |       .getByLabel("Explicit economizer binding JSON", { exact: true })
  90  |       .fill(fixture.bindingJson);
  91  |     await page
  92  |       .getByLabel("Parameter overrides JSON", { exact: true })
  93  |       .fill(fixture.paramsJson);
  94  |     await page
  95  |       .getByLabel("UTC calendar timestamp column", { exact: true })
  96  |       .fill("timestamp_utc");
  97  |     await page
  98  |       .getByLabel("Equipment identity column (optional)", { exact: true })
  99  |       .fill("equipment_id");
  100 |     await page.getByLabel("History CSV", { exact: true }).setInputFiles({
  101 |       name: "actual-2000.csv",
  102 |       mimeType: "text/csv",
  103 |       buffer: Buffer.from(fixture.csv),
  104 |     });
  105 |     await page
  106 |       .getByRole("button", { name: "Evaluate native economizer", exact: true })
  107 |       .click();
  108 |     await expect(
  109 |       page.getByRole("region", {
  110 |         name: "Observation-index native result view",
  111 |         exact: true,
  112 |       }),
  113 |     ).toHaveAttribute("data-view-index", "0");
  114 |     const evidence = await page.evaluate(async (pattern) => {
  115 |       const root = document.querySelector("#economizer-workspace")!;
  116 |       const input = document.querySelector<HTMLInputElement>(
  117 |         "#econ-parameter-econ2_damper",
  118 |       )!;
  119 |       const measured = [];
  120 |       for (let iteration = 0; iteration < 20; iteration++) {
  121 |         const cutoff = iteration % 2 ? 42 : 44;
  122 |         const elapsed = await new Promise<number>((resolve, reject) =>
  123 |           requestAnimationFrame(() => {
  124 |             const began = performance.now();
  125 |             const prior = root
  126 |               .querySelector("[data-view-index]")
  127 |               ?.getAttribute("data-token");
  128 |             const timeout = setTimeout(() => {
  129 |               observer.disconnect();
  130 |               reject(new Error("Complete native chart update timed out"));
  131 |             }, 2000);
  132 |             const observer = new MutationObserver(() => {
  133 |               const ended = performance.now();
  134 |               const view = root.querySelector('[data-view-index="0"]');
  135 |               if (!view || view.getAttribute("data-token") === prior) return;
  136 |               const raw = [...view.querySelectorAll("[data-raw-index]")],
  137 |                 confirmed = [
  138 |                   ...view.querySelectorAll("[data-confirmed-index]"),
  139 |                 ];
  140 |               if (raw.length !== 200 || confirmed.length !== 200) return;
  141 |               for (let index = 0; index < 200; index++) {
  142 |                 const expected =
  143 |                   cutoff === 42 && (pattern === "constant" || index % 2 === 1);
  144 |                 if (
  145 |                   raw[index].getAttribute("data-raw-index") !== String(index) ||
  146 |                   confirmed[index].getAttribute("data-confirmed-index") !==
  147 |                     String(index) ||
  148 |                   raw[index].getAttribute("data-value") !== String(expected) ||
  149 |                   confirmed[index].getAttribute("data-value") !==
  150 |                     String(expected)
  151 |                 )
  152 |                   return;
  153 |               }
  154 |               observer.disconnect();
  155 |               clearTimeout(timeout);
  156 |               resolve(ended - began);
  157 |             });
  158 |             observer.observe(root, {
  159 |               subtree: true,
  160 |               childList: true,
  161 |               attributes: true,
  162 |             });
  163 |             input.value = String(cutoff);
  164 |             input.dispatchEvent(new Event("input", { bubbles: true }));
  165 |           }),
  166 |         );
  167 |         measured.push(elapsed);
  168 |       }
  169 |       const sorted = [...measured].sort((a, b) => a - b);
  170 |       return {
  171 |         pattern,
  172 |         rows: 2000,
```