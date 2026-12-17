"""Private draft installed public APAR routes; metadata gates own every entry."""

from . import metadata
from .clock import validate_kind
from .contract import resolve
from .frame import materialize
from .values import decode, fail, object_keys


def evaluate(
    selected,
    frame,
    params=None,
    *,
    apar_binding,
    profile=None,
    streaming=False,
    dsn=None,
    clock_kind="numeric",
):
    card, rule, backend = metadata.preflight(selected, profile)
    return _admitted(card, rule, backend, frame, params, apar_binding, streaming, dsn, clock_kind)


def evaluate_json(selected, request, *, profile=None, dsn=None):
    card, rule, backend = metadata.preflight(selected, profile)
    request = decode(request)
    object_keys(request, ("input", "aparBinding"), ("params", "streaming", "clock"), "")
    streaming = request.get("streaming", False)
    return _admitted(
        card,
        rule,
        backend,
        request["input"],
        request.get("params"),
        request["aparBinding"],
        streaming,
        dsn,
        request.get("clock", "numeric"),
        lexical=True,
    )


def evaluate_csv(
    selected,
    source,
    params=None,
    *,
    apar_binding,
    profile=None,
    streaming=False,
    dsn=None,
    clock_kind="utc",
):
    card, rule, backend = metadata.preflight(selected, profile)
    return _csv_admitted(
        card, rule, backend, source, params, apar_binding, streaming, dsn, clock_kind
    )


def _csv_admitted(
    card,
    rule,
    backend,
    source,
    params,
    apar_binding,
    streaming,
    dsn,
    clock_kind,
    *,
    lexical=False,
):
    if streaming is not False:
        fail("/streaming", "APAR is batch-only", "not_implemented")
    clock_kind = validate_kind(clock_kind)
    # Validate static binding before parsing or touching CSV contents.
    params = resolve(card, rule, params, apar_binding, lexical=lexical)
    from .csv_ingress import read

    frame = read(source, clock_kind=clock_kind)
    return _admitted(
        card,
        rule,
        backend,
        frame,
        params,
        apar_binding,
        streaming,
        dsn,
        clock_kind,
        lexical=True,
    )


def _admitted(
    card,
    rule,
    backend,
    frame,
    params,
    binding,
    streaming,
    dsn,
    clock_kind,
    *,
    lexical=False,
):
    if streaming is not False:
        fail("/streaming", "APAR is batch-only", "not_implemented")
    clock_kind = validate_kind(clock_kind)
    params = resolve(card, rule, params, binding, lexical=lexical)
    _, data = materialize(frame, rule, binding, clock_kind=clock_kind, lexical=lexical)
    # Lazy native backend imports occur only after every static/input/clock gate.
    from .engine import connect, install, run
    from .output import result

    with connect(backend, dsn) as connection:
        install(connection, backend)
        run(connection, backend, rule, binding, params, data)
        return result(connection, rule)
