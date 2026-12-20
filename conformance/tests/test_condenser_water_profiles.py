"""Metadata/protocol mechanics only: no native evaluator, CLI or source oracle runs."""

import copy
import hashlib
import inspect
import json
from typing import Any
from pathlib import Path

import jsonschema
import pytest

from conformance import condenser_water as producer, profile_runner, profiles
from conformance.condenser_water_matrix import profile_cells
from conformance.condenser_water_protocol import (
    CONTRACT_SHA,
    LANGUAGES,
    MANIFEST,
    PROFILE,
    REGISTRY,
    RULES,
    SOURCE,
    capability,
    compare,
    membership,
)
from conformance.unitary_fcu import loads

METADATA_ERRORS: tuple[type[Exception], ...] = (
    ValueError,
    KeyError,
    OSError,
    jsonschema.ValidationError,
)

ROOT = Path(__file__).resolve().parents[2]
AFTER = ROOT / "docs/plans/cw3-primary-public-contract-20261217/integration-packet/after"


def body(name):
    qualification = ROOT / "docs/evidence/cw3-qualified-postimages-20261217/_generated"
    if qualification.is_dir():
        rows = loads((qualification / "ledger.json").read_bytes())["files"]
        matches = [row for row in rows if row["path"] == name]
        if matches:
            raw = (qualification / "before" / name).read_bytes()
            assert hashlib.sha256(raw).hexdigest() == matches[0]["beforeSha256"]
            return raw
    path = AFTER / name
    return (path if path.is_file() else ROOT / name).read_bytes()


def write(root, name, raw):
    target = root / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(raw)


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=True, allow_nan=False) + "\n").encode()


@pytest.fixture
def context(tmp_path):
    native = loads(body(SOURCE + "contract.json"))
    assert hashlib.sha256(body(SOURCE + "contract.json")).hexdigest() == CONTRACT_SHA
    index = loads(body(SOURCE + "authority-index.json"))
    needed = {row["path"] for row in index["files"]} | set(native["mutableQualificationFiles"])
    needed |= {
        REGISTRY,
        "spec/profile-registry.schema.json",
        "spec/profile-membership-v3.schema.json",
        "spec/profile-capability-v3.schema.json",
    }
    for module in (
        "packages/python/src/open_building_analytics/condenser_water",
        "packages/rust/crates/oba-rules/src/condenser_water",
    ):
        for name in ("contract.json", "authority-index.json"):
            needed.add(module + "/source/_generated/" + name)
    for name in needed:
        write(tmp_path, name, body(name))
    # Digest mechanics exercise the real family-owned file set. The generic corpus
    # digest is stubbed separately and labelled; no synthetic scientific pass report.
    for name in (
        "conformance/condenser_water.py",
        "conformance/condenser_water_protocol.py",
        "conformance/condenser_water_matrix.py",
        "conformance/profiles.py",
        "conformance/profile_runner.py",
        "conformance/profile_matrix.py",
        "conformance/profile-results.schema.json",
        "conformance/build_matrix.py",
        "packages/rust/crates/oba-cli/src/condenser_water.rs",
        "packages/rust/crates/oba-cli/src/main.rs",
        "Cargo.lock",
    ):
        write(tmp_path, name, (ROOT / name).read_bytes())
    return tmp_path


def qualified(root):
    native = loads((root / SOURCE / "contract.json").read_bytes())
    manifest = loads((root / MANIFEST).read_bytes())
    manifest["availability"] = "qualified"
    raw = encoded(manifest)
    assert hashlib.sha256(raw).hexdigest() == native["qualifiedMembership"]["sha256"]
    write(root, MANIFEST, raw)
    registry = loads((root / REGISTRY).read_bytes())
    registry["profiles"][PROFILE] = native["qualifiedMembership"]
    write(root, REGISTRY, encoded(registry))
    for item in native["qualifiedCards"]:
        card = loads((root / item["path"]).read_bytes())
        for language, path in {
            "python": "packages/python/src/open_building_analytics/condenser_water/__init__.py",
            "rust": "packages/rust/crates/oba-rules/src/condenser_water/mod.rs",
        }.items():
            card["implementations"][language]["profiles"][PROFILE].update(
                status="implemented", path=path, membershipManifest=native["qualifiedMembership"]
            )
        raw = encoded(card)
        assert hashlib.sha256(raw).hexdigest() == item["sha256"]
        write(root, item["path"], raw)
    return native


def card(root, rule=RULES[0]):
    return loads(
        (root / "rules/openfdd" / rule.removeprefix("openfdd.") / "card.yaml").read_bytes()
    )


def mechanics_report(root, monkeypatch, language="python") -> dict[str, Any]:
    qualified(root)
    import conformance.provenance

    monkeypatch.setattr(conformance.provenance, "corpus_digest", lambda *_: "0" * 64)
    manifest, reference = membership(root)
    return dict(
        schemaVersion="oba-profile-report-v1",
        evaluationProfile=PROFILE,
        membershipManifest=reference,
        language=language,
        corpusDigest=producer.profile_digest(root, language),
        results=[
            dict(
                ruleId=row["ruleId"],
                caseId=row["caseId"],
                level=2,
                **{"pass": True},
                differences=[],
                implementationVersion="METADATA-MECHANICS-ONLY",
                runtimeVersion="NO-NATIVE-EXECUTION",
            )
            for row in manifest["cases"]
        ],
    )


