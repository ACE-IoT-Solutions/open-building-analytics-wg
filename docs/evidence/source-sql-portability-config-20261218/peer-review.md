# Bounded independent source review — CLEAR

Read only the requested live source diff and three metadata argv tests. No helper imports,
tests, CLI/API/native/scientific calls or Root writes by this reviewer.

The parser factory moves the unchanged argument declarations into argument_parser(), which
is called exactly once at main entry. Only two argument ASTs change: source projection now
has OBA_SOURCE_SQL_PROJECTION as its string default with existing type=Path, and digest now
has OBA_SOURCE_SQL_PROJECTION_SHA256 as its default. Existing source-Python and other family
environment defaults stay unchanged. Argparse converts a string default through type=Path;
explicit command-line flags win over defaults. Environment is read when the parser is
created, not at module import.

Normalized AST comparison confirms every other parser statement and the entire main body
from parse_args onward is unchanged. In particular mutually exclusive --list/--describe,
early metadata return without --out, normal missing-output error, selected/availability
and installed gates retain order. The three source-read tests cover missing environment,
projection Path conversion including spaces, and explicit overrides. Their passing count
is Parent evidence only, not an independent test execution claim.

This lets the maintained portability checker inherit the exact projection configuration for
both actual ordinary subprocesses without extra scientific replay or custom producer.
No query/runtime/native payload change. The changed pinned harness control still requires
a new clean committed projection/artifact epoch; accepted703 artifacts remain dated intact.
