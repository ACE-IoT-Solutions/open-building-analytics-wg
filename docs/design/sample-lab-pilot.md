# Sample lab visual pilot

This pass adds ten charted reference cases across five existing rules, an original
ACE-aligned application shell, and System / Light / Dark appearance. It does not
extend the chart treatment to the full catalog.

## Visual reference and ownership

The local `../ace-visual-system` was inspected at
`ed97d5ed413f82fc1bc6abdca1b520641966ec0b`. Its brand guidance identifies lime,
cyan, blue, orange, ink and frost, with Source Sans / Montserrat typography and
system-font fallbacks. OBA uses those palette and typography facts as a reference.
The new SCSS, components and signal mark are original. No upstream stylesheet,
Vue component, logo artwork or font file is redistributed. This preserves the
owner's earlier instruction to keep the visual system's current terms and use an
original stylesheet here. The provenance manifest retains `original-styles-only`.

Semantic surfaces and readable text/plot colors adapt to light and dark themes.
The System choice follows OS changes while the app is open. Explicit appearance
is saved locally and applied before first paint. Blocked preference storage still
allows session choices and local evaluation. No external font or theme request
is introduced.

## Ten cases

| Sample | Rule | Existing vector | Visual question |
|---|---|---|---|
| Pressure persistence | g36.mzvav.fc01 | default-timing | When does a sustained shortfall become confirmed? |
| Cooling shortfall | g36.mzvav.fc13 | fault | What does warm supply air at full cooling look like? |
| Cooling comparison | g36.mzvav.fc13 | healthy | How does a reference case without a flag differ? |
| Mixed air | g36.mzvav.fc02 | default-timing | How do three related temperatures compare? |
| State hunting | g36.mzvav.fc04 | fault | How do changing state codes relate to assessment timing? |
| Flat sensor | oba.sensor.flatline | fault | When is a constant signal assessable? |
| Exact boundary | g36.mzvav.fc01 | boundary-pressure | Why is equality at an allowance different from exceeding it? |
| Missing temperature | g36.mzvav.fc13 | missing-discharge_air_temperature | What happens when one operand disappears? |
| Fan off | g36.mzvav.fc13 | gate-off | Why can similar measurements be inapplicable? |
| Sampling gap | g36.mzvav.fc01 | gap | What does an interruption do to confirmation? |

These intentionally small, sometimes constant reference vectors are teaching
histories, not operational building captures. Their CSVs and independent expected
results remain available under each example. Choosing contrasting cases for the
same rule makes applicability and timing visible without inventing new data.

## Chart contract

- Measurements and targets share a panel only when their units match. Commands
  and operating/proof states have separate panels on the same elapsed clock.
- Drawing preserves original elapsed spacing. A 65-minute gap stays wide. Step
  traces break for missing observations and excessive gaps; blanks never become
  zero and the final sample is not extrapolated.
- Raw/confirmed lanes and confirmed-interval shading consume the existing Rust
  WASM worker output. The frontend neither evaluates predicates nor infers fault
  duration. The confirmation marker follows the first native confirmed interval.
- The chart shows raw observations. A rule can evaluate processed operands and
  error allowances; authored notes explain that distinction and case overrides.
- Pointer/touch inspection and the keyboard slider select an actual observation.
  Exact values, UTC clock, native sample flags, and a data table are alternatives
  to interpreting color or a chart. The missing-data story starts at its hole.
- Native clear flags do not certify equipment health. Unassessed intervals use a
  hatch pattern; inapplicable summaries do not receive a healthy-looking badge.
- Unit changes convert presentation coordinates/labels only. Worker inputs stay
  in the original canonical SI. Responsive SVG geometry keeps the full time
  range visible on small screens, with discrete ticks for state/proof signals.

The library and the five matching rule pages link to this pilot. Equations,
source limitations and other rule workspaces remain on the definition pages.
Expansion should follow a review of these ten cases, especially processed-operand
views and navigation through larger real-world histories.

## Verification

Frontend unit tests cover the bounded selection, missing values, elapsed spacing,
step gaps, display conversions and theme fallback behavior. Browser tests compare
all ten actual worker responses with their original expected raw/confirmed arrays
and summary fields, then check download links, keyboard inspection, units, mobile
layout, theme persistence, live system-theme changes and blocked storage.
Automated accessibility checks cover both themes at desktop and mobile widths.
Scientific definitions, native implementations and vector expectations are unchanged.

The completed pass has 252 passing frontend tests and five passing production
browser tests. All ten worker evaluations match their original expected flags
and summaries (92 observations total). Four automated accessibility scans found
no violations under the selected WCAG tags. Type checking, lint, formatting, the
worker boundary, style provenance and the production build pass. The existing
large-chunk build warning remains.

Recorded pilot views: [dark desktop](sample-lab-pilot/_generated/dark-desktop.png),
[light desktop](sample-lab-pilot/_generated/light-desktop.png), and
[mobile](sample-lab-pilot/_generated/dark-mobile.png). These are review captures,
not screenshot regression expectations. The generated verification record is
[available beside them](sample-lab-pilot/_generated/verification.json).
