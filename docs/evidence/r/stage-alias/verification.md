# Primitive R stage role alias correction

The root agent authored the literal timestamp-column fixture before native evaluation. Reproduction against the preserved formatted package confirmed that a legal proof role named `timestamp_utc` replaced the observation clock: output timestamps became `[1,0,1]`, all results became unknown and active time was zero. The expected clock is `[0,60,120]`, with raw/confirmed true, unknown, true and 60 active, covered and fault seconds.

The primitive transport now assigns private column keys, remaps its plan once, and restores original public role names in callback operands. Only `R/stages-api.R` changes among the 14 runtime modules. Production `oba_run` folds and kernels, all cards and vectors, and the formatted provenance guards remain byte-identical. Regressions cover timestamp_utc, epoch, original, ts and a private-prefix name, plus shared proof/state/window roles, unsupported-state intervals, caller ownership and callback names.

Both pinned R 4.6.2 and R 4.5.3 full wrappers passed 1,005 canonical rule cases, 44 classifier cases, 25 stage cases and 156 assertions (including 115 alias regression assertions). Eight negative provenance checks, two positive CLI checks, lint, drift and clean R CMD checks also passed. A copied-byte dry formatter check reports 24/24 R files unchanged. Fresh complete rule outputs exactly match both runtimes and the prior 1,005-case Python parity set.

The preserved postformat candidate remains intact. This handoff changes no cards, foreign helpers, UI sources or numerical predicates. The original root-authored hand fixture is copied without changing its expected values.
