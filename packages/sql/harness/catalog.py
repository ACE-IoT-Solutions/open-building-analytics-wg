"""Catalog listing transport shared by the ordinary SQL runner."""

import json


def cards(root):
    result = [json.loads(path.read_text()) for path in sorted((root / "rules").rglob("card.yaml"))]
    if len({card["id"] for card in result}) != len(result):
        raise ValueError("Duplicate catalog card id")
    return result


def describe(root, rule_id):
    for card in cards(root):
        if card["id"] == rule_id:
            return card
    raise KeyError("Unknown rule: " + rule_id)


def runtime_version(engine, dsn, duckdb_version):
    if engine == "postgres":
        import psycopg

        with psycopg.connect(dsn) as database:
            version = database.info.server_version
            return f"PostgreSQL {version // 10000}.{version % 10000}"
    return f"DuckDB {duckdb_version}"
