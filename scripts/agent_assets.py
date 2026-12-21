"""Static task discovery and agent assets; no remote evaluation endpoint."""

import html
import json
from pathlib import Path
from urllib.parse import urlparse
from xml.sax.saxutils import escape

from scripts.catalog_data import encoded


def build_agent_assets(root: Path, catalog, site):
    assets = {}
    if (root / "rules/openfdd/oa-1/card.yaml").is_file():
        from scripts.minimum_oa_presentation import assets as minimum_oa_assets

        assets.update(minimum_oa_assets(root))
    schema_names = []
    documents = []
    for name in [
        "VERSION",
        "README.md",
        "compatibility.json",
        "semantics.md",
        "operating-state.md",
        "staged-operands.md",
    ]:
        path = root / "spec" / name
        if path.is_file():
            assets["spec/" + name] = path.read_bytes()
            documents.append({"name": name, "href": "./" + name})
    for directory in (
        "profiles",
        "apar",
        "vpacc",
        "unitary",
        "aircx",
        "evaluation-profiles",
        "minimum-oa",
        "chw-low-delta",
        "cw-primary",
        "utility-si",
        "zone-comfort",
    ):
        for path in sorted((root / "spec" / directory).rglob("*")):
            if path.is_file() and path.suffix in {".json", ".md"}:
                relative = path.relative_to(root / "spec").as_posix()
                assets["spec/" + relative] = path.read_bytes()
                documents.append({"name": relative, "href": "./" + relative})
    contract_directory = root / "docs/evidence/openfdd-profile-proposal"
    for path in sorted(contract_directory.glob("*")):
        if path.is_file() and path.suffix in {".md", ".json", ".sql", ".log"}:
            assets[path.relative_to(root).as_posix()] = path.read_bytes()
    for path in sorted((root / "docs/evidence/apar-intake").rglob("*")):
        if path.is_file() and path.suffix in {".md", ".json", ".mmd"}:
            assets[path.relative_to(root).as_posix()] = path.read_bytes()
    spec_index = {
        "specVersion": catalog["specVersion"],
        "documents": documents,
        "schemas": "../schemas/index.json",
        "sourceProfileContract": "../docs/evidence/openfdd-profile-proposal/profile-proposal.md"
        if contract_directory.is_dir()
        else None,
        "aparPolicyContract": "./apar/README.md"
        if (root / "spec/apar/README.md").is_file()
        else None,
        "unitaryPolicyContract": "./unitary/README.md"
        if (root / "spec/unitary/README.md").is_file()
        else None,
        "vpaccPolicyContract": "./vpacc/README.md"
        if (root / "spec/vpacc/README.md").is_file()
        else None,
        "aircxPolicyContract": "./aircx/README.md"
        if (root / "spec/aircx/README.md").is_file()
        else None,
        "pathConvention": "Paths inside copied source documents retain their repository meaning.",
    }
    # The document inventory is generated and may contain many fixture controls.
    assets["spec/index.json"] = (json.dumps(spec_index, separators=(",", ":")) + "\n").encode()
    for path in sorted((root / "spec").glob("*.schema.json")):
        assets[f"schemas/{path.name}"] = path.read_bytes()
        schema_names.append(path.name)
    assets["schemas/results.schema.json"] = (root / "conformance/results.schema.json").read_bytes()
    schema_names.append("results.schema.json")
    profile_schema = root / "conformance/profile-results.schema.json"
    if profile_schema.is_file():
        assets["schemas/profile-results.schema.json"] = profile_schema.read_bytes()
        schema_names.append("profile-results.schema.json")
    # Publish exact current report bytes beside their matrix references. Stale
    # evidence remains in repository history instead of becoming a broken link.
    from conformance.profiles import load_profile_reports

    report_paths = sorted((root / "conformance/profile-results").glob("*.json"))
    for path, report in zip(report_paths, load_profile_reports(report_paths, root)):
        if not report["_stale"]:
            assets["conformance/profile-results/" + path.name] = path.read_bytes()
    assets["schemas/catalog.schema.json"] = (root / "web/catalog.schema.json").read_bytes()
    schema_names.append("catalog.schema.json")
    assets["schemas/index.json"] = encoded(
        {
            "specVersion": catalog["specVersion"],
            "schemas": [{"name": name, "href": "./" + name} for name in schema_names],
        }
    )
    verified = {
        language: [r["id"] for r in catalog["rules"] if language in r["verifiedLanguages"]]
        for language in catalog["languages"]
    }
    examples = [r["id"] for r in catalog["rules"] if r["browserExampleDeclared"]]
    capabilities = {
        "schemaVersion": "1.0.0",
        "scope": "static-learning-portal",
        "specVersion": catalog["specVersion"],
        "links": catalog["links"],
        "provenance": catalog["provenance"],
        "capabilities": {
            "metadataSearch": {
                "supported": True,
                "catalog": "./rules.json",
                "facets": [
                    "family",
                    "equipment",
                    "category",
                    "requiredRoles",
                    "optionalRoles",
                    "status",
                    "verifiedLanguages",
                    "faultIdeas",
                ],
            },
            "columnChecklist": {
                "supported": True,
                "scope": "Declared history column names only; multi-relation utility inputs are excluded from header-ready matches. Qualified bindings, utility relations, scope, units, temporal support, proof and assessment require separate review.",
            },
            "equipmentDiscovery": {
                "supported": True,
                "vocabulary": "./equipment.json",
                "graph": "./equipment.ttl",
                "matching": "Explicit aliases and broader/narrower declared card scopes; sibling scopes remain distinct.",
                "siteApplicability": False,
            },
            "authoredBrowserExamples": {
                "supported": bool(examples),
                "execution": "Local Rust/WASM worker on authored examples",
                "declaredRuleIds": examples,
                "note": "Source-bound page capability; fresh vector evidence remains separate in verifiedRuleIdsByLanguage.",
            },
            "remoteEvaluationApi": {
                "supported": False,
                "reason": "This static site has no server-side evaluation endpoint.",
            },
            "bringYourOwnCsv": {
                "supported": True,
                "execution": "Local CSV parsing, explicit SI mapping and native Rust/WASM evaluation in a browser worker; no remote evaluation API.",
                "url": "./#playground",
                "limits": f"64 MiB / 250000 rows / 256 columns / 20 configured jobs; {len(examples)} distinct native rules currently available. Explicit clock, role, unit and equipment evidence required.",
            },
        },
        "verifiedRuleIdsByLanguage": verified,
        "limitations": [
            "Vector verification is not source review or guideline compliance.",
            "No building-data upload is needed for metadata discovery.",
            "Qualified equipment bindings and usable observations must be established separately.",
            "Evaluation semantics are selected by each card pipeline; source-profile and procedural definitions do not imply native execution support.",
        ],
    }
    assets["capabilities.json"] = encoded(capabilities)
    assets["llms.txt"] = f"""# {site["title"]}

> Educational reference screening rules with SI semantics, explicit unknowns and independently authored vectors. No commissioned-control or compliance claim.

## Tasks

- [Find rules](./rules.json): stable catalog; filter metadata by family, equipment, category, required roles, review status, vector-verified language or fault idea.
- [Inspect capabilities](./capabilities.json): current declared browser examples, fresh language evidence, and explicit unsupported actions.
- [Use this site as a tool](./agent-guide.html): fetch definitions and evidence without scraping rendered pages.
- [Read the evaluation specification](./spec/index.json): versioned source semantics and state-binding contract.
- [Inspect schemas](./schemas/index.json): rule card, logic, vector case/expected and conformance result schemas.
- [Check evidence](./conformance.json): per-rule language cells and reasons, with corpus and implementation digests.
- [Check provenance](./catalog-provenance.json): exact card hashes, source paths and matrix build provenance.
- [Resolve sources](./sources.json) and [roles](./roles.json): public witness records and binding scopes.
- [Browse the library](./#rules): human-facing filters and family guides.
- [Equipment concepts](./equipment.json) and [their RDF graph](./equipment.ttl): aliases and broader/narrower discovery scopes, not qualified site matches.

## Fetch contract

Catalog version: {catalog["schemaVersion"]}. Rule semantics version: {catalog["specVersion"]}.
`equipment` retains source labels. `equipmentConceptIds` identifies their discovery concepts;
`equipmentFilterIds` includes related broader/narrower choices, without sibling matches.
The equipment vocabulary records its pinned ontology and authoring-file hashes.
Equipment discovery does not establish usable points, equipment bindings or rule applicability.
Resolve a catalog entry's definition and vector-index links relative to rules.json.
Per-rule definitions preserve rule-card JSON at rules/<id>.json. The pipeline selects canonical stages, an explicit source profile or a separately specified procedural policy.
Vector-index links resolve relative to their own rule-vectors/<id>.json document.
Implementation/witness paths in cards are repository-relative; figure paths are relative to the rule-card directory. Resolve these in the source repository, not against the public JSON URL.
Required-column selection does not establish qualified bindings, units, proof, state, complete windows or a usable assessment.
Only verified language cells in the freshly checked matrix populate verifiedLanguages.
The static site has no remote evaluation API; do not send building data to a guessed endpoint.
""".encode()
    esc = html.escape
    rows = "".join(
        f"<tr><th scope='row'>{esc(language)}</th><td>{len(ids)} of {len(catalog['rules'])} catalog cards</td></tr>"
        for language, ids in verified.items()
    )
    assets["agent-guide.html"] = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Agent guide · {esc(site["title"])}</title><link rel="stylesheet" href="./agent-guide.css"></head>
