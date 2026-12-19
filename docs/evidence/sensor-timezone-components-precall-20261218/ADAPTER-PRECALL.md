# Unlinked owned adapter component checkpoint

adapter_proposed.py contains four small transport primitives only: named ZoneInfo
from owned BytesIO with its exact alias key; dateutil tzfile from owned BytesIO
with an explicit Source display filename; exact-second fixed offset; UTC. It
has never been imported/executed or connected to a native detector or public
string resolver. A filename passed to tzfile is a display label, never a runtime
read path. Actual owned-resource provenance remains a separate record.

This is not a complete timezone-string parser. The full Source named/data/UTC/
dateutil grammar remains required. Caller aliases remain distinct; host fallback,
TZPATH/cache mutation and caller filesystem providers are not introduced.
Native dateutil2.9 tzfile's historical/future behavior is explicitly unqualified;
a matching filename alone cannot establish clock parity with Source dateutil4.
If component evidence exposes a difference, preserve it and review an owned
Source-compatible resolver rather than weakening the clock or expected values.

The separate adapter-controls.json freezes twelve known component expectations
and nine explicitly unverified Source-grammar discovery requests. It includes
NY/US-Eastern full-second LMT in1800, NY/dateutil future July2040, every storage
unit, NaT/signed64 ns bounds, and UTC years1/9999 in seconds. Gregorian arithmetic
is independent. The owned NY TZif first standard offset(-17762), transition/header
facts and literal POSIX tail EST5EDT,M3.2.0,M11.1.0 are pinned as data witnesses;
July2040 lies inside that daylight rule interval. No timezone constructor,
pandas/candidate/original detector or new FDD oracle generated these expectations.

The previously saved10 Source observations can be reused for their unchanged
inputs; no request for replaying them or the124 science cases is made. New
Source constructors and proposed adapter observations require Root's review of
this source/worksheet/actual data pins and an exclusive frozen actor/output.
Every original index object or exception must be saved before comparison, with
actual provider/dtype/unit/ticks/NaT and separate display-label/data provenance.
Discovery refusal/difference is evidence, never automatic passing conformance.

The independent duration substrate worksheet belongs to the Rust peer. Its
active80 controls e60306baded4e69068a17b2b9dcb484beb051655407e0543e6aa5643bb1ec26f
are separate from these timezone controls. Primary call-site audit a7afe044
retains three vector total_seconds uses and the intentionally different cookbook
epoch and runner weather-age operations. Neither adapter primitive nor any
blanket time-helper substitution is wired by this checkpoint.