def test_unavailable_closed21_seven_own_each_six_disjoint_cells(context, monkeypatch):
    manifest, reference = membership(context)
    assert len(manifest["cases"]) == 21 and manifest["availability"] == "metadata_only"
    for rule in RULES:
        own = card(context, rule)
        cells = profile_cells(context, own, [dict(evaluationProfile=profiles.SZVAV)])
        assert (
            set(cells) == {PROFILE}
            and cells[PROFILE]["seriesSemantics"] == "source-screening-booleans"
        )
        assert set(cells[PROFILE]["languages"]) == set(LANGUAGES)
        assert all(
            row["status"] == "not implemented"
            and row["casesRequired"] == 7
            and row["casesPassed"] == 0
            for row in cells[PROFILE]["languages"].values()
        )
        with pytest.raises(ValueError):
            capability(context, own, "python", reference)
        assert all(
            v["status"] == "not_implemented" and v["path"] is None
            for v in own["implementations"].values()
        )
    monkeypatch.setattr(
        producer.subprocess, "run", lambda *_a, **_k: pytest.fail("Native command ran")
    )
    with pytest.raises(ValueError, match="metadata-only|unavailable"):
        producer.run(context, "python")
    with pytest.raises(ValueError, match="actual native public API"):
        profile_runner.run(
            context, PROFILE, "python", evaluator=lambda *_: pytest.fail("Injected evaluator ran")
        )
    assert "evaluator" not in inspect.signature(producer.run).parameters


@pytest.mark.parametrize("change", ["missing", "stale", "mirror", "card"])
def test_native_authority_or_science_card_mutation_refused(context, change):
    index = loads((context / SOURCE / "authority-index.json").read_bytes())
    path = context / index["files"][0]["path"]
    if change == "missing":
        path.unlink()
    elif change == "stale":
        path.write_bytes(path.read_bytes() + b" ")
    elif change == "mirror":
        path = (
            context
            / "packages/python/src/open_building_analytics/condenser_water/source/_generated/contract.json"
        )
        path.write_bytes(path.read_bytes() + b" ")
    else:
        path = context / "rules/openfdd/cw-apr-1/card.yaml"
        value = loads(path.read_bytes())
        value["title"] += " mutation"
        path.write_bytes(encoded(value))
    with pytest.raises(METADATA_ERRORS):
        membership(context)


@pytest.mark.parametrize("change", ["missing", "duplicate", "foreign"])
def test_closed_membership_cannot_be_retargeted(context, change):
    value = loads((context / MANIFEST).read_bytes())
    if change == "missing":
        value["cases"].pop()
    elif change == "duplicate":
        value["cases"][1] = copy.deepcopy(value["cases"][0])
    else:
        value["cases"][0]["ruleId"] = "openfdd.chw-1"
    raw = encoded(value)
    write(context, MANIFEST, raw)
    registry = loads((context / REGISTRY).read_bytes())
    registry["profiles"][PROFILE]["sha256"] = hashlib.sha256(raw).hexdigest()
    write(context, REGISTRY, encoded(registry))
    with pytest.raises(METADATA_ERRORS):
        membership(context)


def test_report_metadata_positive_disjoint_scopes_and_real_freshness(context, monkeypatch):
    report = mechanics_report(context, monkeypatch)
    assert profiles.validate_report(report, context)
    assert producer.profile_digest(context, "rust") != report["corpusDigest"] != "0" * 64
    for rule in RULES:
        own = card(context, rule)
        result = profile_cells(context, own, [report])[PROFILE]
        assert result["conformanceLevel"] == 2
        assert result["languages"]["python"]["status"] == "verified"
        assert result["languages"]["python"]["casesPassed"] == 7
        assert result["languages"]["rust"]["status"] == "unverified"
        assert all(
            result["languages"][lang]["status"] == "not implemented" for lang in LANGUAGES[2:]
        )
        assert all(v["status"] == "not_implemented" for v in own["implementations"].values())
    path = context / "conformance/condenser_water.py"
    path.write_bytes(path.read_bytes() + b"\n")
    assert not profiles.validate_report(report, context)
    assert (
        profile_cells(context, card(context), [report])[PROFILE]["languages"]["python"]["status"]
        == "stale"
    )


@pytest.mark.parametrize(
    "change",
    [
        "missing",
        "duplicate",
        "foreign",
        "wrong-level",
        "bool-level",
        "pass-with-diff",
        "foreign-profile",
        "sql",
    ],
)
def test_reports_reject_incomplete_cross_profile_or_inflated_evidence(context, monkeypatch, change):
    report = mechanics_report(context, monkeypatch)
    if change == "missing":
        report["results"].pop()
    elif change == "duplicate":
        report["results"][1] = copy.deepcopy(report["results"][0])
    elif change == "foreign":
        report["results"][0]["ruleId"] = "g36.szvav.fc02"
    elif change == "wrong-level":
        report["results"][0]["level"] = 1
    elif change == "bool-level":
        report["results"][0]["level"] = True
    elif change == "pass-with-diff":
        report["results"][0]["differences"] = ["actual differs"]
    elif change == "foreign-profile":
        report["evaluationProfile"] = "unregistered-profile"
    else:
        report["language"] = "sql"
    with pytest.raises(METADATA_ERRORS):
        profiles.validate_report(report, context)


