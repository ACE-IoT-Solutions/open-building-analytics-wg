# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: apar-cache.spec.ts >> APAR transport reuse evaluates fresh parameters and rejects changed clocks, identities and containers
- Location: browser/apar-cache.spec.ts:9:1

# Error details

```
Error: expect(received).toContain(expected) // indexOf

Expected substring: "60-second"
Received string:    "invalid_timestamp at /rows/1/timestamp: Datetime projection must preserve clock order and cadence classification"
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
      - paragraph [ref=e21]: apar · single-duct-hydronic-ahu
      - heading "Supply air misses its active target" [level=1] [ref=e22]
      - code [ref=e23]: apar.r25
      - generic [ref=e24]: draft · revision 1
      - list [ref=e25]:
        - listitem [ref=e26]:
          - generic [ref=e27]: government-report
          - link "NISTIR 6964" [ref=e28] [cursor=pointer]:
            - /url: https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6964.pdf
          - text: · NISTIR 6964 Table 3.1 row25, printed25/PDF30; Table 3.2 applicability; section3.2.3 default allowances
        - listitem [ref=e29]:
          - generic [ref=e30]: government-report
          - link "NIST Technical Note1924" [ref=e31] [cursor=pointer]:
            - /url: https://nvlpubs.nist.gov/nistpubs/TechnicalNotes/NIST.TN.1924.pdf
          - text: · TN 1924 Table2 row25, printed3/PDF8; later correction for Rule 18 and all-occupied mode5
        - listitem [ref=e32]:
          - generic [ref=e33]: government-report
          - link "NISTIR 7365" [ref=e34] [cursor=pointer]:
            - /url: https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir7365.pdf
          - text: · Table 4.1 and Appendix 1; EWMA/delay context only, not literal pseudocode parity
        - listitem [ref=e35]:
          - generic [ref=e36]: oba-original
          - link "Open Building Analytics original educational semantics and synthetic examples" [ref=e37] [cursor=pointer]:
            - /url: https://github.com/ACE-IoT-Solutions/open-building-analytics-wg
          - text: · spec/apar/README.md; approved concurrent-clock, missing-data, cadence and summary policy
      - heading "What it detects" [level=2] [ref=e38]
      - paragraph [ref=e39]: In APAR modes 1,2,3,4,5, screen the published relationship abs(S-SP) > et. Read every allowance and input qualification before interpreting a result.
      - heading "Why it matters" [level=3] [ref=e40]
      - paragraph [ref=e41]: A persistent relationship can reveal a control or sensor condition worth inspecting. A command describes controller intent; it does not prove valve, damper or coil response.
      - heading "When to assess" [level=2] [ref=e42]
      - paragraph [ref=e43]: APAR modes are not G36 states. This OBA table policy differs from literal NISTIR 7365 Appendix 1; no controller writes or field-accuracy claim.
      - paragraph [ref=e44]: "Run proof: Explicit controller occupied proof, APAR classifier identity and exact tolerance provenance, Fixed60s sequence and policy-specific warm-up"
      - heading "Measurements in context" [level=2] [ref=e45]
      - figure "Illustrative point locations; verify the actual installation and point mapping before assessment.On small screens, scroll horizontally, or focus the diagram and use the left/right arrow keys. Square markers identify the current own-AHU controller setpoints or commands required by this rule. They are controller bindings, not physical temperature or valve-position feedback sensors." [ref=e46]:
        - region "Air handler diagram viewer" [ref=e47]:
          - 'img "Air handler signal locations Required APAR references for apar.r25: ahu_occupied_operation_status, apar_operating_mode, discharge_air_temperature, discharge_air_temperature_setpoint. Bind every point to the declared AHU. Commands and configured references do not establish physical actuator response or sensor mounting." [ref=e48]':
            - generic [ref=e56]:
              - generic [ref=e57]: Outdoor air
              - generic [ref=e58]: Damper
              - generic [ref=e59]: Filter
              - generic [ref=e60]: Coil
              - generic [ref=e61]: Supply fan
              - generic [ref=e62]: Supply duct
            - generic [ref=e63]: Supply air (SAT)
            - generic [ref=e66]: Supply temperature target
      - heading "Equation" [level=2] [ref=e70]
      - region "Fault equation" [ref=e71]:
        - generic [ref=e72]:
          - math [ref=e74]:
            - generic [ref=e76]:
              - generic [ref=e77]: (
              - generic [ref=e78]: ∣
              - generic [ref=e79]: (
              - generic [ref=e80]:
                - generic [ref=e81]:
                  - generic [ref=e82]: T
                  - generic [ref=e83]: ˉ
                - generic [ref=e84]: s
              - generic [ref=e85]: −
              - generic [ref=e86]:
                - generic [ref=e87]:
                  - generic [ref=e88]: T
                  - generic [ref=e89]: ˉ
                - generic [ref=e90]:
                  - generic [ref=e91]: s
                  - generic [ref=e92]: p
              - generic [ref=e93]: )
              - generic [ref=e94]: ∣
              - generic [ref=e95]: ">"
              - generic [ref=e96]:
                - generic [ref=e97]: ε
                - generic [ref=e98]: t
              - generic [ref=e99]: )
          - generic [aria-hidden] [ref=e100]:
            - generic [ref=e101]:
              - text: (∣(
              - generic [ref=e102]:
                - generic [ref=e106]:
                  - generic [ref=e107]: T
                  - text: ˉ
                - generic [ref=e108]: s
              - text: −
            - generic [ref=e116]:
              - generic [ref=e117]:
                - generic [ref=e121]:
                  - generic [ref=e122]: T
                  - text: ˉ
                - generic [ref=e123]: sp
              - text: )∣ >
            - generic [ref=e132]:
              - generic [ref=e133]:
                - text: ε
                - generic [ref=e134]: t
              - text: )
      - group [ref=e142]:
        - generic "Copyable LaTeX" [ref=e143]
      - heading "Logic" [level=2] [ref=e144]
      - paragraph [ref=e145]: Read each operator as a combination of its input nodes. Temporal stages apply before confirmation.
      - figure "Inputs → arithmetic and comparisons → raw predicate. Gates, windows and confirmation are separate pipeline stages." [ref=e146]:
        - region "Rule expression diagram viewer" [ref=e147]:
          - img "Rule expression graph; inputs flow left to right into comparisons and the final predicate" [ref=e148]:
            - generic "gt" [ref=e151]
            - generic "abs" [ref=e154]
            - generic "sub" [ref=e157]
            - generic "S [APAR EWMA]" [ref=e160]
            - generic "SP [APAR EWMA]" [ref=e163]
            - generic "et [APAR parameter]" [ref=e166]
        - paragraph [ref=e170]: Scroll to inspect the full graph. Focus the diagram and use left/right or up/down arrow keys to pan; labels retain their readable size.
        - group [ref=e171]:
          - generic "Text alternative" [ref=e172]
      - region "Symbols and quantities" [ref=e173]:
        - table "Symbols and quantities" [ref=e174]:
          - caption [ref=e175]: Symbols and quantities
          - rowgroup [ref=e176]:
            - row [ref=e177]:
              - columnheader "Symbol" [ref=e178]
              - columnheader "Meaning" [ref=e179]
              - columnheader "Unit" [ref=e180]
          - rowgroup [ref=e181]:
            - row [ref=e182]:
              - cell [ref=e183]:
                - generic [ref=e184]:
                  - math [ref=e186]:
                    - generic [ref=e189]:
                      - generic [ref=e190]:
                        - generic [ref=e191]: T
                        - generic [ref=e192]: ˉ
                      - generic [ref=e193]: s
                  - generic [ref=e196]:
                    - generic [ref=e200]:
                      - generic [ref=e201]: T
                      - text: ˉ
                    - generic [ref=e202]: s
              - cell "Supply air temperature EWMA" [ref=e210]
              - cell "°C" [ref=e211]
            - row [ref=e212]:
              - cell [ref=e213]:
                - generic [ref=e214]:
                  - math [ref=e216]:
                    - generic [ref=e219]:
                      - generic [ref=e220]:
                        - generic [ref=e221]: T
                        - generic [ref=e222]: ˉ
                      - generic [ref=e223]:
                        - generic [ref=e224]: s
                        - generic [ref=e225]: p
                  - generic [ref=e228]:
                    - generic [ref=e232]:
                      - generic [ref=e233]: T
                      - text: ˉ
                    - generic [ref=e234]: sp
              - cell "Supply air target EWMA" [ref=e243]
              - cell "°C" [ref=e244]
            - row [ref=e245]:
              - cell [ref=e246]:
                - generic [ref=e247]:
                  - math [ref=e249]:
                    - generic [ref=e252]:
                      - generic [ref=e253]: ε
                      - generic [ref=e254]: t
                  - generic [ref=e257]:
                    - text: ε
                    - generic [ref=e258]: t
              - cell "Combined temperature comparison allowance" [ref=e266]
              - cell "K" [ref=e267]
      - heading "Timing example" [level=2] [ref=e268]
      - paragraph [ref=e269]: This APAR table policy starts occupied and mode clocks concurrently and normalizes commands before role-local EWMA. Defaults first assess a stable initial mode at 90 minutes and confirm continuous true at 150 minutes. Rule 28 instead requires occupied delay and a full known rolling hour. Only exact 60-second links contribute duration. Native examples use their explicit qualified APAR hardware and context binding.
      - paragraph [ref=e270]: Concurrent occupied and mode clocks start on known occupied context. Default first assessment at 90 minutes, first persistent confirmation at 150 minutes; Rule 28 instead needs occupied delay and a full known rolling hour, bypassing mode/persistence delay. No synthetic deadline rows.
      - generic [ref=e271]:
        - heading "Try the rule" [level=2] [ref=e272]
        - generic [ref=e273]:
          - text: Example
          - combobox "Example" [ref=e274]:
            - option "Boundary"
            - option "Fault" [selected]
            - option "Gap"
            - option "Gap pending confirmation"
            - option "Gate off"
            - option "Healthy"
            - option "Irregular"
            - option "Missing"
            - option "Missing apar operating mode"
            - option "Missing discharge air temperature"
            - option "Missing discharge air temperature setpoint"
            - option "Negative fault"
        - paragraph [ref=e275]: Adjust a parameter to evaluate the worked-example inputs locally in the Rust worker.
        - paragraph [ref=e276]: Each example starts with its stated parameter overrides. The table below lists the card defaults.
        - group [ref=e277]:
          - generic "Qualified APAR example binding" [ref=e278]
        - generic [ref=e279]:
          - generic [ref=e280]: "temperatureAllowance: 2 K"
          - 'spinbutton "temperatureAllowance: 2 K" [ref=e281]': "2"
        - generic [ref=e282]:
          - generic [ref=e283]: "heatingTolerance: 0.125 1"
          - 'spinbutton "heatingTolerance: 0.125 1" [ref=e284]': "0.125"
        - generic [ref=e285]:
          - generic [ref=e286]: "coolingTolerance: 0.125 1"
          - 'spinbutton "coolingTolerance: 0.125 1" [ref=e287]': "0.125"
        - generic [ref=e288]:
          - generic [ref=e289]: "damperTolerance: 0.125 1"
          - 'spinbutton "damperTolerance: 0.125 1" [ref=e290]': "0.125"
        - generic [ref=e291]:
          - generic [ref=e292]: "occupancyDelaySeconds: 0 s"
          - 'spinbutton "occupancyDelaySeconds: 0 s" [ref=e293]': "0"
        - generic [ref=e294]:
          - generic [ref=e295]: "modeDelaySeconds: 0 s"
          - 'spinbutton "modeDelaySeconds: 0 s" [ref=e296]': "0"
        - generic [ref=e297]:
          - generic [ref=e298]: "ruleDelaySeconds: 0 s"
          - 'spinbutton "ruleDelaySeconds: 0 s" [ref=e299]': "0"
        - generic [ref=e300]:
          - generic [ref=e301]: "smoothingWeight: 1 1"
          - 'spinbutton "smoothingWeight: 1 1" [ref=e302]': "1"
        - status [ref=e303]: fault · 120 fault seconds · 43.00 ms including worker transfer
        - paragraph [ref=e304]: Covered 120 of 120 occupied applicable or unknown-context seconds.
        - 'figure "Held-forward observations in canonical SI. Orange bands: fault; green: false; gray: unassessed or data gap. Band width represents elapsed time." [ref=e305]':
          - generic [ref=e306]:
            - text: Trend signal
            - combobox "Trend signal" [ref=e307]:
              - option "ahu_occupied_operation_status" [selected]
              - option "apar_operating_mode"
              - option "discharge_air_temperature"
              - option "discharge_air_temperature_setpoint"
          - img "ahu_occupied_operation_status held-forward trend and raw and confirmed fault bands; orange is fault, green is false, gray is unassessed or gap" [ref=e308]:
            - generic [ref=e310]: "1"
            - generic [ref=e311]: "1"
            - generic [ref=e312]: Raw
            - generic [ref=e313]: Confirmed
            - generic [ref=e318]: 2026-01-01T00:00:00Z
            - generic [ref=e319]: 2026-01-01T00:02:00Z
        - generic [ref=e321]:
          - text: Inspect sample
          - slider "Inspect sample" [ref=e322]: "0"
        - paragraph [ref=e323]: 2026-01-01T00:00:00Z · raw true · confirmed true
        - table "Actual inputs and processed operands at the selected sample" [ref=e325]:
          - caption [ref=e326]: Actual inputs and processed operands at the selected sample
          - rowgroup [ref=e327]:
            - row [ref=e328]:
              - columnheader "Quantity" [ref=e329]
              - columnheader "Value" [ref=e330]
          - rowgroup [ref=e331]:
            - row [ref=e332]:
              - cell "ahu_occupied_operation_status" [ref=e333]
              - cell "1" [ref=e334]
            - row [ref=e335]:
              - cell "apar_operating_mode" [ref=e336]
              - cell "1" [ref=e337]
            - row [ref=e338]:
              - cell "discharge_air_temperature" [ref=e339]
              - cell "23 °C" [ref=e340]
            - row [ref=e341]:
              - cell "discharge_air_temperature_setpoint" [ref=e342]
              - cell "20 °C" [ref=e343]
            - row [ref=e344]:
              - cell "averagedSupplyAirTemperature" [ref=e345]
              - cell "23 °C" [ref=e346]
            - row [ref=e347]:
              - cell "averagedSupplyAirTemperatureSetpoint" [ref=e348]
              - cell "20 °C" [ref=e349]
            - row [ref=e350]:
              - cell "inputEligibility" [ref=e351]
              - cell "1" [ref=e352]
            - row [ref=e353]:
              - cell "knownContextElapsedSeconds" [ref=e354]
              - cell "0 s" [ref=e355]
            - row [ref=e356]:
              - cell "mode" [ref=e357]
              - cell "1" [ref=e358]
            - row [ref=e359]:
              - cell "modeElapsedSeconds" [ref=e360]
              - cell "0 s" [ref=e361]
            - row [ref=e362]:
              - cell "normalizedCoolingCommand" [ref=e363]
              - cell "unknown / window warmup" [ref=e364]
            - row [ref=e365]:
              - cell "normalizedHeatingCommand" [ref=e366]
              - cell "unknown / window warmup" [ref=e367]
            - row [ref=e368]:
              - cell "normalizedMixingCommand" [ref=e369]
              - cell "unknown / window warmup" [ref=e370]
            - row [ref=e371]:
              - cell "occupancyElapsedSeconds" [ref=e372]
              - cell "0 s" [ref=e373]
            - row [ref=e374]:
              - cell "occupied" [ref=e375]
              - cell "1" [ref=e376]
            - row [ref=e377]:
              - cell "trueElapsedSeconds" [ref=e378]
              - cell "0 s" [ref=e379]
            - row [ref=e380]:
              - cell "unrepresentableArithmetic" [ref=e381]
              - cell "0" [ref=e382]
      - heading "Parameters" [level=2] [ref=e383]
      - paragraph [ref=e384]: Display units can change. Evaluation always uses canonical SI values.
      - region "Parameter defaults and bounds" [ref=e385]:
        - table [ref=e386]:
          - rowgroup [ref=e387]:
            - row [ref=e388]:
              - columnheader "Parameter" [ref=e389]
              - columnheader "Default" [ref=e390]
              - columnheader "Range (SI)" [ref=e391]
              - columnheader "Source" [ref=e392]
          - rowgroup [ref=e393]:
            - row [ref=e394]:
              - cell [ref=e395]:
                - text: temperatureAllowance
                - paragraph [ref=e396]: Combined temperature comparison allowance
              - cell "1.7 K" [ref=e397]
              - cell "0–1.7976931348623157e+308" [ref=e398]
              - cell "nistir-6964" [ref=e399]
            - row [ref=e400]:
              - cell [ref=e401]:
                - text: heatingTolerance
                - paragraph [ref=e402]: Heating command classification/comparison tolerance
              - cell "0.02" [ref=e403]
              - cell "0–0.49999999999999994" [ref=e404]
              - cell "nistir-6964" [ref=e405]
            - row [ref=e406]:
              - cell [ref=e407]:
                - text: coolingTolerance
                - paragraph [ref=e408]: Cooling command classification/comparison tolerance
              - cell "0.02" [ref=e409]
              - cell "0–0.49999999999999994" [ref=e410]
              - cell "nistir-6964" [ref=e411]
            - row [ref=e412]:
              - cell [ref=e413]:
                - text: damperTolerance
                - paragraph [ref=e414]: Normalized mixing command tolerance
              - cell "0.02" [ref=e415]
              - cell "0–0.49999999999999994" [ref=e416]
              - cell "nistir-6964" [ref=e417]
            - row [ref=e418]:
              - cell [ref=e419]:
                - text: occupancyDelaySeconds
                - paragraph [ref=e420]: Concurrent occupied warm-up; OBA timing interpretation
              - cell "5400 s" [ref=e421]
              - cell "0–1.7976931348623157e+308" [ref=e422]
              - cell "nistir-7365" [ref=e423]
            - row [ref=e424]:
              - cell [ref=e425]:
                - text: modeDelaySeconds
                - paragraph [ref=e426]: Unchanged current mode warm-up
              - cell "3600 s" [ref=e427]
              - cell "0–1.7976931348623157e+308" [ref=e428]
              - cell "nistir-7365" [ref=e429]
            - row [ref=e430]:
              - cell [ref=e431]:
                - text: ruleDelaySeconds
                - paragraph [ref=e432]: Continuous eligible true persistence; Rule 28 bypasses
              - cell "3600 s" [ref=e433]
              - cell "0–1.7976931348623157e+308" [ref=e434]
              - cell "nistir-7365" [ref=e435]
            - row [ref=e436]:
              - cell [ref=e437]:
                - text: smoothingWeight
                - paragraph [ref=e438]: Role-local EWMA weight; normalize commands first
              - cell "0.1" [ref=e439]
              - cell "5e-324–1" [ref=e440]
              - cell "nistir-7365" [ref=e441]
      - heading "False positives and limits" [level=2] [ref=e442]
      - list [ref=e443]:
        - listitem [ref=e444]: Warm-up, changing modes or missing signals are unassessed under this policy.
        - listitem [ref=e445]: This APAR comparison uses the independently averaged supply target; a different family may use a current target.
      - heading "Likely causes and next checks" [level=2] [ref=e446]
      - list [ref=e447]:
        - listitem [ref=e448]: A sensor offset or incorrect physical binding
        - listitem [ref=e449]: A controller target or actuator command inconsistent with current demand
        - listitem [ref=e450]: Equipment response that requires a site investigation
      - heading "Next checks" [level=3] [ref=e451]
      - list [ref=e452]:
        - listitem [ref=e453]: Verify every binding against the declared hardware and APAR classifier provenance.
        - listitem [ref=e454]: Inspect the independent worked example and missing/cadence cases.
        - listitem [ref=e455]: Native implementations remain unavailable pending independent card/vector review.
      - heading "Variants" [level=2] [ref=e456]
      - paragraph [ref=e457]: No variant crosswalk has been reviewed yet.
      - article [ref=e458]:
        - 'heading "APAR r25: Supply air misses its active target" [level=3] [ref=e459]'
      - heading "Implementations" [level=2] [ref=e460]
      - tablist "Implementation language" [ref=e461]:
        - tab "python" [selected] [ref=e462]
        - tab "rust" [ref=e463]
        - tab "sql" [ref=e464]
        - tab "r" [ref=e465]
        - tab "axon" [ref=e466]
        - tab "cdl" [ref=e467]
      - tabpanel "python" [ref=e468]:
        - paragraph [ref=e469]: verified · Handwritten APAR batch kernel with explicit qualified hardware/context binding; current corpus-bound matrix determines verification. No streaming or field-validation claim.
        - paragraph [ref=e470]: Every independent vector passes Level 2.
        - generic [ref=e471]:
          - link "Repository file" [ref=e472] [cursor=pointer]:
            - /url: https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/blob/main/packages/python/src/open_building_analytics/apar/__init__.py
          - button "Copy code" [ref=e473]
          - region "Implementation source preview" [ref=e474]:
            - code [ref=e476]:
              - generic [ref=e477]: "\"\"\"Handwritten APAR policy, explicit context bindings and datetime admission.\"\"\""
              - generic [ref=e478]: from .context import APARError, classify_context, normalize_commands
              - generic [ref=e479]: from .engine import evaluate
              - generic [ref=e480]: __all__ = ["APARError", "classify_context", "normalize_commands", "evaluate"]
      - heading "Golden vectors" [level=2] [ref=e481]
      - list [ref=e482]:
        - listitem [ref=e483]:
          - text: Boundary (boundary)
          - button "Download vector" [ref=e484]
          - generic [ref=e485]:
            - text: ·
            - link "input.csv" [ref=e486] [cursor=pointer]:
              - /url: /vectors/apar.r25/boundary/input.csv
          - generic [ref=e487]:
            - text: ·
            - link "case.json" [ref=e488] [cursor=pointer]:
              - /url: /vectors/apar.r25/boundary/case.json
          - generic [ref=e489]:
            - text: ·
            - link "expected.json" [ref=e490] [cursor=pointer]:
              - /url: /vectors/apar.r25/boundary/expected.json
        - listitem [ref=e491]:
          - text: Fault (fault)
          - button "Download vector" [ref=e492]
          - generic [ref=e493]:
            - text: ·
            - link "input.csv" [ref=e494] [cursor=pointer]:
              - /url: /vectors/apar.r25/fault/input.csv
          - generic [ref=e495]:
            - text: ·
            - link "case.json" [ref=e496] [cursor=pointer]:
              - /url: /vectors/apar.r25/fault/case.json
          - generic [ref=e497]:
            - text: ·
            - link "expected.json" [ref=e498] [cursor=pointer]:
              - /url: /vectors/apar.r25/fault/expected.json
        - listitem [ref=e499]:
          - text: Gap (gap)
          - button "Download vector" [ref=e500]
          - generic [ref=e501]:
            - text: ·
            - link "input.csv" [ref=e502] [cursor=pointer]:
              - /url: /vectors/apar.r25/gap/input.csv
          - generic [ref=e503]:
            - text: ·
            - link "case.json" [ref=e504] [cursor=pointer]:
              - /url: /vectors/apar.r25/gap/case.json
          - generic [ref=e505]:
            - text: ·
            - link "expected.json" [ref=e506] [cursor=pointer]:
              - /url: /vectors/apar.r25/gap/expected.json
        - listitem [ref=e507]:
          - text: Gap pending confirmation (gap)
          - button "Download vector" [ref=e508]
          - generic [ref=e509]:
            - text: ·
            - link "input.csv" [ref=e510] [cursor=pointer]:
              - /url: /vectors/apar.r25/gap-pending-confirmation/input.csv
          - generic [ref=e511]:
            - text: ·
            - link "case.json" [ref=e512] [cursor=pointer]:
              - /url: /vectors/apar.r25/gap-pending-confirmation/case.json
          - generic [ref=e513]:
            - text: ·
            - link "expected.json" [ref=e514] [cursor=pointer]:
              - /url: /vectors/apar.r25/gap-pending-confirmation/expected.json
        - listitem [ref=e515]:
          - text: Gate off (gate_off)
          - button "Download vector" [ref=e516]
          - generic [ref=e517]:
            - text: ·
            - link "input.csv" [ref=e518] [cursor=pointer]:
              - /url: /vectors/apar.r25/gate-off/input.csv
          - generic [ref=e519]:
            - text: ·
            - link "case.json" [ref=e520] [cursor=pointer]:
              - /url: /vectors/apar.r25/gate-off/case.json
          - generic [ref=e521]:
            - text: ·
            - link "expected.json" [ref=e522] [cursor=pointer]:
              - /url: /vectors/apar.r25/gate-off/expected.json
        - listitem [ref=e523]:
          - text: Healthy (healthy)
          - button "Download vector" [ref=e524]
          - generic [ref=e525]:
            - text: ·
            - link "input.csv" [ref=e526] [cursor=pointer]:
              - /url: /vectors/apar.r25/healthy/input.csv
          - generic [ref=e527]:
            - text: ·
            - link "case.json" [ref=e528] [cursor=pointer]:
              - /url: /vectors/apar.r25/healthy/case.json
          - generic [ref=e529]:
            - text: ·
            - link "expected.json" [ref=e530] [cursor=pointer]:
              - /url: /vectors/apar.r25/healthy/expected.json
        - listitem [ref=e531]:
          - text: Irregular (irregular)
          - button "Download vector" [ref=e532]
          - generic [ref=e533]:
            - text: ·
            - link "input.csv" [ref=e534] [cursor=pointer]:
              - /url: /vectors/apar.r25/irregular/input.csv
          - generic [ref=e535]:
            - text: ·
            - link "case.json" [ref=e536] [cursor=pointer]:
              - /url: /vectors/apar.r25/irregular/case.json
          - generic [ref=e537]:
            - text: ·
            - link "expected.json" [ref=e538] [cursor=pointer]:
              - /url: /vectors/apar.r25/irregular/expected.json
        - listitem [ref=e539]:
          - text: Missing (missing)
          - button "Download vector" [ref=e540]
          - generic [ref=e541]:
            - text: ·
            - link "input.csv" [ref=e542] [cursor=pointer]:
              - /url: /vectors/apar.r25/missing/input.csv
          - generic [ref=e543]:
            - text: ·
            - link "case.json" [ref=e544] [cursor=pointer]:
              - /url: /vectors/apar.r25/missing/case.json
          - generic [ref=e545]:
            - text: ·
            - link "expected.json" [ref=e546] [cursor=pointer]:
              - /url: /vectors/apar.r25/missing/expected.json
        - listitem [ref=e547]:
          - text: Missing apar operating mode (missing)
          - button "Download vector" [ref=e548]
          - generic [ref=e549]:
            - text: ·
            - link "input.csv" [ref=e550] [cursor=pointer]:
              - /url: /vectors/apar.r25/missing-apar-operating-mode/input.csv
          - generic [ref=e551]:
            - text: ·
            - link "case.json" [ref=e552] [cursor=pointer]:
              - /url: /vectors/apar.r25/missing-apar-operating-mode/case.json
          - generic [ref=e553]:
            - text: ·
            - link "expected.json" [ref=e554] [cursor=pointer]:
              - /url: /vectors/apar.r25/missing-apar-operating-mode/expected.json
        - listitem [ref=e555]:
          - text: Missing discharge air temperature (missing)
          - button "Download vector" [ref=e556]
          - generic [ref=e557]:
            - text: ·
            - link "input.csv" [ref=e558] [cursor=pointer]:
              - /url: /vectors/apar.r25/missing-discharge-air-temperature/input.csv
          - generic [ref=e559]:
            - text: ·
            - link "case.json" [ref=e560] [cursor=pointer]:
              - /url: /vectors/apar.r25/missing-discharge-air-temperature/case.json
          - generic [ref=e561]:
            - text: ·
            - link "expected.json" [ref=e562] [cursor=pointer]:
              - /url: /vectors/apar.r25/missing-discharge-air-temperature/expected.json
        - listitem [ref=e563]:
          - text: Missing discharge air temperature setpoint (missing)
          - button "Download vector" [ref=e564]
          - generic [ref=e565]:
            - text: ·
            - link "input.csv" [ref=e566] [cursor=pointer]:
              - /url: /vectors/apar.r25/missing-discharge-air-temperature-setpoint/input.csv
          - generic [ref=e567]:
            - text: ·
            - link "case.json" [ref=e568] [cursor=pointer]:
              - /url: /vectors/apar.r25/missing-discharge-air-temperature-setpoint/case.json
          - generic [ref=e569]:
            - text: ·
            - link "expected.json" [ref=e570] [cursor=pointer]:
              - /url: /vectors/apar.r25/missing-discharge-air-temperature-setpoint/expected.json
        - listitem [ref=e571]:
          - text: Negative fault (fault)
          - button "Download vector" [ref=e572]
          - generic [ref=e573]:
            - text: ·
            - link "input.csv" [ref=e574] [cursor=pointer]:
              - /url: /vectors/apar.r25/negative-fault/input.csv
          - generic [ref=e575]:
            - text: ·
            - link "case.json" [ref=e576] [cursor=pointer]:
              - /url: /vectors/apar.r25/negative-fault/case.json
          - generic [ref=e577]:
            - text: ·
            - link "expected.json" [ref=e578] [cursor=pointer]:
              - /url: /vectors/apar.r25/negative-fault/expected.json
      - group [ref=e579]:
        - generic "Worked-example derivation and notes" [ref=e580]
      - paragraph [ref=e581]: Original explanation, symbolic metadata and independent hand vectors. Government report facts are attributed; no report table or licensed guideline text copied.
  - contentinfo [ref=e582]:
    - text: Educational screening output · SI evaluation · Explicit unknowns · Original explanations ·
    - link "Licenses and notices" [ref=e583] [cursor=pointer]:
      - /url: /licenses/THIRD_PARTY_NOTICES.md
```

