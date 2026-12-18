"""Selected-first installed payload/dependency/card gate, without checkout or DB fallback."""

import hashlib
from importlib import metadata as distributions
import json
from pathlib import Path
import sys
from typing import Any, NoReturn, cast

from packaging.version import Version

from ..source_layout import IDS as ARTIFACT_IDS

BASE = Path(__file__).parents[1]
PATHS = {
    **{
        "openfdd." + rule: "packages/sql/reset_trim/rules/" + rule + ".sql"
        for rule in ("reset-1", "trim-1")
    },
    **{
        "openfdd.econ-" + str(i): "packages/sql/economizer/rules/econ-" + str(i) + ".sql"
        for i in range(1, 7)
    },
}


class Refusal(ValueError):
    def __init__(self, code, path):
        self.code, self.path = code, path
        super().__init__(code)


def _invalid() -> NoReturn:
    raise Refusal("invalid_configuration", "/card")


def _read(path):
    try:
        return json.loads(path.read_bytes())
    except (OSError, ValueError) as error:
        raise Refusal("invalid_configuration", "/card") from error


def verify():
    from ..source_artifact import verify as verify_artifact

    try:
        return verify_artifact(BASE)
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise Refusal("invalid_configuration", "/card") from error


def _dependencies():
    if sys.version_info[:2] != (3, 13):
        _invalid()
    try:
        if Version(distributions.version("duckdb")) != Version("2.0.1"):
            _invalid()
        driver = Version(distributions.version("psycopg"))
        binary = Version(distributions.version("psycopg-binary"))
        if not Version("3.3") <= driver < Version("4") or binary != driver:
            _invalid()
    except Refusal:
        raise
    except (distributions.PackageNotFoundError, ValueError) as error:
        raise Refusal("invalid_configuration", "/card") from error


def preflight(selected, backend):
    if type(selected) is not str or selected not in PATHS:
        raise Refusal("unknown_rule", "/ruleId")
    if type(backend) is not str or backend not in ("postgres", "duckdb"):
        raise Refusal("invalid_configuration", "/backend")
    manifest = verify()
    _dependencies()
    card_path = BASE / "cards" / (selected + ".json")
    pins = _read(BASE / "_card_pins.json")
    if (
        type(pins) is not dict
        or set(pins) != set(ARTIFACT_IDS)
        or hashlib.sha256(card_path.read_bytes()).hexdigest() != pins[selected]
    ):
        _invalid()
    card = _read(card_path)
    if type(card) is not dict or card.get("id") != selected or card.get("family") != "openfdd":
        _invalid()
    implementations = card.get("implementations")
    sql = implementations.get("sql") if type(implementations) is dict else None
    if type(sql) is not dict:
        _invalid()
    sql = cast(dict[str, Any], sql)
    if manifest["phase"] == "default":
        if sql.get("status") != "not_implemented" or sql.get("path") is not None:
            _invalid()
        raise Refusal("not_implemented", "/ruleId")
    if (
        sql.get("status") != "implemented"
        or sql.get("path") != PATHS[selected]
        or sql.get("expressible") is not True
        or sql.get("reason") is not None
    ):
        _invalid()
    return selected
