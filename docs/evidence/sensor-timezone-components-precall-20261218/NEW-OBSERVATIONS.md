# New NY provider/data observations

Both approved metadata-only processes completed on the existing NY winter
constructor, with UTC tick1767243600000000000. The Source pandas 3.1.2 process
actually used zoneinfo.ZoneInfo; the native pandas 2.3.3 process used
pytz.tzfile.America/New_York. This provider difference is observed, not inferred
from installed dependency names. It does not retroactively pin historical124.

The constructor-phase open ledger records Source reading
/usr/share/zoneinfo/America/New_York, resolving at observation to the OS path
/private/var/db/timezone/tz/2026f.1.0/zoneinfo/America/New_York. Native opened its
immutable pytz2025.2 package resource. Both candidate files contain identical
3552 bytes (SHA256 e9ed07d7bee0c76a9d442d091ef1f01668fee7c4f26014c0a868b19fe6c18a95).
The two packaged tzdata2025.2 NY files contain different1744-byte representations
(SHA256 d7f2206b3a45989fc9ad63d558922532fa7352280d5f87176bf1db79cb1d1fa9).
This is not a claim that the whole host tree equals either package or that
providers interpret future transitions, ambiguous times or aliases identically.

Candidate-data inspection happened after the constructor-phase audit snapshot.
The host candidate hash is an after-constructor read, not a fabricated pre-run
host-file pin. The immutable dependency manifests were fully checked before and
after:3668 Source files and4174 native files, with410/413 actual imported members
matching those inventories. All imported module file hashes were rechecked.
The clean environments contain only the explicit whitelist; no ambient secrets,
process timezone changes or timezone-cache resets were used.

Full metadata/module/data inventories remain external at
/tmp/oba-sensor-timezone-metadata-first-20261218/{source,native}/actual-first/metadata.json,
with exact hashes in the bounded receipt. Each packaged TZif tree has598 entries.
The copied US/Eastern candidate is a data inventory, not an executed alias probe.
DST, alias, fixed-offset/dateutil discovery and broader accepted-provider domain
remain pending Root's owned-data policy review. No FDD calls occurred.
