# W7 local CSV playground

The local feature is implemented and independently reviewed. The explicit acceptance gap is **20 distinct rules**: this catalog has 16 native IDs. Actual 100,000-row runs exercised all 16 distinct rules and, separately, 20 configured jobs using those same IDs. The latter is a capacity check, not 20 distinct implementations. Root integration, CI and public deployment remain pending.

The isolated snapshot is `/tmp/oba-playground-20261214`. It includes the inherited, uncommitted W6/W10 work. Its baseline pins 7,448 paths; 7,439 remain byte-identical. Four existing maintained files have narrow W7 deltas, and five generated catalog/diagnostic files changed locally during verification. The handoff excludes those generated files. Native sources, cards, roles and vectors were preserved. [The machine receipt](playground.json) contains source pins, raw capacity samples, case IDs and log hashes.

## Behavior and boundaries

- `#playground` accepts one qualified equipment time series as UTF-8 CSV, an explicit equipment declaration, timestamp interpretation, column/role/unit bindings and numeric rule parameters.
- Parsing, decimal/clock decoding, SI conversion, native Rust/WASM evaluation, full-result retention and chunked CSV export run in a dedicated worker. TypeScript contains no fault predicates or AST evaluator.
- All compute assets, rule metadata, 16 worked examples and two curated LBNL extracts finish loading before file ingress is enabled. No network request occurs during upload, mapping, assessment or exports. Data is not persisted by default; downloads are explicit.
- Unknown measurement cells stay unknown. Duplicate headers, malformed CSV, invalid UTF-8, unsupported clock forms and nonincreasing timestamps fail visibly. Headers such as `ts`, `epoch` and `__proto__` are safe explicit bindings. Limits are 64 MiB, 250,000 rows, 256 columns and 20 configured jobs, enforced before file reading and incrementally during parsing where applicable.
- Timestamps require explicit ISO UTC/offset evidence or an explicitly selected Unix-seconds interpretation. Offset normalization precedes fractional rounding. No timezone, state, proof, mode history, actuator topology or fan-rise is inferred.
- SI inputs distinguish absolute temperature conversion from temperature differences. Parameters are shown in their declared SI units; users explicitly acknowledge the equipment, bindings and parameters before assessment.
- LBNL extracts remain source-clock observations. Missing UTC offsets and qualified control evidence block unsupported assessment; their original observations are not rewritten into synthetic assessment evidence.
- Per-job native status, fault/covered/active hours and reasons are shown. A bounded trend displays up to 1,001 original observations with exact native event intervals and gaps in that window. Evaluation and exports are not downsampled.
- CSV export includes every original timestamp, native raw/confirmed result and diagnostic for the selected job. Mapping JSON contains declarations and parameters, not observations. Expanded native event timelines remain available to the exact trend window; the original-row CSV is not a full `RuleOutput` serialization.
- Clear, page unmount and failed replacement uploads release the prior session. Oversized and unreadable replacement files cannot leave stale results visible.

The page describes educational screening, not commissioned control logic or compliance. W10 now declares local CSV capability while continuing to declare no remote evaluation API.

## Actual verification

| Check | Evidence |
| --- | --- |
| Fresh pinned WASM build | `wasm-pack 0.15.1`; 422,351 bytes, gzip 126,830 |
| Inherited portal plus W7 | **86 browser tests passed**, CLI duration `1.2m`; 77 inherited and nine W7 |
| Native worker regression | All **1,005** canonical native cases passed in the inherited worker gate |
| New CSV transport | **992 nonempty** literal cases preserved raw, confirmed, summary and exact fresh Python diagnostics through CSV/SI/native/export; **13 empty** CSV datasets were explicitly refused |
| Follow-up test strengthening | Two transport tests passed with explicit finite-summary and expected-empty-error assertions; one uploaded-alias/native kPa→Pa test passed. Application bytes were unchanged for these test-only follow-ups |
| Navigation-only follow-up | The nonexistent LBNL lesson link/notice was corrected to the existing FC13 LBNL illustration; one actual production href test passed (2.2s). No worker, numerical or lifecycle changes |
| Node | **19 passed**, including UTF-8/quoted CSV, strict decimal ingress, clock/offset boundaries, units, limits and implemented/verified metadata admission |
| Catalog | **Seven pytest tests passed**; local CSV and remote API capabilities remain distinct |
| Static/build | TypeScript, full maintained Python type gate, Ruff, ESLint, formatting, domain boundary, authored length and production build passed |
| Accessibility/privacy | Actual keyboard operation, axe in both themes, 390px no-overflow, storage unchanged and zero requests after ingress |

