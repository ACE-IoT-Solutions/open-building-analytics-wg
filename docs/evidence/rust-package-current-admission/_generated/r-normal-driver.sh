#!/usr/bin/env bash
set -euo pipefail
oba_root=/tmp/oba-rust-package-20261214
oba_receipts=/tmp/oba-rust-package-evidence-20261214/r-normal
oba_context=$(mktemp -d /tmp/oba-f7-r-context.XXXXXX)
oba_task=oba-f7-r-normal-$$
cleanup() { podman rm --force "$oba_task" >/dev/null 2>&1 || true; rm -rf "$oba_context"; }
trap cleanup EXIT
mkdir -p "$oba_receipts"
python3 - "$oba_root" "$oba_context" <<'PY'
from pathlib import Path
import shutil,sys
root,context=map(Path,sys.argv[1:])
for name in ['packages/r','rules','spec','classifiers']:
    shutil.copytree(root/name,context/name)
(context/'conformance').mkdir()
for name in ['provenance.py','results.schema.json']:
    shutil.copy2(root/'conformance'/name,context/'conformance'/name)
PY
oba_image=$(python3 - "$oba_root/packages/r/container/runtime-lock.json" <<'PY'
import json,sys
print(json.load(open(sys.argv[1]))['current']['image'])
PY
)
podman build --layers --cpu-period=100000 --cpu-quota=200000 --memory=3g --build-arg "R_IMAGE=$oba_image" -t "localhost/$oba_task" -f "$oba_root/packages/r/container/Containerfile" "$oba_root/packages/r/container" > "$oba_receipts/image-build.log" 2>&1
podman create --name "$oba_task" --cpus=2 --memory=3g --pids-limit=256 --network=none "localhost/$oba_task" sleep infinity >/dev/null
podman start "$oba_task" >/dev/null
podman cp "$oba_context/." "$oba_task:/oba/"
podman exec "$oba_task" Rscript /oba/packages/r/tools/sync-cards.R /oba > "$oba_receipts/sync.log" 2>&1
podman exec "$oba_task" Rscript -e 'stopifnot(as.character(getRversion()) == "4.6.2"); cat(R.version.string, "\n")' > "$oba_receipts/runtime.log" 2>&1
podman exec "$oba_task" R CMD INSTALL /oba/packages/r > "$oba_receipts/install.log" 2>&1
podman exec "$oba_task" Rscript /oba/packages/r/tools/sync-cards.R /oba --check > "$oba_receipts/drift.log" 2>&1
podman exec "$oba_task" Rscript /oba/packages/r/conformance/run.R --root /oba --out /oba/r.json > "$oba_receipts/conformance.log" 2>&1
podman cp "$oba_task:/oba/r.json" "$oba_root/conformance/results/r.json"
podman cp "$oba_task:/oba/packages/r/inst/source-manifest.json" "$oba_receipts/source-manifest.json"
cat "$oba_receipts/conformance.log"
