# Complete pre-native review checkpoint

The governing proposed policy is [policy-freeze-draft.md](policy-freeze-draft.md),
with the original source/edition rationale in the first7338 checkpoint. All
artifacts are authored before any APAR numerical implementation or oracle
execution. The first7338 and continuation655b pins remain unchanged.

Approved by the parent before final trace authoring:

- 6964 numbering/defaults1.7K/6 and table boundaries; later1924 completion18 and
 explicit occupied-mode5; no literal7365 pseudocode parity claim.
- Occupancy-only core, independent ventilation fraction/minimum mixing command.
- Concurrent occupancy/mode/EWMA clocks, inclusive5400/3600/3600 eligible-row
 boundaries, fixed60s cadence and sequence reset on discontinuity.
- Unknown context preserves occupancy clock but resets mode/banks/streaks;
 predicate-only sensor holes reset only affected banks/streaks.
- Rule28 known-hour `(t-3600,t]` count; occupancy prerequisite, no mode/persistence
 delay, no initial-entry count or interpolation.
- Unknown occupancy zero active; occupied unknown context active/uncovered;
 known unsupported modes inactive; no last-row duration; overflow unassessed.

Exact source locators:

- 6964 Table3.1 printed25/PDF30, Table3.2 printed26/PDF31, threshold selection
 printed27–28/PDF32–33, nomenclature printed86/PDF91.
- 1924 Table2 printed3/PDF8 supplies full Rule18 and explicit1–5 occupied label.
- 7365 Table4.1 printed/PDF16, Appendix1 printed/PDF55–69: normalization/mode
 START58–59; counter/EWMA60–61; differing rule code62–67; periodic counter reset69.
 The OBA rolling-hour rule is deliberately different from that periodic reset.

Primary URLs and document SHA256 are in source-pins.json; actual PDFs and
rendered table images remain in /tmp/oba-c4-source-20261214. The actual6964 table
image, not merely OCR, confirms the missing Rule18 fraction expression.

Oracle layers total159 literal cases/traces:88 table comparisons,27 contexts,
11 short temporal traces,3 transition-hour run-length traces,10 summary
precedence cases,2 default-timing run-length traces,5 arithmetic/eligibility
controls and13 malformed/identity/configuration controls. The pointwise symbols
`et/eh/ec/ed/ef/fs/fr/co/fmin` are source notation, not a final public API alias
set. Individual files explicitly distinguish already-processed operands from
current classifier evidence. RLE expansion may repeat declared values only;
it must not derive expected counters, predicates or timer states.

Review requested: equations/mode membership/strict boundaries, the27 normalized
contexts, every literal comparison, EWMA/timer arithmetic and reset precedence,
hour-window edges, active/covered/fault durations and conservative mixed-proof
reasons. Also review hardware identity/typed ingress and the proposed normalized
operand schema shape. No28-card/native acceptance or completed schema claim is
made. Names/reason strings and API details remain reviewable before0.4 changes.
