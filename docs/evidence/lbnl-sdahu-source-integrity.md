# LBNL single-duct AHU illustration audit

The publicly downloadable single-duct AHU archive has an unresolved scenario-identity issue.
Its outdoor-temperature bias files labelled −4°C and +4°C are byte-identical. They cannot be
treated as independently verified examples of those two injected severities. This observation
does not invalidate the independently hand-derived FC02/FC03 conformance vectors.

The [publisher's dataset page](https://faultdetection.lbl.gov/dataset/simulated-sd-ahu/) describes
EnergyPlus/Modelica simulation. It is not measured field data. The
[inventory PDF](https://fdddata.lbl.gov/data/Simulated_LBNL_FDD_Data_Sets_SDAHU/LBNL_FDD_Data_Sets_SDAHU.pdf)
lists separate outdoor-temperature sensor bias scenarios in its file inventory. Both documents
were inspected on 2026-12-14 UTC. The PDF is 530296 bytes with SHA256
`fd439082e4f7c33bec6d440999730fd97b5c0222284e29f71290415b0ca8790b`.

## Observed bytes

Archive URL:
[LBNL_FDD_Data_Sets_SDAHU.zip](https://fdddata.lbl.gov/data/Simulated_LBNL_FDD_Data_Sets_SDAHU/LBNL_FDD_Data_Sets_SDAHU.zip).
The response advertises 607666899 bytes, Last-Modified 2022-10-05T18:25:19Z and ETag
`"243842d3-5ea4db2f0cf80"`. These HTTP identifiers are retrieval evidence, not a whole-archive
cryptographic hash. HTTP byte ranges retrieved its central directory and three complete members;
Python zipfile decompression verified member CRCs. Full annual files remain outside the repository.

| Member under LBNL_FDD_Dataset_SDAHU/ | Uncompressed bytes | SHA256 |
|---|---:|---|
| AHU_annual.csv | 140571390 | 13a61e5b3e62dcf214b387dc57632073a8044c794eb8102d90d074aa80702d8b |
| oa_bias_-4_annual.csv | 143313007 | 07302cf907b48c495609c2db44c5e82cbb62290d1b4d9c05f8012fc00a5388e8 |
| oa_bias_4_annual.csv | 143313007 | 07302cf907b48c495609c2db44c5e82cbb62290d1b4d9c05f8012fc00a5388e8 |

The central directory also assigns the same size and CRC32 `d4980649` to the ±2°C files.
Those two members were not downloaded in full, so their SHA256 identity is not claimed.

Both downloaded scenario files and the baseline have 525540 rows with identical timestamp strings,
from 2018-01-01 01:00:00 through 2018-12-31 23:59:00. For the file labelled +4°C, OA_TEMP minus
baseline OA_TEMP ranges from −0.333055 to +0.198030 in the documented Fahrenheit units; its median
is zero. This is not evidence of the documented constant +4°C (+7.2°F) sensor bias. No corrective
offset was invented or applied. Whether the scenario was imposed elsewhere in the simulation
cannot be established from these files alone.

## Consequence for this project

Keep the LBNL illustration requirement open until a suitable, independently checked scenario is
available. Do not relabel these files as successful injected-fault illustrations, derive expected
G36 verdicts from their filenames, or substitute synthetic data under the LBNL label. Timestamp
strings also lack a UTC offset, and SYS_CTL occupancy is not automatically the latest actual mode
change across every served zone group. A later illustration needs explicit time and role binding.

This audit is scoped to these retrieved archive bytes. No maintainer contact was made and no
claim is made about every LBNL dataset or a newer corrected publication.
