# Source observations, not a VPACC assessment

This crop contains 240 consecutive rows from the published parallel fan-powered
fault-free simulation member. It is a different topology from the governing
pressure-independent throttling-box model. The filename is scenario metadata,
not a VPACC healthy verdict or a commissioned training baseline.

Lawrence Berkeley National Laboratory and Drexel University, LBNL FDD Data Sets,
2022, DOI [10.25984/1881324](https://doi.org/10.25984/1881324),
[CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/).
The [official metadata](https://catalog.data.gov/dataset/lbnl-fault-detection-and-diagnostics-datasets)
records the dataset licence. Preserve attribution and identify changes.

`raw.csv` retains the original header and complete selected raw rows, including
all zones and their original offset-free clock tokens. `observations.csv` and
`observations.json` select the west-zone observations and apply only stated SI
unit conversions. Primary and discharge flow remain separate. Command and position
feedback remain separate. Relative elapsed coordinates follow verified one-minute
adjacent source labels, without adding a UTC or time-zone qualification.

No occupancy, entering-air sensor, calibration, fault series or assessment summary
is inferred. System mode and fan status do not become terminal occupied truth.
These rows cannot establish a VPACC verdict or transfer validation.

`manifest.json` pins the selected member, CRC, acquired compressed range, crop and
conversions. The whole 2.19 GB archive was not downloaded or hashed; its SHA is
explicitly absent. The full inflated member is not redistributed here.

Reproduce with the exact acquired member:

```sh
uv run python scripts/curate_lbnl_fpu.py --member /path/to/PFPU_FaultFree.csv
uv run python scripts/curate_lbnl_fpu.py --member /path/to/PFPU_FaultFree.csv --check
```

The first command writes only the crop assets. `--check` is read-only. The acquisition
and member-proof receipts are retained in the C5 metadata admission evidence.
