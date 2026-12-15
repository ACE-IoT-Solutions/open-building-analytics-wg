# RESET/TRIM UI overhead audit

This isolated change starts at `1b462cd39f0bc5041fada81cac225599f15d6100`. Its actual native artifact is the core performance candidate SHA256 `329e835026156edaa8434ebf935f2cac01f4c19719dc5b2750f677dad3fbe2db`; native code is unchanged here. Catalog synchronization remains pending Root's fresh reports.

## First diagnostic, before source changes

The instrumented main-thread V8 profile and CDP metrics are retained unchanged. Six actual 2,000-row parameter edits each verified all 200 visible rows and nine fields against its fresh native worker reply. Input-to-post was 3.0–5.2 ms, post-to-main-reply 19.9–21.9 ms, and reply-to-complete-DOM 1.5–2.5 ms. Chrome recorded 108.73 ms of layout, 12 layouts and 10.77 ms of style recalculation over that diagnostic. Large textarea updates and table text writes appeared in the profile. These instrumented diagnostic figures are attribution evidence, not acceptance timing or a latency claim under load.

The complete first CPU profile, phase events, CDP counters and source-map-derived stack summary are under `_generated/baseline-first`. Baseline assets were reconstructed from the exact base source after capture; every script filename/hash referenced by the original profile matched. This is documented separately and did not regenerate or alter the original trace. Both reconstructed baseline and actual candidate built assets have byte/archival hash inventories. The actual WASM bytes remain pinned.

## Minimum presentation change approved by Root

The raw request textarea uses `wrap="off"`; all original text and line breaks remain editable, with horizontal keyboard scrolling. This avoids soft-wrapping a roughly 500 KB minified request after every tuner edit. On native page-zero replies, the already-local bounded views are adopted synchronously instead of awaiting two local values through Promise.all. Other paging still awaits the actual worker reply. Old native cells and attributes still clear immediately on invalidation; no prior result is reused.

No history, row, field, native call, numeric lexeme, signed bit, source-unit control or exported byte is removed or approximated. The worker, framing helper, native core and budgets are unchanged. There is no native result cache.

## Functional verification

The first candidate browser cohort passed all six tests, including all 70 independent literal native responses and six frozen ordinary-JSON sentinel controls. The existing real 2,000-row test now runs at 390 px, verifies the full raw text survives horizontal keyboard scrolling, pages to row 1500, edits a continuous parameter, checks immediate blank invalidation, observes exactly two full evaluation commands, and compares all 200 × nine current DOM fields against the fresh full native export. Raw history text stays byte-identical. Existing keyboard/axe/privacy checks pass. All 78 web units, types and lint pass. Full raw native output/error strings remain byte-exact across all 270 frozen cases, with catalog objects equal.

No new acceptance latency cohort or post-change latency claim was made. The original three failed cohorts remain immutable: the original is pinned in the base source; the later controlled before/after cohorts are copied with hashes under `_generated/preserved-prior-cohorts`. Core optimization, composition, independent review and any new quiet acceptance cohort remain Root-owned.
