# Pinned ontologies and term witnesses

Brick is a complete release asset. QUDT and Haystack remain small term-definition extracts. `lock.json`
records each source's exact version/commit, download URL, full source SHA256, extraction scope,
local path and local SHA256. The unchanged Open-FDD role vocabulary has its own upstream lock.

- Brick 1.5.0, commit `3fdb57060a520d333910eb3902eb02ac25c5cf86`, BSD-3-Clause:
  complete unchanged `Brick.ttl`, with its license in `brick-LICENSE.txt`.
- QUDT 3.4.0, CC BY 4.0: canonical unit identifiers used by the slice.
- Project Haystack definitions, commit `52f092f334d02f3873c78cef995d61728b46b89b`,
  Academic Free License 3.0: complete Trio definition blocks for the required markers.

The earlier Brick slice is superseded. QUDT extracts retain subject rdf:type and rdfs:label
statements. Haystack extracts retain
complete source blocks separated by dashes. Full source hashes were checked against the pinned
sibling ontology manifest for Brick/QUDT and a fresh git checkout for Haystack. An exact term
witness proves that a term exists; the role scope and mapping still require domain review.

`python scripts/validate_roles.py` verifies local witness hashes, QUDT term existence, Brick class
existence, Haystack marker existence, unchanged upstream grounding and explained null mappings.
It rejects explicitly deprecated Brick classes. It does not claim that an arbitrary composition
of valid Haystack markers denotes the right
site point. Original operating-state and normalized-signal roles have explicitly absent physical
ontology bindings; do not substitute near matches.

The full Brick asset has 62,579 triples and 1,482 explicitly declared OWL classes across its
included vocabularies. Parsing does not fetch `owl:imports`; this is not an assertion that all
external dependencies or arbitrary site-model constraints have been validated. KG1 draft
extensions and proposed mappings live separately in [../ontology/README.md](../ontology/README.md).
