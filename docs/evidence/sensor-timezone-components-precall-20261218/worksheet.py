"""Independent Gregorian wall-clock/offset worksheet, no TZ resolver/FDD calls."""

from datetime import date
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).with_name("_generated")


def ticks(year, month, day, hour=0, minute=0):
    days = (date(year, month, day) - date(1970, 1, 1)).days
    return str((days * 86400 + hour * 3600 + minute * 60) * 10**9)


rows = []


def normal(identifier, zone, ymd, offset, source_acceptance="known-IANA-data"):
    wall = ticks(*ymd)
    rows.append(
        dict(
            id=identifier,
            index=dict(kind="datetime", unit="ns", timezone=zone, ticks=[wall]),
            expectedSemantic=dict(
                acceptanceAuthority=source_acceptance,
                offsetSeconds=offset,
                utcTicksIfAccepted=[str(int(wall) - offset * 10**9)],
                callerTimezoneSpelling=zone,
            ),
            providerClassNameOrDtypeAsserted=False,
            scientificResultAsserted=False,
        )
    )


normal("UTC-normal", "UTC", (2026, 1, 1), 0)
normal("NY-winter-existing124", "America/New_York", (2026, 1, 1), -18000)
normal("NY-summer", "America/New_York", (2026, 7, 1), -14400)
normal("US-Eastern-alias", "US/Eastern", (2026, 1, 1), -18000)
normal("Etc-UTC-alias", "Etc/UTC", (2026, 1, 1), 0)
normal("Etc-GMT-plus5-sign", "Etc/GMT+5", (2026, 1, 1), -18000)
normal(
    "dateutil-NY-discovery",
    "dateutil/America/New_York",
    (2026, 1, 1),
    -18000,
    "source-domain-discovery; acceptance unverified",
)
normal(
    "fixedoffset-plus0530-discovery",
    "UTC+05:30",
    (2026, 1, 1),
    19800,
    "source-domain-discovery; acceptance unverified",
)
wall = ticks(2026, 11, 1, 1, 30)
rows.append(
    dict(
        id="NY-fall-ambiguous",
        index=dict(kind="datetime", unit="ns", timezone="America/New_York", ticks=[wall]),
        expectedSemantic=dict(
            classification="ambiguous-refusal",
            utcAlternatives=[str(int(wall) + 14400 * 10**9), str(int(wall) + 18000 * 10**9)],
            basis="2026 first Sunday November repeated01:00 hour; default ambiguous=raise, no chosen fold",
        ),
        exceptionClassOrMessageAsserted=False,
        scientificResultAsserted=False,
    )
)
rows.append(
    dict(
        id="NY-spring-nonexistent",
        index=dict(
            kind="datetime",
            unit="ns",
            timezone="America/New_York",
            ticks=[ticks(2026, 3, 8, 2, 30)],
        ),
        expectedSemantic=dict(
            classification="nonexistent-refusal",
            basis="2026 second Sunday March skipped02:00 hour; default nonexistent=raise, no shift",
        ),
        exceptionClassOrMessageAsserted=False,
        scientificResultAsserted=False,
    )
)
(OUT / "controls.json").write_text(
    json.dumps(
        dict(
            status="PREDECLARED_UNEXECUTED_COMPONENT_ONLY",
            scope="Naive local storage→actual UTC and provider metadata only; no FDD expected",
            cases=rows,
        ),
        indent=2,
    )
    + "\n"
)
print(
    json.dumps(
        dict(
            controls=len(rows),
            sha256=hashlib.sha256((OUT / "controls.json").read_bytes()).hexdigest(),
        )
    )
)
