# C6 mixed-format fixture clock correction

This isolated overlay starts at Root commit
`8a29a58c8cb18c7dfa1d56bc77fe64a1db13ea57`. It changes only conformance fixture
coordinate projection in `conformance/aircx.py` and the CLI's
`aircx_conformance.rs`, plus controls and evidence. No native clock parser,
detector, default, golden, card, capability, schema or public API is changed.

The independent peer froze a schema-valid literal UTC input with unchanged RLE
expectations, SHA256
`a917dcd504a68cf644b748693b130f40ab5132f280e9fdc21df95719528097d2`.
The old Python loader raised `KeyError: epochMicroseconds`; Rust required explicit
decimal microticks. Both schemas already permit the input and expected forms.
Exact peer bytes, peer probe and original source files are preserved in
`before-and-peer.zip`. The overlay's own Python reproduction and failing old Rust
fixture tests are retained separately.

## Independent projection

Python validates complete zero-offset UTC text, checks that every digit after six
fractional places is zero, then uses standard-library datetime calendar validation
and integer days/seconds plus microseconds relative to the epoch. Rust independently
checks the ASCII UTC shape, zero offset, calendar range and submicrosecond evidence,
then uses chrono RFC3339 parsing and `timestamp_micros`. Its zero-offset and integral
microsecond guards remain explicit. Neither calls a native detector clock parser,
uses epoch Float64 arithmetic or infers an expected assessment.

Decimal microsecond strings retain their original exact spelling. Literal expected
objects and typed error envelopes remain copied unchanged. RLE observation values
are copied verbatim; only their original row clock is projected to decimal text.
Cardinality checks and strict keys/types/binary64/wireHex comparison are unchanged.

The hand coordinate controls and both language test bodies were frozen before
execution at `controls-before-execution.json`, SHA256
`7f5e25c428271a6ca0a24feb4de070a58f12ffa734fba632e8955e5f326e1e37`.
Their exact bytes remain in `controls-before-execution.zip`. Corrected source was
separately frozen before postfix tests at `source-before-posttests.json`, SHA256
`9cad28d7fb1cfbf1826e5197d409976eda298d00040fad0035f2dc828e801d0f`.

Nine positive scalar coordinates cover year0001, its next microsecond, negative
epoch, zero, leap day and year9999's final microsecond. They include Z, +00:00 and
extra all-zero fractional tails. Ten negative controls cover nonzero submicrosecond
digits, nonzero/unknown offsets, invalid calendar dates, year bounds, leap seconds
and malformed forms. Four representation combinations cover decimal/UTC input
with literal/RLE expectations. Literal typed refusal remains independent of clock
projection. Focused Python controls pass37/37; Rust1.85 CLI controls pass3/3.

## Actual normal-report proof

An explicit temporary104-card copy lives at
`/tmp/oba-aircx-fixture-clock-104-validation-20261215`. Only the17 C6 Python/Rust
implementation metadata entries are temporarily enabled in that copy and its Rust
bundle; all other87 card bytes are preserved. The production worktree remains
unavailable for C6. No capability promotion is an output of this validation.

Four supplementary fixtures copy the peer's original case into the full format
matrix. RLE expected bytes are identical to the original hand expected file;
literal expectations are expanded solely by repeating its literal observations
and copying the original decimal row ticks. No detector supplies expected values.
A fifth supplementary fixture checks native invalid-calendar refusal with a
literal error envelope. All five case/expected pairs validate against the existing
schemas before their final normal report execution.

Both actual normal conformance paths pass459/459:454 original cases plus the five
supplementary fixtures. The Python command uses its normal conformance module;
Rust1.85 uses `oba-cli conformance`. Full reports and logs are in `_generated`.
Their language-specific source digests were independently recomputed, including
Python recomputation of the Rust digest. The peer case also projects exactly to
the original287-row literal expected object. `verification.json` records these
checks and every supplementary report entry.

All454 original expected files remain byte-identical in this worktree, Root's
original native-admission worktree and the temporary copy. Their exact pins and
temporary metadata changes are in `temporary104-overlay.json`. The temporary
card/bundle and supplementary fixture bytes are archived in
`_generated/temporary104-validation-overlay.zip` for independent reproduction.

The initial supplementary refusal used a deliberately inexact submicrosecond
transport. Both runners correctly refused it, but that input is outside the case
schema. Its original case and the first passing reports are preserved and are not
claimed as schema-valid fixture evidence. Only that supplementary input was
replaced with schema-valid, semantically invalid2019-02-29 UTC text. The final five
fixture hashes were frozen before rerunning the normal reports at
`supplementary-controls-before-final-reports.json`, SHA256
`377bea7ef9f3de32e2e01b9fc0cd9e8e7984d7858dc306e40c08c9d7d3eb1276`.
No loader or detector was adjusted in response to this fixture-schema correction.

Ruff, explicit pyrefly, Rust formatting, stable Clippy with warnings denied and
the authored-file length check pass. No WASM or unrelated backend replay was
necessary for this harness-only correction. Independent peer acknowledgement and
any later adoption remain Root's responsibility; no PR or promotion is performed.
