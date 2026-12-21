# Portal browser release repair

Deployment run 50729689468 passed installed SQL portability, Python/Rust tests
and native conformance, then failed 11 of 355 browser tests. Publication was
skipped. The failures comprise nine schedule editor scroll-origin assertions
and two performance limits.

Linux Chromium retained a small textarea scroll offset after Home while the
selection was correctly at character zero. The editor now explicitly returns
to horizontal offset zero on Home/left-arrow release when the caret is at zero.
The original strict zero-offset assertion remains. It also checks the exact
caret position, end-of-line scrolling, original Unicode/number lexemes,
complete native rows and byte-exact request export at both viewport sizes,
including 100,000 rows.

The schedule JSON decoder now borrows raw lexical spans from the source string
instead of allocating a copy of every container and scalar. Scalars retain the
same arbitrary-precision deserializer; object kinds, duplicate-key handling,
source validation and screening calculations are unchanged. Trace microsecond
durations now produce their exact six-place JSON text directly, avoiding
thousands of unnecessary BigInt parse/format cycles. Summary arithmetic still
uses the original decimal implementation. A hand-written wire test checks exact
number spellings from zero through one microsecond and one hour. All 525 pinned
schedule conformance cases pass. The other 93 Rust rule reports were reused
under their unchanged input digests.

RESET/TRIM reuses the presentation width cache's canvas context rather than
creating a new canvas for each timeline/summary update. Font descriptors and
width invalidation are still checked on every measurement; disposal releases
the context. Timeline rows also memoize unchanged displayed cells. Each update
still evaluates the full request natively and compares the resulting cell text;
no assessed result is reused. Pending views still lose native row identities,
remain hidden/inert, and clear after refusals. Native exports and row counts
are unchanged.

Local validation before the hosted retry:

- All 35 related production browser checks pass, including pending identities,
  paging, refusal/Clear, original strict Home positioning and 100,000-row cases.
- The affected browser paths retain their strict original scroll assertion,
  5 ms worker budget and 16.7 ms complete-table update budget.
- All 410 Rust workspace tests, formatting and clippy pass.
- All 252 frontend unit tests, types, lint, formatting and production build pass.
- Full source lint/types/card checks and workflow actionlint pass.

The first hosted early check (run 50838875447) caught remaining timing misses
and the 100,000-row scroll case before SQL qualification, motivating the direct
trace formatting, cell memoization and explicit Home normalization above.
Local timing does not substitute for the hosted Linux gate.

The workflow exercises these browser paths before the long SQL campaign.
The complete conformance and portal/browser gates still run afterward, and only
their successful completion permits publication.
