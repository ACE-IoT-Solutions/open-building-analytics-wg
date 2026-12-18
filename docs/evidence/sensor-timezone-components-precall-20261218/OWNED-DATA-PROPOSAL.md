# Deterministic source clock DATA and provider proposal

The normative target is the observed Source pandas3.1.2 clock behavior, using
CPython3.13.14 ZoneInfo and an owned snapshot of the actual Source lookup DATA.
It is not the native pandas2.3.3 default pytz provider, a canonical-only zone list,
a different jiff/tzdata release, or an unpinned host fallback. No adapter or
resolver is wired by this proposal.

The approved10 Source and10 native component observations completed separately
at /tmp/oba-sensor-timezone-components-first-20261218/campaign-first. Every known
clock expectation passes; dateutil/America/New_York and UTC+05:30 are accepted at
the predeclared offsets, explicitly discovery scope. Raw index pickles and full
success/exception/provider/dtype/ticks records precede comparisons. The initial
NY-only metadata observations remain separate with their post-host-hash label.

Before and after each phase, the actual four lookup roots, tzdata/pytz/dateutil
package trees and /etc/localtime were snapshotted and hashed. All stayed exact;
all3668/4174 immutable dependency members and known provider files stayed exact.
Additional observer stdlib modules (argparse/gettext/_colorize/traceback) are
labeled after-only in the import addendum; the actor itself was frozen before.
No missing pre-pin is reconstructed. No Source/native FDD function was imported.

The owned source DATA candidate is Source/data-before/tzpath-0:604 files,599 TZif
names, no directory aliases. Original spelling and every alias/name are retained;
identical file hashes do not collapse caller identities. The extra posixrules
name is present in the Source root while both packaged598-name trees omit it.
Five non-TZif witnesses are +VERSION, iso3166.tab, leapseconds, tzdata.zi and zone.tab.
The literal +VERSION says2026f and tzdata.zi says2026f-rearguard; these are recorded
file claims/OS labels, not an independently established upstream IANA release.
The bytes and lookup provenance, rather than a label alone, define this candidate.

A future package can store TZif bytes by content hash with a closed exact name→
object mapping and preserved metadata witnesses. Each caller alias remains its
own key even when the object is shared. Lookup must refuse missing/tampered/alias
resources, never consult the host or another package. Filesystem provider paths
are not a caller extension point. This must be labeled as the owned wire boundary,
not a claim to support arbitrary user-supplied datetime.tzinfo subclasses/files.
None/naive, UTC and accepted fixed-offset forms remain explicit distinct cases.

For named keys, native Python may construct standard-library ZoneInfo.from_file
from the owned bytes with the exact caller key, then supply that object to pandas;
this is a proposal pending component proof, not an implicit TZPATH/cache reset or
dependency upgrade. Rust needs an owned parser/resolver preserving full-second
historical offsets, TZif64 transitions and POSIX future rules, with exact accepted
aliases. The same DATA cannot by itself prove different providers agree.

The10 observations expose provider differences even where UTC ticks agree:
Source dateutil uses dateutil.tz._tzfile, native uses dateutil.tz.tz; Source DST
refusals are ValueError, native uses pytz-specific exceptions. Full texts remain
saved. The source-rendered dateutil index timezone/dtype includes the selected
file label; an owned adapter must not silently substitute another label or claim
that an owned file was read from the old host path. Root must resolve this output
identity/provenance contract before wiring or wider named-profile admission.

Remaining component obligations include historical LMT seconds, future POSIX
rules, extended storage units/limits/NaT, accepted UTC/offset string grammar and
named/dateutil aliases. They require separately frozen Source expectations or
explicit discovery recipes before calls. Existing124 establishes only its actual
clock cases, including one normal NY winter example, not this entire domain.
No scientific outcome beyond124, canonical state or streaming claim follows.
