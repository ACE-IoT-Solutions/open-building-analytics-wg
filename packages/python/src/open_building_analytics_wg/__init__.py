"""Compatibility namespace for the pre-monorepo legacy API.

Alias module identities so old/new imports share model classes and historical rule functions.
"""

from importlib import import_module
import pkgutil
import sys

from open_building_analytics import legacy
from open_building_analytics.legacy import *  # noqa: F403
from open_building_analytics.legacy import __path__ as __path__
from open_building_analytics.legacy import __version__ as __version__
from open_building_analytics.legacy import main as main

for _module in pkgutil.walk_packages(legacy.__path__, legacy.__name__ + "."):
    _loaded = import_module(_module.name)
    _old_name = _module.name.replace(legacy.__name__, __name__, 1)
    sys.modules[_old_name] = _loaded
    _relative_name = _module.name.removeprefix(legacy.__name__ + ".")
    if "." not in _relative_name:
        globals()[_relative_name] = _loaded

for _name in (
    "ahu_leaking_cooling_valve",
    "ahu_sensor_bias",
    "ahu_stuck_oa_damper",
    "vav_leaking_reheat_valve",
):
    _historical = import_module(f"{legacy.__name__}.rules.historical.{_name}")
    sys.modules[f"{__name__}.rules.{_name}"] = _historical
    sys.modules[f"{legacy.__name__}.rules.{_name}"] = _historical
