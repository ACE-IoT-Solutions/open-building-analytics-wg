# Economizer render and transport optimization

This overlay follows `2d2fbeb25f8c55d1310b94f1035a356df6b8e61a`. It changes only the
economizer browser presentation/transport and adds a structural regression test.
Native kernels, cards, schema, vectors, expected results and existing performance
samplers/budgets remain unchanged. The first CI alternating-row failure is retained
with all20 raw samples: median12.8ms/p9518.6ms against16.7ms.

The prior parameter path discarded the snapshot, unmounted the whole view, mounted
a replacement, requested a separate worker window, and rebuilt600 SVG circles.
A four-change functional profile on unchanged Root4255 confirmed2400 removed
circles, replacement of the view/SVG/all200 input nodes, and four window requests.

The view now keeps only caller input rows and their geometry across parameter
edits. Native Boolean marks are cleared immediately; exports and current-result
attributes are invalidated. Source/binding/weather edits release the retained
inputs as well. A fresh complete native evaluation can return its requested200-row
viewport in the same worker reply. Direct callers that do not request a viewport
retain the previous lightweight reply. Native five-field raw export is unchanged.

A persistent keyed view and memoized input geometry avoid rebuilding the input
DOM. The optimized four-change functional profile retains the same view/SVG/all200
input and raw-mark nodes, removes zero circles and makes zero extra window requests.
It still makes four real native parameter calls and observes four invalidations
without current marks. No FDD result is reused as an evaluation answer. Every
parameter request still executes the entire native batch before copying its view.

Built-preview functional14/14 (including all355 exact native cases), unit71/71,
Vue types, lint, boundary and build checks passed using actual WASM b54b960e…b653.
A first lint-only unused-destructuring failure and the deliberately failing baseline
structural test are preserved. An initial root-cwd invocation failed before test
execution because existing fixture readers expect web cwd; the corrected baseline
profile is retained separately. Original CI evidence and earlier archives are not
rewritten. No local latency cohort or unchanged CI retry was run; Root owns the
quiet latency/whole-suite/actual-CI gate with its integrated candidate WASM.

Clock strings, raw weather, numeric values and exact source summary strings remain
unchanged. The observation-index display remains200 consecutive rows over the full
native history. Native weather joins/confirmation remain exclusively in Rust.
These are educational reference screens, not commissioned controls or proof of
healthy equipment. No capability promotion, merge, push or publication is included.
Generated logs/preimages under `_generated` retain machine output verbatim and are
exempt from the authored-source500-line limit.
