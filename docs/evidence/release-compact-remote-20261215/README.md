# Actual compact remote release verification

Ordinary release workflow [49650090663](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49650090663)
succeeded on clean main `107be0afc41571680fbd84aa822f9587c34712e6` with publication disabled.
All five publication/preflight jobs were skipped. No registry or publisher setting changed.

Independent download verification matched the GitHub SHA256
`872326a6fd3f196cf637643ad38855896f39a3907aabc0fc2eacb0c8d4e41174`.
The 145,964,126-byte archive is 73.4% smaller than the preceding full archive.
Its 57,087 paths exactly equal the previous selection minus the seven approved compiler-cache
exclusions. All 76 proof/log files, seven root receipts, 23 release files and checksum manifest
remain present. The standalone verifier passed all 23 files. All 13,206 prior source pins
remain intact; 46,367 copied source members match byte for byte.

Cross-run package bytes need not match: the R archive records a new packaging timestamp,
and Axon generated libraries/pods and runtime receipts were rebuilt. Current receipts match
current payloads. The independent comparison records these differences explicitly.

The complete verification program, reports, raw GitHub metadata and protected ZIP members
are retained losslessly under `_generated`, indexed by decoded hashes in
`_generated/lossless-locations.json`; archive paths are relative to this evidence directory.
The complete ZIP remains external at
`/tmp/oba-release-compact-remote-proof-20261215/release-compact-remote.zip`.
The earlier full release and first download failure remain in
[their separate receipt](../release-remote-dryrun-20261215/README.md).

This verifies the ordinary release feature at its 110-card, 88-native source state.
Later VPACC and RESET/TRIM admission remains separate. Reservations, publisher configuration,
r-universe registration and actual publication remain pending.
