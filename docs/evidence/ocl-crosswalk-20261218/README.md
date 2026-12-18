# Open Control Library physical-idea cross-links

C9 requires matching external fault codes, while preserving differences between
families. The crosswalk now links all fifteen G36 multi-zone AHU concepts to
Open Control Library AHU-0001 through AHU-0015. Existing APAR/G36 groupings remain;
two new entries cover inactive cooling- and heating-coil temperature changes.
The portal displays each external code, its pinned card link, the G36 card used
for comparison and the reviewed differences.

The source is commit `48bc61c112ee0a5dce28d7001727e3bc7f875735` of
[Open Control Library](https://github.com/jscott3201/open-control-library/tree/48bc61c112ee0a5dce28d7001727e3bc7f875735).
Its registry contains 137 faults and two reference routines. The registry,
README and selected MIT licence are retained byte-exact with Git blob IDs and
SHA-256 hashes. Thirty additional card/graph witnesses were fetched at that
same commit and checked against the registry's sizes and hashes. They remain
in `/tmp/oba-ocl-crosswalk-source-20261218`; their hashes are recorded here.
Some upstream cards explicitly transcribe guideline prose, so those card bodies
are not committed here. Original comparisons and source links provide the
teaching content. Upstream code was inspected without importing or executing it.

The associations describe related physical questions. They establish neither
equivalent outputs nor OBA implementation or review status. The upstream engine's
`verified` field is deliberately excluded from resolved references. For example,
the fan-speed threshold, mixing-envelope allowances, state-transition counting,
outdoor-fraction target and coil measurement paths differ. The authored
`rules/ocl-crosswalk.yaml` records the specific differences for each comparison.
The resolver requires a matching registry hash, unique fault codes and a reviewed
association with a card present in that idea; routine identifiers cannot pass as
fault references.

The source is dual licensed MIT or Apache-2.0; these registry copies use MIT and
retain Justin Scott's copyright and licence. This is source review and a local
cross-link, not coordinated upstream work. External maintainer outreach remains
pending. Remaining families, uncatalogued original methods and full C9 acceptance
remain open. No native evaluator, golden vector, card or scientific policy changed.

Local source checks pass: 19 focused crosswalk tests, all 237 portal unit tests,
Python lint/format/types, portal lint/format/types, file length, links and source
notices. The preservation receipt confirms all 33 previous idea rows and their
card/external-variant memberships remain intact. Two older notes were clarified
to account for the new cross-links. The initial relative-link check failed on
the verbatim upstream README's upstream-relative links; the same bytes are now
retained as `README.md.txt`, with their local path recorded. The validator was
not changed. Production build and browser evidence below was captured from
committed source.

The subsequent production build from clean source `7e5a3870` passed. One browser
case visited all fifteen G36 pages and checked each code, pinned URL, named
comparison card and limits; a separate mounted-base case passed. Independent
saved-data checks match all 942 declared machine assets between public and dist,
all 121 source-card hashes and the unchanged WASM package. The scientific matrix
keeps its original evidence-snapshot commit; the actual UI source commit is
recorded separately. No new native/WASM vector or timing campaign was run.

Initial static JavaScript is 164,242 gzip bytes; entry plus all worker static
graphs is 226,830, below 300 KiB. The unchanged WASM is 1,142,980 bytes at gzip
level 9, below 2 MiB. The older 1,152,904 figure was level 6; its previous blanket
level-9 description is corrected in the budget record. The first sizing script
failed on a `dist/pkg` path assumption; its successor discovers the actual
hash-named dist asset. That bookkeeping failure and the original script remain.

The independent `/root/schedule_reports_current` source review authenticated all
33 source witnesses and the fifteen associations, read the graph wiring against
the OBA cards, and found no blocking issue after explicit comparison-card
attribution was added. It made no engine, browser or test calls.

The closed complete proof is
`/tmp/oba-ocl-crosswalk-portable-20261218/ocl-crosswalk-proof.tar.gz`, SHA-256
`93ed5532541be0a3a1db2c33e86d304493d1de834af02e38502dd1b6ea478cc3`.
All 14,165 regular payloads (80,173,240 expanded bytes), modes, safe unique names,
sizes and hashes were reread. The archive is 8,780,001 bytes. It includes the used
dist, exact new source, raw upstream witnesses, first failures, checks and browser
receipts. The source epoch is sealed; small review/build/size receipts are copied
here. Full C9 acceptance remains open.
