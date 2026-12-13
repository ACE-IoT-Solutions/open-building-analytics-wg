"""Validate source references and pinned bytes; optionally check network retrievals."""

import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import urllib.request

import yaml

ROOT = Path(__file__).resolve().parents[1]


def online(source: dict) -> list[str]:
    if source.get("status") == "original":
        return []
    try:
        request = urllib.request.Request(
            source["url"],
            headers={"User-Agent": "Mozilla/5.0", "Accept": "text/turtle, application/json, */*"},
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            content = response.read()
        if source.get("pinKind") == "document-bytes":
            actual = hashlib.sha256(content).hexdigest()
            if actual != source.get("sha256"):
                return [f"{source['id']}: document hash changed"]
    except Exception as exc:
        return [f"{source['id']}: {exc}"]
    return []


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true")
    args = parser.parse_args()
    sources = json.loads((ROOT / "spec/sources.json").read_text())["sources"]
    online_records = list(sources)
    ids = [s["id"] for s in sources]
    errors = []
    if len(ids) != len(set(ids)):
        errors.append("Duplicate source ids")
    for source in sources:
        pin = source.get("pinnedFile")
        if pin:
            path = ROOT / pin
            if not path.is_file():
                errors.append(f"{source['id']}: missing pinned file {pin}")
            elif hashlib.sha256(path.read_bytes()).hexdigest() != source.get("sha256"):
                errors.append(f"{source['id']}: pinned hash mismatch")
    for path in (ROOT / "rules").glob("**/card.yaml"):
        card = yaml.safe_load(path.read_text())
        for source in card.get("sources", []):
            if source["id"] not in ids:
                errors.append(f"{path.relative_to(ROOT)}: unknown source {source['id']}")
    lock = json.loads((ROOT / "spec/upstream/openfdd.lock.json").read_text())
    for source_path, entry in lock["files"].items():
        if "vendoredPath" in entry:
            path = ROOT / entry["vendoredPath"]
            if (
                not path.is_file()
                or hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]
            ):
                errors.append(f"Vendored upstream mismatch: {source_path}")
    # License and ontology witnesses are imports too; validate their exact local bytes.
    manifests = [ROOT / "licenses/manifest.json", ROOT / "spec/ontologies/lock.json"]
    manifests.extend(ROOT / source["manifest"] for source in sources if source.get("manifest"))
    for manifest in dict.fromkeys(manifests):
        if not manifest.is_file():
            errors.append(f"Missing source manifest: {manifest.relative_to(ROOT)}")
            continue
        for entry in json.loads(manifest.read_text())["files"]:
            path = ROOT / entry["path"]
            # Some manifests pin read-only remote reference files rather than vendoring them.
            if path.exists() or manifest.parent.name in {"licenses", "ontologies"}:
                if (
                    not path.is_file()
                    or hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]
                ):
                    errors.append(f"Pinned import hash mismatch: {entry['path']}")
            if entry.get("npmPackage"):
                npm_lock = json.loads((ROOT / "web/package-lock.json").read_text())["packages"]
                locked = npm_lock.get("node_modules/" + entry["npmPackage"], {}).get("version")
                if locked != entry["npmVersion"]:
                    errors.append(f"Stale npm notice version: {entry['npmPackage']}")
                source_files = entry.get("sourceFiles", [])
                if entry.get("installedFile"):
                    source_files = source_files + [
                        {"path": entry["installedFile"], "sha256": entry["sha256"]}
                    ]
                for source_file in source_files:
                    installed = ROOT / source_file["path"]
                    if (
                        installed.exists()
                        and hashlib.sha256(installed.read_bytes()).hexdigest()
                        != source_file["sha256"]
                    ):
                        errors.append(f"Installed notice/font bytes changed: {source_file['path']}")
            if entry.get("localOnly"):
                continue
            online_records.append(
                {
                    "id": entry["path"],
                    "url": entry["url"],
                    "sha256": entry.get("sourceSha256", entry["sha256"]),
                    "pinKind": "document-bytes",
                }
            )
    rust_manifest = ROOT / "licenses/generated/rust/manifest.json"
    if rust_manifest.is_file():
        import tomllib

        cargo_lock = tomllib.loads((ROOT / "Cargo.lock").read_text())
        checksums = {
            (package["name"], package["version"]): package.get("checksum")
            for package in cargo_lock["package"]
        }
        for crate in json.loads(rust_manifest.read_text())["crates"]:
            if checksums.get((crate["name"], crate["version"])) != crate["crateSha256"]:
                errors.append(f"Stale crate licence version/checksum: {crate['name']}")
            for entry in crate["files"]:
                path = ROOT / entry["path"]
                if (
                    not path.is_file()
                    or hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]
                ):
                    errors.append(f"Retained crate notice hash mismatch: {entry['path']}")
    if args.online:
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            for result in pool.map(online, online_records):
                errors.extend(result)
    for error in errors:
        print(error)
    if errors:
        raise SystemExit(1)
    print(
        f"Checked {len(sources)} source records" + (" and online retrievals" if args.online else "")
    )


if __name__ == "__main__":
    main()
