# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: metadata.spec.ts >> mobile light: dedicated allowances require commissioning and refusal downloads stay typed
- Location: browser/unitary/metadata.spec.ts:50:3

# Error details

```
Error: expect(received).toEqual(expected) // deep equality

- Expected  -  1
+ Received  + 52

- Array []
+ Array [
+   Object {
+     "description": "Ensure elements that have scrollable content are accessible by keyboard in Safari",
+     "help": "Scrollable region must have keyboard access",
+     "helpUrl": "https://dequeuniversity.com/rules/axe/4.14/scrollable-region-focusable?application=playwright",
+     "id": "scrollable-region-focusable",
+     "impact": "serious",
+     "nodes": Array [
+       Object {
+         "all": Array [],
+         "any": Array [
+           Object {
+             "data": null,
+             "id": "focusable-content",
+             "impact": "serious",
+             "message": "Element should have focusable content",
+             "relatedNodes": Array [],
+           },
+           Object {
+             "data": null,
+             "id": "focusable-element",
+             "impact": "serious",
+             "message": "Element should be focusable",
+             "relatedNodes": Array [],
+           },
+         ],
+         "failureSummary": "Fix any of the following:
+   Element should have focusable content
+   Element should be focusable",
+         "html": "<div class=\"table-scroll\">",
+         "impact": "serious",
+         "none": Array [],
+         "target": Array [
+           ".table-scroll:nth-child(16)",
+         ],
+       },
+     ],
+     "tags": Array [
+       "cat.keyboard",
+       "wcag2a",
+       "wcag211",
+       "wcag213",
+       "TTv5",
+       "TT4.a",
+       "EN-301-549",
+       "EN-9.2.1.1",
+       "EN-9.2.1.3",
+       "RGAAv4",
+       "RGAA-7.3.2",
+     ],
+   },
+ ]
```

# Page snapshot

