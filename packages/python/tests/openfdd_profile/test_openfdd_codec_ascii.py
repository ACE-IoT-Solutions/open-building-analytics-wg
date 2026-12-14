"""Root-authored pre-fix ingress witnesses; Unicode digits are not PG numeric tokens."""

import pytest
from open_building_analytics.openfdd_profile._codec import (
    CodecError,
    PgNumeric,
    parse_utc_microseconds,
)


@pytest.mark.parametrize(
    "token,operation,code",
    [
        ("2026-01-01T00:00:00.١٢٣٤٥٦Z", parse_utc_microseconds, "invalid_timestamp"),
        ("١.٢", PgNumeric.from_text, "invalid_numeric_text"),
    ],
)
def test_pg_rejects_unicode_decimal_digits(token, operation, code):
    with pytest.raises(CodecError) as error:
        operation(token)
    assert error.value.code == code
