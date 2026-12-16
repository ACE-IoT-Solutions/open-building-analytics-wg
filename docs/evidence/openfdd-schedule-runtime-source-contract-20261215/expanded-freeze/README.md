# Expanded literal input and independent arithmetic freeze

This packet extends the original 28 controls without editing their bytes. It materializes
the remaining source and adapter controls from the historical handcase-plan.md before any
source execution or native candidate work. Original source pins, inherited intake and the
first packet-manifest.json remain untouched. This expansion has its own manifest.

`requests/<rule>/<case>.json` contains complete literal closed requests, including real UTC
microsecond strings and explicit column arrays. Inputs `1e309` are valid JSON numbers but
outside finite float8; bare `NaN` tokens are deliberately invalid strict JSON. Those four
negative transport fixtures are retained as literal bytes and must not be normalized by a
JSON parser before validation. All other inputs are strict JSON.

`answers/<rule>/<case>.json` separately freezes independent expectations and transparent
arithmetic. A success expectation is an exact-rational projection of the response summary
and trace. Runtime identity fields echo the request under contract.md. Fractions p/q are
not runtime number encodings. Compare numeric summaries to the rational value with absolute
tolerance 1e-9 in hours and percent; timestamps and Boolean judgments are exact. Held/count
seconds are exact integer-microsecond rationals, not epoch float subtraction. Source
arithmetic errors must retain source authority rather than becoming healthy outputs.

Raw row bits, proof choices, observed cycle events, short events and coarse flags were
hand-declared from the pinned witness. Exact Fraction arithmetic then sums their forward
holds, current-inclusive prefix contributions and SQL RANGE counts. This arithmetic does
not select proof from role values or infer cycles from duty input: those scientific
judgments remain separately authored and auditable. No native rule module, source import,
upstream renderer or SELECT produced any expected value. All expansion answers are pending
independent peer review. A static consistency check is not numerical conformance evidence.

[index/](index/) maps all literal controls to their coverage and separate answers.
[coverage.md](coverage.md) closes each planned group, including impossible-domain cases.
[ingress-addendum.md](ingress-addendum.md) closes adapter error text and phase details.
[source-error-authority.md](source-error-authority.md) explicitly separates upstream caught
parse errors, proposed adapter refusals and pending PostgreSQL execution evidence.
No source execution or whole source-equivalence conclusion is claimed.

A future candidate author must receive only the standalone blind archive described in
[blind-handoff.md](blind-handoff.md). It contains literal requests, original source witnesses,
roles/parameters and the closed contract; it excludes every hand answer, event annotation,
old hand case and answer hash. Candidate outputs must be retained before a separate reviewer
unblinds answers. Root will arrange actual owned read-only PostgreSQL 17.12 comparison after
independent review of this freeze, then private hand-written Python/Rust candidate work.
No production cards, public capability or schema admission changes here.