```yaml
- generic [ref=e2]:
  - link "Skip to content" [ref=e3] [cursor=pointer]:
    - /url: /mounted/#main
  - banner [ref=e4]:
    - link "Open Building Analytics" [ref=e5] [cursor=pointer]:
      - /url: /mounted/#rules
    - paragraph [ref=e6]: Understand the rule. Inspect the evidence. Investigate the building.
    - navigation "Main" [ref=e7]:
      - link "Learn" [ref=e8] [cursor=pointer]:
        - /url: /mounted/#learn
      - link "Rule library" [ref=e9] [cursor=pointer]:
        - /url: /mounted/#rules
      - link "Playground" [ref=e10] [cursor=pointer]:
        - /url: /mounted/#playground
      - link "Conformance" [ref=e11] [cursor=pointer]:
        - /url: /mounted/#conformance
      - link "Glossary" [ref=e12] [cursor=pointer]:
        - /url: /mounted/#glossary
      - link "About" [ref=e13] [cursor=pointer]:
        - /url: /mounted/#about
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
      - paragraph [ref=e21]: g36.szvav · single-zone-vav-air-handling-unit
      - heading "Excess outdoor-air indication at minimum demand" [level=1] [ref=e22]
      - code [ref=e23]: g36.szvav.fc06
      - generic [ref=e24]: draft · revision 1
      - list [ref=e25]:
        - listitem [ref=e26]:
          - generic [ref=e27]: public-addendum
          - link "Addendum p to ASHRAE Guideline 36-2021" [ref=e28] [cursor=pointer]:
            - /url: https://www.ashrae.org/file%20library/technical%20resources/standards%20and%20guidelines/standards%20addenda/g36_2021_p_20240229.pdf
          - text: · g36-2021-p printed22-25 final table
        - listitem [ref=e29]:
          - generic [ref=e30]: oba-original
          - link "Open Building Analytics original educational semantics and synthetic examples" [ref=e31] [cursor=pointer]:
            - /url: https://github.com/ACE-IoT-Solutions/open-building-analytics-wg
          - text: · spec/unitary/README.md; reviewed operational policy and hand controls
      - heading "What it detects" [level=2] [ref=e32]
      - paragraph [ref=e33]: Excess outdoor-air indication at minimum demand. Reviewed source and operational metadata; native execution is unavailable.
      - heading "Why it matters" [level=3] [ref=e34]
      - paragraph [ref=e35]: This screening condition identifies evidence worth investigating without establishing a unique root cause.
      - heading "When to assess" [level=2] [ref=e36]
      - paragraph [ref=e37]: Thermal selection requires MAT. Station selection without MAT allows partial true/unknown assessment; it never silently removes the distance branch. Positive SZ fixtures qualify integrated common-OA topology. An absent economizer is not fabricated as a measured endpoint; future schema must explicitly refuse unsupported topology or separately review omission/classification behavior.
      - paragraph [ref=e38]: "Run proof: Explicit own operating status, Qualified family classifier and installed/absent coils, Known served-group mode history, Known own-condition alarm reportability"
      - heading "Measurements in context" [level=2] [ref=e39]
      - region "Unitary equipment context" [ref=e40]:
        - paragraph [ref=e41]: own single-zone VAV AHU with qualified common-OA economizer and explicitly installed/absent hydronic paths Positive SZ fixtures qualify integrated common-OA topology. An absent economizer is not fabricated as a measured endpoint; future schema must explicitly refuse unsupported topology or separately review omission/classification behavior.
        - figure "Qualified physical measurements · original OBA teaching diagram" [ref=e42]:
          - figure "Inputs → arithmetic and comparisons → raw predicate. Gates, windows and confirmation are separate pipeline stages." [ref=e44]:
            - region "Qualified physical measurements diagram viewer" [ref=e45]:
              - img "Rule expression graph; inputs flow left to right into comparisons and the final predicate" [ref=e46]:
                - generic "Qualified return reference R" [ref=e55]:
                  - generic "Qualified return reference R" [ref=e57]: Qualified returnreference R
                - generic "Own mixing interval" [ref=e58]
                - generic "Qualified outdoor reference O" [ref=e61]:
                  - generic "Qualified outdoor reference O" [ref=e63]: Qualified outdoorreference O
                - generic "Own mixed-air sensor M" [ref=e64]
                - generic "Independent R mean" [ref=e67]
                - generic "Independent O mean" [ref=e70]
                - generic "Independent M mean" [ref=e73]
                - generic "Explicit thermalRatio OR airflowStation selection" [ref=e76]:
                  - generic "Explicit thermalRatio OR airflowStation selection" [ref=e78]: Explicit thermalRatioOR airflowStationselection
                - generic "Selected current fraction branch" [ref=e79]:
                  - generic "Selected current fraction branch" [ref=e81]: Selected currentfraction branch
                - generic "Current active minimum and qualified total flow" [ref=e82]:
                  - generic "Current active minimum and qualified total flow" [ref=e84]: Current active minimumand qualified total flow
                - generic "OA station only when selected" [ref=e85]:
                  - generic "OA station only when selected" [ref=e87]: OA station only whenselected
                - generic "Separate mean-distance branch; unavailable if MAT absent" [ref=e88]:
                  - generic "Separate mean-distance branch; unavailable if MAT absent" [ref=e90]: Separate mean-distancebranch; unavailable ifMAT absent
            - paragraph [ref=e92]: Scroll to inspect the full graph. Focus the diagram and use left/right or up/down arrow keys to pan; labels retain their readable size.
            - group [ref=e93]:
              - generic "Text alternative" [ref=e94]
          - group [ref=e95]:
            - generic "Original Mermaid source" [ref=e96]
        - figure "Structural and operating-state applicability · original OBA teaching diagram" [ref=e97]:
          - figure "Inputs → arithmetic and comparisons → raw predicate. Gates, windows and confirmation are separate pipeline stages." [ref=e99]:
            - region "Structural and operating-state applicability diagram viewer" [ref=e100]:
              - img "Rule expression graph; inputs flow left to right into comparisons and the final predicate" [ref=e101]:
                - generic "Explicit installed / absent bindings" [ref=e105]:
                  - generic "Explicit installed / absent bindings" [ref=e107]: Explicit installed /absent bindings
                - generic "Condition structurally available?" [ref=e108]:
                  - generic "Condition structurally available?" [ref=e110]: Condition structurallyavailable?
                - 'generic "Not applicable: no invented inputs" [ref=e111]':
                  - 'generic "Not applicable: no invented inputs" [ref=e113]': "Not applicable: noinvented inputs"
                - generic "no" [ref=e114]
                - generic "Own-family current classifier" [ref=e117]:
                  - generic "Own-family current classifier" [ref=e119]: Own-family currentclassifier
                - generic "yes" [ref=e120]
                - generic "Known supported states 1,4" [ref=e123]:
                  - generic "Known supported states 1,4" [ref=e125]: Known supported states1,4
                - 'generic "Unknown evidence: not residual state" [ref=e126]':
                  - 'generic "Unknown evidence: not residual state" [ref=e128]': "Unknown evidence: notresidual state"
                - generic "Assess only with local operand readiness" [ref=e129]:
                  - generic "Assess only with local operand readiness" [ref=e131]: Assess only with localoperand readiness
                - generic "Active running time remains uncovered" [ref=e132]:
                  - generic "Active running time remains uncovered" [ref=e134]: Active running timeremains uncovered
            - paragraph [ref=e136]: Scroll to inspect the full graph. Focus the diagram and use left/right or up/down arrow keys to pan; labels retain their readable size.
            - group [ref=e137]:
              - generic "Text alternative" [ref=e138]
          - group [ref=e139]:
            - generic "Original Mermaid source" [ref=e140]
        - figure "Independent evidence and alarm reporting · original OBA teaching diagram" [ref=e141]:
          - figure "Inputs → arithmetic and comparisons → raw predicate. Gates, windows and confirmation are separate pipeline stages." [ref=e143]:
            - region "Independent evidence and alarm reporting diagram viewer" [ref=e144]:
              - img "Rule expression graph; inputs flow left to right into comparisons and the final predicate" [ref=e145]:
                - generic "Supplied 60s observations" [ref=e150]:
                  - generic "Supplied 60s observations" [ref=e152]: Supplied 60sobservations
                - generic "Independent full windows" [ref=e153]
                - generic "Current commands and proof" [ref=e156]:
                  - generic "Current commands and proof" [ref=e158]: Current commands andproof
                - 'generic "Handwritten condition: native absent" [ref=e159]':
                  - 'generic "Handwritten condition: native absent" [ref=e161]': Handwritten condition:native absent
                - generic "Unsuppressed confirmation" [ref=e162]:
                  - generic "Unsuppressed confirmation" [ref=e164]: Unsuppressedconfirmation
                - generic "Reportability gate" [ref=e165]
                - 'generic "Operator suppression: separate" [ref=e168]':
                  - 'generic "Operator suppression: separate" [ref=e170]': Operator suppression:separate
                - generic "Public covered and fault time" [ref=e171]:
                  - generic "Public covered and fault time" [ref=e173]: Public covered andfault time
            - paragraph [ref=e175]: Scroll to inspect the full graph. Focus the diagram and use left/right or up/down arrow keys to pan; labels retain their readable size.
            - group [ref=e176]:
              - generic "Text alternative" [ref=e177]
          - group [ref=e178]:
            - generic "Original Mermaid source" [ref=e179]
        - paragraph [ref=e180]: This draft uses its own unitary state and reporting policy. All native implementations are unavailable; the multi-zone AHU schematic and operating-state classifier do not apply to this page.
      - heading "Equation" [level=2] [ref=e181]
      - generic [ref=e183]:
        - math [ref=e185]:
          - generic [ref=e187]:
            - generic [ref=e188]: (
            - generic [ref=e189]:
              - generic [ref=e190]: (
              - generic [ref=e191]:
                - generic [ref=e192]: ∣
                - generic [ref=e193]:
                  - generic [ref=e194]: (
                  - generic [ref=e195]:
                    - generic [ref=e196]: R
                    - generic [ref=e197]: ‾
                  - generic [ref=e198]: −
                  - generic [ref=e199]:
                    - generic [ref=e200]: O
                    - generic [ref=e201]: ‾
                  - generic [ref=e202]: )
                - generic [ref=e203]: ∣
              - generic [ref=e204]: ≥
              - generic [ref=e205]: Δ
              - generic [ref=e206]:
                - generic [ref=e207]: T
                - generic [ref=e208]: min
                - generic: ⁡
              - generic [ref=e209]: )
            - generic [ref=e210]: ∧
            - generic [ref=e211]:
              - generic [ref=e212]: (
              - generic [ref=e213]:
                - generic [ref=e214]: (
                - generic [ref=e215]:
                  - generic [ref=e216]: ∣
                  - generic [ref=e217]:
                    - generic [ref=e218]: (
                    - generic [ref=e219]:
                      - generic [ref=e220]: R
                      - generic [ref=e221]: ‾
                    - generic [ref=e222]: −
                    - generic [ref=e223]:
                      - generic [ref=e224]: M
                      - generic [ref=e225]: ‾
                    - generic [ref=e226]: )
                  - generic [ref=e227]: ∣
                - generic [ref=e228]: ">"
                - generic [ref=e229]:
                  - generic [ref=e230]: ∣
                  - generic [ref=e231]:
                    - generic [ref=e232]: (
                    - generic [ref=e233]:
                      - generic [ref=e234]: O
                      - generic [ref=e235]: ‾
                    - generic [ref=e236]: −
                    - generic [ref=e237]:
                      - generic [ref=e238]: M
                      - generic [ref=e239]: ‾
                    - generic [ref=e240]: )
                  - generic [ref=e241]: ∣
                - generic [ref=e242]: )
              - generic [ref=e243]: ∨
              - generic [ref=e244]:
                - generic [ref=e245]: (
                - generic [ref=e246]:
                  - generic [ref=e247]: ∣
                  - generic [ref=e248]:
                    - generic [ref=e249]: (
                    - generic [ref=e250]:
                      - generic [ref=e251]: f
                      - generic [ref=e252]:
                        - generic [ref=e253]: s
                        - generic [ref=e254]: e
                        - generic [ref=e255]: l
                        - generic [ref=e256]: e
                        - generic [ref=e257]: c
                        - generic [ref=e258]: t
                        - generic [ref=e259]: e
                        - generic [ref=e260]: d
                    - generic [ref=e261]: −
                    - generic [ref=e262]:
                      - generic [ref=e263]: f
                      - generic [ref=e264]:
                        - generic [ref=e265]: m
                        - generic [ref=e266]: i
                        - generic [ref=e267]: "n"
                    - generic [ref=e268]: )
                  - generic [ref=e269]: ∣
                - generic [ref=e270]: ">"
                - generic [ref=e271]:
                  - generic [ref=e272]: e
                  - generic [ref=e273]:
                    - generic [ref=e274]: f
                    - generic [ref=e275]: r
                    - generic [ref=e276]: a
                    - generic [ref=e277]: c
                    - generic [ref=e278]: t
                    - generic [ref=e279]: i
                    - generic [ref=e280]: o
                    - generic [ref=e281]: "n"
                - generic [ref=e282]: )
              - generic [ref=e283]: )
            - generic [ref=e284]: )
        - generic [ref=e287]:
          - generic [ref=e288]: (
          - generic [ref=e289]:
            - generic [ref=e290]: (
            - generic [ref=e303]:
              - generic [ref=e304]: (
              - generic [ref=e305]: R
              - text: −
              - generic [ref=e311]: O
              - generic [ref=e317]: )
            - text: ≥ Δ
            - generic [ref=e329]:
              - text: T
              - generic [ref=e330]: min
            - generic [ref=e340]: )
          - text: ∧
          - generic [ref=e341]:
            - generic [ref=e342]: (
            - generic [ref=e343]:
              - generic [ref=e344]: (
              - generic [ref=e357]:
                - generic [ref=e358]: (
                - generic [ref=e359]: R
                - text: −
                - generic [ref=e365]: M
                - generic [ref=e371]: )
              - text: ">"
              - generic [ref=e395]:
                - generic [ref=e396]: (
                - generic [ref=e397]: O
                - text: −
                - generic [ref=e403]: M
                - generic [ref=e409]: )
              - generic [ref=e421]: )
            - text: ∨
            - generic [ref=e422]:
              - text: (
              - generic [ref=e423]:
                - text: ∣
                - generic [ref=e424]:
                  - text: (
                  - generic [ref=e425]:
                    - text: f
                    - generic [ref=e426]: selected
                  - text: −
                  - generic [ref=e436]:
                    - text: f
                    - generic [ref=e437]: min
                  - text: )
                - text: ∣
              - text: ">"
              - generic [ref=e447]:
                - text: e
                - generic [ref=e448]: fraction
              - text: )
            - generic [ref=e458]: )
          - generic [ref=e459]: )
      - group [ref=e460]:
        - generic "Copyable LaTeX" [ref=e461]
      - heading "Logic" [level=2] [ref=e462]
      - paragraph [ref=e463]: These are read-only unitary expression labels. Independent measurement banks, current operands, structural branches and alarm-only suppression follow the separately reviewed unitary policy. No browser fault math or native evaluation is available.
      - figure "Inputs → arithmetic and comparisons → raw predicate. Gates, windows and confirmation are separate pipeline stages." [ref=e464]:
        - region "Rule expression diagram viewer" [ref=e465]:
          - img "Rule expression graph; inputs flow left to right into comparisons and the final predicate" [ref=e466]:
            - generic "and" [ref=e483]
            - generic "gte" [ref=e486]
            - generic "abs" [ref=e489]
            - generic "sub" [ref=e492]
            - generic "Rmean (held-mean)" [ref=e495]
            - generic "Omean (held-mean)" [ref=e498]
            - generic "minimumSeparationK (parameter)" [ref=e501]:
              - generic "minimumSeparationK (parameter)" [ref=e503]: minimumSeparationK(parameter)
            - generic "or" [ref=e504]
            - generic "gt" [ref=e507]
            - generic "abs" [ref=e510]
            - generic "sub" [ref=e513]
            - generic "Rmean (held-mean)" [ref=e516]
            - generic "Mmean (held-mean)" [ref=e519]
            - generic "abs" [ref=e522]
            - generic "sub" [ref=e525]
            - generic "Omean (held-mean)" [ref=e528]
            - generic "Mmean (held-mean)" [ref=e531]
            - generic "gt" [ref=e534]
            - generic "abs" [ref=e537]
            - generic "sub" [ref=e540]
            - generic "selectedOutdoorFraction (qualified-derived)" [ref=e543]:
              - generic "selectedOutdoorFraction (qualified-derived)" [ref=e545]: selectedOutdoorFraction(qualified-derived)
            - generic "minimumOutdoorFraction (qualified-derived)" [ref=e546]:
              - generic "minimumOutdoorFraction (qualified-derived)" [ref=e548]: minimumOutdoorFraction(qualified-derived)
            - generic "flowErrorPercentagePoints (parameter)" [ref=e549]
        - paragraph [ref=e553]: Scroll to inspect the full graph. Focus the diagram and use left/right or up/down arrow keys to pan; labels retain their readable size.
        - group [ref=e554]:
          - generic "Text alternative" [ref=e555]
      - table "Symbols and quantities" [ref=e557]:
        - caption [ref=e558]: Symbols and quantities
        - rowgroup [ref=e559]:
          - row [ref=e560]:
            - columnheader "Symbol" [ref=e561]
            - columnheader "Meaning" [ref=e562]
            - columnheader "Unit" [ref=e563]
        - rowgroup [ref=e564]:
          - row [ref=e565]:
            - cell [ref=e566]:
              - generic [ref=e567]:
                - math [ref=e569]:
                  - generic [ref=e572]:
                    - generic [ref=e573]: M
                    - generic [ref=e574]: ‾
                - generic [ref=e576]: M
            - cell "Qualified own-equipment independent held mean plus current availability" [ref=e583]
            - cell "°C" [ref=e584]
          - row [ref=e585]:
            - cell [ref=e586]:
              - generic [ref=e587]:
                - math [ref=e589]:
                  - generic [ref=e592]:
                    - generic [ref=e593]: O
                    - generic [ref=e594]: ‾
                - generic [ref=e596]: O
            - cell "Qualified own-equipment independent held mean plus current availability" [ref=e603]
            - cell "°C" [ref=e604]
          - row [ref=e605]:
            - cell [ref=e606]:
              - generic [ref=e607]:
                - math [ref=e609]:
                  - generic [ref=e612]:
                    - generic [ref=e613]: R
                    - generic [ref=e614]: ‾
                - generic [ref=e616]: R
            - cell "Qualified own-equipment independent held mean plus current availability" [ref=e623]
            - cell "°C" [ref=e624]
          - row [ref=e625]:
            - cell [ref=e626]:
              - generic [ref=e627]:
                - math [ref=e629]:
                  - generic [ref=e632]:
                    - generic [ref=e633]: e
                    - generic [ref=e634]:
                      - generic [ref=e635]: f
                      - generic [ref=e636]: r
                      - generic [ref=e637]: a
                      - generic [ref=e638]: c
                      - generic [ref=e639]: t
                      - generic [ref=e640]: i
                      - generic [ref=e641]: o
                      - generic [ref=e642]: "n"
                - generic [ref=e645]:
                  - text: e
                  - generic [ref=e646]: fraction
            - cell "Named control in the separately reviewed unitary policy. Physical binding and source attribution remain required." [ref=e656]
            - cell "%" [ref=e657]
          - row [ref=e658]:
            - cell [ref=e659]:
              - generic [ref=e660]:
                - math [ref=e662]:
                  - generic [ref=e665]:
                    - generic [ref=e666]: f
                    - generic [ref=e667]:
                      - generic [ref=e668]: m
                      - generic [ref=e669]: i
                      - generic [ref=e670]: "n"
                - generic [ref=e673]:
                  - text: f
                  - generic [ref=e674]: min
            - cell "100 * (current active minimum flow / current total flow), without clamping." [ref=e684]
            - cell "%" [ref=e685]
          - row [ref=e686]:
            - cell [ref=e687]:
              - generic [ref=e688]:
                - math [ref=e690]:
                  - generic [ref=e692]:
                    - generic [ref=e693]: Δ
                    - generic [ref=e694]:
                      - generic [ref=e695]: T
                      - generic [ref=e696]: min
                      - generic: ⁡
                - generic [ref=e698]:
                  - text: Δ
                  - generic [ref=e699]:
                    - text: T
                    - generic [ref=e700]: min
            - cell "Named control in the separately reviewed unitary policy. Physical binding and source attribution remain required." [ref=e710]
            - cell "K" [ref=e711]
          - row [ref=e712]:
            - cell [ref=e713]:
              - generic [ref=e714]:
                - math [ref=e716]:
                  - generic [ref=e719]:
                    - generic [ref=e720]: f
                    - generic [ref=e721]:
                      - generic [ref=e722]: s
                      - generic [ref=e723]: e
                      - generic [ref=e724]: l
                      - generic [ref=e725]: e
                      - generic [ref=e726]: c
                      - generic [ref=e727]: t
                      - generic [ref=e728]: e
                      - generic [ref=e729]: d
                - generic [ref=e732]:
                  - text: f
                  - generic [ref=e733]: selected
            - cell "Selected current thermal-ratio or measured-station percentage, without clamping; binding-specific availability." [ref=e743]
            - cell "%" [ref=e744]
      - heading "Timing example" [level=2] [ref=e745]
      - paragraph [ref=e746]: Independent evidence banks and unsuppressed confirmation follow the unitary policy. Alarm suppression preserves raw evidence and the actual streak but gates public coverage. Counter conditions require a complete known hour; missing grid steps exclude the gap and restart history. These are reviewed hand timing controls, with no native evaluator available.
      - paragraph [ref=e747]: Interactive evaluation awaits a native Rust implementation. The worked vectors and available language implementations remain available below.
      - heading "Parameters" [level=2] [ref=e748]
      - paragraph [ref=e749]: Display units can change. Evaluation always uses canonical SI values.
      - table [ref=e751]:
        - rowgroup [ref=e752]:
          - row [ref=e753]:
            - columnheader "Parameter" [ref=e754]
            - columnheader "Default" [ref=e755]
            - columnheader "Range (SI)" [ref=e756]
            - columnheader "Source" [ref=e757]
        - rowgroup [ref=e758]:
          - row [ref=e759]:
            - cell [ref=e760]:
              - text: alarmDelaySeconds
              - paragraph [ref=e761]: Named control in the separately reviewed unitary policy. Physical binding and source attribution remain required.
            - cell "1800 s" [ref=e762]
            - cell "0–86400" [ref=e763]
            - cell "g36-2021-p" [ref=e764]
          - row [ref=e765]:
            - cell [ref=e766]:
              - text: allMeasurementWindowSeconds
              - paragraph [ref=e767]: Named control in the separately reviewed unitary policy. Physical binding and source attribution remain required.
            - cell "300 s" [ref=e768]
            - cell "0–86400" [ref=e769]
            - cell "g36-2021-p" [ref=e770]
          - row [ref=e771]:
            - cell [ref=e772]:
              - text: coverageFloor
              - paragraph [ref=e773]: Named control in the separately reviewed unitary policy. Physical binding and source attribution remain required.
            - cell "0" [ref=e774]
            - cell "0–1" [ref=e775]
            - cell "oba-original" [ref=e776]
          - row [ref=e777]:
            - cell [ref=e778]:
              - text: flowErrorPercentagePoints
              - paragraph [ref=e779]: Named control in the separately reviewed unitary policy. Physical binding and source attribution remain required.
            - cell "30 %" [ref=e780]
            - cell "0–100" [ref=e781]
            - cell "g36-2021-p" [ref=e782]
          - row [ref=e783]:
            - cell [ref=e784]:
              - text: minimumSeparationK
              - paragraph [ref=e785]: Named control in the separately reviewed unitary policy. Physical binding and source attribution remain required.
            - cell "6 K" [ref=e786]
            - cell "0–86400" [ref=e787]
            - cell "g36-2021-p" [ref=e788]
          - row [ref=e789]:
            - cell [ref=e790]:
              - text: modeDelaySeconds
              - paragraph [ref=e791]: Named control in the separately reviewed unitary policy. Physical binding and source attribution remain required.
            - cell "1800 s" [ref=e792]
            - cell "0–86400" [ref=e793]
            - cell "g36-2021-p" [ref=e794]
          - row [ref=e795]:
            - cell [ref=e796]:
              - text: startupSeconds
              - paragraph [ref=e797]: Named control in the separately reviewed unitary policy. Physical binding and source attribution remain required.
            - cell "0 s" [ref=e798]
            - cell "0–86400" [ref=e799]
            - cell "oba-original" [ref=e800]
          - row [ref=e801]:
            - cell [ref=e802]:
              - text: testModeDurationSeconds
              - paragraph [ref=e803]: Named control in the separately reviewed unitary policy. Physical binding and source attribution remain required.
            - cell "7200 s" [ref=e804]
            - cell "0–7200" [ref=e805]
            - cell "g36-2021-p" [ref=e806]
          - row [ref=e807]:
            - cell [ref=e808]:
              - text: testModeStartedAt
              - paragraph [ref=e809]: Named control in the separately reviewed unitary policy. Physical binding and source attribution remain required.
            - cell "-1 s" [ref=e810]
            - cell "-1000000000000000–86400" [ref=e811]
            - cell "oba-original" [ref=e812]
      - heading "False positives and limits" [level=2] [ref=e813]
      - list [ref=e814]:
        - listitem [ref=e815]: Missing measurements and unavailable structural branches are not healthy evidence.
        - listitem [ref=e816]: Sensor placement, commissioned allowances and actual controller targets must match the binding.
      - heading "Likely causes and next checks" [level=2] [ref=e817]
      - list [ref=e818]:
        - listitem [ref=e819]: Use the qualified physical context and original notes to investigate a screening alarm.
      - heading "Next checks" [level=3] [ref=e820]
      - list [ref=e821]:
        - listitem [ref=e822]: Independent review of the admitted metadata projection.
        - listitem [ref=e823]: Implement and verify this exact unitary policy independently before promoting any runtime capability.
      - heading "Variants" [level=2] [ref=e824]
      - list [ref=e825]:
        - listitem [ref=e826]: g36.mzvav
      - heading "Implementations" [level=2] [ref=e827]
      - tablist "Implementation language" [ref=e828]:
        - tab "python" [selected] [ref=e829]
        - tab "rust" [ref=e830]
        - tab "sql" [ref=e831]
        - tab "r" [ref=e832]
        - tab "axon" [ref=e833]
        - tab "cdl" [ref=e834]
      - tabpanel "python" [ref=e835]:
        - paragraph [ref=e836]: not implemented · No native unitary evaluator has been admitted.
        - paragraph [ref=e837]: No native implementation evidence.
      - heading "Hand vectors (native unavailable)" [level=2] [ref=e838]
      - list [ref=e839]:
        - listitem [ref=e840]:
          - text: Current not mean percentage (boundary)
          - button "Download vector" [ref=e841]
          - generic [ref=e842]:
            - text: ·
            - link "input.csv" [ref=e843] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/current-not-mean-percentage/input.csv
          - generic [ref=e844]:
            - text: ·
            - link "case.json" [ref=e845] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/current-not-mean-percentage/case.json
          - generic [ref=e846]:
            - text: ·
            - link "expected.json" [ref=e847] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/current-not-mean-percentage/expected.json
        - listitem [ref=e848]:
          - text: Derived invalid max false distance (boundary)
          - button "Download vector" [ref=e849]
          - generic [ref=e850]:
            - text: ·
            - link "input.csv" [ref=e851] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-invalid-max-false-distance/input.csv
          - generic [ref=e852]:
            - text: ·
            - link "case.json" [ref=e853] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-invalid-max-false-distance/case.json
          - generic [ref=e854]:
            - text: ·
            - link "expected.json" [ref=e855] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-invalid-max-false-distance/expected.json
        - listitem [ref=e856]:
          - text: Derived invalid static max (boundary)
          - button "Download vector" [ref=e857]
          - generic [ref=e858]:
            - text: ·
            - link "input.csv" [ref=e859] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-invalid-static-max/input.csv
          - generic [ref=e860]:
            - text: ·
            - link "case.json" [ref=e861] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-invalid-static-max/case.json
          - generic [ref=e862]:
            - text: ·
            - link "expected.json" [ref=e863] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-invalid-static-max/expected.json
        - listitem [ref=e864]:
          - text: Derived missing fs false distance (missing)
          - button "Download vector" [ref=e865]
          - generic [ref=e866]:
            - text: ·
            - link "input.csv" [ref=e867] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-FS-false-distance/input.csv
          - generic [ref=e868]:
            - text: ·
            - link "case.json" [ref=e869] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-FS-false-distance/case.json
          - generic [ref=e870]:
            - text: ·
            - link "expected.json" [ref=e871] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-FS-false-distance/expected.json
        - listitem [ref=e872]:
          - text: Derived missing fs true distance (missing)
          - button "Download vector" [ref=e873]
          - generic [ref=e874]:
            - text: ·
            - link "input.csv" [ref=e875] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-FS-true-distance/input.csv
          - generic [ref=e876]:
            - text: ·
            - link "case.json" [ref=e877] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-FS-true-distance/case.json
          - generic [ref=e878]:
            - text: ·
            - link "expected.json" [ref=e879] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-FS-true-distance/expected.json
        - listitem [ref=e880]:
          - text: Derived missing maxcoolspeed false distance (missing)
          - button "Download vector" [ref=e881]
          - generic [ref=e882]:
            - text: ·
            - link "input.csv" [ref=e883] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-MaxCoolSpeed-false-distance/input.csv
          - generic [ref=e884]:
            - text: ·
            - link "case.json" [ref=e885] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-MaxCoolSpeed-false-distance/case.json
          - generic [ref=e886]:
            - text: ·
            - link "expected.json" [ref=e887] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-MaxCoolSpeed-false-distance/expected.json
        - listitem [ref=e888]:
          - text: Derived missing maxcoolspeed true distance (missing)
          - button "Download vector" [ref=e889]
          - generic [ref=e890]:
            - text: ·
            - link "input.csv" [ref=e891] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-MaxCoolSpeed-true-distance/input.csv
          - generic [ref=e892]:
            - text: ·
            - link "case.json" [ref=e893] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-MaxCoolSpeed-true-distance/case.json
          - generic [ref=e894]:
            - text: ·
            - link "expected.json" [ref=e895] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-MaxCoolSpeed-true-distance/expected.json
        - listitem [ref=e896]:
          - text: Derived missing design constant (missing)
          - button "Download vector" [ref=e897]
          - generic [ref=e898]:
            - text: ·
            - link "input.csv" [ref=e899] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-design-constant/input.csv
          - generic [ref=e900]:
            - text: ·
            - link "case.json" [ref=e901] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-design-constant/case.json
          - generic [ref=e902]:
            - text: ·
            - link "expected.json" [ref=e903] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-missing-design-constant/expected.json
        - listitem [ref=e904]:
          - text: Derived total unclamped (boundary)
          - button "Download vector" [ref=e905]
          - generic [ref=e906]:
            - text: ·
            - link "input.csv" [ref=e907] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-total-unclamped/input.csv
          - generic [ref=e908]:
            - text: ·
            - link "case.json" [ref=e909] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-total-unclamped/case.json
          - generic [ref=e910]:
            - text: ·
            - link "expected.json" [ref=e911] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-total-unclamped/expected.json
        - listitem [ref=e912]:
          - text: Derived total valid (boundary)
          - button "Download vector" [ref=e913]
          - generic [ref=e914]:
            - text: ·
            - link "input.csv" [ref=e915] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-total-valid/input.csv
          - generic [ref=e916]:
            - text: ·
            - link "case.json" [ref=e917] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-total-valid/case.json
          - generic [ref=e918]:
            - text: ·
            - link "expected.json" [ref=e919] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-total-valid/expected.json
        - listitem [ref=e920]:
          - text: Derived zero flow known distance (boundary)
          - button "Download vector" [ref=e921]
          - generic [ref=e922]:
            - text: ·
            - link "input.csv" [ref=e923] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-zero-flow-known-distance/input.csv
          - generic [ref=e924]:
            - text: ·
            - link "case.json" [ref=e925] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-zero-flow-known-distance/case.json
          - generic [ref=e926]:
            - text: ·
            - link "expected.json" [ref=e927] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/derived-zero-flow-known-distance/expected.json
        - listitem [ref=e928]:
          - text: Distance only current mean discriminator (boundary)
          - button "Download vector" [ref=e929]
          - generic [ref=e930]:
            - text: ·
            - link "input.csv" [ref=e931] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/distance-only-current-mean-discriminator/input.csv
          - generic [ref=e932]:
            - text: ·
            - link "case.json" [ref=e933] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/distance-only-current-mean-discriminator/case.json
          - generic [ref=e934]:
            - text: ·
            - link "expected.json" [ref=e935] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/distance-only-current-mean-discriminator/expected.json
        - listitem [ref=e936]:
          - text: Distance only fault (boundary)
          - button "Download vector" [ref=e937]
          - generic [ref=e938]:
            - text: ·
            - link "input.csv" [ref=e939] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/distance-only-fault/input.csv
          - generic [ref=e940]:
            - text: ·
            - link "case.json" [ref=e941] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/distance-only-fault/case.json
          - generic [ref=e942]:
            - text: ·
            - link "expected.json" [ref=e943] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/distance-only-fault/expected.json
        - listitem [ref=e944]:
          - text: Edge (boundary)
          - button "Download vector" [ref=e945]
          - generic [ref=e946]:
            - text: ·
            - link "input.csv" [ref=e947] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/edge/input.csv
          - generic [ref=e948]:
            - text: ·
            - link "case.json" [ref=e949] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/edge/case.json
          - generic [ref=e950]:
            - text: ·
            - link "expected.json" [ref=e951] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/edge/expected.json
        - listitem [ref=e952]:
          - text: Fault (fault)
          - button "Download vector" [ref=e953]
          - generic [ref=e954]:
            - text: ·
            - link "input.csv" [ref=e955] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/fault/input.csv
          - generic [ref=e956]:
            - text: ·
            - link "case.json" [ref=e957] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/fault/case.json
          - generic [ref=e958]:
            - text: ·
            - link "expected.json" [ref=e959] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/fault/expected.json
        - listitem [ref=e960]:
          - text: Gap resets confirmation (gap)
          - button "Download vector" [ref=e961]
          - generic [ref=e962]:
            - text: ·
            - link "input.csv" [ref=e963] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/gap-resets-confirmation/input.csv
          - generic [ref=e964]:
            - text: ·
            - link "case.json" [ref=e965] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/gap-resets-confirmation/case.json
          - generic [ref=e966]:
            - text: ·
            - link "expected.json" [ref=e967] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/gap-resets-confirmation/expected.json
        - listitem [ref=e968]:
          - text: Irregular (irregular)
          - button "Download vector" [ref=e969]
          - generic [ref=e970]:
            - text: ·
            - link "input.csv" [ref=e971] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/irregular/input.csv
          - generic [ref=e972]:
            - text: ·
            - link "case.json" [ref=e973] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/irregular/case.json
          - generic [ref=e974]:
            - text: ·
            - link "expected.json" [ref=e975] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/irregular/expected.json
        - listitem [ref=e976]:
          - text: Known unsupported state (boundary)
          - button "Download vector" [ref=e977]
          - generic [ref=e978]:
            - text: ·
            - link "input.csv" [ref=e979] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/known-unsupported-state/input.csv
          - generic [ref=e980]:
            - text: ·
            - link "case.json" [ref=e981] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/known-unsupported-state/case.json
          - generic [ref=e982]:
            - text: ·
            - link "expected.json" [ref=e983] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/known-unsupported-state/expected.json
        - listitem [ref=e984]:
          - text: Missing (missing)
          - button "Download vector" [ref=e985]
          - generic [ref=e986]:
            - text: ·
            - link "input.csv" [ref=e987] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing/input.csv
          - generic [ref=e988]:
            - text: ·
            - link "case.json" [ref=e989] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing/case.json
          - generic [ref=e990]:
            - text: ·
            - link "expected.json" [ref=e991] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing/expected.json
        - listitem [ref=e992]:
          - text: Missing c (missing)
          - button "Download vector" [ref=e993]
          - generic [ref=e994]:
            - text: ·
            - link "input.csv" [ref=e995] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-C/input.csv
          - generic [ref=e996]:
            - text: ·
            - link "case.json" [ref=e997] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-C/case.json
          - generic [ref=e998]:
            - text: ·
            - link "expected.json" [ref=e999] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-C/expected.json
        - listitem [ref=e1000]:
          - text: Missing d (missing)
          - button "Download vector" [ref=e1001]
          - generic [ref=e1002]:
            - text: ·
            - link "input.csv" [ref=e1003] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-D/input.csv
          - generic [ref=e1004]:
            - text: ·
            - link "case.json" [ref=e1005] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-D/case.json
          - generic [ref=e1006]:
            - text: ·
            - link "expected.json" [ref=e1007] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-D/expected.json
        - listitem [ref=e1008]:
          - text: Missing h (missing)
          - button "Download vector" [ref=e1009]
          - generic [ref=e1010]:
            - text: ·
            - link "input.csv" [ref=e1011] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-H/input.csv
          - generic [ref=e1012]:
            - text: ·
            - link "case.json" [ref=e1013] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-H/case.json
          - generic [ref=e1014]:
            - text: ·
            - link "expected.json" [ref=e1015] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-H/expected.json
        - listitem [ref=e1016]:
          - text: Missing m (missing)
          - button "Download vector" [ref=e1017]
          - generic [ref=e1018]:
            - text: ·
            - link "input.csv" [ref=e1019] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-M/input.csv
          - generic [ref=e1020]:
            - text: ·
            - link "case.json" [ref=e1021] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-M/case.json
          - generic [ref=e1022]:
            - text: ·
            - link "expected.json" [ref=e1023] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-M/expected.json
        - listitem [ref=e1024]:
          - text: Missing minoa (missing)
          - button "Download vector" [ref=e1025]
          - generic [ref=e1026]:
            - text: ·
            - link "input.csv" [ref=e1027] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-MinOA/input.csv
          - generic [ref=e1028]:
            - text: ·
            - link "case.json" [ref=e1029] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-MinOA/case.json
          - generic [ref=e1030]:
            - text: ·
            - link "expected.json" [ref=e1031] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-MinOA/expected.json
        - listitem [ref=e1032]:
          - text: Missing o (missing)
          - button "Download vector" [ref=e1033]
          - generic [ref=e1034]:
            - text: ·
            - link "input.csv" [ref=e1035] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-O/input.csv
          - generic [ref=e1036]:
            - text: ·
            - link "case.json" [ref=e1037] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-O/case.json
          - generic [ref=e1038]:
            - text: ·
            - link "expected.json" [ref=e1039] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-O/expected.json
        - listitem [ref=e1040]:
          - text: Missing r (missing)
          - button "Download vector" [ref=e1041]
          - generic [ref=e1042]:
            - text: ·
            - link "input.csv" [ref=e1043] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-R/input.csv
          - generic [ref=e1044]:
            - text: ·
            - link "case.json" [ref=e1045] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-R/case.json
          - generic [ref=e1046]:
            - text: ·
            - link "expected.json" [ref=e1047] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-R/expected.json
        - listitem [ref=e1048]:
          - text: Missing vmin (missing)
          - button "Download vector" [ref=e1049]
          - generic [ref=e1050]:
            - text: ·
            - link "input.csv" [ref=e1051] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-Vmin/input.csv
          - generic [ref=e1052]:
            - text: ·
            - link "case.json" [ref=e1053] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-Vmin/case.json
          - generic [ref=e1054]:
            - text: ·
            - link "expected.json" [ref=e1055] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-Vmin/expected.json
        - listitem [ref=e1056]:
          - text: Missing vmin false distance (missing)
          - button "Download vector" [ref=e1057]
          - generic [ref=e1058]:
            - text: ·
            - link "input.csv" [ref=e1059] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-Vmin-false-distance/input.csv
          - generic [ref=e1060]:
            - text: ·
            - link "case.json" [ref=e1061] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-Vmin-false-distance/case.json
          - generic [ref=e1062]:
            - text: ·
            - link "expected.json" [ref=e1063] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-Vmin-false-distance/expected.json
        - listitem [ref=e1064]:
          - text: Missing vtotal (missing)
          - button "Download vector" [ref=e1065]
          - generic [ref=e1066]:
            - text: ·
            - link "input.csv" [ref=e1067] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-Vtotal/input.csv
          - generic [ref=e1068]:
            - text: ·
            - link "case.json" [ref=e1069] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-Vtotal/case.json
          - generic [ref=e1070]:
            - text: ·
            - link "expected.json" [ref=e1071] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-Vtotal/expected.json
        - listitem [ref=e1072]:
          - text: Missing vtotal false distance (missing)
          - button "Download vector" [ref=e1073]
          - generic [ref=e1074]:
            - text: ·
            - link "input.csv" [ref=e1075] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-Vtotal-false-distance/input.csv
          - generic [ref=e1076]:
            - text: ·
            - link "case.json" [ref=e1077] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-Vtotal-false-distance/case.json
          - generic [ref=e1078]:
            - text: ·
            - link "expected.json" [ref=e1079] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-Vtotal-false-distance/expected.json
        - listitem [ref=e1080]:
          - text: Missing modechangedat (missing)
          - button "Download vector" [ref=e1081]
          - generic [ref=e1082]:
            - text: ·
            - link "input.csv" [ref=e1083] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-modeChangedAt/input.csv
          - generic [ref=e1084]:
            - text: ·
            - link "case.json" [ref=e1085] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-modeChangedAt/case.json
          - generic [ref=e1086]:
            - text: ·
            - link "expected.json" [ref=e1087] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-modeChangedAt/expected.json
        - listitem [ref=e1088]:
          - text: Missing operationstatus (missing)
          - button "Download vector" [ref=e1089]
          - generic [ref=e1090]:
            - text: ·
            - link "input.csv" [ref=e1091] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-operationStatus/input.csv
          - generic [ref=e1092]:
            - text: ·
            - link "case.json" [ref=e1093] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-operationStatus/case.json
          - generic [ref=e1094]:
            - text: ·
            - link "expected.json" [ref=e1095] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-operationStatus/expected.json
        - listitem [ref=e1096]:
          - text: Missing operatorsuppression (missing)
          - button "Download vector" [ref=e1097]
          - generic [ref=e1098]:
            - text: ·
            - link "input.csv" [ref=e1099] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-operatorSuppression/input.csv
          - generic [ref=e1100]:
            - text: ·
            - link "case.json" [ref=e1101] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-operatorSuppression/case.json
          - generic [ref=e1102]:
            - text: ·
            - link "expected.json" [ref=e1103] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/missing-operatorSuppression/expected.json
        - listitem [ref=e1104]:
          - text: Normal (healthy)
          - button "Download vector" [ref=e1105]
          - generic [ref=e1106]:
            - text: ·
            - link "input.csv" [ref=e1107] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/normal/input.csv
          - generic [ref=e1108]:
            - text: ·
            - link "case.json" [ref=e1109] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/normal/case.json
          - generic [ref=e1110]:
            - text: ·
            - link "expected.json" [ref=e1111] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/normal/expected.json
        - listitem [ref=e1112]:
          - text: Off (gate_off)
          - button "Download vector" [ref=e1113]
          - generic [ref=e1114]:
            - text: ·
            - link "input.csv" [ref=e1115] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/off/input.csv
          - generic [ref=e1116]:
            - text: ·
            - link "case.json" [ref=e1117] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/off/case.json
          - generic [ref=e1118]:
            - text: ·
            - link "expected.json" [ref=e1119] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/off/expected.json
        - listitem [ref=e1120]:
          - text: Percentage only fault (boundary)
          - button "Download vector" [ref=e1121]
          - generic [ref=e1122]:
            - text: ·
            - link "input.csv" [ref=e1123] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/percentage-only-fault/input.csv
          - generic [ref=e1124]:
            - text: ·
            - link "case.json" [ref=e1125] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/percentage-only-fault/case.json
          - generic [ref=e1126]:
            - text: ·
            - link "expected.json" [ref=e1127] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/percentage-only-fault/expected.json
        - listitem [ref=e1128]:
          - text: Published timing defaults (boundary)
          - button "Download vector" [ref=e1129]
          - generic [ref=e1130]:
            - text: ·
            - link "input.csv" [ref=e1131] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/published-timing-defaults/input.csv
          - generic [ref=e1132]:
            - text: ·
            - link "case.json" [ref=e1133] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/published-timing-defaults/case.json
          - generic [ref=e1134]:
            - text: ·
            - link "expected.json" [ref=e1135] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/published-timing-defaults/expected.json
        - listitem [ref=e1136]:
          - text: Separation below blocks both (boundary)
          - button "Download vector" [ref=e1137]
          - generic [ref=e1138]:
            - text: ·
            - link "input.csv" [ref=e1139] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/separation-below-blocks-both/input.csv
          - generic [ref=e1140]:
            - text: ·
            - link "case.json" [ref=e1141] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/separation-below-blocks-both/case.json
          - generic [ref=e1142]:
            - text: ·
            - link "expected.json" [ref=e1143] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/separation-below-blocks-both/expected.json
        - listitem [ref=e1144]:
          - text: Separation exact boundary (boundary)
          - button "Download vector" [ref=e1145]
          - generic [ref=e1146]:
            - text: ·
            - link "input.csv" [ref=e1147] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/separation-exact-boundary/input.csv
          - generic [ref=e1148]:
            - text: ·
            - link "case.json" [ref=e1149] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/separation-exact-boundary/case.json
          - generic [ref=e1150]:
            - text: ·
            - link "expected.json" [ref=e1151] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/separation-exact-boundary/expected.json
        - listitem [ref=e1152]:
          - text: Station current mat hole false (boundary)
          - button "Download vector" [ref=e1153]
          - generic [ref=e1154]:
            - text: ·
            - link "input.csv" [ref=e1155] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-current-MAT-hole-false/input.csv
          - generic [ref=e1156]:
            - text: ·
            - link "case.json" [ref=e1157] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-current-MAT-hole-false/case.json
          - generic [ref=e1158]:
            - text: ·
            - link "expected.json" [ref=e1159] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-current-MAT-hole-false/expected.json
        - listitem [ref=e1160]:
          - text: Station current mat hole true (boundary)
          - button "Download vector" [ref=e1161]
          - generic [ref=e1162]:
            - text: ·
            - link "input.csv" [ref=e1163] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-current-MAT-hole-true/input.csv
          - generic [ref=e1164]:
            - text: ·
            - link "case.json" [ref=e1165] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-current-MAT-hole-true/case.json
          - generic [ref=e1166]:
            - text: ·
            - link "expected.json" [ref=e1167] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-current-MAT-hole-true/expected.json
        - listitem [ref=e1168]:
          - text: Station missing m false fraction (missing)
          - button "Download vector" [ref=e1169]
          - generic [ref=e1170]:
            - text: ·
            - link "input.csv" [ref=e1171] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-missing-M-false-fraction/input.csv
          - generic [ref=e1172]:
            - text: ·
            - link "case.json" [ref=e1173] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-missing-M-false-fraction/case.json
          - generic [ref=e1174]:
            - text: ·
            - link "expected.json" [ref=e1175] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-missing-M-false-fraction/expected.json
        - listitem [ref=e1176]:
          - text: Station missing m true fraction (missing)
          - button "Download vector" [ref=e1177]
          - generic [ref=e1178]:
            - text: ·
            - link "input.csv" [ref=e1179] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-missing-M-true-fraction/input.csv
          - generic [ref=e1180]:
            - text: ·
            - link "case.json" [ref=e1181] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-missing-M-true-fraction/case.json
          - generic [ref=e1182]:
            - text: ·
            - link "expected.json" [ref=e1183] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-missing-M-true-fraction/expected.json
        - listitem [ref=e1184]:
          - text: Station missing voa false distance (missing)
          - button "Download vector" [ref=e1185]
          - generic [ref=e1186]:
            - text: ·
            - link "input.csv" [ref=e1187] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-missing-Voa-false-distance/input.csv
          - generic [ref=e1188]:
            - text: ·
            - link "case.json" [ref=e1189] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-missing-Voa-false-distance/case.json
          - generic [ref=e1190]:
            - text: ·
            - link "expected.json" [ref=e1191] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-missing-Voa-false-distance/expected.json
        - listitem [ref=e1192]:
          - text: Station missing voa true distance (missing)
          - button "Download vector" [ref=e1193]
          - generic [ref=e1194]:
            - text: ·
            - link "input.csv" [ref=e1195] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-missing-Voa-true-distance/input.csv
          - generic [ref=e1196]:
            - text: ·
            - link "case.json" [ref=e1197] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-missing-Voa-true-distance/case.json
          - generic [ref=e1198]:
            - text: ·
            - link "expected.json" [ref=e1199] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-missing-Voa-true-distance/expected.json
        - listitem [ref=e1200]:
          - text: Station no mat missing vmin (missing)
          - button "Download vector" [ref=e1201]
          - generic [ref=e1202]:
            - text: ·
            - link "input.csv" [ref=e1203] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-no-MAT-missing-Vmin/input.csv
          - generic [ref=e1204]:
            - text: ·
            - link "case.json" [ref=e1205] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-no-MAT-missing-Vmin/case.json
          - generic [ref=e1206]:
            - text: ·
            - link "expected.json" [ref=e1207] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-no-MAT-missing-Vmin/expected.json
        - listitem [ref=e1208]:
          - text: Station no mat missing voa (missing)
          - button "Download vector" [ref=e1209]
          - generic [ref=e1210]:
            - text: ·
            - link "input.csv" [ref=e1211] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-no-MAT-missing-Voa/input.csv
          - generic [ref=e1212]:
            - text: ·
            - link "case.json" [ref=e1213] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-no-MAT-missing-Voa/case.json
          - generic [ref=e1214]:
            - text: ·
            - link "expected.json" [ref=e1215] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-no-MAT-missing-Voa/expected.json
        - listitem [ref=e1216]:
          - text: Station no mat missing vtotal (missing)
          - button "Download vector" [ref=e1217]
          - generic [ref=e1218]:
            - text: ·
            - link "input.csv" [ref=e1219] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-no-MAT-missing-Vtotal/input.csv
          - generic [ref=e1220]:
            - text: ·
            - link "case.json" [ref=e1221] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-no-MAT-missing-Vtotal/case.json
          - generic [ref=e1222]:
            - text: ·
            - link "expected.json" [ref=e1223] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-no-MAT-missing-Vtotal/expected.json
        - listitem [ref=e1224]:
          - text: Station structural mat false (boundary)
          - button "Download vector" [ref=e1225]
          - generic [ref=e1226]:
            - text: ·
            - link "input.csv" [ref=e1227] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-structural-MAT-false/input.csv
          - generic [ref=e1228]:
            - text: ·
            - link "case.json" [ref=e1229] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-structural-MAT-false/case.json
          - generic [ref=e1230]:
            - text: ·
            - link "expected.json" [ref=e1231] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-structural-MAT-false/expected.json
        - listitem [ref=e1232]:
          - text: Station structural mat true (boundary)
          - button "Download vector" [ref=e1233]
          - generic [ref=e1234]:
            - text: ·
            - link "input.csv" [ref=e1235] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-structural-MAT-true/input.csv
          - generic [ref=e1236]:
            - text: ·
            - link "case.json" [ref=e1237] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-structural-MAT-true/case.json
          - generic [ref=e1238]:
            - text: ·
            - link "expected.json" [ref=e1239] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/station-structural-MAT-true/expected.json
        - listitem [ref=e1240]:
          - text: Supported state traversal (boundary)
          - button "Download vector" [ref=e1241]
          - generic [ref=e1242]:
            - text: ·
            - link "input.csv" [ref=e1243] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/supported-state-traversal/input.csv
          - generic [ref=e1244]:
            - text: ·
            - link "case.json" [ref=e1245] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/supported-state-traversal/case.json
          - generic [ref=e1246]:
            - text: ·
            - link "expected.json" [ref=e1247] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/supported-state-traversal/expected.json
        - listitem [ref=e1248]:
          - text: Suppression release (boundary)
          - button "Download vector" [ref=e1249]
          - generic [ref=e1250]:
            - text: ·
            - link "input.csv" [ref=e1251] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/suppression-release/input.csv
          - generic [ref=e1252]:
            - text: ·
            - link "case.json" [ref=e1253] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/suppression-release/case.json
          - generic [ref=e1254]:
            - text: ·
            - link "expected.json" [ref=e1255] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/suppression-release/expected.json
        - listitem [ref=e1256]:
          - text: Thermal structural mat refusal (boundary)
          - button "Download vector" [ref=e1257]
          - generic [ref=e1258]:
            - text: ·
            - link "input.csv" [ref=e1259] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/thermal-structural-MAT-refusal/input.csv
          - generic [ref=e1260]:
            - text: ·
            - link "case.json" [ref=e1261] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/thermal-structural-MAT-refusal/case.json
          - generic [ref=e1262]:
            - text: ·
            - link "expected.json" [ref=e1263] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/thermal-structural-MAT-refusal/expected.json
        - listitem [ref=e1264]:
          - text: Threshold (boundary)
          - button "Download vector" [ref=e1265]
          - generic [ref=e1266]:
            - text: ·
            - link "input.csv" [ref=e1267] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/threshold/input.csv
          - generic [ref=e1268]:
            - text: ·
            - link "case.json" [ref=e1269] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/threshold/case.json
          - generic [ref=e1270]:
            - text: ·
            - link "expected.json" [ref=e1271] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/threshold/expected.json
        - listitem [ref=e1272]:
          - text: Unsupported breaks confirmation (boundary)
          - button "Download vector" [ref=e1273]
          - generic [ref=e1274]:
            - text: ·
            - link "input.csv" [ref=e1275] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/unsupported-breaks-confirmation/input.csv
          - generic [ref=e1276]:
            - text: ·
            - link "case.json" [ref=e1277] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/unsupported-breaks-confirmation/case.json
          - generic [ref=e1278]:
            - text: ·
            - link "expected.json" [ref=e1279] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/unsupported-breaks-confirmation/expected.json
        - listitem [ref=e1280]:
          - text: Zero current denominator (boundary)
          - button "Download vector" [ref=e1281]
          - generic [ref=e1282]:
            - text: ·
            - link "input.csv" [ref=e1283] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/zero-current-denominator/input.csv
          - generic [ref=e1284]:
            - text: ·
            - link "case.json" [ref=e1285] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/zero-current-denominator/case.json
          - generic [ref=e1286]:
            - text: ·
            - link "expected.json" [ref=e1287] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/zero-current-denominator/expected.json
        - listitem [ref=e1288]:
          - text: Zero total known distance true (boundary)
          - button "Download vector" [ref=e1289]
          - generic [ref=e1290]:
            - text: ·
            - link "input.csv" [ref=e1291] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/zero-total-known-distance-true/input.csv
          - generic [ref=e1292]:
            - text: ·
            - link "case.json" [ref=e1293] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/zero-total-known-distance-true/case.json
          - generic [ref=e1294]:
            - text: ·
            - link "expected.json" [ref=e1295] [cursor=pointer]:
              - /url: /mounted/vectors/g36.szvav.fc06/zero-total-known-distance-true/expected.json
      - group [ref=e1296]:
        - generic "Worked-example derivation and notes" [ref=e1297]
      - paragraph [ref=e1298]: Original notes and figures CC-BY-4.0; no ASHRAE table, artwork or licensed guideline text is reproduced. No endorsement or complete guideline-compliance claim.
  - contentinfo [ref=e1299]:
    - text: Educational screening output · SI evaluation · Explicit unknowns · Original explanations ·
    - link "Licenses and notices" [ref=e1300] [cursor=pointer]:
      - /url: /mounted/licenses/THIRD_PARTY_NOTICES.md
```

