# LBNL cooling-valve illustration

FC13 now links a published simulation illustration with paired baseline and stuck-25% valve
observations. Two charts show supply temperature/target and command/actual valve position;
a keyboard-controlled sample selector exposes the original observations. Source-clock strings
and239 elapsed minutes remain explicit. No UTC offset, diagnostic state, served-group mode,
native raw/confirmed band or fault duration is invented from incomplete evidence.

The [packaged source manifest](../../web/public/datasets/lbnl-sdahu/manifest.json) pins both
complete annual members, ZIP CRC verification, raw cropped rows, conversions, source/license
links and the inventory DOI discrepancy. The four CSV files reproduce byte-for-byte from the
complete SHA256-matched annual files using `scripts/curate_lbnl_sdahu.py`. The build-time
checker verifies four hashes, aligned240-row source windows, literal offset-free clocks and
every F→C / fraction→percent conversion. Original conformance vectors remain separate.

The [independent source review](lbnl-illustration-review.md) checks source/data semantics,
the reproducer, attribution, current-command versus position distinction and missing evidence.
It also confirms conversion precedes display rounding; CSV/chart precision is retained.
This is an agent review, separate from rendered acceptance.

Fourteen focused browser checks pass in6.5s, combining the new illustration checks with the
eleven existing coil checks. Subsequent display-only mobile polish rounds table values to
two decimals and uses a focusable horizontal table scroller instead of splitting labels and
long numbers. All three illustration checks pass again in3.1s, covering actual source values,
imperial conversion, all240 chart vertices per series, exact raw downloads, mobile light/dark
keyboard panning, no external evaluation requests, serious/critical axe checks and a missing
asset error. Desktop/light and mobile/dark captures confirm no document overflow or page errors.

Build, lint, formatting, types, domain boundary, source/hash/units and reference checks pass.
The initial script is56,137 gzip bytes, below300KiB; the illustration component loads lazily
only after its details are opened. Existing canonical reports remain fresh at48 green cells.
No additional complete browser/performance or whole Python suite run is claimed for this
observational-data change. Logs and digests are retained in the [receipt](lbnl-illustration.json).

Only FC13's additional illustration is delivered here. The packaged all-fifteen-condition
inventory identifies other candidates, absent direct injections and unresolved sensor-bias
file identities. Those cases remain open; the byte-identical outdoor-bias files are not used
as reliable labeled examples. PR18 CI49228368764 and main CI49233494955 pass; deployment49233603982 succeeds.
The actual public HTTPS illustration passes all three unchanged-assertion checks in5.0s,
with no skips, failures or flaky results at commit946750dc243429642e2e0689c5f203fc67644ca9.
The [public receipt](lbnl-live-946750d.json) records the test/source hashes and the two
reversible adaptations: mounted navigation prefixes and the permitted public request origin.
This adds illustration acceptance only; no additional whole-corpus timing claim is made.
