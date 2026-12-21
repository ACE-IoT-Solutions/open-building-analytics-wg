#!/usr/bin/env bash
# Use one rootful engine on ephemeral HyperEnv hosts, including cgroup limits.
set -euo pipefail
sudo apt-get update
sudo apt-get install -y --no-install-recommends podman
sudo /usr/bin/podman --conmon /usr/bin/conmon info >/dev/null
oba_shims="${RUNNER_TEMP:?}/oba-ci-bin"
mkdir -p "$oba_shims"
cat > "$oba_shims/podman" <<'SH'
#!/usr/bin/env bash
exec sudo /usr/bin/podman --conmon /usr/bin/conmon "$@"
SH
chmod 0755 "$oba_shims/podman"
printf '%s\n' "$oba_shims" >> "${GITHUB_PATH:?}"