# Test source

```ts
  1  | import { test, expect } from "@playwright/test";
  2  | import AxeBuilder from "@axe-core/playwright";
  3  | import { readFileSync } from "node:fs";
  4  | import { resolve } from "node:path";
  5  | 
  6  | test("draft FCU metadata shows its own diagrams and exact hand downloads without native execution", async ({
  7  |   page,
  8  | }) => {
  9  |   await page.goto("./#rules/g36.fcu.fc04");
  10 |   await expect(page.getByRole("heading", { level: 1 })).toContainText(
  11 |     "cooling",
  12 |   );
  13 |   await expect(
  14 |     page.getByText("All native implementations are unavailable", {
  15 |       exact: false,
  16 |     }),
  17 |   ).toBeVisible();
  18 |   await expect(
  19 |     page.getByLabel("Qualified physical measurements diagram viewer"),
  20 |   ).toBeVisible();
  21 |   await expect(
  22 |     page.getByLabel(
  23 |       "Structural and operating-state applicability diagram viewer",
  24 |     ),
  25 |   ).toBeVisible();
  26 |   await expect(
  27 |     page.getByLabel("Independent evidence and alarm reporting diagram viewer"),
  28 |   ).toBeVisible();
  29 |   await expect(
  30 |     page.getByRole("heading", { name: "Hand vectors (native unavailable)" }),
  31 |   ).toBeVisible();
  32 |   await expect(page.getByRole("button", { name: "Evaluate" })).toHaveCount(0);
  33 |   const response = await page.request.get(
  34 |     "./vectors/g36.fcu.fc04/threshold/expected.json",
  35 |   );
  36 |   expect(await response.body()).toEqual(
  37 |     readFileSync(
  38 |       resolve("../rules/g36.fcu/fc04/vectors/threshold/expected.json"),
  39 |     ),
  40 |   );
  41 |   const audit = await new AxeBuilder({ page }).analyze();
  42 |   expect(
  43 |     audit.violations.filter((item) =>
  44 |       ["serious", "critical"].includes(item.impact || ""),
  45 |     ),
  46 |   ).toEqual([]);
  47 | });
  48 | 
  49 | for (const colorScheme of ["light", "dark"] as const) {
  50 |   test(`mobile ${colorScheme}: dedicated allowances require commissioning and refusal downloads stay typed`, async ({
  51 |     page,
  52 |   }) => {
  53 |     await page.setViewportSize({ width: 390, height: 844 });
  54 |     await page.emulateMedia({ colorScheme });
  55 |     await page.goto("./#rules/g36.szvav.fc14");
  56 |     await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  57 |     await expect(
  58 |       page.getByText("Commissioning required", { exact: true }),
  59 |     ).toHaveCount(2);
  60 |     expect(
  61 |       await page.evaluate(
  62 |         () => document.documentElement.scrollWidth <= window.innerWidth,
  63 |       ),
  64 |     ).toBe(true);
  65 |     await page.goto("./#rules/g36.szvav.fc06");
  66 |     await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  67 |     const response = await page.request.get(
  68 |       "./vectors/g36.szvav.fc06/derived-missing-design-constant/expected.json",
  69 |     );
  70 |     expect(await response.json()).toEqual({
  71 |       policyId: "oba-g36-fcu-sz-60s-v1",
  72 |       error: { code: "invalid_configuration" },
  73 |     });
  74 |     const audit = await new AxeBuilder({ page }).analyze();
  75 |     expect(
  76 |       audit.violations.filter((item) =>
  77 |         ["serious", "critical"].includes(item.impact || ""),
  78 |       ),
> 79 |     ).toEqual([]);
     |       ^ Error: expect(received).toEqual(expected) // deep equality
  80 |   });
  81 | }
  82 | 
```