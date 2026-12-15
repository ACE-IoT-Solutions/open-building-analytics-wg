# Python CSV width correction

This narrow overlay closes the independently observed short-row admission bug.
`csv.DictReader` supplies None for cells absent from a short record. The adapter
now rejects those malformed widths before timestamp parsing or native evaluation,
just as it already rejected extra cells. Explicit trailing empty or quoted-empty
cells retain their meaning as valid unknown measurements. Equipment strings stay
unchanged, and the numerical modules, 351 golden fixtures and native outputs do
not change.

The independent peer's original CSV/probe files are copied byte-for-byte. Six
preauthored controls initially yield two expected failures and four passes; final
public API/CSV/CLI tests pass all 408 cases. Normal conformance passes 1,769 cases,
and all 351 full captured outputs remain byte-identical to the initial candidate.
A new wheel built from its sdist passes all 1,769 cases through two loaders outside
the checkout, with bit-exact full-output/timeline parity, exact 59-card bytes and
preserved distribution/Source notices. Earlier full-suite evidence remains scoped
to the identified earlier layer; this correction claims no repeated whole suite,
browser, performance or global matrix acceptance. The existing pandas nanosecond
clock-domain refusal is explicit and unchanged.

The original 522635 and d38 artifacts remain immutable in their named snapshots.
Root's 47c547 runtime manifest and before-custody snapshots are preserved. Root
separately owns Rust/WASM/CLI guards, cards and final integrated reports.
