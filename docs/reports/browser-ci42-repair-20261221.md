# Portal browser release repair

Deployment run 50729689468 passed installed SQL portability, Python/Rust tests
and native conformance, then failed 11 of 355 browser tests. Publication was
skipped. The failures comprise nine schedule editor scroll-origin assertions
and two performance limits.

Linux Chromium returned a two-pixel textarea scroll offset after Home while
the selection was correctly at character zero. The editor test now bounds that
offset by the textarea's computed left padding, preserving the requirement
that the first character is visible. It still checks the exact caret position,
end-of-line scrolling, original Unicode/number lexemes, complete native rows
and byte-exact request export at both viewport sizes, including 100,000 rows.

The schedule JSON decoder now borrows raw lexical spans from the source string
instead of allocating a copy of every container and scalar. Scalars retain the
same arbitrary-precision deserializer; object kinds, duplicate-key handling,
source validation and screening calculations are unchanged. All 525 pinned
schedule conformance cases pass. The other 93 Rust rule reports were reused
under their unchanged input digests.

RESET/TRIM reuses the presentation width cache's canvas context rather than
creating a new canvas for each timeline/summary update. Font descriptors and
width invalidation are still checked on every measurement; disposal releases
the context. Native results and row counts are unchanged.

Local validation before the hosted retry:

- All 16 affected browser tests pass against rebuilt production WASM/assets.
- Schedule worker p95: 3.1–4.9 ms, retaining the 5 ms budget. Complete table
  updates: 10.2–11.5 ms, retaining the 16.7 ms budget.
- RESET/TRIM complete-table update p95: 9.7 ms, retaining the 16.7 ms budget.
- All 409 Rust workspace tests, formatting and clippy pass.
- All 252 frontend unit tests, types, lint, formatting and production build pass.
- Full source lint/types/card checks and workflow actionlint pass.

The workflow now exercises these browser paths before the long SQL campaign.
The complete conformance and portal/browser gates still run afterward, and only
their successful completion permits publication. Local timing is not a claim
that the hosted Linux timing gate has passed; that retry remains required.
