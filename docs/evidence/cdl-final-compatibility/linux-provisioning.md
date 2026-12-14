# Pinned Linux provisioning candidate

This is a concrete optional external-tool recipe, not a claim that a Linux CI job
ran. The actual local translation/roundtrip evidence uses the separately pinned
macOS OpenModelica 1.28 development build. Linux 1.27.1 is an independently selected
published compiler target; its 16-model compatibility still requires execution.
There is no Modelica numerical simulation/parity claim on either platform.

The official [OpenModelica Docker page](https://openmodelica.org/download/docker/)
identifies the minimal image as containing command-line omc and states that
Modelica libraries are separate. Remote OCI manifests were actually read; the
platform digests below are not guessed tags. `linux-toolchain.json` records both
amd64 and arm64, source archive hashes and the Node tag-list witness. This example
uses Linux/amd64:

```sh
export OBA_OMC_IMAGE='docker.io/openmodelica/openmodelica@sha256:1fa776fd2f03cdcfc03db6f6ac69888dd48c8eca442034495b178dc73b96dc40'
export OBA_NODE_IMAGE='docker.io/library/node@sha256:40168539433ce47c04c4106f8ca42aee6f493cff42c08dede9e1f2ca0398b05b'
export OBA_CONTEXT="$PWD/oba-modelica-ci"
export OBA_OUTPUT="$OBA_CONTEXT/output"
mkdir -p "$OBA_CONTEXT/tools/modelica-json" "$OBA_CONTEXT/bin" "$OBA_OUTPUT"
git -C "$OBA_CONTEXT/tools/modelica-json" init
git -C "$OBA_CONTEXT/tools/modelica-json" fetch --depth=1 https://github.com/lbl-srg/modelica-json dc4b1435ed2d8fe088890d5f46b6e0cc07b5bc77
git -C "$OBA_CONTEXT/tools/modelica-json" checkout --detach FETCH_HEAD
test "$(git -C "$OBA_CONTEXT/tools/modelica-json" rev-parse HEAD)" = dc4b1435ed2d8fe088890d5f46b6e0cc07b5bc77
gzip -dc docs/evidence/cdl4-modelica/toolchain/modelica-json-package-lock.json.gz > "$OBA_CONTEXT/tools/modelica-json/package-lock.json"
```

Verify that extracted lock SHA256 is
`bac0f5f72404a909611672cf5d2acd9202de1ae909ef7efbc067a128aab6a401`.
Fetch the exact Buildings/MSL archives listed in `linux-toolchain.json`; verify
archive SHA256 BEFORE safe extraction into `$OBA_CONTEXT/tools`. This provides
Buildings 15.0.0 at d3d8e6f… and MSL 4.1.0 at 8df0769a…. Their full expected directory
names and URLs are in that lock. They are compiler dependencies, distinct from
the older Buildings 13.0.1 structural-source witness used by canonical cards.

Provision dependencies in an owned bounded setup container. Network is allowed
only for this pinned package-install phase; npm ci consumes the frozen lock and
upstream's own published ANTLR postinstall patch. Do not edit published tool source.
The used raw-json/CXF parser is JavaScript ANTLR; the recipe does not assume a Java
parser generator is needed for those modes.

```sh
podman run --rm --name oba-modelica-node-setup --cpus=1 --memory=768m --pids-limit=128 -v "$OBA_CONTEXT/tools/modelica-json:/work:rw" -w /work --entrypoint npm "$OBA_NODE_IMAGE" ci --include=dev
```

The setup writes only the owned tool checkout/node_modules. Recheck the lock
hash and require no tracked upstream source changes. Record image IDs and
`node --version`/`omc --version` in the job artifact. CI needs Linux Podman, Git,
Python 3.13/uv from the project lock and a Rust toolchain supporting the declared
MSRV. Build published cdl-cli 0.2.0 with its lock and this checkout's oba-modelica;
these are separate binaries. Do not substitute a guessed published exporter.

Create the following shims under `$OBA_CONTEXT/bin`, each executable. The entire
context is read-only during execution except the explicitly owned output subtree.
The compiler has 1 CPU/2GiB and the extractor 1 CPU/768MiB. Network is disabled after
provisioning. Do not stop, inspect or reconfigure unrelated containers.

`node` shim:

```sh
#!/bin/sh
set -eu
exec podman run --rm --name "oba-modelica-node-$$" --cpus=1 --memory=768m --memory-swap=768m --pids-limit=128 --network=none --read-only --tmpfs /tmp:rw,size=128m -v "$OBA_CONTEXT:$OBA_CONTEXT:ro" -v "$OBA_OUTPUT:$OBA_OUTPUT:rw" -w "$(pwd -P)" -e MODELICAPATH --entrypoint node "$OBA_NODE_IMAGE" "$@"
```

`omc` shim:

```sh
#!/bin/sh
set -eu
exec podman run --rm --name "oba-modelica-omc-$$" --cpus=1 --memory=2g --memory-swap=2g --pids-limit=256 --network=none --read-only --tmpfs /tmp:rw,size=256m --tmpfs /root:rw,size=64m -v "$OBA_CONTEXT:$OBA_CONTEXT:ro" -v "$OBA_OUTPUT:$OBA_OUTPUT:rw" -w "$(pwd -P)" -e MODELICAPATH --entrypoint omc "$OBA_OMC_IMAGE" "$@"
```

Call the existing external verifier with explicit tool paths. The host Rust CLI
reads selected graphs and writes Modelica into `$OBA_OUTPUT`; the shims parse and
compile those actual files. Forwarded MODELICAPATH points to the separately pinned
libraries under the same absolute context path. The actual compiler image's default
container home is an isolated tmpfs; no host HOME/RUSTUP/Cargo configuration is
repurposed. This assumes the official image's root user and must be checked during
Linux provisioning rather than inferred as a completed runtime observation.

```sh
PATH="$OBA_CONTEXT/bin:$PATH" uv run python packages/cdl/modelica/check_exports.py --exporter "$OBA_MODELICA_EXPORTER" --cli "$OBA_PUBLISHED_CDL_CLI" --modelica-json "$OBA_CONTEXT/tools/modelica-json" --omc "$OBA_CONTEXT/bin/omc" --buildings "$OBA_CONTEXT/tools/modelica-buildings-d3d8e6f76514dfbc7d65574c6b5a777b686fe1b7" --msl "$OBA_CONTEXT/tools/OpenModelica-ModelicaStandardLibrary-8df0769a9cee6ad04ddfff95faee64cd70f662ec" --graphs "$OBA_GRAPH_INPUT" --output "$OBA_OUTPUT/verified" --recover-final-from-ast
```

Missing required dependencies must fail this optional job, not turn it into a
skipped green result. Preserve bare published outputs/failures, raw parser ASTs,
compatibility CXF, compiler logs and re-export evidence. Upload only the owned
output/artifacts. A remote CI run and Linux compatibility remain separate checks;
manifest inspection alone does not close them.
