# Exact a380 source/proof review — CLEAR for one first hosted experiment

Reviewed exact0066c159->a380df004f1420ec1c0fdc36530cd45bbc2f9814. The diff contains
exactly five files: Body.vue, Results.vue, two focused browser specs and the actual-
renderer cache test. All five committed source hashes match the author custody
ledger and clean physical tree. No edits, native execution or timing were performed.

Results preformats only the same exact strings already used for measurement/render:
NULL, signed-zero text, Unicode and every decimal digit stay unchanged. Native rows,
confirmation, worker/RPC/export and complete evaluation remain untouched. Presentation
storage is bounded by the existing200-row windows, not a cache of assessed results.

Page ownership follows each actually adopted Page.start, including empty/out-of-range
pages; distinct timeline/summary keys separate owners. Requested indexes/reset-to-zero
do not prematurely replace the retained pending owner. Revision guards remain around
async adoption. Actual fresh page0 replacement changes the owner only at adoption.
Clear/refusal/paging clear the string matrices when the original rows clear; pending
retains old presentation only under the original visibility/inert/ARIA barriers.
No body-cache hit makes a token or native output current.

Markers are outside memoization on fresh tr nodes. Active requires actual snapshot
and current page; inactive transitions remove native/summary markers even when cell
VNodes reuse. The root token/index expressions remain unchanged. Memo dependencies
include original response index, column, exact text and wrapper mode, so a changed
value or code wrapper cannot reuse stale content. Different actual pages have new
component owners; overlapping rows cannot migrate cached mounted nodes across them.

Pinned Vue3.5.47 passes the instance renderCache as the second render argument.
withMemo writes memo/cacheIndex there; renderer unmount clears that same owner's
entry. This component uses that actual array, not an arbitrary parallel cache.
Pre-patch truncation is followed by onUpdated truncation because removing old cells
can extend the array with undefined entries; onUnmounted clears/releases the owned
array. Old owner cleanup cannot clear a new owner's separate cache. Existing parent
uses a stable wrapper mode per owner. Future Vue scheduler/cache-internal upgrades
remain a maintenance risk and should retain these actual-renderer regressions.

The child is a tbody, adding no layout wrapper. Font/padding/nowrap/code/pseudo rules
move with matching specificity. Preserved six-scenario style/bounds/scroll/page proof
covers both themes, mobile, actual font load, resize and paging, exact exports and no
extra full evaluation. This is author execution evidence inspected and pinned here.

Proof reviewed: final19 browser checks, six focused unit checks plus cache-clear
regression, source70, raw/view/UTF8/window/export/lifecycle270, full2k every-field/
paging and100k bounded capacity, build/lint/types and actual styles/exports. The new
adjacent-row adapter is explicitly presentation-only: it mutates a worker reply for
NULL/-0/Unicode/decimal display invalidation, not scientific conformance. Separate
unaltered native tests supply the numerical/transport evidence. The actual-renderer
test executes Body source through Vue and verifies1800 unique entries, field-specific
invalidation, active-marker updates, exact blanking, shrink, old-owner length0 and
attached-node/cache consistency. It is not merely a mock of the memo algorithm.

Reviewer independently compared the70 saved native response bodies to unchanged
literal expectedJson with exact keys/kinds/binary64 including negative zero. Other
functional/raw270/capacity executions were not rerun; scripts, logs, raw/custody and
source closure were reviewed. This distinction does not turn logs into new execution.

Git object equality proves all Python/Rust/rules/spec/conformance, worker and resetTrim
runtime/helper trees, package lock, performance spec, cohort fixtures and preview
client remain identical. The built main hash4454881b... matches custody; actual worker
6959ba19... and WASMed9d7710... match baseline and before/after paired custody. Thus
scientific bytes and original complete-DOM/performance endpoint are unchanged.

No source/functional blocker found for the one separately authorized first Linux/x86
experiment. This does not pass latency promotion: Mac all40/arm mean regresses1.46%
and the sparse P95 drop is not causal gain proof. Preserve that rejection, original
budgets/cohorts/endpoints/all cold samples and every first hosted failure. No push,
CI run, strict retry, merge or promotion was performed by this review.
