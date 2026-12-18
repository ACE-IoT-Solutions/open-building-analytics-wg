# Timezone component/data closure, before further clock probes

Wire datetime ticks are naive local storage. For the already qualified NY normal
case, 1767225600000000000 local yields 1767243600000000000 UTC. Caller timezone
spelling and caller ticks are provenance; each actual seriesIndices owns the
resolved UTC ticks/dtype/unit/timezone descriptor. Do not relabel them as the same
clock or infer whole TZ-domain parity from one winter example.

The original source uses pandas 3.1.2/dateutil 4/tzdata 2025.2 with no installed pytz;
the current native target uses pandas 2.3.3/dateutil 2.9/pytz 2025.2/tzdata 2025.2.
These are dependency metadata facts, not a provider-class inference. Source
ZoneInfo may use host TZPATH before packaged tzdata; native pandas may choose
another provider. Provider objects, accepted names and data actually selected
need new metadata observations. Historical 124 did not capture those paths/classes.

First recipe: an isolated fresh process, unchanged clean env/flags, import only
pandas/NumPy/timezone dependency modules and construct the existing approved normal
NY component. Capture provider class/module/zone/key, versions, actual UTC ticks,
zoneinfo.TZPATH, TZ/PYTHONTZPATH/PYTZ_TZDATADIR, relevant binary/data hashes and
lookup-path provenance. No original/native FDD functions, host-setting changes,
clock inference, clear_cache/reset_tzpath or global library mutation. Label all
metadata NEW; do not restamp historical receipts. Keep Source/native contexts
separate. No new original detector oracle is authorized by this recipe.

Then Root reviews the frozen independent component packet before DST/alias/fixed-
offset probes. Normal and DST worksheet expectations use explicit Gregorian
arithmetic and declared 2026 NY offset transition facts. IANA aliases remain caller
spellings, not canonical-only membership. dateutil/fixed-offset strings are
explicit accepted-domain discovery: acceptance is unverified, while the displayed
offset arithmetic is conditional if the source accepts that representation.
Exact source exception class/message/provider rendering must be observed, not
invented. Discovery is not a passing conformance assertion.

Inventory both packaged TZif trees/aliases and source host lookup candidates with
hashes, preserving aliases and actual data bytes needed for a deterministic owned
resolver. Root/Rust must choose a qualified data/provider policy after observation;
never substitute the older canonical-only AIRCx helper, unrelated jiff dataset,
or assume host TZDB equals packaged 2025b. Full accepted Source string/domain and
historical/forward offset rules remain open until closed. Existing 124 only proves
its normal NY example; no wider timezone, ambiguity, nonexistent-time or POSIX/
dateutil/fixed-offset scientific parity is claimed.

The metadata observer is frozen before execution. Its only timezone constructor is
the existing NY normal case; the remaining nine controls stay unexecuted pending
Root review. The file-open ledger is snapshotted immediately after that constructor,
before any explicit candidate-data inspection. Lookup candidates alone do not prove
selected bytes. Initial source lint reported only four E402 findings for imports
after path/audit setup; explicit annotations preserve that required ordering.
