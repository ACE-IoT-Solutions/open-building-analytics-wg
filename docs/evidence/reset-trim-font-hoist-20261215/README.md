# RESET/TRIM fresh per-pass font primitives

Only measureColumns changes from7b5f92c9: snapshot the current computed font, kerning and letter-spacing primitives once per table/header/presentation pass. Configure the Canvas header font once before its header and data font once before each column data loop. Every distinct actual text retains the same whitespace processing, advance/ink bounds, padding, rounding and per-pass deduplication. No cross-pass cache, native/scientific changes, retained invalidated values or CSS changes. Dynamic styles are freshly sampled each pass.

Types/lint/build and81 units pass.72 paired old/new comparisons across3viewports ×3font families ×2letter spacings ×2native/synthetic contents ×2tables produce byte-identical width arrays and identical sequences of every measureText argument and active Canvas font/kerning/spacing. Includes200%text, mobile390px, Unicode/combining/emoji/wide ligatures anddecimal text with500 fractional digits.

All15 actual-worker browser tests pass, including original/effective source, native results, stale exports, held replies, delayed files/errors, example/manual/Clear races and all70literal replies. Threeviewport pendinggeometry and blank/inert privacy checks pass. All200x9 native fields plus2000export parity and synthetic fulltext bounds pass. Standalone100k capacity/last-row/export passes. No worker or UI latency acceptance ran. Allprior firstfailures remain preserved in the ancestor evidence commits.

Frozen source/package/dist11509-file manifest and actualstaticdist remain at `/tmp/oba-reset-trim-font-hoist-proof-20261215`; preview4282 serves this exactbuild. Generatedproof retains oldhelper, exact paired scripts/results, functional logs and freeze. Fresh independent review and separate quietGO precede one unchanged original acceptancecohort.

## First original performance acceptance: PASS

Independent peer CLEAR covered144paired checks,15browser tests,3viewports and100k capacity. Root then granted one quiet original acceptance: R containers completed/cleaned, Root heavy jobs complete and other actors quiet or lightdrafting. User/system workloads stayed active and untouched. Actual frozen23634a34 dist served4282; all11509 source/package/dist hashes remained identical after the run.

All3 original tests pass. RESET worker median4.4ms/p954.8ms and TRIM median4.4ms/p954.6ms meet unchanged<5ms. Full2000-row parameter-to-complete200x9 DOM median11.3ms/p9514.5ms meets unchanged<16.7ms. All20 rawUI samples and25worker samples perrule remain preserved, with original warmups and no sample/outlier removal.100k capacity reaches the last row, exports every native row and issues zero outbound data requests. No retry or source edits occurred. Root was notified and the quietlease released immediately.

Originalspec SHA2564e76147ff2127bfbb5ce6a4165ad557736322c0bc51ee414860d90a2076f32ff, freeze SHA25670c59254a44f19c8e9dc3480bd38ff490c1ebb743d507dc6561a94feec59b8d6. `_generated/acceptance-first.tar.gz` retains originalspec/config, log, everyfirstsample, before/afteraffinity and artifacthashes. Earlier failures remain intact in ancestor commits.
