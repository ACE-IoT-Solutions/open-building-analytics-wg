# Upstream findings

No upstream issues have been filed by this implementation session. The following are observations,
not claims of accepted upstream defects. Record a public issue URL before calling a finding reported.

- The roadmap snapshot16b34032 differs from tagv5.1.0 (41899e1). The lock uses the exact roadmap
  commit and records both identities. Oracles must install the commit, not silently use the tag.
- The pinned upstream `docs/rules/defaults-g36.md` already discloses differences from published
  G36 defaults. G36 and Open-FDD cards must remain distinct variants.
- v5.0.23 has no split notebook math tables; the drift tool treats those as absent in historical
  comparisons, while requiring every pinned file for the current lock.
