# Sensor runtime import preflight: parent review

The isolated native-runtime prototype imports the exact retained Source substrate:
NumPy 2.5.5, pandas 3.1.2 and python-dateutil 4.0.0 on CPython 3.13.14/macOS ARM64.
The source assessment found no requirement to keep pandas 2.3.3; the package
allows pandas >= 2.2. Qualifying the actual substrate avoids replacing pandas
calendar, duration and boxing behavior merely to bridge dependency versions.
This is preparation for qualification, not adoption of a new shared dependency.

The first metadata preflight stopped before library imports because macOS exposed
an additional startup environment key. A separately frozen environment-only
diagnostic identified `__CF_USER_TEXT_ENCODING`; it retained the name, byte length
and hash without printing the value. The corrected observer permits only that
optional exact value plus the original bounded LC_CTYPE policy. Original source,
failure and diagnostic remain retained. The explicit launch environment is unchanged.

The one corrected import preflight exited 0. Module origins are in the owned
dependency directory; both timezone paths point to the 604-file owned TZif snapshot.
NumPy error settings and pandas options match the frozen source facts. Reading two
deprecated pandas options emitted two captured `Pandas4Warning` messages. No SDK
or upstream evaluator was imported among 574 import events; the complete audit
has 1,368 events. No explicit clock constructor or detector was called.

The independent parent reviewer reread all 4,246 dependency files, all 604 timezone
files and five complete installed site trees, including their sizes, hashes and
modes. All match the original construction ledgers. The 11 original plan inputs
also remain unchanged. It checked the exact command, environment, observer source,
terminal exits, saved module origins and audit. The retained reviewer performs
saved-data and physical-byte checks only.

Small literal results and source are retained in `_generated/retention.json`.
The complete physical runtime, ledgers and audit remain in the external directories
recorded there. This receipt is not a portable runtime distribution, authenticated
wheel-download claim, full OS attestation or cross-platform qualification.

Shared `pyproject.toml`, lock files, production packages and canonical cards remain
unchanged. The proposed 678 scientific/control calls have not run. Owned timezone
cache behavior, public/native sensor qualification, current ordinary 97-rule and
named-profile refreshes, and canonical admission retain their separate gates.

A read-only matrix rebuild still accepts all seven ordinary and eight named-profile
reports under the unchanged production dependencies. Its 121 scientific rule cells
match the existing matrix exactly; only `buildCommit` differs. This is evidence
that the documentation/prototype work did not invalidate those production reports,
not evidence for running the production packages with the prototype dependencies.
