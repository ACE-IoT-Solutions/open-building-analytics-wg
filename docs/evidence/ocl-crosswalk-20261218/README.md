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
not changed. Production build and browser evidence are recorded separately once
run from committed source.
