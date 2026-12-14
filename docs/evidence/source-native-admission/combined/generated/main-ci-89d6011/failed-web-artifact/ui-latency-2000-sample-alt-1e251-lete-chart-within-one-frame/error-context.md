# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: ui-latency.spec.ts >> 2000-sample alternating slider changes update the complete chart within one frame
- Location: browser/ui-latency.spec.ts:8:3

# Error details

```
Error: expect(received).toBeLessThan(expected)

Expected: < 16.7
Received:   18.5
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
      - paragraph [ref=e21]: g36.mzvav · multi-zone-vav-ahu
      - heading "Duct pressure below target at full fan command" [level=1] [ref=e22]
      - code [ref=e23]: g36.mzvav.fc01
      - generic [ref=e24]: reviewed · revision 10
      - list [ref=e25]:
        - listitem [ref=e26]:
          - generic [ref=e27]: public-addendum
          - link "Addendum u to ASHRAE Guideline 36-2018" [ref=e28] [cursor=pointer]:
            - /url: https://www.ashrae.org/file%20library/technical%20resources/standards%20and%20guidelines/standards%20addenda/g36_2018_u_20210330.pdf
          - text: · §5.16.14.6; Tables5.16.14.7–8; amended §5.16.14.11(b), .14 and .15 (mode suppression, alarm persistence, bounded test mode)
        - listitem [ref=e29]:
          - generic [ref=e30]: open-source-code
          - link "Open-FDD roadmap snapshot; app5.1.0 / PyPI4.6.0" [ref=e31] [cursor=pointer]:
            - /url: https://github.com/bbartling/open-fdd/tree/16b34032255f76fc4ff527c094c1b63f6f7085bd
          - text: · docs/rules/defaults-g36.md; registry FC1/FC4 and corresponding rule_math_a/b/c entries at pinned commit; representative source, variants retained
        - listitem [ref=e32]:
          - generic [ref=e33]: open-source-code
          - link "LBNL Modelica Buildings Library 13.0.1, G36 multi-zone VAV controller and CDL operators" [ref=e34] [cursor=pointer]:
            - /url: https://raw.githubusercontent.com/lbl-srg/modelica-buildings/3a4069890867437c9d23780f289de1d01d68d442/Buildings/Controls/OBC/ASHRAE/G36/AHUs/MultiZone/VAV/Controller.mo
          - text: · MultiZone/VAV/Controller.mo, SetPoints/SupplyFan.mo; CDL Reals/MovingAverage.mo and Logical/TrueDelay.mo; structure/operator witness, not an FC predicate
        - listitem [ref=e35]:
          - generic [ref=e36]: oba-original
          - link "Open Building Analytics original educational semantics and synthetic examples" [ref=e37] [cursor=pointer]:
            - /url: https://github.com/ACE-IoT-Solutions/open-building-analytics-wg
          - text: · spec/semantics.md; held-forward intervals, complete-window coverage, missing-data resets and zero startup holdoff are explicit educational choices
      - heading "What it detects" [level=2] [ref=e38]
      - paragraph [ref=e39]: The fan is being asked to work near its maximum, but measured duct pressure remains below target. Check pressure sensing and air distribution before changing the pressure target.
      - heading "Why it matters" [level=3] [ref=e40]
      - paragraph [ref=e41]: Persistent low duct pressure can leave terminals short of requested airflow. This screen directs a pressure, fan and air-path investigation; it does not identify a failed component or quantify savings.
      - heading "When to assess" [level=2] [ref=e42]
      - paragraph [ref=e43]: A fan command is not proof of delivered fan speed. A moving pressure setpoint can make this screening test transient. Public-addendum and representative-code basis; zone-group mode timestamps must cover every served group.
      - paragraph [ref=e44]: "Run proof: supply_fan_operating_status > 0.05, latest served-zone-group mode change is at least modeDelaySeconds old, except during bounded test mode"
      - group [ref=e45]:
        - generic "See this condition in the operating-state system" [ref=e46]
      - heading "Measurements in context" [level=2] [ref=e47]
      - figure "Illustrative point locations; verify the actual installation and point mapping before assessment.On small screens, scroll horizontally, or focus the diagram and use the left/right arrow keys." [ref=e48]:
        - region "Air handler diagram viewer" [ref=e49]:
          - img "Air handler signal locations Outdoor air passes a damper, filter, coil and supply fan before entering the supply duct. Fan proof and command connect to the fan. Duct pressure sensing and its target connect downstream. Operating state is controller information." [ref=e50]:
            - generic [ref=e58]:
              - generic [ref=e59]: Outdoor air
              - generic [ref=e60]: Damper
              - generic [ref=e61]: Filter
              - generic [ref=e62]: Coil
              - generic [ref=e63]: Supply fan
              - generic [ref=e64]: Supply duct
            - generic [ref=e65]: Duct pressure
            - generic [ref=e68]: Pressure target
            - generic [ref=e71]: Fan command
            - generic [ref=e74]: Fan run proof
      - heading "Equation" [level=2] [ref=e78]
      - generic [ref=e80]:
        - math [ref=e82]:
          - generic [ref=e84]:
            - generic [ref=e85]:
              - generic [ref=e86]:
                - generic [ref=e87]: p
                - generic [ref=e88]: ˉ
              - generic [ref=e89]: d
            - generic [ref=e90]: <
            - generic [ref=e91]:
              - generic [ref=e92]: p
              - generic [ref=e93]:
                - generic [ref=e94]: s
                - generic [ref=e95]: p
            - generic [ref=e96]: −
            - generic [ref=e97]:
              - generic [ref=e98]: ϵ
              - generic [ref=e99]: p
            - generic [ref=e100]: ∧
            - generic [ref=e101]:
              - generic [ref=e102]: u
              - generic [ref=e103]: f
            - generic [ref=e104]: ≥
            - generic [ref=e105]:
              - generic [ref=e106]: u
              - generic [ref=e107]:
                - generic [ref=e108]: f
                - generic [ref=e109]: u
                - generic [ref=e110]: l
                - generic [ref=e111]: l
            - generic [ref=e112]: −
            - generic [ref=e113]:
              - generic [ref=e114]: ϵ
              - generic [ref=e115]: u
        - generic [aria-hidden] [ref=e116]:
          - generic [ref=e117]:
            - generic [ref=e118]:
              - generic [ref=e122]:
                - generic [ref=e123]: p
                - text: ˉ
              - generic [ref=e127]: d
            - text: <
          - generic [ref=e135]:
            - generic [ref=e136]:
              - text: p
              - generic [ref=e137]: sp
            - text: −
          - generic [ref=e146]:
            - generic [ref=e147]:
              - text: ϵ
              - generic [ref=e148]: p
            - text: ∧
          - generic [ref=e156]:
            - generic [ref=e157]:
              - text: u
              - generic [ref=e158]: f
            - text: ≥
          - generic [ref=e166]:
            - generic [ref=e167]:
              - text: u
              - generic [ref=e168]: full
            - text: −
          - generic [ref=e178]:
            - text: ϵ
            - generic [ref=e179]: u
      - group [ref=e187]:
        - generic "Copyable LaTeX" [ref=e188]
      - heading "Logic" [level=2] [ref=e189]
      - paragraph [ref=e190]: Read each operator as a combination of its input nodes. Temporal stages apply before confirmation.
      - figure "Inputs → arithmetic and comparisons → raw predicate. Gates, windows and confirmation are separate pipeline stages." [ref=e191]:
        - region "Rule expression diagram viewer" [ref=e192]:
          - img "Rule expression graph; inputs flow left to right into comparisons and the final predicate" [ref=e193]:
            - generic "and" [ref=e200]
            - generic "lt" [ref=e203]
            - generic "discharge_air_static_pressure" [ref=e206]
            - generic "sub" [ref=e209]
            - generic "discharge_air_static_pressure_setpoint" [ref=e212]
            - generic "pressureError" [ref=e215]
            - generic "gte" [ref=e218]
            - generic "supply_fan_speed_command" [ref=e221]
            - generic "sub" [ref=e224]
            - generic "fullLoadThreshold" [ref=e227]
            - generic "fanSpeedError" [ref=e230]
        - paragraph [ref=e234]: Scroll to inspect the full graph. Focus the diagram and use left/right or up/down arrow keys to pan; labels retain their readable size.
        - group [ref=e235]:
          - generic "Text alternative" [ref=e236]
      - table "Symbols and quantities" [ref=e238]:
        - caption [ref=e239]: Symbols and quantities
        - rowgroup [ref=e240]:
          - row [ref=e241]:
            - columnheader "Symbol" [ref=e242]
            - columnheader "Meaning" [ref=e243]
            - columnheader "Unit" [ref=e244]
        - rowgroup [ref=e245]:
          - row [ref=e246]:
            - cell [ref=e247]:
              - generic [ref=e248]:
                - math [ref=e250]:
                  - generic [ref=e253]:
                    - generic [ref=e254]:
                      - generic [ref=e255]: p
                      - generic [ref=e256]: ˉ
                    - generic [ref=e257]: d
                - generic [ref=e260]:
                  - generic [ref=e264]:
                    - generic [ref=e265]: p
                    - text: ˉ
                  - generic [ref=e269]: d
            - cell "Trailing time-weighted discharge pressure; discharge_air_static_pressure after smoothing" [ref=e277]
            - cell "Pa" [ref=e278]
          - row [ref=e279]:
            - cell [ref=e280]:
              - generic [ref=e281]:
                - math [ref=e283]:
                  - generic [ref=e286]:
                    - generic [ref=e287]: p
                    - generic [ref=e288]:
                      - generic [ref=e289]: s
                      - generic [ref=e290]: p
                - generic [ref=e293]:
                  - text: p
                  - generic [ref=e294]: sp
            - cell "Current discharge_air_static_pressure_setpoint" [ref=e303]
            - cell "Pa" [ref=e304]
          - row [ref=e305]:
            - cell [ref=e306]:
              - generic [ref=e307]:
                - math [ref=e309]:
                  - generic [ref=e312]:
                    - generic [ref=e313]: ϵ
                    - generic [ref=e314]: p
                - generic [ref=e317]:
                  - text: ϵ
                  - generic [ref=e318]: p
            - cell "pressureError allowance" [ref=e326]
            - cell "Pa" [ref=e327]
          - row [ref=e328]:
            - cell [ref=e329]:
              - generic [ref=e330]:
                - math [ref=e332]:
                  - generic [ref=e335]:
                    - generic [ref=e336]: u
                    - generic [ref=e337]: f
                - generic [ref=e340]:
                  - text: u
                  - generic [ref=e341]: f
            - cell "Current supply_fan_speed_command" [ref=e349]
            - cell "%" [ref=e350]
          - row [ref=e351]:
            - cell [ref=e352]:
              - generic [ref=e353]:
                - math [ref=e355]:
                  - generic [ref=e358]:
                    - generic [ref=e359]: u
                    - generic [ref=e360]:
                      - generic [ref=e361]: f
                      - generic [ref=e362]: u
                      - generic [ref=e363]: l
                      - generic [ref=e364]: l
                - generic [ref=e367]:
                  - text: u
                  - generic [ref=e368]: full
            - cell "fullLoadThreshold nominal full command" [ref=e377]
            - cell "%" [ref=e378]
          - row [ref=e379]:
            - cell [ref=e380]:
              - generic [ref=e381]:
                - math [ref=e383]:
                  - generic [ref=e386]:
                    - generic [ref=e387]: ϵ
                    - generic [ref=e388]: u
                - generic [ref=e391]:
                  - text: ϵ
                  - generic [ref=e392]: u
            - cell "fanSpeedError allowance in percentage points" [ref=e400]
            - cell "%" [ref=e401]
      - heading "Timing example" [level=2] [ref=e402]
      - paragraph [ref=e403]: Unknown intervals are unassessed. Confirmation begins after the required elapsed duration; it does not add fault time retroactively.
      - generic [ref=e404]:
        - heading "Try the rule" [level=2] [ref=e405]
        - generic [ref=e406]:
          - text: Example
          - combobox "Example" [ref=e407]:
            - option "2000 held samples" [selected]
        - paragraph [ref=e408]: Adjust a parameter to evaluate the worked-example inputs locally in the Rust worker.
        - paragraph [ref=e409]: Each example starts with its stated parameter overrides. The table below lists the card defaults.
        - generic [ref=e410]:
          - generic [ref=e411]: "pressureError: 25 Pa"
          - 'slider "pressureError: 25 Pa" [ref=e412]': "25"
        - generic [ref=e413]:
          - generic [ref=e414]: "fullLoadThreshold: 99 %"
          - 'slider "fullLoadThreshold: 99 %" [ref=e415]': "99"
        - generic [ref=e416]:
          - generic [ref=e417]: "fanSpeedError: 5 %"
          - 'slider "fanSpeedError: 5 %" [ref=e418]': "5"
        - generic [ref=e419]:
          - generic [ref=e420]: "smoothingSeconds: 0 s"
          - 'slider "smoothingSeconds: 0 s" [ref=e421]': "0"
        - generic [ref=e422]:
          - generic [ref=e423]: "confirmationSeconds: 0 s"
          - 'slider "confirmationSeconds: 0 s" [ref=e424]': "0"
        - generic [ref=e425]:
          - generic [ref=e426]: "holdoffSeconds: 0 s"
          - 'slider "holdoffSeconds: 0 s" [ref=e427]': "0"
        - generic [ref=e428]:
          - generic [ref=e429]: "maxGapSeconds: 3600 s"
          - 'slider "maxGapSeconds: 3600 s" [ref=e430]': "3600"
        - generic [ref=e431]:
          - generic [ref=e432]: "coverageFloor: 0 1"
          - 'slider "coverageFloor: 0 1" [ref=e433]': "0"
        - generic [ref=e434]:
          - generic [ref=e435]: "modeDelaySeconds: 1800 s"
          - 'slider "modeDelaySeconds: 1800 s" [ref=e436]': "1800"
        - generic [ref=e437]:
          - generic [ref=e438]: "testModeStartedAt: -1 s"
          - 'slider "testModeStartedAt: -1 s" [ref=e439]': "-1"
        - generic [ref=e440]:
          - generic [ref=e441]: "testModeDurationSeconds: 7200 s"
          - 'slider "testModeDurationSeconds: 7200 s" [ref=e442]': "7200"
        - status [ref=e443]: fault · 59940 fault seconds · 14.00 ms including worker transfer
        - paragraph [ref=e444]: Covered 119940 of 119940 running seconds.
        - 'figure "Held-forward observations in canonical SI. Orange bands: fault; green: false; gray: unassessed or data gap. Band width represents elapsed time." [ref=e445]':
          - generic [ref=e446]:
            - text: Trend signal
            - combobox "Trend signal" [ref=e447]:
              - option "discharge_air_static_pressure" [selected]
              - option "discharge_air_static_pressure_setpoint"
              - option "supply_fan_speed_command"
              - option "supply_fan_operating_status"
              - option "zone_group_mode_last_changed_at"
          - img "discharge_air_static_pressure held-forward trend and raw and confirmed fault bands; orange is fault, green is false, gray is unassessed or gap" [ref=e448]:
            - generic [ref=e450]: "200"
            - generic [ref=e451]: "200"
            - generic [ref=e452]: Raw
            - generic [ref=e453]: Confirmed
            - generic [ref=e460]: 2026-01-01T00:00:00.000Z
            - generic [ref=e461]: 2026-01-02T09:19:00.000Z
        - generic [ref=e463]:
          - text: Inspect sample
          - slider "Inspect sample" [ref=e464]: "0"
        - paragraph [ref=e465]: 2026-01-01T00:00:00.000Z · raw false · confirmed false
        - table "Actual inputs and processed operands at the selected sample" [ref=e467]:
          - caption [ref=e468]: Actual inputs and processed operands at the selected sample
          - rowgroup [ref=e469]:
            - row [ref=e470]:
              - columnheader "Quantity" [ref=e471]
              - columnheader "Value" [ref=e472]
          - rowgroup [ref=e473]:
            - row [ref=e474]:
              - cell "discharge_air_static_pressure" [ref=e475]
              - cell "200 Pa" [ref=e476]
            - row [ref=e477]:
              - cell "discharge_air_static_pressure_setpoint" [ref=e478]
              - cell "250 Pa" [ref=e479]
            - row [ref=e480]:
              - cell "supply_fan_speed_command" [ref=e481]
              - cell "90 %" [ref=e482]
            - row [ref=e483]:
              - cell "supply_fan_operating_status" [ref=e484]
              - cell "1" [ref=e485]
            - row [ref=e486]:
              - cell "zone_group_mode_last_changed_at" [ref=e487]
              - cell "0 s" [ref=e488]
            - row [ref=e489]:
              - cell "averagedPressure" [ref=e490]
              - cell "200" [ref=e491]
            - row [ref=e492]:
              - cell "modeSuppressed" [ref=e493]
              - cell "0" [ref=e494]
            - row [ref=e495]:
              - cell "rawInstant" [ref=e496]
              - cell "0" [ref=e497]
            - row [ref=e498]:
              - cell "testModeActive" [ref=e499]
              - cell "0" [ref=e500]
      - heading "Parameters" [level=2] [ref=e501]
      - paragraph [ref=e502]: Display units can change. Evaluation always uses canonical SI values.
      - table [ref=e504]:
        - rowgroup [ref=e505]:
          - row [ref=e506]:
            - columnheader "Parameter" [ref=e507]
            - columnheader "Default" [ref=e508]
            - columnheader "Range (SI)" [ref=e509]
            - columnheader "Source" [ref=e510]
        - rowgroup [ref=e511]:
          - row [ref=e512]:
            - cell [ref=e513]:
              - text: pressureError
              - paragraph [ref=e514]: Duct pressure tolerance; draft public-addendum interpretation.
            - cell "25 Pa" [ref=e515]
            - cell "0–1000" [ref=e516]
            - cell "g36-2018-u" [ref=e517]
          - row [ref=e518]:
            - cell [ref=e519]:
              - text: fullLoadThreshold
              - paragraph [ref=e520]: Nominal full-load command threshold.
            - cell "99 %" [ref=e521]
            - cell "0–100" [ref=e522]
            - cell "g36-2018-u" [ref=e523]
          - row [ref=e524]:
            - cell [ref=e525]:
              - text: fanSpeedError
              - paragraph [ref=e526]: Fan command tolerance deducted from full-load threshold.
            - cell "5 %" [ref=e527]
            - cell "0–100" [ref=e528]
            - cell "g36-2018-u" [ref=e529]
          - row [ref=e530]:
            - cell [ref=e531]:
              - text: smoothingSeconds
              - paragraph [ref=e532]: Trailing full-window time-weighted mean of measured duct pressure.
            - cell "300 s" [ref=e533]
            - cell "0–86400" [ref=e534]
            - cell "g36-2018-u" [ref=e535]
          - row [ref=e536]:
            - cell [ref=e537]:
              - text: confirmationSeconds
              - paragraph [ref=e538]: Uninterrupted raw-fault duration before confirmation; counts only subsequent time.
            - cell "1800 s" [ref=e539]
            - cell "0–86400" [ref=e540]
            - cell "g36-2018-u" [ref=e541]
          - row [ref=e542]:
            - cell [ref=e543]:
              - text: holdoffSeconds
              - paragraph [ref=e544]: Educational slice startup suppression; guideline mode-change handling remains unverified.
            - cell "0 s" [ref=e545]
            - cell "0–86400" [ref=e546]
            - cell "oba-original" [ref=e547]
          - row [ref=e548]:
            - cell [ref=e549]:
              - text: maxGapSeconds
              - paragraph [ref=e550]: Larger forward intervals are uncovered and reset state.
            - cell "3600 s" [ref=e551]
            - cell "1–86400" [ref=e552]
            - cell "oba-original" [ref=e553]
          - row [ref=e554]:
            - cell [ref=e555]:
              - text: coverageFloor
              - paragraph [ref=e556]: Minimum covered-to-active fraction for assessment.
            - cell "0" [ref=e557]
            - cell "0–1" [ref=e558]
            - cell "oba-original" [ref=e559]
          - row [ref=e560]:
            - cell [ref=e561]:
              - text: modeDelaySeconds
              - paragraph [ref=e562]: Suppress evaluation until this elapsed interval has passed after the latest change in any served zone group.
            - cell "1800 s" [ref=e563]
            - cell "0–86400" [ref=e564]
            - cell "g36-2018-u" [ref=e565]
          - row [ref=e566]:
            - cell [ref=e567]:
              - text: testModeStartedAt
              - paragraph [ref=e568]: UTC Unix seconds at test start; -1 disables the bounded commissioning override.
            - cell "-1 s" [ref=e569]
            - cell "-1–4102444800" [ref=e570]
            - cell "oba-original" [ref=e571]
          - row [ref=e572]:
            - cell [ref=e573]:
              - text: testModeDurationSeconds
              - paragraph [ref=e574]: Temporarily zero mode-change and alarm delays for at most two hours, then restore normal delays.
            - cell "7200 s" [ref=e575]
            - cell "1–7200" [ref=e576]
            - cell "g36-2018-u" [ref=e577]
      - heading "False positives and limits" [level=2] [ref=e578]
      - list [ref=e579]:
        - listitem [ref=e580]: A fan command is not proof of delivered fan speed.
        - listitem [ref=e581]: A moving pressure setpoint can make this screening test transient.
      - heading "Likely causes and next checks" [level=2] [ref=e582]
      - list [ref=e583]:
        - listitem [ref=e584]: Air path restriction or leakage
        - listitem [ref=e585]: Fan capacity or drive problem
        - listitem [ref=e586]: Pressure measurement or setpoint error
      - heading "Next checks" [level=3] [ref=e587]
      - list [ref=e588]:
        - listitem [ref=e589]: Compare the duct pressure reading with an independent instrument and verify its units and measurement location.
        - listitem [ref=e590]: Compare drive speed feedback with its command; inspect belt, rotation, fan and damper operation.
        - listitem [ref=e591]: Inspect duct leakage and terminal demand before increasing the pressure target.
      - heading "Variants" [level=2] [ref=e592]
      - list [ref=e593]:
        - listitem [ref=e594]: openfdd.fc1
      - article [ref=e595]:
        - heading "Duct pressure below target at full fan command" [level=3] [ref=e596]
        - generic [ref=e597]:
          - link "openfdd.fc1 at the pinned upstream commit" [ref=e598] [cursor=pointer]:
            - /url: https://github.com/bbartling/open-fdd/blob/16b34032255f76fc4ff527c094c1b63f6f7085bd/sql/fdd/postgres/rules/fc1_duct_static_low.sql
          - paragraph [ref=e599]: The upstream reference is available; its OBA card is still being authored.
          - list [ref=e600]:
            - listitem [ref=e601]: This card uses a five-minute trailing pressure mean; pinned Open-FDD compares the current pressure sample.
            - listitem [ref=e602]: This card uses pressure allowance25Pa and fan threshold99-5=94%; pinned Open-FDD uses29.8608Pa and100-13=87%.
            - listitem [ref=e603]: This card defaults to1800s confirmation; pinned Open-FDD FC1 uses300s and additional upstream run-proof/operational gates.
      - heading "Implementations" [level=2] [ref=e604]
      - tablist "Implementation language" [ref=e605]:
        - tab "python" [selected] [ref=e606]
        - tab "rust" [ref=e607]
        - tab "sql" [ref=e608]
        - tab "r" [ref=e609]
        - tab "axon" [ref=e610]
        - tab "cdl" [ref=e611]
      - tabpanel "python" [ref=e612]:
        - paragraph [ref=e613]: verified · Native implementation; run conformance to establish current vector coverage.
        - paragraph [ref=e614]: Every independent vector passes Level 2.
        - generic [ref=e615]:
          - link "Repository file" [ref=e616] [cursor=pointer]:
            - /url: https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/blob/main/packages/python/src/open_building_analytics/rules/g36/mzvav/fc01.py
          - button "Copy code" [ref=e617]
          - region "Implementation source preview" [ref=e618]:
            - code [ref=e620]:
              - generic [ref=e621]: "\"\"\"Low duct pressure when the fan is near full load.\"\"\""
              - generic [ref=e622]: "def predicate(values, params):"
              - generic [ref=e623]: pressure = values["discharge_air_static_pressure"]
              - generic [ref=e624]: setpoint = values["discharge_air_static_pressure_setpoint"]
              - generic [ref=e625]: speed = values["supply_fan_speed_command"]
              - generic [ref=e626]: return (
              - generic [ref=e627]: pressure < setpoint - params["pressureError"]
              - generic [ref=e628]: and speed >= params["fullLoadThreshold"] - params["fanSpeedError"]
              - generic [ref=e629]: )
      - heading "Golden vectors" [level=2] [ref=e630]
      - list [ref=e631]:
        - listitem [ref=e632]:
          - text: 2000 held samples (fault)
          - button "Download vector" [ref=e633]
          - generic [ref=e634]:
            - text: ·
            - link "input.csv" [ref=e635] [cursor=pointer]:
              - /url: /vectors/g36.mzvav.fc01/ui-latency-2000-alternating/input.csv
          - generic [ref=e636]:
            - text: ·
            - link "case.json" [ref=e637] [cursor=pointer]:
              - /url: /vectors/g36.mzvav.fc01/ui-latency-2000-alternating/case.json
          - generic [ref=e638]:
            - text: ·
            - link "expected.json" [ref=e639] [cursor=pointer]:
              - /url: /vectors/g36.mzvav.fc01/ui-latency-2000-alternating/expected.json
      - group [ref=e640]:
        - generic "Worked-example derivation and notes" [ref=e641]
      - paragraph [ref=e642]: Original explanatory prose and independently authored logic. Public addendum plus accepted representative Open-FDD source; LBNL source supplies control/operator context. No ASHRAE table or clause text reproduced.
  - contentinfo [ref=e643]:
    - text: Educational screening output · SI evaluation · Explicit unknowns · Original explanations ·
    - link "Licenses and notices" [ref=e644] [cursor=pointer]:
      - /url: /licenses/THIRD_PARTY_NOTICES.md
```

