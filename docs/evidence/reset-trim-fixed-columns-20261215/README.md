# Measured fixed-column table prototype

This UI-only prototype measures actual displayed text in the matching table font,
including glyph ink bounds and padding. Explicit column widths prevent auto-table
intrinsic scans; full text stays visible through the existing horizontal scroll.
Only width integers persist while invalidated values/tokens are cleared. Without
Canvas measurement the table falls back to automatic layout. No numeric evaluation,
native code, row count or export changes.

Types, lint, production build,78 frontend units and7 actual-worker browser tests pass.
Desktop/mobile/200% text preserve pending geometry and invalidation. Native wide Unicode,
combining marks and emoji IDs retain all200x9 visible cells and exact2000-row exports;
separately synthetic presentation-only long-decimal fixtures also fit every measured cell.
No clipping, ellipsis or hidden rows are added. No latency claim or timing run yet.

Source/artifact freeze and full stress/geometry scripts/results are lossless in the archive.
Independent review and the original performance gate remain required.