def test_complete_comparison_exact_types_fields_order_and_signed_zero():
    good = {"a": [True, None, 1, 1.0, -0.0]}
    assert not compare(copy.deepcopy(good), good)
    for bad in (
        {"a": [1, None, 1, 1.0, -0.0]},
        {"a": [True, None, 1.0, 1.0, -0.0]},
        {"a": [True, None, 1, 1.0, 0.0]},
        {"a": [True]},
        {"a": good["a"], "extra": 1},
    ):
        assert compare(bad, good)


def test_old_schema_branches_unchanged_and_cli_preflights_before_file():
    before = loads(
        (
            ROOT
            / "docs/evidence/cw3-profile-adapters-source-20261217/_generated/before/conformance/profile-results.schema.json"
        ).read_bytes()
    )
    after = loads((ROOT / "conformance/profile-results.schema.json").read_bytes())
    assert after["allOf"][:-1] == before["allOf"]
    assert after["properties"]["cacheContext"] == {
        "type": "string",
        "pattern": "^[a-f0-9]{64}$",
    }
    assert {
        key: value for key, value in after["properties"].items() if key != "cacheContext"
    } == before["properties"]
    text = (ROOT / "packages/rust/crates/oba-cli/src/condenser_water.rs").read_text()
    assert text.index("condenser_water::preflight(id)") < text.index("fs::read(")
    assert "evaluate_raw(id, &raw)" in text and "error.envelope(id)" in text


def test_registered_validator_checks_all_literal_triples_without_native(context, monkeypatch):
    from scripts.cw_primary.validate import validate_card
    from scripts.cw_primary.profile_availability import available

    monkeypatch.setattr(producer.subprocess, "run", lambda *_a, **_k: pytest.fail("Native ran"))
    assert not available(context)
    for rule in RULES:
        path = context / "rules/openfdd" / rule.removeprefix("openfdd.") / "card.yaml"
        assert validate_card(path, context) == []
    qualified(context)
    assert available(context)
    # Mixed known card states are neither a valid unavailable default nor qualified.
    path = context / "rules/openfdd/cw-apr-1/card.yaml"
    write(context, path.relative_to(context), body("rules/openfdd/cw-apr-1/card.yaml"))
    with pytest.raises(ValueError):
        available(context)


def test_length_exceptions_are_five_exact_byte_pins_only(context):
    from scripts.check_file_length import generated_cw_metadata

    for name in ("spec/rule-card.schema.json", "spec/roles/oba-roles.json"):
        raw = (ROOT / name).read_bytes()
        for relative in (name, "packages/rust/crates/oba-rules/bundle/" + name):
            path = context / relative
            write(context, relative, raw)
            assert generated_cw_metadata(path, Path(relative))
            path.write_bytes(raw + b" ")
            assert not generated_cw_metadata(path, Path(relative))
        other = context / "spec/some-other.schema.json"
        other.write_bytes(raw)
        assert not generated_cw_metadata(other, Path("spec/some-other.schema.json"))
    relative = Path("web/public/roles.json")
    raw = body("spec/roles/oba-roles.json")
    write(context, relative, raw)
    assert generated_cw_metadata(context / relative, relative)
    (context / relative).write_bytes(raw + b" ")
    assert not generated_cw_metadata(context / relative, relative)
    unexpected = Path("packages/rust/crates/oba-rules/bundle/web/public/roles.json")
    write(context, unexpected, raw)
    assert not generated_cw_metadata(context / unexpected, unexpected)


def test_make_routes_native_only_after_qualified_metadata_and_preserves_prior_commands():
    text = (ROOT / "Makefile").read_text()
    assert "scripts/cw_primary/profile_availability.py --run" in text
    assert "conformance-cw-primary:" in text
    reports = next(line for line in text.splitlines() if line.startswith("PROFILE_REPORTS :="))
    wildcard = reports.partition("$(wildcard ")[2].split(")", 1)[0].split()
    assert {
        "conformance/profile-results/cw3-python.json",
        "conformance/profile-results/cw3-rust.json",
    } <= set(wildcard)
    prior = (
        ROOT / "docs/evidence/cw3-profile-adapters-source-20261217/_generated/before/Makefile"
    ).read_text()
    for line in prior.splitlines():
        if line.startswith("\t") and "--profile " in line:
            native, output = line.strip().rsplit(" --out ", 1)
            native = native.removeprefix("uv run ")
            assert any(
                native in current and f"--out {output}" in current for current in text.splitlines()
            )
    cap = (ROOT / "scripts/check_file_length.py").read_text()
    assert '"packages/r/inst/economizer/registry.json"' in cap
