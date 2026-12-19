"""Public metadata availability errors, separate from original scientific error owners."""

PROFILE = "openfdd-vav2-pandas-16b34032-v1"
RULE = "openfdd.vav-2"
SELECTORS = (RULE, "VAV-2")
ENTRYPOINT = "packages/python/src/open_building_analytics/terminal_setback/__init__.py"
OUTPUT = "oba-vav2-source16-typed-indexed-v1"


class TerminalSetbackUnavailable(NotImplementedError):
    """The installed physical named profile has not been made available."""


def unavailable():
    return TerminalSetbackUnavailable(
        "terminal_setback named profile is unavailable in this artifact"
    )