<body><header><a href="./#rules">{esc(site["title"])}</a><h1>Fetch the rule, then inspect its evidence</h1></header>
<main id="main"><p>This static site exposes original educational screening definitions and evidence. You can inspect them without scraping the interactive pages or uploading building data.</p>
<h2>Choose a task</h2><ol><li>Fetch <a href="./rules.json">rules.json</a>. Its rules array supplies stable IDs, required column names, fault ideas, source records and links.</li><li>Follow an entry's definition link to rule-card JSON. Its pipeline identifies canonical stages, a separately specified source profile or an explicit procedural policy. Resolve its vector-index link against the catalog URL, then resolve input/case/expected links against that vector-index URL.</li><li>Inspect <a href="./conformance.json">conformance.json</a>. Fresh verified cells, not a declared implementation status, determine verifiedLanguages.</li><li>Read <a href="./spec/index.json">the evaluation specification</a>, <a href="./schemas/index.json">the schema index</a>, <a href="./sources.json">source register</a> and <a href="./roles.json">role scopes</a> before interpreting the data.</li></ol>
<h2>Capabilities in this build</h2><p><a href="./capabilities.json">capabilities.json</a> is the machine-readable authority for supported tasks and language evidence.</p><table><caption>Cards with fresh vector evidence by language</caption><thead><tr><th scope="col">Language</th><th scope="col">Evidence</th></tr></thead><tbody>{rows}</tbody></table>
<h2>A column name is not a qualified point</h2><p>The library's column checklist compares declared required names only. It does not establish qualified equipment bindings, units, fan proof, operating-state evidence, complete windows or an assessment. Canonical role units are SI; source-specific placement and provenance remain part of the binding contract.</p>
<h2>Keep the boundaries explicit</h2><p>Authored examples run locally in the Rust/WASM browser worker. The CSV playground parses and evaluates locally with explicit SI and equipment bindings. The site has no remote evaluation endpoint. Do not upload building data to a guessed API. Vector verification does not establish guideline compliance or replace commissioned controls.</p>
<h2>Provenance and versions</h2><p>Catalog version {esc(catalog["schemaVersion"])}; rule semantics {esc(catalog["specVersion"])}. <a href="./catalog-provenance.json">Exact card hashes and matrix provenance</a> identify this snapshot. A source commit is supplied only when the corresponding committed card bytes match; otherwise the public card asset and SHA256 identify the definition. Repository-relative source paths belong to the <a href="{esc(site["sourceRepository"])}">source repository</a>.</p></main>
<footer><a href="./llms.txt">Task index</a> · <a href="./#rules">Rule library</a> · <a href="./licenses/THIRD_PARTY_NOTICES.md">Licenses and notices</a></footer></body></html>
""".encode()
    base = site["canonicalUrl"]
    parsed = urlparse(base)
    if (
        parsed.scheme not in {"https", "http"}
        or not parsed.netloc
        or not base.endswith("/")
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("site canonicalUrl must be an absolute HTTP(S) directory URL")
    # Hash routes are enumerated in the catalog; the sitemap lists static entry documents.
    locations = [base, base + "agent-guide.html"]
    assets["sitemap.xml"] = (
        "<?xml version='1.0' encoding='UTF-8'?>\n<urlset xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'>\n"
        + "".join(f"<url><loc>{escape(url)}</loc></url>\n" for url in locations)
        + "</urlset>\n"
    ).encode()
    assets["robots.txt"] = f"User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n".encode()
    assets["site.webmanifest"] = encoded(
        {
            "name": site["title"],
            "short_name": "OBA",
            "start_url": "./",
            "scope": "./",
            "display": "browser",
            "description": "Inspectable educational screening rules and evidence",
            "background_color": "#141c27",
            "theme_color": "#141c27",
        }
    )
    return assets
