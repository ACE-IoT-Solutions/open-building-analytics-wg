# First no-wrap editor functional run

The first production no-wrap candidate passes seven of twelve functional tests: complete source outcomes, both atomic lifecycle tests, and all four desktop full-value/native-export cases. Five mobile cases fail the unchanged whole-page viewport clamp at 390 pixels, including the additional worst-size 100,000-row motor source. Native keyboard endpoint, full raw value and internal horizontal scrolling checks pass before that assertion.

The measured overflow is five pixels. A geometry inspection identifies the native file upload input at left 41, right 395.1875 and width 354.1875, exceeding the mobile viewport. The textarea remains clamped and retains its full content. The required responsive fix scopes max-width to the local file input; no assertion, viewport, source value or native endpoint is relaxed.

First build/lint logs, all original failures and browser contexts remain in the archive. This run makes no latency claim.
