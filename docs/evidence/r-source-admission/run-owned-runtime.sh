#!/usr/bin/env bash
set -euo pipefail
oba_container="$1"
oba_receipts="$2"
oba_source=/tmp/oba-openfdd-r-public-overlay-20261214
mkdir -p "$oba_receipts"
podman exec "$oba_container" rm -rf /oba/packages/r /oba/rules /oba/spec /oba/classifiers
podman exec "$oba_container" mkdir -p /oba/packages/r /oba/conformance
podman cp "$oba_source/packages/r/." "$oba_container:/oba/packages/r/"
podman cp "$oba_source/rules" "$oba_container:/oba/rules"
podman cp "$oba_source/spec" "$oba_container:/oba/spec"
podman cp "$oba_source/classifiers" "$oba_container:/oba/classifiers"
podman cp "$oba_source/conformance/provenance.py" "$oba_container:/oba/conformance/provenance.py"
podman cp "$oba_source/conformance/results.schema.json" "$oba_container:/oba/conformance/results.schema.json"
podman exec "$oba_container" Rscript -e 'cat(R.version.string,"\n");x<-installed.packages();write.csv(x[c("data.table","jsonlite","digest","testthat","lintr","styler"),c("Package","Version")],row.names=FALSE)' > "$oba_receipts/runtime.log" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/tools/sync-cards.R /oba > "$oba_receipts/metadata.log" 2>&1
podman exec "$oba_container" R CMD INSTALL /oba/packages/r > "$oba_receipts/install.log" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/conformance/run.R --root /oba --out /oba/r-public.json > "$oba_receipts/public-conformance.log" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/tools/dump-results.R /oba /oba/r-public-capture.json > "$oba_receipts/public-capture.log" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/tools/check-source-public.R /oba > "$oba_receipts/public-cli.log" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/conformance/openfdd-primitives.R /oba --installed > "$oba_receipts/primitives.log" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/conformance/openfdd-diagnostics.R /oba --installed > "$oba_receipts/hand-diagnostics.log" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/conformance/openfdd-negative.R /oba > "$oba_receipts/source-negative.log" 2>&1
podman exec "$oba_container" Rscript -e 'testthat::test_local("/oba/packages/r");x<-lintr::lint_package("/oba/packages/r");print(x);stopifnot(!length(x))' > "$oba_receipts/tests-lint.log" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/tools/check-utilities.R /oba > "$oba_receipts/utilities.log" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/tools/check-installed-provenance.R /oba > "$oba_receipts/provenance.log" 2>&1
podman exec --workdir /oba "$oba_container" R CMD build packages/r > "$oba_receipts/build.log" 2>&1
podman exec --workdir /oba "$oba_container" R CMD check --no-manual --no-vignettes openbuildinganalytics_0.1.0.tar.gz > "$oba_receipts/check.log" 2>&1
grep -q '^Status: OK$' "$oba_receipts/check.log"
for oba_file in r-public.json r-public-capture.json source-public-cli.json source-primitives.json source-diagnostics.json source-negative.json; do
  podman cp "$oba_container:/oba/$oba_file" "$(cd "$oba_receipts" && pwd -P)/$oba_file"
done
podman cp "$oba_container:/oba/packages/r/inst/source-manifest.json" "$(cd "$oba_receipts" && pwd -P)/installed-source-manifest.json"
echo 'Public runtime wrapper completed'
