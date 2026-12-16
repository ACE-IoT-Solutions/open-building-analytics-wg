# Portable first-six source-screening evidence

This archive restores access to original evidence named by the first-six cards'
`oracle-basis.json` records. Their original logical paths are archive member paths.
No expected values, rule implementations, review states or capabilities changed.
These are educational reference screening rules, not commissioned controls.

The [archive](_generated/original-checkpoint.tar.gz) contains the original 988
evidence files, sixteen original manifest parts, their frozen checkpoint, and
51 upstream source files with their original manifest. The upstream MIT license
is included. Authored project prose retains its existing CC BY 4.0 terms.

The checkpoint identity `155fc32` abbreviates its SHA-256, rather than a Git commit.
Its full digest is
`155fc32c66637a625668bb60d652813a1a2b1312240c9ddc2eb4f61ba12099db`.
All evidence bytes were checked against its original manifest chain before packing.
All 51 source files were also independently compared with Git blobs at upstream
commit `16b34032255f76fc4ff527c094c1b63f6f7085bd`; every member matched.
The [comparison receipt](_generated/source-commit-comparison.json) records that check.

Run the [verifier](verify.py) from any directory with Python. It checks archive
membership, duplicates, every member's size/hash, the original checkpoint and its
manifest chain without extracting or executing members:

```sh
python3 docs/evidence/source-screening-portable-custody-20261216/verify.py
```

The generated [index](_generated/archive-index.json) records the archive checksum
and all 1,057 members. Original reproduction scripts retain their historical local
paths unchanged. Their presence establishes custody; this work did not execute a
new detector replay or establish additional conformance or source-review coverage.
