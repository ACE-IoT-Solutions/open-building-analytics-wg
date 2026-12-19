"""Generate portal data from canonical cards and vectors; fail on broken references."""

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "web/src/data/generated"
PUBLIC_VECTORS = ROOT / "web/public/vectors"
sys.path.insert(0, str(ROOT))
from scripts.chilled_water_presentation import presentation as chilled_water_presentation  # noqa: E402
from scripts.cw_primary.presentation import presentation as cw_primary_presentation  # noqa: E402
from scripts.build_catalog import synchronize  # noqa: E402 - direct-script repository bootstrap
from scripts.crosswalk_data import resolve_crosswalk  # noqa: E402
from scripts.unitary_fcu_presentation import presentation as fcu_presentation  # noqa: E402
from scripts.unitary_szvav_presentation import presentation as szvav_presentation  # noqa: E402
from scripts.unitary_figures import diagram, teaching_figures  # noqa: E402
from scripts.aircx_presentation import presentation as aircx_presentation  # noqa: E402
from scripts.schedule_runtime_presentation import presentation as schedule_presentation  # noqa: E402
from scripts.utility_si_presentation import presentation as utility_presentation  # noqa: E402
from scripts.reset_trim_presentation import composite, figures as reset_trim_figures  # noqa: E402


def encoded(value):
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def build():
    files = {}
    public_files = {}
    index = []
    state_rules = []
    for path in sorted((ROOT / "rules").rglob("card.yaml")):
        card = json.loads(path.read_text())
        if card["family"] == "g36.mzvav":
            state_rules.append(
                {
                    "id": card["id"],
                    "title": card["title"],
                    "states": card["applicability"]["operatingStates"],
                }
            )
        vectors = []
        for case in sorted(path.parent.glob("vectors/*/case.json")):
            case_data = json.loads(case.read_text())
            if "terminalSetback" in card["pipeline"]:
                continue  # Exact Source JSON, never generic CSV.
            if "zoneComfort" in card["pipeline"]:
                continue  # Dedicated typed JSON branch; never generic CSV.
            if "utilitySIAggregate" in card["pipeline"]:
                # Request/aggregate examples are published below, never read as CSV/series.
                continue
            if "resetTrim" in card["pipeline"]:
                public_files[f"{card['id']}/{case.parent.name}/case.json"] = case.read_bytes()
                vectors.append(composite(case))
                continue
            for filename in (
                ("case.json", "expected.json")
                if "aircx" in card["pipeline"]
                else ("input.csv", "case.json", "expected.json")
                + (("input.typed.json",) if "typedInput" in case_data else ())
            ):
                public_files[f"{card['id']}/{case.parent.name}/{filename}"] = (
                    case.parent / filename
                ).read_bytes()
            if "aircx" in card["pipeline"]:
                continue
            if "economizerScreening" in card["pipeline"]:
                for extra in ("request.json", "weather.csv"):
                    if (case.parent / extra).is_file():
                        public_files[f"{card['id']}/{case.parent.name}/{extra}"] = (
                            case.parent / extra
                        ).read_bytes()
            with (case.parent / "input.csv").open() as stream:
                rows = list(csv.DictReader(stream))
            vectors.append(
                {
                    "case": case_data,
                    **(
                        {
                            "typedInputFrame": json.loads(
                                (case.parent / "input.typed.json").read_text()
                            )
                        }
                        if "typedInput" in case_data
                        else {}
                    ),
                    "input": rows,
                    "expected": json.loads((case.parent / "expected.json").read_text()),
                }
            )
            weather_csv = case.parent / "weather.csv"
            if "economizerScreening" in card["pipeline"] and weather_csv.is_file():
                with weather_csv.open(newline="") as stream:
                    vectors[-1]["weather"] = list(csv.DictReader(stream))
        figures = {}
        for figure in [] if "scheduleRuntime" in card["pipeline"] else card["figures"]:
            target = path.parent / figure["path"]
            if not target.is_file():
                raise ValueError(f"{card['id']}: missing figure {target}")
            figures[figure["kind"]] = json.loads(target.read_text())
        code = {}
        for language, implementation in card["implementations"].items():
            if implementation["path"]:
                target = ROOT / implementation["path"]
                if not target.is_file():
                    raise ValueError(f"{card['id']}: missing implementation {target}")
                if language != "cdl":
                    code[language] = target.read_text()
        notes = path.parent / "notes.md"
        payload = {
            **card,
            "vectors": vectors,
            "figureData": figures,
            "code": code,
            "notes": notes.read_text() if notes.exists() else "",
            "notesSourcePath": notes.relative_to(ROOT).as_posix(),
        }
        if "terminalSetback" in card["pipeline"]:
            from scripts.terminal_setback.presentation import presentation as setback_presentation

            payload["terminalSetbackPresentation"] = setback_presentation(ROOT, path, public_files)
        if "zoneComfort" in card["pipeline"]:
            from scripts.zone_comfort.presentation import presentation as zone_presentation

            payload["zoneComfortPresentation"] = zone_presentation(ROOT, path, public_files)
        if "utilitySIAggregate" in card["pipeline"]:
            payload["utilitySIPresentation"] = utility_presentation(path, public_files)
            code["sql"] = (
                ROOT / card["pipeline"]["utilitySIAggregate"]["nativeSQLPath"]
            ).read_text()
        if "condenserWaterPrimary" in card["pipeline"]:
            payload["condenserWaterPresentation"] = cw_primary_presentation(
                ROOT, path, public_files
            )
        if "chilledWaterLowDelta" in card["pipeline"]:
            payload["chilledWaterPresentation"] = chilled_water_presentation(path, public_files)
        if "scheduleRuntime" in card["pipeline"]:
            payload["scheduleRuntimePresentation"] = schedule_presentation(
                path.parent, card["id"], public_files
            )
        if "resetTrim" in card["pipeline"]:
            payload["resetTrimVectors"] = vectors
            payload["vectors"] = []
            payload["resetTrimFigures"] = reset_trim_figures(path.parent / "figures")
        if "aircx" in card["pipeline"]:
            payload["aircxPresentation"], payload["aircxVectors"] = aircx_presentation(ROOT, path)
        if card["family"] == "g36.fcu":
            payload["unitaryFCUNative"] = fcu_presentation(ROOT, path, public_files)
        if card["family"] == "g36.szvav":
            payload["unitarySZVAVNative"] = szvav_presentation(ROOT, path, public_files)
        if "unitary" in card["pipeline"]:
            payload["unitaryFigures"] = teaching_figures(path.parent / "figures")
            payload["unitaryVectors"] = vectors
            payload["vectors"] = []
        if "economizerScreening" in card["pipeline"]:
            payload["economizerVectors"] = vectors
            payload["vectors"] = []
            payload["economizerFigures"] = [
                {
                    "id": name,
                    "title": title,
                    "source": (path.parent / f"figures/{name}.mmd").read_text(),
                    "graph": diagram((path.parent / f"figures/{name}.mmd").read_text()),
                }
                for name, title in [
                    ("processing", "Physical scope and measurements"),
                    ("logic", "Literal source comparison"),
                    ("pipeline", "Completed batch processing"),
                ]
            ]
        profile = card["pipeline"].get("profile")
        if profile:
            registry_path = ROOT / f"spec/profiles/{profile['id']}/registry.json"
            registry = json.loads(registry_path.read_text())
            definition = next(item for item in registry["rules"] if item["cardId"] == card["id"])
            payload["sourceProfile"] = {
                "id": registry["id"],
                "sourceRuleId": definition["sourceRuleId"],
                "sourceCommit": registry["sourceCommit"],
                "sqlFile": definition["sqlFile"],
                "sqlSha256": definition["sqlSha256"],
                "clock": registry["clock"],
                "streaming": registry["streaming"],
                "operands": [
                    {
                        "id": name,
                        "unit": value["unit"],
                        "kind": value["kind"],
                        "details": json.dumps(value, indent=2, ensure_ascii=False),
                    }
                    for name, value in definition["operands"].items()
                ],
                "parameters": [
                    {
                        "name": name,
                        "wireKey": value["wireKey"],
                        "adapter": value["adapter"],
                        "canonicalUnit": value["canonicalUnit"],
                        "sourceDefaultLiteral": repr(value["source"]["default"]),
                        "sourceUnit": value["source"].get("unit", "unrecorded"),
                        "details": json.dumps(value, indent=2, ensure_ascii=False),
                    }
                    for name, value in definition["parameters"].items()
                ],
                "bindingDetails": json.dumps(
                    {
                        key: value
                        for key, value in definition.items()
                        if key not in {"parameters", "operands"}
                    },
                    indent=2,
                    ensure_ascii=False,
                ),
                "policyDetails": json.dumps(
                    {
                        key: registry[key]
                        for key in (
                            "numberCodec",
                            "adapter",
                            "clock",
                            "streaming",
                            "runtimeDefaults",
                            "sourceSummary",
                        )
                    },
                    indent=2,
                    ensure_ascii=False,
                ),
            }
        files[f"rule-{card['id']}.json"] = encoded(payload)
        index.append(
            {
                key: card[key]
                for key in (
                    "id",
                    "title",
                    "family",
                    "status",
                    "revision",
                    "equipment",
                    "category",
                    "summary",
                )
            }
        )
    files["rules.json"] = encoded(index)
    files["g36-state-rules.json"] = encoded(state_rules)
    for name, source in (("sources", "spec/sources.json"), ("roles", "spec/roles/oba-roles.json")):
        files[f"{name}.json"] = (ROOT / source).read_text()
    files["crosswalk.json"] = encoded(resolve_crosswalk(ROOT, index))
    return files, public_files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files, public_files = build()
    if not args.check:
        DESTINATION.mkdir(parents=True, exist_ok=True)
    stale = []
    for name, content in files.items():
        target = DESTINATION / name
        if args.check:
            if target.exists() and name.startswith("rule-"):
                stored = json.loads(target.read_text())
                for key in (
                    "mathHtml",
                    "eligibilityMathHtml",
                    "codeHtml",
                    "codeAssets",
                    "symbolHtml",
                    "notesHtml",
                    "presentationDigest",
                ):
                    stored.pop(key, None)
                matches = stored == json.loads(content)
            else:
                matches = target.exists() and target.read_text() == content
            if not matches:
                stale.append(name)
        else:
            target.write_text(content)
    obsolete = set(DESTINATION.glob("*.json")) - {DESTINATION / name for name in files}
    for path in obsolete:
        if args.check:
            stale.append(path.name)
        else:
            path.unlink()
    for name, content in public_files.items():
        target = PUBLIC_VECTORS / name
        if args.check:
            if not target.exists() or target.read_bytes() != content:
                stale.append(f"public/vectors/{name}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
    for target in PUBLIC_VECTORS.rglob("*"):
        if target.is_file() and target.relative_to(PUBLIC_VECTORS).as_posix() not in public_files:
            if args.check:
                stale.append(f"public/vectors/{target.relative_to(PUBLIC_VECTORS)}")
            else:
                target.unlink()
    if stale:
        raise SystemExit(f"stale generated content: {', '.join(stale)}")
    synchronize(root=ROOT, check=args.check)
    print(f"Portal content: {len(files)} files {'checked' if args.check else 'generated'}")


if __name__ == "__main__":
    main()
