# Missing legacy proof aliases: bounded unit decision

Only aliases without an exact unified-role unit record are listed here. Every
source witness below is Git16b34032; file SHA/member locations are independently
checked against the frozen original-wheel portable ledger in
`legacy-unit-witnesses.json`. No new original/native calls. Numeric thresholds are
source-value thresholds; neither a Boolean ontology nor percent magnitude is inferred.

All seven occur in `rules/operational_gate.py:130–144`, with exact whole-column
priority. `:154–158` converts numeric, fills missing0, compares strict>.05;
`:225–234` uses that rule first for proof, then command fallback. Known off blocks
lower alternatives. No per-row fallback or point-unit inference occurs.

| Legacy alias | Branch | Proposed quantity / canonical→source unit | Exact additional witness and limit |
|---|---|---|---|
| hw-pump-status | proof>.05 | numeric operating evidence /1→1 | quality.py:63–66 explicitly STATUS; analytics/units.py:33 explicitly bool display. Numeric evidence extension, not Boolean ontology. |
| pump-speed-feedback | proof>.05 | speed ratio /1→% (*100) | quality.py:58 bound0..100 and :91 POSITION; :24 says position scaling0–1 versus0–100. Physical gate does not itself normalize this proof. Needs explicit chosen scaling record. |
| pump-current | proof>.05 | electric current /A→A | quality.py:56 has current bound0..500; matching current branch :suffix current uses nonnegative physical rule. analytics/units.py:39 establishes A for another current role but does NOT explicitly bind pump-current. Proposed extension, not exact unit witness. |
| pump-power | proof>.05 | electric power /W→kW (/1000) | quality.py:52 places pump-power beside chiller_electric_power in power bounds; binding/units.py:1–6 explicitly states ALL FDD power math kW. No spelling-only conversion. |
| water-flow | proof>.05 | water volume flow /m3/s→L/s (*1000) | quality.py:24 explicitly SI L/s, :42–43 identical water-flow and chilled_water_volume_flow_rate bounds0..1261.804. Threshold stays .05L/s, not SQL-specific .0630902. |
| pump-cmd | command fallback>.05 | numeric command fraction /1→1 | quality.py:77 COMMAND; operational_gate.py:158 explicitly says command fraction0–1, no magnitude guess. It is not an implicit percent sensor. |
| hw-pump-cmd | command fallback>.05 | numeric command fraction /1→1 | quality.py:79 COMMAND; same explicit fraction contract. analytics/role_map.py:111 maps historical pump command/speed source names, which is NOT by itself proof of percent conversion. |

The fractional speed and electric-current assignments above require an explicit
project role extension decision if accepted. Until then source-unit adapter keeps
all seven exact source channels with their declared observed-source unit/provenance;
canonical conversion must refuse an ungrounded binding, never silently drop it.
Other known upstream roles are intentionally excluded from this question. Aliases
used solely in optional quality metadata do not create a new hydronic proof branch.

Root agent source review approved the table on2026-12-17, including the two
explicit project extensions: canonical speed ratio×100→source percent, and
pump-current A identity. This is project input-contract review, not a published
pump-specific unit assertion or organization endorsement. Preserve strict>.05
AFTER conversion; canonical speed.0005 corresponds to source.05percent equality.
Freeze conversion signed-zero/boundary/overflow controls before SI execution.
