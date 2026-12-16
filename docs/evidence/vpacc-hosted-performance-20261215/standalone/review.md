# Extracted WASM package verification

The actual new `oba-wasm` crate was packaged, extracted and built against the
previously pinned `oba-rules` archive SHA256
`e5138dbaa06ad6e3558e72b459744c3a35e8f5b8a029162a9912cba1feffdee4`.
All 261 published core source members and all 12 WASM package source members
match the current source. Cargo's generated manifest, lock and VCS metadata are
retained separately from source comparisons. The isolated Cargo patch names only
the extracted core. Dependency metadata and compiler logs confirm both local
packages resolve inside the extracted proof, with no checkout source fallback.

The generated JavaScript binding matches the checkout-built wrapper byte for
byte (SHA256 `3d149627f7f7021311e04c32e8a80642ea4427c7f976b99df7e09e82f59ac522`).
The independently built extracted WASM is SHA256
`4a14000e4ef646c07bf280f157fab0a5a6956b8d86f27e27f9d88bca7a1ced08`.
Actual browser imports of this generated binding pass all 85 independent rich
hand histories through both stateless and owned batch entry points, plus the
12 owned API guards. A functional production-worker mirror replaces only its
WASM asset with this exact extracted binary; the generated binding ABI matches
byte for byte. All nine functional tests pass, including 85 rich histories and
48 lifecycle/coercion/parity checks. This is functional packaging evidence;
no acceptance timing was repeated.

The archive preserves the actual crate files, extracted sources, isolated Cargo
configuration, generated binding and WASM, build log, full dependency metadata,
source-member comparisons, test scripts and raw outputs. The app distribution
mirror and compilation intermediates are excluded; its served WASM path and
hash are pinned separately.

Initial evidence is retained: the first naive WASM packaging command could not
resolve the unpublished registry dependency. An older remote-proof core archive
matched only 240 of 249 compared members and was rejected. A redundant fresh
core packaging command succeeded during lookup, but this verification uses the
previously pinned source-matching core above. Two metadata assertions initially
compared mixed `/tmp` and `/private/tmp` spellings; resolved-path checks pass
without changing source, build or dependency resolution. The packaging command added an unused-patch record to the workspace lockfile;
its exact diff is retained and the workspace lockfile was restored byte exactly.
Nothing was published.
