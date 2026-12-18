"""Data-only twelve-rule installed layout; no driver or detector imports."""

SCHEDULE = ("sched-1", "sched-247", "sched-motor-offhrs", "short-cycle")
FIXED = ("reset-1", "trim-1", *("econ-" + str(i) for i in range(1, 7)))
IDS = tuple("openfdd." + slug for slug in SCHEDULE + FIXED)
PATHS = {
    "openfdd." + slug: "packages/sql/" + family + "/rules/" + slug + ".sql"
    for family, slugs in (
        ("schedule_runtime", SCHEDULE),
        ("reset_trim", FIXED[:2]),
        ("economizer", FIXED[2:]),
    )
    for slug in slugs
}
PHASES = ("default", "private-positive", "production")
DISTRIBUTION = "oba-native-source-sql"
NAMESPACE = "oba_source_sql"

NOTES = "Native retrospective SQL with source-profile semantics; production conformance evidence is reported separately."
