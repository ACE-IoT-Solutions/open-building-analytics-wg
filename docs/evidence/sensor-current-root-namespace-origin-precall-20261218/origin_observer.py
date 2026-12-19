"""Raw module origin metadata and resolved ownership, no package imports."""

from pathlib import Path


def record_origins(modules):
    rows = {}
    for name, module in modules.items():
        if not name.startswith("open_building_analytics"):
            continue
        spec = getattr(module, "__spec__", None)
        spec_paths = None if spec is None else getattr(spec, "submodule_search_locations", None)
        package_paths = getattr(module, "__path__", None)
        rows[name] = {
            "file": getattr(module, "__file__", None),
            "specSearchLocations": None if spec_paths is None else list(spec_paths),
            "packagePath": None if package_paths is None else list(package_paths),
        }
    return rows


def validate_origins(rows, site):
    own = Path(site).resolve()
    assert rows
    for name, row in rows.items():
        assert name == "open_building_analytics" or name.startswith("open_building_analytics.")
        locations = []
        if row["file"] is not None:
            assert isinstance(row["file"], str)
            locations.append(row["file"])
        else:
            # Namespace modules must retain both actual runtime ownership carriers.
            assert row["specSearchLocations"] and row["packagePath"], name
        for field in ["specSearchLocations", "packagePath"]:
            if row[field] is not None:
                assert isinstance(row[field], list)
                locations.extend(row[field])
        assert locations, name
        for path in locations:
            assert isinstance(path, str) and Path(path).resolve().is_relative_to(own), (name, path)
