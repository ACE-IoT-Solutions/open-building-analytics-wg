# Bind installed artifact phase to canonical source-card identity

The standalone SQL artifact verifier checked installed card images and consistent
phase labels, but did not bind that phase to the projection's canonical source
card digest. A locally rebuilt private fixture could therefore carry consistent
production labels while still describing pre-admission canonical source cards.
The ordinary production preparer already requires actual canonical admission
and a fresh reviewed source projection; this is a standalone attribution repair,
not evidence of an ordinary production bypass.

The verifier now requires each selected ID's exact canonical and witness paths,
the closed three-phase image map, matching independent before/post digests and
the correct canonical source digest for its phase. Default/private builds require
the unavailable canonical preimage; production requires the admitted postimage.
It preserves the existing twelve-member, source-payload and nested-card checks.
No producer, query, numeric code, original vector or expected value changed.

The author froze nine metadata scenarios before testing. The corrected suite
passes 23 controls; the unchanged earlier verifier passes 17 and fails the six
new gap controls with the same complete fixtures. Four initial synthetic-fixture
setup errors are retained in the external source-only packet, followed by the
corrected run. Root authenticated all 77 frozen packet members, checked the two
exact preimages and reviewed/applied only the verifier and metadata test. Root's
actual 23-test run, Ruff lint/format and explicit Python 3.13 type checks pass.

The source-only packet remains at
`/tmp/oba-source-sql-twelve-phase-attribution-repair-20261218`, with the parent
application receipt under `/tmp/oba-source-sql-phase-repair-parent-20261218`.
The previously accepted e4 artifact manufacture/install evidence is preserved
for that earlier source epoch. A new frozen manufacture/install/boundary epoch
is required for this changed verifier. No installed call, native SQL evaluation,
source oracle, canonical admission or production report was performed here.
