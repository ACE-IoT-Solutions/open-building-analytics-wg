# Rust hexadecimal zero: source-backed repair

The schedule/runtime occupancy parser rejected valid hexadecimal zero text when
the exponent exceeded `i32`, before checking whether the significand was zero.
For example, `0x0p2147483648` became unavailable numeric evidence instead of zero.
The occupancy helper consequently treated it as occupied, although zero satisfies
the governing unoccupied comparison. The repair validates complete exponent syntax,
returns signed zero before numeric exponent conversion, and uses arbitrary-precision
exponent arithmetic for nonzero significands. Float8 range guards remain in place.

Ten independent controls were frozen before observation or repair: four signed
zero spellings beyond `i32`, four malformed exponent/full-string guards and two
nonzero range failures. One component campaign called host libc `strtod_l`, actual
PostgreSQL 17.12 float8 casts and the exact pinned Open-FDD 16b `try_double` helper.
All 30 raw outcomes were saved before comparison. The four zeros retain their sign
bits with errno 0 and complete consumption. Malformed casts report 22P02; nonzero
range failures report 22003. The original helper returns NULL for those six guards.
No detector, candidate parser or original 525-case replay ran in that campaign.

The source campaign used UTF8/C/C, numeric locale C and an exclusive Unix socket
with TCP disabled. Its owned server stopped with exit 0 and no remaining pid file.
Parent review reread all 99 archived payloads, checked their sizes and hashes, and
rechecked all 14,773 actual runtime input files. The archive is retained at
`/tmp/oba-zerohex-precall-20261218/proof.tar.gz`, SHA-256
`f2e42682f0330d4d2a20df3811384626e904919701f3b2890d43a4e93abbad7d`.
System libc is identified through its actual shared-cache image/symbol metadata;
this is not an independently hashed OS image or cross-platform libc claim.

Three regression tests retain all ten controls. Before repair, the zero test failed
with `None` versus positive-zero bits; syntax and range tests passed. That first
failure is preserved. After repair, all 408 Rust 1.85 workspace tests, formatting,
strict workspace/all-target Clippy and the native CLI build pass. No canonical card,
golden vector, tolerance, dependency or other-language implementation changed.

`_generated/retention.json` records small literal source observations and checks.
The Rust code change invalidates its previous ordinary and named-profile reports;
fresh producer and WASM evidence must be verified separately before those snapshots
are described as current. The full six-workplan goal remains active.
