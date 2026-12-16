#!/usr/bin/env bash
# Read-only hardware/toolchain context for the unchanged browser benchmarks.
set -euo pipefail
cd "$(dirname "$0")/.."
date -u '+UTC: %Y-%m-%dT%H:%M:%SZ'
printf 'Runner: %s; OS: %s; arch: %s; workflow label: ubuntu-24.04\n' \
  "${RUNNER_NAME:-unknown}" "${RUNNER_OS:-unknown}" "${RUNNER_ARCH:-unknown}"
printf 'Image: %s; version: %s\n' "${ImageOS:-unknown}" "${ImageVersion:-unknown}"
uname -srmo
if command -v lscpu >/dev/null; then lscpu; else echo 'lscpu: unavailable'; fi
printf 'Available processors: '
nproc
if command -v taskset >/dev/null; then taskset -pc "$$"; fi
for path in \
  /sys/fs/cgroup/cpu.max \
  /sys/fs/cgroup/cpuset.cpus.effective \
  /sys/fs/cgroup/cpu/cpu.cfs_quota_us \
  /sys/fs/cgroup/cpu/cpu.cfs_period_us \
  /sys/fs/cgroup/cpuset/cpuset.cpus; do
  if [[ -r "$path" ]]; then
    printf '%s: ' "$path"
    cat "$path"
  fi
done
node --version
rustc +stable --version --verbose
wasm-pack --version
node --input-type=module <<'JS'
import { chromium } from './web/node_modules/playwright-core/index.mjs';
import { execFileSync } from 'node:child_process';
console.log('Installed Chromium:', execFileSync(chromium.executablePath(), ['--version'],
  { encoding: 'utf8' }).trim());
JS
