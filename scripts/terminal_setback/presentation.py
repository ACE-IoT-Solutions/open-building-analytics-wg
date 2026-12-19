"""Read-only exact JSON/SVG publication; no CSV manufacture or evaluation."""

from pathlib import Path
from typing import Any
import xml.etree.ElementTree as ET
from scripts.terminal_setback.data import INDEX, INDEX_SHA, PROFILE, RULE, RULE_DIR, raw, load
from scripts.terminal_setback.validate import checked_card


def add(public: dict[str, bytes], destination: str, body: bytes) -> str:
    if destination in public and public[destination] != body:
        raise ValueError("Conflicting terminal setback download")
    public[destination] = body
    return "./vectors/" + destination


def presentation(root: Path, card_path: Path, public: dict[str, bytes]) -> dict[str, Any]:
    card, rows = checked_card(card_path, root)
    examples = []
    for row in rows:
        links = []
        for kind, reference in row["files"].items():
            destination = f"{RULE}/source/{row['id']}/{kind}.json"
            url = add(public, destination, raw(root, reference["path"], reference["sha256"]))
            links.append(dict(name=kind + ".json", url=url, sha256=reference["sha256"]))
        examples.append(
            dict(
                id=row["id"],
                title=row["title"],
                kind=row["kind"],
                minimum=row["minimum"],
                epoch=row["epoch"],
                files=links,
            )
        )
    figures = []
    for item in card["figures"]:
        descriptor = load(root, RULE_DIR + item["path"])
        body = raw(root, RULE_DIR + descriptor["svg"])
        document = ET.fromstring(body)
        namespace = "{http://www.w3.org/2000/svg}"
        title = document.findtext(namespace + "title")
        description = document.findtext(namespace + "desc")
        if document.attrib.get("role") != "img" or not title or not description:
            raise ValueError("Original SVG needs title/description/image semantics")
        identifiers = {node.attrib["id"] for node in document.iter() if "id" in node.attrib}
        if not set(
            document.attrib.get("aria-labelledby", "").split()
        ) <= identifiers or not document.attrib.get("aria-labelledby"):
            raise ValueError("Original SVG accessible labels differ")
        for node in document.iter():
            if node.tag.rsplit("}", 1)[-1] in {"script", "foreignObject", "iframe"}:
                raise ValueError("Unsupported active SVG content")
            if any(
                key.lower().startswith("on")
                or ("href" in key.lower() and not value.startswith("#"))
                for key, value in node.attrib.items()
            ):
                raise ValueError("Unsupported SVG event/external reference")
        viewbox = document.attrib["viewBox"].split()
        if (
            len(viewbox) != 4
            or viewbox[:2] != ["0", "0"]
            or any(not value.isdigit() or int(value) <= 0 for value in viewbox[2:])
        ):
            raise ValueError("Unsupported original SVG viewBox")
        url = add(public, f"{RULE}/figures/{item['kind']}.svg", body)
        figures.append(
            dict(
                kind=item["kind"],
                title=title,
                alt=description,
                url=url,
                width=int(viewbox[2]),
                height=int(viewbox[3]),
            )
        )
    authority_url = add(public, f"{RULE}/source/authority-index.json", raw(root, INDEX, INDEX_SHA))
    cap = card["implementations"]["python"]["profiles"][PROFILE]
    from scripts.terminal_setback.source_assets import source_assets

    source_files = (
        source_assets(root, public, cap["membershipManifest"])
        if cap["status"] == "implemented"
        else []
    )
    return dict(
        sourceFiles=source_files,
        profileId=PROFILE,
        namedAvailability=cap["status"],
        globalAvailability="not_implemented",
        qualification="No current native qualification credit is inferred from Source observations.",
        provenance="One saved healthy original observation plus fourteen later original calls; initial campaign remains failed, not one fifteen-case pass.",
        readiness="Headers alone do not establish a commissioned own-zone binding, opaque occupancy meaning, actual clock, units or Source kwargs. Browser evaluation is unavailable.",
        parameters=card["parameters"],
        examples=examples,
        figures=figures,
        authority=dict(url=authority_url, sha256=INDEX_SHA),
    )


def catalog_cases(root: Path, card_path: Path) -> list[dict[str, Any]]:
    _, rows = checked_card(card_path, root)
    return [
        dict(
            id=r["id"],
            kind=r["kind"],
            title=r["title"],
            minimum=r["minimum"],
            epoch=r["epoch"],
            basis=dict(
                kind="oracle",
                source="Accepted original observations; no native result substitution",
            ),
            inputFormat="terminal-setback-source-dataframe-request-v1",
            links={kind: f"../vectors/{RULE}/source/{r['id']}/{kind}.json" for kind in r["files"]},
        )
        for r in rows
    ]
