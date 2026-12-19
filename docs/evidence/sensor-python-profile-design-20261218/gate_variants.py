"""Physical mutations of an explicitly disposable installed-package clone only."""

from contextlib import contextmanager
import json
from pathlib import Path


def encoded(value):
    return (json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode()


@contextmanager
def mutation(package: Path, proposal: Path, rule: str, variant: str):
    card = package / "data/openfdd" / rule.removeprefix("openfdd.") / "card.yaml"
    owner = package / "sensor_sweeps"
    backups = []
    aliases = []
    moved = []

    def change(path, body):
        backups.append((path, path.read_bytes(), path.stat().st_mode))
        if body is None:
            path.unlink()
        else:
            path.write_bytes(body)

    def alias(path):
        backup = path.with_name(path.name + ".owned-metadata-alias-target")
        assert not backup.exists() and not backup.is_symlink()
        path.rename(backup)
        path.symlink_to(backup.name, target_is_directory=backup.is_dir())
        aliases.append((path, backup))

    try:
        if variant == "unregistered-default":
            yield
            return
        if variant.startswith("data-owner-"):
            directory = package / "data"
            if variant == "data-owner-samebyte-alias":
                alias(directory)
            else:
                backup = directory.with_name(directory.name + ".owned-metadata-owner-backup")
                assert not backup.exists()
                directory.rename(backup)
                moved.append((directory, backup))
                if variant == "data-owner-not-directory":
                    directory.write_bytes(b"not a card directory")
                elif variant != "data-owner-missing":
                    raise AssertionError(variant)
            yield
            return
        body = json.loads(card.read_bytes())
        profiles = body["implementations"]["python"]["profiles"]
        selected = next(iter(profiles))
        child = profiles[selected]
        descriptor = json.loads((owner / "_source/profile-contracts.json").read_bytes())[
            "profiles"
        ][rule]
        if variant == "baseline-NIM":
            source = (
                proposal / "postimages/rules/openfdd" / rule.removeprefix("openfdd.") / "card.yaml"
            )
            change(card, source.read_bytes())
        elif variant in {"active-wrong-caller-profile", "unknown-selector"}:
            pass
        elif variant == "card-file-missing":
            change(card, None)
        elif variant == "card-file-samebyte-alias":
            alias(card)
        elif variant.startswith("registration-"):
            path = owner / "_source/registration.json"
            policy = json.loads((owner / "_source/profile-contracts.json").read_bytes())[
                "registrationPolicy"
            ]
            if variant == "registration-samebyte-alias":
                alias(path)
            elif variant == "registration-missing":
                change(path, None)
            elif variant == "registration-nonobject":
                change(path, b"[]")
            elif variant == "registration-tampered":
                change(path, path.read_bytes() + b"UNREVIEWED")
            elif variant == "registration-partial":
                change(
                    path,
                    encoded({"schemaVersion": "oba-sensor-registration-v1", "ruleIds": [rule]}),
                )
            elif variant in {
                "registration-empty-with-active",
                "registration-and-activation-empty-with-cards",
            }:
                data = (
                    json.dumps(policy["unregistered"], sort_keys=True, separators=(",", ":")) + "\n"
                ).encode()
                change(path, data)
                if variant == "registration-and-activation-empty-with-cards":
                    change(owner / "_source/admission.json", b"{}\n")
            else:
                raise AssertionError(variant)
        elif variant.startswith("card-"):
            raw = card.read_bytes()
            values = {
                "card-invalid-json": b"{",
                "card-invalid-utf8": b"\xff",
                "card-nonobject": b"[]",
                "card-duplicate-member": b'{"id":'
                + json.dumps(rule).encode()
                + b","
                + raw.lstrip()[1:],
            }
            if variant in values:
                change(card, values[variant])
            else:
                if variant == "card-lone-surrogate":
                    body["title"] = "\ud800"
                elif variant == "card-revision-missing":
                    body.pop("revision")
                elif variant == "card-revision-kind":
                    body["revision"] = True
                else:
                    raise AssertionError(variant)
                change(card, encoded(body))
        elif variant in {
            "implementations-nonobject",
            "python-nonobject",
            "profiles-nonobject",
            "child-nonobject",
        }:
            if variant == "implementations-nonobject":
                body["implementations"] = []
            if variant == "python-nonobject":
                body["implementations"]["python"] = []
            if variant == "profiles-nonobject":
                body["implementations"]["python"]["profiles"] = []
            if variant == "child-nonobject":
                profiles[selected] = []
            change(card, encoded(body))
        elif variant.startswith("child-"):
            changes = {
                "child-status-array": ("status", []),
                "child-status-unknown": ("status", "unknown"),
                "child-path-wrong": ("path", "other.py"),
                "child-profile-wrong": ("profileId", "other"),
                "child-authority-wrong": ("authorityId", "other"),
                "child-output-contract-wrong": ("outputContractId", "other"),
                "child-level-lowered": ("conformanceLevel", 1),
                "child-series-semantics-wrong": ("seriesSemantics", "canonical-state"),
                "child-extra-field": ("unreviewed", True),
            }
            if variant in changes:
                key, value = changes[variant]
                child[key] = value
            elif variant == "child-membership-path-wrong":
                child["membershipManifest"]["path"] = "other.json"
            elif variant == "child-membership-hash-wrong":
                child["membershipManifest"]["sha256"] = "0" * 64
            else:
                raise AssertionError(variant)
            change(card, encoded(body))
        elif variant in {
            "python-extra-profile",
            "global-python-promoted",
            "global-rust-promoted",
            "foreign-notes-changed",
            "protected-science-changed",
        }:
            if variant == "python-extra-profile":
                profiles["other"] = {}
            if variant == "global-python-promoted":
                body["implementations"]["python"]["status"] = "implemented"
            if variant == "global-rust-promoted":
                body["implementations"]["rust"]["status"] = "implemented"
            if variant == "foreign-notes-changed":
                body["implementations"]["sql"]["notes"] = "unreviewed"
            if variant == "protected-science-changed":
                body["math"]["latex"] += " unreviewed"
            change(card, encoded(body))
        else:
            authority = owner / "bundle" / descriptor["authorityIndex"]["path"]
            authority_body = json.loads(authority.read_bytes())
            membership = owner / "bundle" / descriptor["membershipManifest"]["path"]
            member = json.loads(membership.read_bytes())["cases"][0]
            targets = {
                "contracts": owner / "_source/profile-contracts.json",
                "activation": owner / "_source/admission.json",
                "native-index": owner / "_source/native-source-index.json",
                "native-source": owner / "parameters.py",
                "authority-index": authority,
                "authority-witness": owner / "bundle" / authority_body["files"][0]["path"],
                "authority-directory": owner / "bundle/spec/sensor-sweeps/v1/authority",
                "member-request": owner / "bundle" / member["request"]["path"],
                "member-expected": owner / "bundle" / member["expected"]["path"],
                "output-contract": owner / "bundle" / descriptor["outputSchema"]["path"],
            }
            prefix = next(
                (
                    key
                    for key in sorted(targets, key=len, reverse=True)
                    if variant.startswith(key + "-")
                ),
                None,
            )
            assert prefix, variant
            target = targets[prefix]
            action = variant[len(prefix) + 1 :]
            if action == "samebyte-alias":
                alias(target)
            elif action == "missing":
                change(target, None)
            elif action == "malformed":
                change(target, b"{")
            elif action == "nonobject":
                change(target, b"[]")
            elif action == "tampered":
                change(target, target.read_bytes() + b"\nUNREVIEWED")
            else:
                raise AssertionError(variant)
        yield
    finally:
        for path, backup in reversed(moved):
            if path.exists():
                assert path.is_file() and not path.is_symlink()
                path.unlink()
            backup.rename(path)
        for path, backup in reversed(aliases):
            assert path.is_symlink()
            path.unlink()
            backup.rename(path)
        for path, body, mode in reversed(backups):
            assert not path.is_symlink()
            path.write_bytes(body)
            path.chmod(mode)
