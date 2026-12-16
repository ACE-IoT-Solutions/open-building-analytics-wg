"""Keep generated-literal length scope separate from authored schemas/prose and aliases."""

from pathlib import Path

import pytest

from scripts.check_file_length import generated_szvav_public_literal


@pytest.mark.parametrize(
    "name",
    [
        "web/public/vectors/g36.szvav.fc02/native/example/request.json",
        "web/public/vectors/g36.szvav.fc15/native/example/expected.json",
        "web/public/vectors/g36.szvav.fc02/native/example/authority.json",
        "web/public/vectors/g36.szvav.fc15/native/index.json",
    ],
)
def test_exact_generated_destinations(name):
    assert generated_szvav_public_literal(Path(name))


@pytest.mark.parametrize(
    "name",
    [
        "web/public/vectors/g36.szvav.fc01/native/example/request.json",
        "web/public/vectors/g36.szvav.fc2/native/example/request.json",
        "web/public/vectors/g36.szvav.fc002/native/example/request.json",
        "web/public/vectors/g36.fcu.fc02/native/example/request.json",
        "web/public/vectors/g36.szvav.fc02/native/example/schema.json",
        "web/public/vectors/g36.szvav.fc02/native/example/README.md",
        "web/public/vectors/g36.szvav.fc02/native/example/deeper/request.json",
        "web/public/vectors/g36.szvav.fc02/native/example/index.json",
        "rules/g36.szvav/fc02/native-vectors/example/request.json",
    ],
)
def test_authored_or_noncanonical_destinations_remain_checked(name):
    assert not generated_szvav_public_literal(Path(name))
