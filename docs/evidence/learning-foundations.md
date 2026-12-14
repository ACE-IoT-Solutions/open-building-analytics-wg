# First five lessons and the G36 state view

Five original lessons now cover screening evidence, air-handler observations, rule anatomy,
sensor allowances and the fifteen-condition system. Each has stable section deep links, a
figure/text alternative, independently explained worked reasoning and a live example reusing
the rule page's native WASM component. Large rule data loads only when a reader opens a demo.
The lesson schema and source/role/demo reference validator run in portal builds and `make cards`.

The [independent source review](learning-foundations-review.md) checks all five lessons,
ten sections, source witnesses, arithmetic and presentation intent. It caught and confirmed
fixes to pressure-role aliases and a nonexistent-control instruction. This is an agent review,
not practitioner approval. Content remains explicitly labelled authored.

The shared accessible state view derives its condition membership from canonical cards. It
includes exact H/C/D command conditions and topology-dependent endpoints without inferring
airflow. FC01–FC03 require no state input; FC04 counts known transitions; FC05–FC15 have state
gates. Missing and ambiguous classifications remain distinct from residual known state5.
All fifteen G36 pages link the view; lesson5 embeds it directly.

The [machine receipt](learning-foundations.json) records the complete67-browser pass (CLI
duration1.2m), including all1,005 exact worker outputs and diagnostics. Seven focused learning
checks pass separately in3.2s: five actual native demos, deferred rule loading, all card-derived
state memberships, direct section links, mobile390px light/dark navigation and keyboard opening.
There are no serious/critical axe findings. Six Node checks, frontend build/lint/format/types,
Python tooling lint/types and reference/drift checks pass. A drift-check repair excludes the
build-time eligibility HTML from raw-content comparison while its enrichment checker continues
to verify that HTML separately.

The unchanged fixed2000-sample FC01 worker measures median/p950.20/0.30ms against5ms. Both
constant and alternating full-chart cohorts measure2.00/2.20ms against16.7ms, retaining five
warmups/fifteen timed changes, six paths and3998 exact native intervals. Agent heavy jobs were
paused. These are regression cohorts, not separate latency measurements for every lesson/rule.
The initial application script is54,944 gzip bytes against300KiB; WASM is126,578 against2MiB.
Rule data remains in separate chunks. Desktop/light and mobile/dark state-map captures and
mobile/light sensor-allowance captures have no page errors or document overflow.

This meets the local first-five-lesson phase and operating-state-view checks. The other nine
lessons, broader diagrams, rule browsing, dataset illustrations and
remaining workplans have their own acceptance gates. The subsequent [public acceptance](learning-live-acceptance.md) verifies all five lessons on actual HTTPS.
No canonical card, kernel, conformance
input or expected output changed. Governance and quiz-result alternatives remain owner-held.
