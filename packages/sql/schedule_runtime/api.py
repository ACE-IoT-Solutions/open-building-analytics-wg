"""Batch-only installed source-profile API, without foreign detector imports."""

from . import metadata
from .admission import Admission, SOURCES
from .codec import decode
from .errors import PROFILE, Refusal


def evaluate_json(selected, request, *, profile, dsn=None, streaming=False):
    try:
        source, backend = metadata.preflight(selected, profile)
        if streaming is not False:
            raise Refusal(
                source, "batch_only", "/ruleId", "Schedule/runtime is retrospective batch-only."
            )
        decoded = decode(request)
        if (
            type(decoded) is dict
            and type(decoded.get("profile")) is str
            and decoded["profile"] == PROFILE
            and type(decoded.get("ruleId")) is str
            and decoded["ruleId"] in SOURCES
            and decoded["ruleId"] != source
        ):
            raise Refusal(
                source, "invalid_configuration", "/ruleId", "Selected rule and request disagree."
            )
        data = Admission(decoded).admit()
        from .transport import validate

        validate(data)
        from . import engine, output

        with engine.connect(backend, dsn) as connection:
            engine.install(connection, backend)
            rows, summary = engine.run(connection, backend, data)
        return output.body(data, rows, summary)
    except Refusal as error:
        return error.envelope()
