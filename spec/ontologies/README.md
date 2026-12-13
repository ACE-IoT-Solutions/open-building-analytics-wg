# Pinned ontology term witnesses

These are small term-definition extracts, not complete ontology distributions. `lock.json`
records each source's exact version/commit, download URL, full source SHA256, extraction scope,
local path and local SHA256. The unchanged Open-FDD role vocabulary has its own upstream lock.

- Brick 1.5.0, commit `3fdb57060a520d333910eb3902eb02ac25c5cf86`, BSD-3-Clause:
  four physical point classes, scoped to discharge air or the supply fan by the role binding.
- QUDT 3.4.0, CC BY 4.0: canonical unit identifiers used by the slice.
- Project Haystack definitions, commit `52f092f334d02f3873c78cef995d61728b46b89b`,
  Academic Free License 3.0: complete Trio definition blocks for the required markers.

Brick/QUDT extracts retain subject rdf:type and rdfs:label statements. Haystack extracts retain
complete source blocks separated by dashes. Full source hashes were checked against the pinned
sibling ontology manifest for Brick/QUDT and a fresh git checkout for Haystack. An exact term
witness proves that a term exists; the role scope and mapping still require domain review.

`python scripts/validate_roles.py` verifies local witness hashes, QUDT term existence, Brick class
existence, Haystack marker existence, unchanged upstream grounding and explained null mappings.
It does not claim that an arbitrary composition of valid Haystack markers denotes the right
site point. Original operating-state and normalized-signal roles have explicitly absent physical
ontology bindings; do not substitute near matches.
