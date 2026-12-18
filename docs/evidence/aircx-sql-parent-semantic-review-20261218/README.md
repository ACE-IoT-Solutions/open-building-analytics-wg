# Parent review of saved AIRCx SQL scientific bodies

The parent independently compared all 908 saved complete bodies against the
original 454 cases for each PostgreSQL and DuckDB run. All pass. The review reads
the original 908 case/expected Git blobs at `cf7b67e8`, confirms current bytes
remain identical, expands their literal run lengths, and compares the entire
result tree. It imports and calls no candidate evaluator.

The comparison covers 1,385,838 nodes and 30,608 exact binary64 comparisons.
Object member sets, array order and length, and primitive types and values are
exact. The four numeric fields declared by the existing conformance contract
use binary64 equality, including signed zero; all `wireHex` strings are also
compared. These particular scientific bodies contain no negative-zero witness.
Typed-input and arithmetic boundary controls have separate evidence.

Both backend ledgers have exactly the original 454 identities and ordinal set,
with no duplicates, omissions or additional bodies. Every actual body's SHA256
matches its saved ledger. The complete archive hash matches the earlier
[parent custody review](../private-portable-parent-review-20261218/README.md).

See the [receipt](_generated/receipt.json), [original input pins](_generated/source-pins.json),
[body hashes](_generated/bodies.json), and [saved-only verifier](review_saved.py).
The first identical comparison and its verifier bytes remain in `_generated/first/`;
the final run uses formatting changes with identical Python AST and results.
The final verifier passes Ruff lint/format and Pyrefly; repository relative
Markdown links resolve.

This establishes the saved known-selected private science epoch. The later
public unknown-selector correction is separate: the original source diff from
`a8b12927` to `7bdd5106` changes only the preflight refusal from
`unsupported_profile` to `unknown_rule`. It changes no admitted-condition graph.
Production bridge review, physical installed-resource gates, canonical SQL
admission and actual current ordinary reports remain pending. The original six
workplans are not complete.

The [core source receipt](_generated/core-source-review.json) independently checks
all 87 committed native, pyproject and original producer members at `d193abd7`
against the qualified final source, including the one-line selector-only diff.
The [production overlay receipt](_generated/production-source-overlay-review.json)
records exact unchanged beforeimages in the retained integration checkout before
applying the later source handoff. Neither receipt applies canonical metadata.
