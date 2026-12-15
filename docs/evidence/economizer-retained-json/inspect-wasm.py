from pathlib import Path
import hashlib
import json

p = Path("/tmp/oba-econ-worker-proof-20261215")


def inspect(path):
    b = path.read_bytes()
    pos = 8
    sections = {}
    names = {}

    def leb():
        nonlocal pos
        r = s = 0
        while True:
            c = b[pos]
            pos += 1
            r |= (c & 127) << s
            if c < 128:
                return r
            s += 7

    while pos < len(b):
        sec = b[pos]
        pos += 1
        n = leb()
        stop = pos + n
        if sec:
            sections[sec] = hashlib.sha256(b[pos:stop]).hexdigest()
        else:
            length = leb()
            name = b[pos : pos + length]
            pos += length
            if name == b"name":
                while pos < stop:
                    sub = b[pos]
                    pos += 1
                    length = leb()
                    substop = pos + length
                    if sub == 1:
                        for i in range(leb()):
                            idx = leb()
                            length = leb()
                            names[idx] = b[pos : pos + length].decode()
                            pos += length
                    pos = substop
        pos = stop
    return sections, names


base, _ = inspect(p / "baseline-pkg/oba_wasm_bg.wasm")
for path in p.glob("named-*.wasm"):
    sections, names = inspect(path)
    print(
        path.name,
        "code identical",
        sections == base,
        "different sections",
        [k for k in sections if sections[k] != base.get(k)],
    )
    print({k: names.get(k) for k in [69, 74, 198, 831, 832]})
    (p / (path.stem + "-names.json")).write_text(json.dumps(names, indent=2) + "\n")
