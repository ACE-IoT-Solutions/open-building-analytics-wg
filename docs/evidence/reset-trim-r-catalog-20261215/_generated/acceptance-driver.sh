#!/usr/bin/env bash
set -euo pipefail
oba_version="$1"
oba_kind="$2"
oba_container="oba-reset-trim-r-$oba_kind-20261215"
oba_receipts="/tmp/oba-reset-trim-r-catalog-proof-20261215/$oba_kind"
oba_context=/tmp/oba-reset-trim-r-context-20261215
oba_image="$3"
if [[ "$oba_kind" == previous ]]; then
  podman create --name "$oba_container" --cpus=2 --memory=3g --pids-limit=256 --network=none "$oba_image" sleep infinity > "$oba_receipts/create.log"
  podman start "$oba_container" >> "$oba_receipts/create.log"
  podman cp "$oba_context/." "$oba_container:/oba/"
fi
podman inspect "$oba_container" > "$oba_receipts/container-inspect.json"
podman image inspect "$oba_image" > "$oba_receipts/image-inspect.json"
podman exec "$oba_container" mkdir -p /proof /outside /external-lib
podman cp /tmp/oba-reset-trim-r-external-metadata-20261215.R "$oba_container:/proof/external-metadata.R"
podman exec "$oba_container" Rscript -e 'stopifnot(as.character(getRversion()) == commandArgs(TRUE)[1]); cat(R.version.string,"\n")' "$oba_version" > "$oba_receipts/runtime.log" 2>&1
podman exec "$oba_container" Rscript -e 'x <- installed.packages(); write.csv(x[c("data.table","jsonlite","digest","testthat","roxygen2","lintr","styler"),c("Package","Version")],row.names=FALSE)' > "$oba_receipts/dependencies.csv" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/tools/sync-cards.R /oba --check > "$oba_receipts/card-drift-before.log" 2>&1
podman exec "$oba_container" Rscript -e 'testthat::test_local("/oba/packages/r"); x <- lintr::lint_package("/oba/packages/r"); print(x); stopifnot(!length(x))' > "$oba_receipts/tests-lint.log" 2>&1
podman exec --workdir /proof "$oba_container" R CMD build /oba/packages/r > "$oba_receipts/build.log" 2>&1
podman exec --workdir /proof "$oba_container" R CMD check --no-manual --no-vignettes openbuildinganalytics_0.1.0.tar.gz > "$oba_receipts/check.log" 2>&1
podman cp "$oba_container:/proof/openbuildinganalytics.Rcheck/00check.log" "$oba_receipts/00check.log"
podman exec --workdir /outside "$oba_container" R CMD INSTALL --library=/external-lib /proof/openbuildinganalytics_0.1.0.tar.gz > "$oba_receipts/external-install.log" 2>&1
podman exec --env R_LIBS_USER=/external-lib --workdir /outside "$oba_container" Rscript /proof/external-metadata.R > "$oba_receipts/external-catalog.log" 2>&1
podman exec --env R_LIBS_USER=/external-lib --workdir /outside "$oba_container" Rscript /oba/packages/r/tools/check-utilities.R /oba > "$oba_receipts/utilities.log" 2>&1
podman exec --env R_LIBS_USER=/external-lib --workdir /outside "$oba_container" Rscript /oba/packages/r/tools/check-installed-provenance.R /oba > "$oba_receipts/provenance-negative.log" 2>&1
podman exec --env R_LIBS_USER=/external-lib --workdir /outside "$oba_container" Rscript /oba/packages/r/conformance/run.R --root /oba --out /proof/results.json > "$oba_receipts/conformance.log" 2>&1
podman exec --env R_LIBS_USER=/external-lib --workdir /outside "$oba_container" Rscript /oba/packages/r/tools/dump-results.R /oba /proof/observed.json > "$oba_receipts/observed.log" 2>&1
podman exec "$oba_container" Rscript /oba/packages/r/tools/sync-cards.R /oba --check > "$oba_receipts/card-drift-after.log" 2>&1
for oba_name in external-catalog.json results.json observed.json openbuildinganalytics_0.1.0.tar.gz; do podman cp "$oba_container:/proof/$oba_name" "$oba_receipts/$oba_name"; done
podman cp "$oba_container:/oba/packages/r/inst/source-manifest.json" "$oba_receipts/source-manifest.json"
rg -q '^Status: OK$' "$oba_receipts/check.log"
cat "$oba_receipts/conformance.log"
