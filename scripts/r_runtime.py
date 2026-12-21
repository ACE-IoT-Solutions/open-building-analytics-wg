"""Choose an architecture-specific R image; never reinterpret an ARM manifest as x86."""

import platform


def runtime_image(lock: dict, version: str, machine: str | None = None) -> str:
    architecture = (machine or platform.machine()).lower()
    target = {
        "arm64": "linux/arm64",
        "aarch64": "linux/arm64",
        "x86_64": "linux/amd64",
        "amd64": "linux/amd64",
    }.get(architecture)
    if target is None:
        raise ValueError(f"Unsupported R container architecture: {architecture}")
    images = lock.get("platforms", {}).get(target)
    if images is None:
        if lock["platform"] != target:
            raise ValueError(f"No pinned R image for {target}")
        images = {key: lock[key] for key in ("current", "previous")}
    matches = [record["image"] for record in images.values() if record["version"] == version]
    if len(matches) != 1:
        raise ValueError(f"No unique pinned R {version} image for {target}")
    return matches[0]
