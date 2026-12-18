# Exact Source-wheel origin and payload projection

The four reviewed wheels were acquired once from their exact official registry
URLs into an ordinary external proof directory. All declared lengths and SHA256
digests matched:17,142,587 bytes total. The frozen pre-GET plan pins every raw
official release response. No wheel was installed, extracted to an import site
or executed; shared caches, environments and lockfiles were not changed.

| Distribution | Exact wheel tag | SHA256 |
| --- | --- | --- |
| NumPy2.5.5 | cp313-cp313-macosx_14_0_arm64 | e0cf407a83118faf0463ade48a4533982f1737c7c58aac29e08855f7d9ad2977 |
| pandas3.1.2 | cp313-cp313-macosx_11_0_arm64 | 7993f966066ad8d33e0011bc13937205e1a679fde3dae97a2f46c712dffce375 |
| python-dateutil4.0.0 | py3-none-any | a5e246f79eb80475e691bf93862cead98decd8a498cf53ba0516fcdc0f50dc1c |
| tzdata2025.2 | py2.py3-none-any | 1a403fada01ff9221ca8044d701868fa132215d84beb92242d9acd2147f667a8 |

Exact artifact URLs, sizes, tags, unyanked status and core-metadata digests are
preserved in the generated findings and download plan. The official sources are
the exact [NumPy release metadata](https://pypi.org/pypi/numpy/2.5.5/json),
[pandas release metadata](https://pypi.org/pypi/pandas/3.1.2/json),
[dateutil release metadata](https://pypi.org/pypi/python-dateutil/4.0.0/json) and
[tzdata release metadata](https://pypi.org/pypi/tzdata/2025.2/json).

## Complete comparison, explicit differences

All3,140 ZIP files have safe unique paths; no aliases/symlinks or case-fold
collisions were accepted. Every wheel RECORD row was checked against actual
member bytes/length, with only the standard unhashed RECORD self-row. ZIP CRCs
were checked while reading. No member content was executed.

All3,085 package/runtime members and51 wheel-provided metadata members are
byte-exact to the qualified retained Source payload. This includes modules,
native extensions, required data, type files, METADATA, WHEEL, entry points and
licenses. There are no unexpected byte or membership differences.

The four raw RECORD files differ. Their common rows have identical values;
installed rows add exactly eight INSTALLER/REQUESTED members and two generated
NumPy console scripts. INSTALLER is `uv`; REQUESTED is empty. No direct_url.json
exists in these four installed distributions. The NumPy f2py/numpy-config scripts
match their declared entry points and original installed RECORD hashes; their
original environment-specific shebangs are recorded. They are installation
artifacts, not detector payload. No other membership exclusions were applied.

Permissions are deliberately reported separately:74 differences, fully listed.
Nine ZIP metadata files have0664 versus0644 in both the original provider and
retained copy. Sixty-five files have0755 in the ZIP and original provider but0644
in the retained copy. All74 original-provider bytes equal the qualified bytes.
These are observed permission triples, not a whole-tree mode-equivalence claim
or an inferred installer implementation. No chmod occurred.

Post-custody checks confirm all3,148 qualified distribution files retain their
exact bytes/modes and all four downloaded artifacts retain their exact hashes.
The raw before/after RECORDs and full membermaps remain external; bounded diffs,
receipts, sources and maps are versioned here. Original proof epochs are intact.

## Reproducible path and remaining qualification

The earlier Source-runtime proposal authenticated installed RECORD bytes but had
not established compressed wheel identities. This later acquisition resolves
that artifact gap for these four exact files/platforms without rewriting the
dated proposal. Retained uv cache metadata also contains the registry wheel
digests, and installed METADATA hashes match official core-metadata hashes.
The cache reader's first trailing-framing assumption failed before network GETs;
its source/error is preserved. The corrected reader records trailing byte hashes
without claiming to interpret the entire uv cache format.

The next reviewed environment can install these exact hash-pinned wheels in an
isolated site, with the retained native15 dependency closure and owned TZDATA
context declared explicitly. New INSTALLER/REQUESTED/RECORD/shebang bytes must be
captured as that installation's artifacts. Shared adoption still requires the
current Root97/3405 plus Python profiles441, relevant package/type tests and
honest provenance/report refresh after any dependency-lock change. macOS ARM64
and these pure-Python wheels do not establish other platform wheels. Broader
clock/cache/label and huge-integer ownership requirements remain separate.

External evidence: `/tmp/oba-sensor-source-runtime-wheel-acquisition-first-20261218`
and `/tmp/oba-sensor-source-runtime-adoption-provenance-first-20261218`.
The17MB wheel files and raw registry bodies remain external; no raw wheel blob is
added to Git. No currentRoot97 execution or dependency adoption is claimed.
