#!/usr/bin/env bash
set -euo pipefail
oba_container="$1"
oba_output="$2"
mkdir -p "$oba_output"
podman cp /tmp/oba-source-root-integration-20261214/packages/r/DESCRIPTION "$oba_container:/oba/packages/r/DESCRIPTION"
podman cp /tmp/oba-source-root-integration-20261214/packages/r/README.md "$oba_container:/oba/packages/r/README.md"
podman exec "$oba_container" Rscript /oba/packages/r/tools/sync-cards.R /oba > "$oba_output/metadata.log" 2>&1
podman exec "$oba_container" R CMD INSTALL /oba/packages/r > "$oba_output/install.log" 2>&1
podman exec "$oba_container" Rscript -e 'ns<-asNamespace("openbuildinganalytics");get(".oba_assert_package",ns)("/oba");stopifnot(identical(packageDescription("openbuildinganalytics")$Maintainer,"Andrew Rodgers <andrew@aceiotsolutions.com>"));for(id in c("g36.mzvav.fc01","openfdd.fc1")){folder<-if(id=="openfdd.fc1")"openfdd/fc1"else"g36.mzvav/fc01";path<-file.path("/oba/rules",folder,"vectors/empty/input.csv");if(id=="openfdd.fc1"){data<-get(".oba_source_csv",ns)(path)}else{card<-get("oba_describe",ns)(id);names<-vapply(card$roles$required,`[[`,"","name");data<-as.data.frame(setNames(lapply(names,function(x)numeric()),names));data$timestamp_utc<-as.POSIXct(character(),tz="UTC")};result<-get("oba_run_with_diagnostics",ns)(id,data);stopifnot(nrow(result)==0L)};cat(R.version.string,"\nConfirmed maintainer, installed custody and two public empty cases pass\n")' > "$oba_output/installed.log" 2>&1
podman exec --workdir /oba "$oba_container" R CMD build packages/r > "$oba_output/build.log" 2>&1
podman exec --workdir /oba "$oba_container" R CMD check --no-manual --no-vignettes openbuildinganalytics_0.1.0.tar.gz > "$oba_output/check.log" 2>&1
rg -q '^Status: OK$' "$oba_output/check.log"
podman cp "$oba_container:/oba/packages/r/inst/source-manifest.json" "$oba_output/source-manifest.json"