The full isolated browser run used port 54170. Only the temporary preview/base URL and one inherited LBNL privacy-origin literal were adapted from 4173; the latter was restored and its baseline hash checked. Native worker and slider cohorts, warmups and thresholds were unchanged: worker 2,000-sample median/p95 **0.20/0.20 ms** against 5 ms; both slider patterns **2.00/2.20 ms** against 16.7 ms, six paths preserving 3,998 exact band segments.

## 100,000-row capacity

The same explicit wide CSV and default parameters were used for each cohort. Values are constant finite physical observations at 60-second intervals; this is representative capacity evidence, not a worst-case claim for arbitrary parameters.

| Final quiet integrated cohort | 16 distinct jobs | 20 configured jobs / 16 IDs |
| --- | ---: | ---: |
| File ingress and parse wall time | 65 ms | 70 ms |
| Assessment-to-results wall time | 388 ms | 906 ms |
| Worker native evaluation + SI binding | 317.9 ms | 370.7 ms |
| Live interface counter interaction | 30 ms | 32 ms |
| Largest sampled frame interval | 16.8 ms | 16.8 ms |
| Main-thread long tasks during parse/evaluation | 0 | 0 |
| Selected full CSV export rows | 100,000 | 100,000 |

Raw rAF intervals and long-task records are retained in the JSON. Initial Playwright **Buffer-based** file materialization showed a 222 ms main-thread task; a diagnostic repeat and those raw samples are preserved. Actual filesystem-backed `File` ingress removed that automation materialization cost with the same CSV and job workloads. No application optimization, relaxed threshold, changed values or discarded raw cohort was used to hide it.

Independent agent `/root/sources` reviewed the worker/native boundary, CSV/clock/unit contracts, lifecycle and privacy. Four independent findings were corrected: fractional-clock double rounding, complete Clear reset, admission of stronger `verified` native metadata, and stale results on early upload failure. A final source-evidence link audit also corrected the LBNL navigation target; its focused check and source-review supplement are separate from the earlier 86-test/performance snapshot. The reviewer verified source pins and performed pure-clock probes; the browser/transport execution evidence is the author's work, not a claimed independent rerun.

No broader backend pytest run, M3 completion, 20-distinct-rule acceptance, remote CI or deployed public acceptance is claimed here. Owner-held governance, naming, archive and outreach actions remain pending.

Root admission atop native Axon20e144d preserves all21 owned source file hashes
before adding this integration note. The combined86-browser suite passes in
2.0min on isolated54172, including992 exact CSV/native cases and13 explicitly
refused empty datasets. Mounted-path acceptance also passes. Later Playwright
cleanup removed the temporary root capacity JSON; only the two capacity tests
were repeated, with actual raw receipts now copied outside that cleanup path.
The [root receipt](playground/root-integration.json) retains both new100,000-row
cohorts with zero post-ingress requests and zero main-thread long tasks, and
pins every log. Twenty distinct rule IDs remain pending. The only temporary
privacy-origin test adaptation is hash-restored. Earlier author cohorts remain
unchanged. No missing first-run raw receipt or second full86 run is claimed.

After rebasing onto merged Axon027dc699, all19 maintained W7 source pins
remain exact. Catalog generation/check and seven catalog tests pass again
in1.24s. Three generated catalog/provenance assets refresh card commit IDs;
no second full86-browser run is claimed for that metadata-only refresh.

The make web mounted-path command now writes test-results/mounted, so its
cleanup preserves the full-suite raw capacity receipts in a sibling directory.
An actual mounted-path run passes and both capacity-file SHA256 values remain
byte-exact before/after; [retention receipt](playground/mounted-receipt-retention.json).
This corrects the original cleanup issue for future CI runs, with no change to
application code, test cohorts or performance thresholds.

Final PR23 head7163ab8 passes all ten jobs in CI49277682568 and is merged
as39c55e437567ea442a628726a8dcb236dd68010f. The actual remote web gate
passes86 browsers in1.9min plus mounted acceptance. Its downloaded
artifact16747036607 has SHA395178ab58133379e335ede7c142c795b62f3f69ed47f0192e604c86a212d71b;
both raw100,000-row cohorts survive cleanup, with zero main-thread long tasks
and no post-ingress requests. See [raw CI cohorts](playground/ci-49277682568.json).
Actual public playground acceptance and20distinct-rule coverage remain open.
