#!/usr/bin/env bash
# Preparation/build only. Does not launch a browser or execute a timing campaign.
set -euo pipefail
oba_checkout="$(git rev-parse --show-toplevel)"
oba_prepared="$1"
test ! -e "$oba_prepared"
mkdir -p "$oba_prepared"
oba_old='0066c1597d300051ed398dc0b129f560a5696813'
oba_new='a380df004f1420ec1c0fdc36530cd45bbc2f9814'
git worktree add --detach "$oba_prepared/old" "$oba_old"
git worktree add --detach "$oba_prepared/new" "$oba_new"
# Immutable scientific source and worker boundary; candidate changes exactly five Vue/test files.
git diff --exit-code "$oba_old" "$oba_new" -- packages/rust packages/python spec rules classifiers conformance web/src/workers web/src/lib/resetTrim web/package-lock.json
npm --prefix "$oba_checkout/web" ci
npm --prefix "$oba_prepared/old/web" ci
ln -s "$oba_prepared/old/web/node_modules" "$oba_prepared/new/web/node_modules"
uv sync --locked --project "$oba_prepared/old"
(cd "$oba_prepared/old" && bash scripts/build-wasm.sh) > "$oba_prepared/wasm-build.log" 2>&1
cp -R "$oba_prepared/old/web/pkg" "$oba_prepared/new/web/pkg"
for oba_arm in old new; do
  (cd "$oba_prepared/$oba_arm/web" && UV_PROJECT_ENVIRONMENT="$oba_prepared/old/.venv" UV_NO_SYNC=1 npm run build) > "$oba_prepared/build-$oba_arm.log" 2>&1
  git -C "$oba_prepared/$oba_arm" diff --exit-code
  git -C "$oba_prepared/$oba_arm" ls-tree -r HEAD > "$oba_prepared/source-$oba_arm.git-tree.txt"
done
cmp "$oba_prepared/old/web/pkg/oba_wasm_bg.wasm" "$oba_prepared/new/web/pkg/oba_wasm_bg.wasm"
# Retain actual distributions/source maps before the diagnostic, not new product builds later.
for oba_arm in old new; do
  tar -C "$oba_prepared/$oba_arm/web" -czf "$oba_prepared/dist-$oba_arm.tar.gz" dist pkg
  git -C "$oba_prepared/$oba_arm" rev-parse HEAD HEAD^{tree}
done > "$oba_prepared/source-heads.txt"
