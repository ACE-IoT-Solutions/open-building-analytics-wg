# Source clock conversion ownership

Bounded read-only retrieval preserved exact timezones.pyx and tzconversion.pyx at
the commits reported by actual installed Source3.1.2 (c00460c6) and native2.3.3
(9c8bc3e5) version metadata. Raw/stored hashes, URLs, licenses and first log are in
`_generated`. This is reported-commit source identity, not independently rebuilt
binary identity. No parser, constructor, helper or detector ran for this intake;
installed dependencies and prior actuals are unchanged.

## Source findings governing implementation

- Source maybe_get_tz168–193 defaults names to ZoneInfo; native145–170 defaults to
  pytz. Source exact UTC/utc, tzlocal(), dateutil/ and fixed-offset branches remain
  distinct. Offset branches use fixed int slices, not a canonical grammar regex:
  separators/trailing text and compact forms must not be silently tightened.
- Source dateutil gettz retains its real name/space/alias/tzstr behavior. A None
  resolver result is possible; its constructor outcome must be established rather
  than assumed invalid or healthy. Caller filesystem providers remain outside the
  agreed owned wire. Trusted Source display filenames are output data only.
- Native tzconversion298–310 subtracts timezone deltas without checked int64
  shifts. Source371–388 checks shifts and excludes landing on NaT. A tzinfo swap
  alone cannot repair overflow/sentinel behavior or prove full storage parity.
- Source timezones338–383 distinguishes named cached zones from from_file objects
  without a trustworthy twin. Its converter100–107 sends every no-twin value to
  the tzinfo API, which911–920 has a Python datetime year bound. This is a specific
  route, not a universal year restriction on the Source wire.
- Source125–132 preserves the beginning-of-time sentinel when scaling cached
  transition units; blindly dividing that sentinel would impose a false1677
  boundary. Named cached prehistory therefore cannot be replaced by a uniformly
  Python-year-limited from_file localization.
- Source future flattening425–509 uses historical TTIs, first-before offset,
  recurrence expansion/verification through2099, and a per-value API fallback.
  The future/native-dateutil2.9 mismatch remains held. Native2.3's generic ZoneInfo
  path is not an equivalent implementation of those Source rules.

## Concrete owner repair direction

Use owned pinned Source TZif bytes and the same pinned CPython zoneinfo parser to
obtain historical transitions, before-first offset and POSIX recurrence data.
Handwrite the Source checked shift, unit/sentinel preservation and route selection;
do not call native pandas2 localization as its correctness oracle. Source cached,
fixed/UTC and generic/no-twin paths need their actual distinct supported domains
and refusals. Preserve all named aliases and the full Source string-resolution
policy; no canonical-only allowlist, ISO-only restriction or blanket year bound.

An explicit request-local clock owner must retain caller spelling, resolved key,
Source display timezone/dtype, DATA hash and actual math-provider provenance.
Source labels cannot be inferred from native provider equality. All outputs must
still pair their values with the resulting logical clock's actual UTC storage,
unit, ordering and label representation.

A candidate representation to review is internal UTC storage plus an explicit
logical Source clock, avoiding native2's named-zone conversion/boxing. For these
four kernels, elapsed arithmetic and weather matching use UTC storage; they do
not contain local-calendar decisions. This needs an explicit source inverse and
callsite review before use, not a claim of general pandas dataframe equivalence.
It would require threading the owner through quality first/last, per-role
timestamps, sparse intervals/summary, Series index rendering and STALE labels.
It must not copy caller labels onto an unrelated output index or rely on a global
timezone/label cache. Non-datetime scalar Timestamp parsing remains separate.

The previous ZoneInfo.from_file owner prototype remains unlinked diagnostic
source. No production clock wiring is approved by this intake. The next source
implementation must close these concrete conversion/formatting boundaries while
retaining the frozen Source expectations and original124/494 proofs. Component
controls then test that owner, rather than repeatedly observing unchanged runtime
defaults. Canonical Level2 admission remains held.
