"""Distinct SI SQL execution; unit arithmetic remains in PostgreSQL."""

from .output import aggregate
from .errors import UtilitySIError


def run_prepared(connection, resources, prepared):
    rule = prepared["rule"]
    bill = "utility_interval" if rule == "UTIL-INTERVAL" else "utility_monthly"
    tables = {
        "history": ("utility_si_history", 3),
        "utility_interval": ("utility_si_interval", 2),
        "utility_monthly": ("utility_si_monthly", 2),
    }
    with connection.transaction():
        with connection.cursor() as cursor:
            cursor.execute("SET LOCAL TIME ZONE 'UTC'")
            cursor.execute(
                "SELECT current_setting('server_version_num')::int, current_setting('server_encoding'), datcollate, datctype, current_setting('TimeZone') FROM pg_database WHERE datname=current_database()"
            )
            runtime = cursor.fetchone()
            if runtime != (170012, "UTF8", "C", "C", "UTC"):
                raise UtilitySIError(
                    "invalid_configuration",
                    "/runtime",
                    "Utility SI profile requires PostgreSQL17.12 UTF8/C/C/UTC",
                )
            # Ordered SI threshold conversion is a SQL scalar stage BEFORE the kernel.
            threshold = prepared["thresholdSI"]
            if rule == "UTIL-INTERVAL":
                cursor.execute(
                    "SELECT CAST(%s AS DOUBLE PRECISION) / 3600000.0::DOUBLE PRECISION",
                    (threshold,),
                )
                threshold = cursor.fetchone()[0]
            cursor.execute(resources["resources.sql"])
            cursor.execute(resources["fold/eligible-history.sql"])
            for name in ("history", bill):
                table, count = tables[name]
                statement = "INSERT INTO " + table + " VALUES (" + ",".join(["%s"] * count) + ")"
                for row in prepared["relations"][name]:
                    cursor.execute(statement, row)
            cursor.execute(resources["rules/" + rule.lower() + ".sql"], {"threshold": threshold})
            columns = tuple((c.name, c.type_code) for c in cursor.description)
            rows = cursor.fetchall()
            cursor.execute("DROP VIEW utility_si_bas_intervals")
            for name, _ in tables.values():
                cursor.execute("DROP TABLE " + name)
            return aggregate(prepared, columns, rows)
