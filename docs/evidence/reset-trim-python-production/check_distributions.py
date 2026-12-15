"""Check built distribution license metadata and exact notices; no capability claim."""

from email.parser import BytesParser
import hashlib
import json
from pathlib import Path
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[3]
ARTIFACTS = Path("/tmp/oba-reset-trim-python-production-distributions-20261215")
PACKAGE = ROOT / "packages/python"
NOTICE_FILES = [
    "LICENSE",
    "NOTICE",
    "src/open_building_analytics/reset_trim/licenses/OPENFDD-LICENSE",
    "src/open_building_analytics/reset_trim/licenses/POSTGRESQL-COPYRIGHT",
]
EXPRESSION = "MIT AND CC-BY-4.0 AND PostgreSQL"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inspect(read, names, metadata_name, license_prefix):
    metadata = BytesParser().parsebytes(read(metadata_name))
    assert metadata["License-Expression"] == EXPRESSION
    assert sorted(metadata.get_all("License-File")) == sorted(NOTICE_FILES)
    notices = {}
    for filename in NOTICE_FILES:
        name = license_prefix + filename
        assert name in names
        data = read(name)
        assert data == (PACKAGE / filename).read_bytes()
        notices[filename] = sha(data)
    return {"licenseExpression": metadata["License-Expression"], "exactNotices": notices}


def main():
    result = {}
    for path in sorted(ARTIFACTS.iterdir()):
        if path.suffix == ".whl":
            with zipfile.ZipFile(path) as archive:
                names = archive.namelist()
                metadata = next(name for name in names if name.endswith(".dist-info/METADATA"))
                prefix = metadata.removesuffix("METADATA") + "licenses/"
                check = inspect(archive.read, names, metadata, prefix)
        elif path.name.endswith(".tar.gz"):
            with tarfile.open(path) as archive:
                names = archive.getnames()
                metadata = next(name for name in names if name.endswith("/PKG-INFO"))
                prefix = metadata.removesuffix("PKG-INFO")

                def read(name):
                    stream = archive.extractfile(name)
                    assert stream is not None
                    return stream.read()

                check = inspect(read, names, metadata, prefix)
        else:
            continue
        result[path.name] = {"sha256": sha(path.read_bytes()), **check}
    assert len(result) == 2
    output = Path(__file__).with_name("_generated") / "package-license-proof.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    print("Wheel and sdist declare PostgreSQL and retain all four exact notices.")


if __name__ == "__main__":
    main()
