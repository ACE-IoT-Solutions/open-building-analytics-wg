"""Independent Gregorian/owned TZif Source controls; no timezone constructors."""

from datetime import date
import hashlib
import json
from pathlib import Path
import struct

DATA = Path(
    "/tmp/oba-sensor-timezone-components-first-20261218/campaign-first/source/data-before/tzpath-0"
)
OUT = Path(__file__).with_name("_generated")


def seconds(year, month, day, hour=0, minute=0, second=0):
    return (
        (date(year, month, day) - date(1970, 1, 1)).days * 86400
        + hour * 3600
        + minute * 60
        + second
    )


def ny_binary_witness():
    body = (DATA / "America/New_York").read_bytes()
    assert (
        hashlib.sha256(body).hexdigest()
        == "e9ed07d7bee0c76a9d442d091ef1f01668fee7c4f26014c0a868b19fe6c18a95"
    )
    counts = struct.unpack(">6I", body[20:44])
    ut, st, leaps, times, types, chars = counts
    first_type = 44 + times * 4 + times
    offset, dst, abbreviation = struct.unpack(">lBB", body[first_type : first_type + 6])
    tail = body[body.rfind(b"\n", 0, len(body) - 1) + 1 : -1].decode("ascii")
    assert offset == -17762 and dst == 0
    assert tail == "EST5EDT,M3.2.0,M11.1.0"
    return dict(
        sha256=hashlib.sha256(body).hexdigest(),
        firstStandardOffsetSeconds=offset,
        firstTypeAbbreviationOffset=abbreviation,
        firstTransitionUtcSeconds=struct.unpack(">l", body[44:48])[0],
        posixTail=tail,
        headerCounts=list(counts),
        unusedCounts=dict(ut=ut, st=st, leaps=leaps, types=types, chars=chars),
    )


def main():
    witness = ny_binary_witness()
    rows = []
    for key, prefix in [("America/New_York", "named"), ("US/Eastern", "named-alias")]:
        wall = seconds(1800, 1, 1)
        rows.append(
            dict(
                id=prefix + "-LMT1800",
                sourceTimezone=key,
                unit="ns",
                ticks=[str(wall * 10**9)],
                adapter="named",
                key=key,
                expected=dict(
                    utcTicks=[str((wall + 17762) * 10**9)],
                    basis="Owned NY TZif first non-DST type LMT before first transition; full-second offset, no minute rounding",
                    callerKeyPreserved=True,
                ),
            )
        )
    for year in [1800, 2040]:
        month = 1 if year == 1800 else 7
        offset = -17762 if year == 1800 else -14400
        wall = seconds(year, month, 1)
        for method in ["named", "dateutil_file"]:
            rows.append(
                dict(
                    id=method + "-" + str(year) + "-s",
                    sourceTimezone=("dateutil/" if method == "dateutil_file" else "")
                    + "America/New_York",
                    unit="s",
                    ticks=[str(wall)],
                    adapter=method,
                    key="America/New_York",
                    sourceDisplayFilename="/usr/share/zoneinfo/America/New_York",
                    expected=dict(
                        utcTicks=[str(wall - offset)],
                        basis="LMT first type"
                        if year == 1800
                        else "Owned POSIX tail EST5EDT; July inside second-Sunday-March/first-Sunday-November daylight interval",
                    ),
                )
            )
    for unit, multiple in [("s", 1), ("ms", 1000), ("us", 10**6), ("ns", 10**9)]:
        wall = seconds(2026, 1, 1)
        rows.append(
            dict(
                id="UTC-unit-" + unit,
                sourceTimezone="UTC",
                unit=unit,
                ticks=[str(wall * multiple)],
                adapter="utc",
                expected=dict(utcTicks=[str(wall * multiple)], unit=unit),
            )
        )
    rows += [
        dict(
            id="UTC-ns-NaT-and-bounds",
            sourceTimezone="UTC",
            unit="ns",
            ticks=[str(-(1 << 63)), str(-(1 << 63) + 1), str((1 << 63) - 1)],
            adapter="utc",
            expected=dict(
                utcTicks=[str(-(1 << 63)), str(-(1 << 63) + 1), str((1 << 63) - 1)],
                isNaT=[True, False, False],
            ),
        ),
        dict(
            id="UTC-s-years1-9999",
            sourceTimezone="UTC",
            unit="s",
            ticks=[str(seconds(1, 1, 1)), str(seconds(9999, 12, 31, 23, 59, 59))],
            adapter="utc",
            expected=dict(
                utcTicks=[str(seconds(1, 1, 1)), str(seconds(9999, 12, 31, 23, 59, 59))], unit="s"
            ),
        ),
    ]
    discovery = [
        "utc",
        "Z",
        "+05:30",
        "+0530",
        "UTC+5",
        "GMT+05:30",
        "UTC-00:00",
        "dateutil/UTC0",
        "dateutil/EST5EDT,M3.2.0,M11.1.0",
    ]
    packet = dict(
        status="PRECALL_UNEXECUTED_ADAPTER_COMPONENTS_ONLY",
        sourceDataNy=witness,
        cases=rows,
        sourceGrammarDiscovery=[
            dict(
                id="grammar-" + str(n),
                sourceTimezone=name,
                unit="ns",
                ticks=[str(seconds(2026, 1, 1) * 10**9)],
                expectedAcceptance="UNVERIFIED_DISCOVERY_NOT_PASS",
            )
            for n, name in enumerate(discovery)
        ],
        existingTenSourceObservationsReusableWithoutReplay=True,
        fullStringParserClaim=False,
        detectorCalls=0,
    )
    (OUT / "adapter-controls.json").write_text(json.dumps(packet, indent=2) + "\n")
    print(
        json.dumps(
            dict(
                knownControls=len(rows),
                discovery=len(discovery),
                sha256=hashlib.sha256((OUT / "adapter-controls.json").read_bytes()).hexdigest(),
            )
        )
    )


if __name__ == "__main__":
    main()
