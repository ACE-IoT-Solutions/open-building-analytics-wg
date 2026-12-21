#!/usr/bin/env bash
# Uses only this invocation's oba-r-* resources; never mounts the host workspace.
set -euo pipefail
oba_root="$(cd "$(dirname "$0")/../../.." && pwd)"
oba_version="${1:-4.6.2}"
oba_receipts="${2:-/tmp/oba-r-check-$oba_version}"
oba_image="$(python3 - "$oba_root/packages/r/container/runtime-lock.json" "$oba_version" <<'PY'
import json,sys,runpy
from pathlib import Path
lock=json.load(open(sys.argv[1]))
selector=runpy.run_path(str(Path(sys.argv[1]).resolve().parents[3]/'scripts/r_runtime.py'))
print(selector['runtime_image'](lock,sys.argv[2]))
PY
)"
oba_task="oba-r-check-${oba_version//./-}-$$"
oba_context="$(mktemp -d /tmp/oba-r-context.XXXXXX)"
oba_container=""
cleanup() {
  if [[ -n "$oba_container" ]]; then podman rm --force "$oba_container" >/dev/null; fi
  rm -rf "$oba_context"
}
trap cleanup EXIT
mkdir -p "$oba_receipts"
oba_receipts="$(cd "$oba_receipts" && pwd -P)"
python3 - "$oba_root" "$oba_context" <<'PY'
from pathlib import Path
import runpy,shutil,sys
root,context=map(Path,sys.argv[1:])
for name in ['packages/r','rules','spec','classifiers']:
    shutil.copytree(root/name,context/name)
(context/'conformance').mkdir()
for name in ['provenance.py','results.schema.json','aircx.py','economizer.py','vpacc.py','reset_trim.py']:
    if (root/'conformance'/name).is_file():
        shutil.copy2(root/'conformance'/name,context/'conformance'/name)
for name in ['vpacc-rich-hand-contracts','vpacc-rich-supplement']:
    source=root/'docs/evidence'/name/'_generated'
    if source.is_dir():
        shutil.copytree(source,context/'docs/evidence'/name/'_generated')
runpy.run_path(str(root/'conformance/schedule_runtime.py'))['copy_context'](root,context)
digest=runpy.run_path(str(root/'conformance/provenance.py'))['corpus_digest']
if digest(root,'r') != digest(context,'r'):
    raise RuntimeError('Isolated R context omits or changes conformance inputs')
PY
podman build --layers --cpu-period=100000 --cpu-quota=200000 --memory=3g \
  --build-arg "R_IMAGE=$oba_image" -t "localhost/$oba_task" \
  -f "$oba_root/packages/r/container/Containerfile" "$oba_root/packages/r/container" \
  > "$oba_receipts/image-build.log" 2>&1
oba_container="$oba_task"
podman create --name "$oba_container" --cpus=2 --memory=3g --pids-limit=256 \
  --network=none "localhost/$oba_task" sleep infinity >/dev/null
podman start "$oba_container" >/dev/null
podman cp "$oba_context/." "$oba_container:/oba/"
podman exec "$oba_container" Rscript /oba/packages/r/tools/sync-cards.R /oba > "$oba_receipts/source-manifest.log" 2>&1
podman exec "$oba_container" Rscript -e   'stopifnot(as.character(getRversion()) == commandArgs(TRUE)[1]); cat(R.version.string, "\n")'   "$oba_version" > "$oba_receipts/runtime.log" 2>&1
podman exec "$oba_container" Rscript -e   'x <- installed.packages(); write.csv(x[c("data.table", "jsonlite", "digest", "testthat", "roxygen2", "lintr", "styler", "knitr"), c("Package", "Version")], row.names=FALSE)'   > "$oba_receipts/dependencies.csv" 2>&1

podman exec "$oba_container" Rscript -e \
  'testthat::test_local("/oba/packages/r"); x <- lintr::lint_package("/oba/packages/r"); print(x); stopifnot(!length(x))' \
  > "$oba_receipts/tests-lint.log" 2>&1
podman exec "$oba_container" R CMD INSTALL /oba/packages/r > "$oba_receipts/install.log" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/tools/check-utilities.R /oba > "$oba_receipts/utilities.log" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/tools/check-installed-provenance.R /oba > "$oba_receipts/provenance-negative.log" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/tools/sync-cards.R /oba --check > "$oba_receipts/card-drift.log" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/conformance/run.R \
  --root /oba --out /oba/r.json --diagnostics-out /oba/source-actuals.json \
  > "$oba_receipts/conformance.log" 2>&1
# The runner captures source-family public bodies from the same full replay.
# The older generic DataFrame exporter cannot dispatch the admitted batch APIs.
podman cp "$oba_container:/oba/source-actuals.json" "$oba_receipts/source-actuals.json"
podman cp "$oba_container:/oba/packages/r/inst/source-manifest.json" "$oba_receipts/source-manifest.json"
podman exec --workdir /oba "$oba_container" R CMD build packages/r > "$oba_receipts/build.log" 2>&1
podman exec --workdir /oba "$oba_container" R CMD check --no-manual --no-vignettes \
  openbuildinganalytics_0.1.0.tar.gz > "$oba_receipts/check.log" 2>&1
podman cp "$oba_container:/oba/r.json" "$oba_receipts/results.json"
podman cp "$oba_container:/oba/openbuildinganalytics.Rcheck/00check.log" "$oba_receipts/00check.log"
grep -q '^Status: OK$' "$oba_receipts/check.log"
cat "$oba_receipts/conformance.log"
printf 'R %s: clean package check; receipts: %s\n' "$oba_version" "$oba_receipts"
