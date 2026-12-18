# Unlinked Source clock and label ownership proposal

The first adapter remains preserved. Its native dateutil 2.9 `tzfile` route is
not Source-equivalent after the last explicit transition: Source dateutil 4
uses the TZif POSIX tail. The frozen dateutil July 2040 expectation remains
−14400 seconds. No expected value, original result or scientific call changes.

`clock_owner_proposed.py` replaces that proposed arithmetic route with
`ZoneInfo.from_file(BytesIO(owned_bytes), key=trusted_key)`. A separate immutable
request-local owner retains caller spelling, Source timezone label/provider,
resource key and SHA256. Source labels are output data, not a claim that the
native math provider is dateutil, and never a filesystem read path. In particular,
the trusted Source dateutil display label remains
`tzfile('/usr/share/zoneinfo/America/New_York')`; the actual bytes come from the
closed owned DATA snapshot. Aliases have distinct keys/owners even when bytes match.

The prototype is unlinked and unexecuted. Complete TZif parsing alone does not
prove identical Source dateutil transition selection, ambiguous/nonexistent
handling, overflow or extended-unit behavior. Those remain component obligations.

## Proposed consuming boundaries

1. A closed DATA resolver authenticates the entire frozen name→resource map and
   exact bytes before first use. It admits Source names/aliases, not only AIRCx
   canonical names. It has no host TZPATH, package fallback, caller path, process
   TZ change or global cache mutation. The recorded OS `2026f` label is not an
   independently established upstream IANA release claim.
2. `carrier.index` constructs the actual index with the owner's math timezone.
   Naive local storage, timezone localization, unit and NaT remain separate;
   ticks are never silently reinterpreted as UTC. The complete signed64 storage
   range stays prospective; years 1..9999 controls do not define a narrower range.
3. A request-local collection keeps the owners alive through all kernels and
   output. `indexed.index_record` obtains ticks, unit, name and ordering from the
   actual outgoing index. It may use the Source label only when that index has
   the exact retained math timezone object. Converted UTC and other new owners
   require explicit lineage/ownership, not labels copied from the caller.
4. Timestamp evidence still formats the actual localized timestamp, preserving
   its offset. No naive-wall-clock replacement is permitted. Weather UTC and
   cookbook epoch conversion remain their distinct existing operations.

No native file is edited by this proposal. No generic exception mapping, Source
refusal mapping or source scientific outcome is extended.

## Frozen component acceptance before wiring

Reuse the original ten saved Source/native observations and immutable DATA
snapshots. Preserve the existing twelve known controls and nine discovery
requests in `adapter-controls.json` byte-for-byte. The proposed native dateutil
file route for those controls is now the file clock owner, not dateutil 2.9.
The Source actor continues to use the actual pinned Source provider. Known
expectations remain full-second LMT −17762, future tail −14400, all four storage
units, UTC NaT/int64 endpoints and extended second-resolution years.

Before calls, freeze a new observer and exact route manifest. Save actual storage,
unit, timezone/provider identity, owner labels, resource pins and raw success or
exception before comparison. Save equivalent lossless component records first:
`ZoneInfo.from_file` objects are not pickleable, so a pickle must not be the only
pre-comparison capture. Any attempted pickle failure is retained, not repaired by
inventing a different original object.

Additional transition-boundary/fold/gap, future recurring-tail and extended-unit
cases need independently frozen Source expectations or explicit discovery before
their first calls. Compare owner labels with actual Source `str(tz)` and dtype;
do not infer equality from offsets or provider names alone. Index propagation
through sort, joins, plot series and UTC conversion needs component evidence.

The nine string forms are discovery, not an accepted-name allowlist. The complete
Source `dateutil/` gettz/tzstr and UTC/fixed-offset grammar still requires source
inventory and explicit resolver design. Rejected discovery cannot license a
canonical-only resolver or shrink the reviewed Source domain. Caller filesystem
providers remain outside the agreed plain wire boundary. No candidate-equivalence
or FDD calls are authorized by this document.
