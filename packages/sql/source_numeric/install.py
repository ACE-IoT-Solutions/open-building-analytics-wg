"""Install authenticated native numeric resources; no catalog or request-dependent SQL."""

from pathlib import Path

BASE = Path(__file__).parent


def resource(connection, path):
    connection.script(path.read_text(encoding="utf-8"))


def install(connection):
    if connection.backend == "postgres":
        names = (
            "postgres-parts.sql",
            "postgres-underflow.sql",
            "postgres-overflow.sql",
            "postgres-operations.sql",
        )
        for name in names:
            resource(connection, BASE / "ieee" / name)
        resource(connection, BASE / "postgres-interface.sql")
    elif connection.backend == "duckdb":
        resource(connection, BASE / "ieee" / "duckdb.sql")
        for name in (
            "duckdb-decimal-parts.sql",
            "duckdb-numeric-divide.sql",
            "duckdb-interface.sql",
        ):
            resource(connection, BASE / name)
    else:
        raise ValueError("Unknown authenticated numeric backend")
