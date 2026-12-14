# Source and reuse assessment

Date 2026-12-14. Read-only source inspection; no upstream changes or contacts.

## Published reusable stack

The clean sibling `ace-cdl-explorer` checkout is commit
`852985aa95af6bd1dcbd18a1c842487099570649`. Its root has no AGENTS.md or CLAUDE.md;
OBA's contributor instructions apply to this separate spike. It declares Rust 1.85 and
cdl-model/cdl-cxf/cdl-blocks/cdl-exec version 0.2.0. `cdl-cxf`'s Rust library name is `cxf`.
The crates.io API confirms all four versions exist and are not yanked; checksum identities
are in Cargo.lock/cdl0-source-review.json. Actual builds use those registry releases.

The typed model validates wiring/classes; cxf imports/exports; the registry supplies
standard kernels; the executor compiles slot-based programs. Unsupported classes fail
compilation, with no expression fallback enabled in this experiment. Core class declarations
come from modelica-json pin f75058d25bafb8c503e894dd193d3fa8037aef23, not the Buildings 13
fault-source pin. Do not confuse source editions or claim equal runtime semantics from
shared class names. Published dependency LICENSE files retain upstream terms.

Recommendation: reuse this published stack for OBA CDL generation/execution, subject to
full independent profile tests and declared limitations. No new general control engine
is warranted. Hand author the three M1 graphs before translating the typed OBA model.

## Open Control Library and engine

Library commit `c2bf33182b57f0e8cfbb968da670085b017ba30c`, ENGINE_PIN
`df80f1f7715f7b86b2dddcfcec6cc2c9f7ebb54b`. The registry actually contains 137 fault
bundles and 2 reference routines. Current fault vector files contain 1864 scenarios; this
is a file count, not an executed verification claim or the older 1835 claim in SCHEMA.md.
The source contract is `graph.oce`; pinned `oce` emits graph.cxf.jsonld. Vectors use
`oce/vectors/v1`, an explicit step/horizon clock and output expectation windows, rather
than OBA's CSV plus point series/duration summaries. No expectations were copied.

Inspected nearest bundles and their actual source graphs/cards:

| OBA rule | Library witness | Material distinction |
|---|---|---|
| FC1 | AHU-0001 | Library uses speed feedback strictly >99, pressure gap >25 and 1800s delay; OBA uses current commanded speed>=99−5 with explicit proof/mode/window stages |
| FC4 | AHU-0004 | Library integrates a change pulse through MovingAverage 3600 and multiplies by 12 under its 300s clock; OBA counts transition timestamps in a left-open elapsed window and requires complete history |
| Flatline | SYS-0009 | Library compares current signal to a periodically sampled baseline, then dwell; OBA compares full trailing max-minus-min, so this is not the same predicate |

The pinned engine's docs identify 133 CDL classes and a pure metadata/execution seam.
The engine is an alternative runtime, not a registry dependency of this experiment;
its toolchain is pinned 1.97.1 and no engine replay/build was performed. Its inherited
source guide was read; it is not being modified. No interoperability or semantic parity
with `cdl-exec` is asserted. Link related rules with named differences; author OBA's own
graphs for its explicit semantics. Contact/contribution remains owner-pending.

## Modelica Buildings content audit

Fetched exact Buildings 13.0.1 commit `3a4069890867437c9d23780f289de1d01d68d442`.
All 5624 tracked Buildings/*.mo files are present in the sparse checkout, not merely a
GitHub path inventory. A content scan for fault-detection/AFDD/FC#/fault-condition text
returns no matches; the exact query and counts are retained in buildings-content-hits.json.
This search alone is not proof that semantically equivalent unnamed logic cannot exist.

Manual content review includes G36 controller alarm interfaces, terminal Reheat/Subsequences/
Alarms.mo and ThermalZones/Alarms.mo. These contain low-flow, airflow calibration, leaking
valve/damper, low-discharge-temperature, zone-temperature and CO2 alarm logic. Fan relief
and freeze-protection sequences also have alarm interfaces. They are not the fifteen
multi-zone AHU AFDD sensor-error equations under review. No reusable FC1–FC15 predicate
block was found in this audited pinned content; retain the actual G36 public-addendum
witnesses for OBA's fault predicates and use Buildings for operator/control context.
No blanket claim about future versions or every possible equivalent equation is made.

Sources: https://obc.lbl.gov/specification/cdl.html and /cxf.html;
https://github.com/jscott3201/open-control-library at the exact pin above;
https://github.com/jscott3201/open-control-engine at ENGINE_PIN;
https://github.com/lbl-srg/modelica-buildings at the exact pin above.
No licensed guideline PDF or copied source prose is included in the artifacts.

The later admission candidate hand-builds full M1 pipeline profiles and is documented in `cdl-admission.md`. This source/reuse review does not claim completion of the generator, every-card expressibility metadata, or the owner-held contact action.