# Test source

```ts
  123 |             (resolve, reject) => {
  124 |               requestAnimationFrame(() => {
  125 |                 let changes = 0;
  126 |                 const started = performance.now();
  127 |                 const timeout = setTimeout(() => {
  128 |                   observer.disconnect();
  129 |                   reject(new Error("Fault-band DOM update timed out"));
  130 |                 }, 2000);
  131 |                 const observer = new MutationObserver((records) => {
  132 |                   changes += records.length;
  133 |                   // Capture observer entry time, then synchronously validate the complete DOM state.
  134 |                   // No other task can change the DOM during this validation.
  135 |                   const ended = performance.now();
  136 |                   const rectangles = geometry();
  137 |                   const complete = [200, 240].every((y) => {
  138 |                     const row = rectangles
  139 |                       .filter((rectangle) => rectangle.y === y)
  140 |                       .sort((a, b) => a.x - b.x);
  141 |                     let cursor = 0;
  142 |                     for (const rectangle of row) {
  143 |                       const left = ((rectangle.x - 80) * 1999) / 690;
  144 |                       const right = left + (rectangle.width * 1999) / 690;
  145 |                       const first = Math.round(left),
  146 |                         last = Math.round(right);
  147 |                       if (
  148 |                         Math.abs(left - first) > 1e-6 ||
  149 |                         Math.abs(right - last) > 1e-6 ||
  150 |                         first !== cursor ||
  151 |                         last <= first
  152 |                       )
  153 |                         return false;
  154 |                       for (let index = first; index < last; index++) {
  155 |                         const fault =
  156 |                           value === 25 &&
  157 |                           (pattern === "constant" || index % 2 === 1);
  158 |                         if (rectangle.fill !== (fault ? "#f6511d" : "#4a9470"))
  159 |                           return false;
  160 |                       }
  161 |                       cursor = last;
  162 |                     }
  163 |                     return cursor === 1999;
  164 |                   });
  165 |                   if (!complete) return;
  166 |                   observer.disconnect();
  167 |                   clearTimeout(timeout);
  168 |                   maximumSegments = Math.max(
  169 |                     maximumSegments,
  170 |                     rectangles.length,
  171 |                   );
  172 |                   resolve({ ms: ended - started, mutations: changes });
  173 |                 });
  174 |                 observer.observe(svg, {
  175 |                   subtree: true,
  176 |                   attributes: true,
  177 |                   attributeFilter: ["fill", "d", "x", "width"],
  178 |                   childList: true,
  179 |                 });
  180 |                 slider.value = String(value);
  181 |                 slider.dispatchEvent(new Event("input", { bubbles: true }));
  182 |               });
  183 |             },
  184 |           );
  185 |           if (iteration >= 5) {
  186 |             measured.push(sample.ms);
  187 |             mutations.push(sample.mutations);
  188 |           }
  189 |         }
  190 |         const widths = [200, 240].map((y) =>
  191 |           geometry()
  192 |             .filter((segment) => segment.y === y)
  193 |             .reduce((sum, segment) => sum + segment.width, 0),
  194 |         );
  195 |         const sorted = [...measured].sort((a, b) => a - b);
  196 |         return {
  197 |           measured,
  198 |           mutations,
  199 |           median: sorted[Math.floor(sorted.length / 2)],
  200 |           p95: sorted[Math.ceil(sorted.length * 0.95) - 1],
  201 |           bandNodes,
  202 |           maximumSegments,
  203 |           widths,
  204 |           warmups: 5,
  205 |           timedChanges: measured.length,
  206 |         };
  207 |       },
  208 |       { pattern },
  209 |     );
  210 |     const receipt = testInfo.outputPath("slider-to-chart-latency.json");
  211 |     writeFileSync(receipt, JSON.stringify(evidence, null, 2));
  212 |     await testInfo.attach("slider-to-chart-latency.json", {
  213 |       path: receipt,
  214 |       contentType: "application/json",
  215 |     });
  216 |     console.log(
  217 |       `Slider->chart DOM: median ${evidence.median.toFixed(2)}ms p95 ${evidence.p95.toFixed(2)}ms; ${evidence.bandNodes} band paths / ${evidence.maximumSegments} exact segments`,
  218 |     );
  219 |     expect(evidence.timedChanges).toBe(15);
  220 |     expect(evidence.bandNodes).toBe(6);
  221 |     expect(evidence.maximumSegments).toBe(3998);
  222 |     for (const width of evidence.widths) expect(width).toBeCloseTo(690, 6);
> 223 |     expect(evidence.p95).toBeLessThan(16.7);
      |                          ^ Error: expect(received).toBeLessThan(expected)
  224 |   });
  225 | 
  226 | test("color-grouped paths retain exact oversized-gap boundaries", async ({
  227 |   page,
  228 | }) => {
  229 |   for (const [family, directory, id] of [
  230 |     ["g36.mzvav", "fc01", "g36.mzvav.fc01"],
  231 |     ["g36.mzvav", "fc04", "g36.mzvav.fc04"],
  232 |     ["oba", "sensor-flatline", "oba.sensor.flatline"],
  233 |   ]) {
  234 |     const root = resolve("..", "rules", family, directory);
  235 |     const card = JSON.parse(readFileSync(resolve(root, "card.yaml"), "utf8"));
  236 |     const info = JSON.parse(
  237 |       readFileSync(resolve(root, "vectors/gap/case.json"), "utf8"),
  238 |     );
  239 |     const expected = JSON.parse(
  240 |       readFileSync(resolve(root, "vectors/gap/expected.json"), "utf8"),
  241 |     );
  242 |     const timestamps = readFileSync(
  243 |       resolve(root, "vectors/gap/input.csv"),
  244 |       "utf8",
  245 |     )
  246 |       .trim()
  247 |       .split(/\r?\n/)
  248 |       .slice(1)
  249 |       .map((row) => Date.parse(row.split(",")[0]) / 1000);
  250 |     const maxGap =
  251 |       info.params.maxGapSeconds ??
  252 |       card.parameters.find(
  253 |         (parameter: { name: string }) => parameter.name === "maxGapSeconds",
  254 |       ).default;
  255 |     await page.goto(`/#rules/${id}`);
  256 |     await page
  257 |       .getByRole("combobox", { name: "Example", exact: true })
  258 |       .selectOption("gap");
  259 |     await expect(page.getByRole("status")).toContainText(
  260 |       `${expected.summary.faultSeconds} fault seconds`,
  261 |     );
  262 |     const chart = page.getByRole("img", {
  263 |       name: /held-forward trend and raw and confirmed fault bands/,
  264 |     });
  265 |     const rectangles = await chart
  266 |       .locator('path[data-band][fill="#777"]')
  267 |       .evaluateAll((elements) =>
  268 |         elements.flatMap((element) =>
  269 |           Array.from(
  270 |             element
  271 |               .getAttribute("d")!
  272 |               .matchAll(
  273 |                 /M([-\d.e+]+),([-\d.e+]+)h([-\d.e+]+)v25h([-\d.e+]+)Z/g,
  274 |               ),
  275 |             (match) => ({
  276 |               x: Number(match[1]),
  277 |               y: Number(match[2]),
  278 |               width: Number(match[3]),
  279 |             }),
  280 |           ),
  281 |         ),
  282 |       );
  283 |     const duration = timestamps.at(-1)! - timestamps[0];
  284 |     let gaps = 0;
  285 |     for (let index = 0; index + 1 < timestamps.length; index++) {
  286 |       if (timestamps[index + 1] - timestamps[index] <= maxGap) continue;
  287 |       gaps++;
  288 |       const x = 80 + (690 * (timestamps[index] - timestamps[0])) / duration;
  289 |       const width =
  290 |         (690 * (timestamps[index + 1] - timestamps[index])) / duration;
  291 |       for (const y of [200, 240])
  292 |         expect(
  293 |           rectangles.some(
  294 |             (rectangle) =>
  295 |               rectangle.y === y &&
  296 |               Math.abs(rectangle.x - x) < 1e-6 &&
  297 |               Math.abs(rectangle.width - width) < 1e-6,
  298 |           ),
  299 |         ).toBe(true);
  300 |     }
  301 |     expect(gaps).toBeGreaterThan(0);
  302 |   }
  303 | });
  304 | 
  305 | test("band geometry invalidates on equal-length shifted control events and changed gap limits", async ({
  306 |   page,
  307 | }) => {
  308 |   await page.goto("/#rules/g36.mzvav.fc01");
  309 |   await page
  310 |     .getByRole("combobox", { name: "Example", exact: true })
  311 |     .selectOption("sparse-mode-expiry");
  312 |   const chart = page.getByRole("img", {
  313 |     name: /held-forward trend and raw and confirmed fault bands/,
  314 |   });
  315 |   const geometry = () =>
  316 |     chart
  317 |       .locator("path[data-band]")
  318 |       .evaluateAll((paths) =>
  319 |         paths
  320 |           .flatMap((path) =>
  321 |             Array.from(
  322 |               path
  323 |                 .getAttribute("d")!
```