# OA-1 isolated draft contract and bound corpus

Read [CONTRACT.md](CONTRACT.md) and the five draft schemas. Nothing is registered
under spec/, cards, public capabilities or evaluator dispatch. This batch is a
review checkpoint before implementation.

The seven minimum kinds map as follows:

| Kind | Frozen original hand case |
|---|---|
| healthy | healthy-fraction20 |
| fault | fault-default |
| boundary | fraction-equality15 |
| missing | missing-mat |
| gate_off | proof-off |
| gap | gap-breaks-confirmation |
| irregular | irregular-early-long-hold |

`_generated/initial-seven` contains explicit bound requests, original-decimal
expected envelopes and labelled provenance. `source-decimal-oracles` contains
all 74 original deterministic raw CSVs byte-for-byte, alongside decimal text/null
projections. It includes 74 source equipment aggregates plus one empty case;
these do not silently become singular equipment requests. The corpus index pins
archive members, original raw CSV bytes and original hand files. Extraction checks
every raw member against the original archive manifest.

The reusable `scripts/oa1_source/draft_corpus.py` only copies original literals,
reshapes explicit bindings and projects CSV text into envelopes. It never runs
SQL, a renderer, candidate logic or expected arithmetic. All original frozen
rationals, source pins, first six consumer flags and PG raw archive stay intact.
The existing alias23 and primitive8 probes are separate evidence, not replays of
the original detector.

The first structural run passed33 checks (14 seven-kind documents plus19
positive/negative schema controls). Every draft schema is valid Draft2020-12.
This is schema/copy evidence only; the receipt lists semantic checks not yet
implemented. No evaluator or scientific conformance is implied.
