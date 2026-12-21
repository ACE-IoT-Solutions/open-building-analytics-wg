"""Refuse an incompatible database before expensive or cached qualification."""

from contextlib import contextmanager
import sys

import pytest

from packages.sql.source_transport import native
from scripts import check_sql_portability


def test_preflight_uses_the_evaluator_runtime_gate(monkeypatch, capsys):
    observations = []

    @contextmanager
    def connect(backend, dsn):
        observations.append((backend, dsn))
        yield object()
        observations.append("closed")

    monkeypatch.setattr(native, "connect", connect)
    check_sql_portability.preflight("owned-dsn")
    assert observations == [("postgres", "owned-dsn"), "closed"]
    assert "17.12 / UTF8 / C / C" in capsys.readouterr().out


def test_runtime_refusal_precedes_all_native_campaigns(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["check_sql_portability.py", "--dsn", "owned-dsn"])

    def refuse(dsn):
        raise RuntimeError("Qualification requires PostgreSQL17.12/UTF8/C/C")

    def forbidden(*args, **kwargs):
        raise AssertionError("An invalid runtime must not start either engine campaign")

    monkeypatch.setattr(check_sql_portability, "preflight", refuse)
    monkeypatch.setattr(check_sql_portability.subprocess, "run", forbidden)
    with pytest.raises(RuntimeError, match="PostgreSQL17.12/UTF8/C/C"):
        check_sql_portability.main()