# Test source

```ts
  30  |         columns: {
  31  |           ahu_occupied_operation_status: new Float64Array([1, 1, 1]),
  32  |           apar_operating_mode: new Float64Array([1, 1, 1]),
  33  |           discharge_air_temperature: new Float64Array([23, 23, 23]),
  34  |           discharge_air_temperature_setpoint: new Float64Array([20, 20, 20]),
  35  |         },
  36  |       };
  37  |       const call = (overrides: Record<string, unknown> = {}) =>
  38  |         new Promise<{ error?: string; raw?: number[]; faultSeconds?: number }>(
  39  |           (resolve, reject) => {
  40  |             const timeout = setTimeout(
  41  |               () => reject(new Error("Native worker did not reply")),
  42  |               5000,
  43  |             );
  44  |             worker.onmessage = ({ data }) => {
  45  |               clearTimeout(timeout);
  46  |               resolve(
  47  |                 data.error
  48  |                   ? { error: data.error }
  49  |                   : {
  50  |                       raw: Array.from(data.result.raw),
  51  |                       faultSeconds: data.result.summary.faultSeconds,
  52  |                     },
  53  |               );
  54  |             };
  55  |             worker.postMessage({
  56  |               requestId: ++next,
  57  |               type: "run",
  58  |               ruleId: "apar.r25",
  59  |               input,
  60  |               params,
  61  |               aparBinding: binding,
  62  |               ...overrides,
  63  |             });
  64  |           },
  65  |         );
  66  |       try {
  67  |         const initial = await call();
  68  |         const threshold = await call({
  69  |           params: { ...params, temperatureAllowance: 4 },
  70  |         });
  71  |         input.columns.discharge_air_temperature.fill(20);
  72  |         const edited = await call();
  73  |         input.columns.discharge_air_temperature.fill(23);
  74  |         const restored = await call();
  75  |         const wrongContainer = await call({
  76  |           input: {
  77  |             ...input,
  78  |             columns: {
  79  |               ...input.columns,
  80  |               discharge_air_temperature: new Float32Array([23, 23, 23]),
  81  |             },
  82  |           },
  83  |         });
  84  |         const wrongIdentity = await call({
  85  |           input: { ...input, equipmentIds: ["OTHER", "AHU-APAR", "AHU-APAR"] },
  86  |         });
  87  |         const wrongBinding = await call({
  88  |           aparBinding: { ...binding, equipmentId: "OTHER" },
  89  |         });
  90  |         const invalidParameter = await call({
  91  |           params: { ...params, temperatureAllowance: true },
  92  |         });
  93  |         const collidingClock = await call({
  94  |           input: {
  95  |             ...input,
  96  |             timestampsUtc: [
  97  |               input.timestampsUtc[0],
  98  |               "2026-01-01T00:01:00.000000100Z",
  99  |               input.timestampsUtc[2],
  100 |             ],
  101 |           },
  102 |         });
  103 |         const final = await call();
  104 |         return {
  105 |           initial,
  106 |           threshold,
  107 |           edited,
  108 |           restored,
  109 |           wrongContainer,
  110 |           wrongIdentity,
  111 |           wrongBinding,
  112 |           invalidParameter,
  113 |           collidingClock,
  114 |           final,
  115 |         };
  116 |       } finally {
  117 |         worker.terminate();
  118 |       }
  119 |     },
  120 |     { url, params: definition.params, binding: definition.aparBinding },
  121 |   );
  122 |   expect(evidence.initial).toEqual({ raw: [1, 1, 1], faultSeconds: 120 });
  123 |   expect(evidence.threshold).toEqual({ raw: [0, 0, 0], faultSeconds: 0 });
  124 |   expect(evidence.edited).toEqual(evidence.threshold);
  125 |   expect(evidence.restored).toEqual(evidence.initial);
  126 |   expect(evidence.wrongContainer.error).toContain("Float64Array");
  127 |   expect(evidence.wrongIdentity.error).toBeTruthy();
  128 |   expect(evidence.wrongBinding.error).toBeTruthy();
  129 |   expect(evidence.invalidParameter.error).toContain("temperatureAllowance");
> 130 |   expect(evidence.collidingClock.error).toContain("60-second");
      |                                         ^ Error: expect(received).toContain(expected) // indexOf
  131 |   expect(evidence.final).toEqual(evidence.initial);
  132 | });
  133 | 
```