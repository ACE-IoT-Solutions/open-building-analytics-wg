# Curated LBNL AHU command/position illustration candidate

This bundle contains an attributed **simulation** illustration from the published
single-duct AHU data, not a detector benchmark or conformance oracle. On the source
clock, 2018-07-05 06:01–10:00 contains 240 consecutive one-minute observations.
The documented supply-fan status is 1; cooling command is 100%; recorded valve
position is fixed at 25%. The supply temperature is 72.18–83.87°F while its target
is 55.184°F. The paired source baseline on exactly the same timestamp strings
tracks about 55°F, with modulating valve position. See exact bounds in the manifest.

The complete stuck-25% annual member was downloaded, ZIP-CRC checked and SHA256
pinned. Its valve position is exactly 0.25 on all 525540 rows, independently supporting
its published scenario label. This is distinct evidence; it does not rehabilitate
the byte-identical ±4°C outdoor-bias files. The baseline is separately pinned.

`*-raw-source-slice.csv` preserves the original header and complete literal rows.
`*-plot-observations.csv` selects teaching channels, adds an elapsed-source-clock
axis, converts F→C with (F−32)×5/9 and command/position fractions→percent with 100×x.
No source values, missing cells, sampling intervals or labels are repaired. This
window was chosen after inspection for a visible pattern, not as a blind test.

The source timestamps have no offset. Chicago location does not determine their
UTC/DST convention. Keep the source strings or the relative axis; do not create a
`timestamp_utc` column. The command is CHWC_VLV_DM, feedback is CHWC_VLV, and proof
is SF_SPD_DM according to the inventory. Do not use fan command as status.

This can illustrate FC13's named temperature/controller operands and why command
and actual motion differ. It cannot yet supply a complete FC13 assessment: heating
command and a qualified MaxRA-P endpoint are absent, so current damper values do
not independently establish diagnostic state 4. The schematic omits heating while
the prose mentions it; that omission does not establish absent equipment. SYS_CTL
is occupancy, not every served group's latest mode-change timestamp. No inferred
mode history, hardcoded state, commissioning override or UTC offset is supplied.
There is no expected.json, fault label computed from the rule, or native evaluation.

Attribution: Lawrence Berkeley National Laboratory / Pacific Northwest National
Laboratory, LBNL FDD Data Sets, DOI 10.25984/1881324, CC BY 4.0. The inventory also
prints DOI 10.25984/1881321; that discrepancy is preserved. The manifest links the
publisher, inventory, archive and federal license record and identifies all crop
and unit-conversion changes. Full annual files and the PDF remain outside this
small curated bundle. At the initial source handoff, no project source or normative corpus was changed.
The packaged portal illustration retains those four byte-pinned CSV assets. Reproduce them
with `scripts/curate_lbnl_sdahu.py` from complete SHA256-matched members;
`scripts/check_lbnl_illustration.py` verifies their bytes, source clocks and conversions.
