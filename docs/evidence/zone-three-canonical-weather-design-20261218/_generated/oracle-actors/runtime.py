"""Deferred actual runtime/helper observations; imports happen only under future GO."""
import importlib
import importlib.abc
import importlib.util
import inspect
import os
import sys
import traceback
import warnings
from pathlib import Path
from common import digest, save


class Blocked(ImportError):
    pass


class Guard(importlib.abc.MetaPathFinder):
    def __init__(self):
        self.events = []

    def find_spec(self, fullname, path=None, target=None):
        if fullname == 'open_fdd' or fullname.startswith('open_fdd.') or (
            fullname == 'open_building_analytics' or fullname.startswith('open_building_analytics.')
        ):
            self.events.append(fullname)
            raise Blocked('Forbidden package import: ' + fullname)


def exception(error):
    return {'class': type(error).__name__, 'module': type(error).__module__,
            'message': str(error), 'argsRepr': repr(error.args),
            'traceback': ''.join(traceback.format_exception(type(error), error, error.__traceback__))}


def options(pd):
    from pandas._config import config
    return {key: {'class': type(value).__module__ + '.' + type(value).__name__, 'repr': repr(value)}
            for key in sorted(config._registered_options)
            for value in [config._get_option_impl(key, warn=False)]}


def state(np, pd, guard):
    return {'numpyErrors': np.geterr(), 'pandasOptions': options(pd),
            'warningFilters': repr(warnings.filters), 'guardEvents': list(guard.events),
            'forbiddenLoaded': [n for n in sys.modules if n == 'open_fdd' or n.startswith('open_fdd.')
                                or n == 'open_building_analytics'
                                or n.startswith('open_building_analytics.')],
            'loadedExtensions': {n: m.__file__ for n, m in tuple(sys.modules.items())
                                 if getattr(m, '__file__', None)
                                 and str(m.__file__).endswith(('.so', '.dylib'))}}


def preflight(packet, ref, out, initialized):
    guard = Guard()
    sys.meta_path.insert(0, guard)
    for name in ('open_fdd', 'open_building_analytics'):
        caught = None
        try:
            importlib.import_module(name)
        except Blocked as error:
            caught = exception(error)
        save(out / ('guard-' + name + '.json'), {'events': list(guard.events), 'caught': caught})
        if caught is None or guard.events[-1:] != [name]:
            raise RuntimeError('Import guard positive control failed')
    guard.events.clear()
    sys.path.insert(0, ref['dependencies'])
    import numpy as np
    import pandas as pd
    # Publish the earliest usable initialized state before any later setup.
    before = {'state': state(np, pd, guard),
              'origins': {'numpy': np.__file__, 'pandas': pd.__file__}}
    initialized.update(np=np, pd=pd, guard=guard, before=before)
    save(out / 'runtime-initialized.json', before)
    import dateutil
    actual = {'versions': {'numpy': np.__version__, 'pandas': pd.__version__,
                           'dateutil': dateutil.__version__},
              'origins': {'numpy': np.__file__, 'pandas': pd.__file__, 'dateutil': dateutil.__file__},
              'optionalOrigins': {n: None if (s := importlib.util.find_spec(n)) is None else s.origin
                                  for n in ('pytz', 'pyarrow', 'bottleneck', 'numexpr', 'numba')},
              'python': sys.version, 'executable': sys.executable, 'platform': sys.platform,
              'uname': list(os.uname()), 'sysPath': list(sys.path), 'flags': str(sys.flags),
              'SeriesSignature': str(inspect.signature(pd.Series)), 'state': state(np, pd, guard)}
    before['origins']['dateutil'] = dateutil.__file__
    save(out / 'runtime-before.json', actual)
    if actual['versions'] != ref['expectedVersions'] or sys.version_info[:3] != (3, 13, 14):
        raise RuntimeError('Pinned runtime version mismatch')
    if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise RuntimeError('Isolated/noSite/noBytecode required')
    if not all(Path(p).is_relative_to(Path(ref['dependencies'])) for p in actual['origins'].values()):
        raise RuntimeError('Dependency origin mismatch')
    if actual['state']['guardEvents'] or actual['state']['forbiddenLoaded']:
        raise RuntimeError('Forbidden runtime import')
    name = '_oba_independent_weather_oracle'
    helper = packet / 'source/weather_psychrometrics.py'
    spec = importlib.util.spec_from_file_location(name, helper)
    if spec is None or spec.loader is None:
        raise RuntimeError('No helper loader')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    observed = {'path': module.__file__, 'sha256': digest(module.__file__),
                'functions': {n: {'module': getattr(module, n).__module__,
                                 'file': getattr(module, n).__code__.co_filename,
                                 'firstLine': getattr(module, n).__code__.co_firstlineno,
                                 'signature': str(inspect.signature(getattr(module, n)))}
                              for n in ('dewpoint_c_from_db_rh', 'wetbulb_c_stull')}}
    save(out / 'helper-before.json', observed)
    if Path(module.__file__).resolve() != helper.resolve():
        raise RuntimeError('Wrong helper origin')
    return np, pd, module, guard, actual


def postflight(np, pd, guard, before, out):
    actual = state(np, pd, guard)
    actual['origins'] = {name: getattr(sys.modules.get(name), '__file__', None)
                         for name in before['origins']}
    save(out / 'runtime-after.json', actual)
    issues = []
    for key in ('numpyErrors', 'pandasOptions', 'warningFilters'):
        if actual[key] != before['state'][key]:
            issues.append('Changed runtime policy: ' + key)
    if actual['guardEvents'] or actual['forbiddenLoaded']:
        issues.append('Unexpected forbidden import')
    if actual['origins'] != before['origins']:
        issues.append('Changed dependency origin')
    save(out / 'runtime-postflight-verdict.json', {'issues': issues, 'equal': not issues})
    if issues:
        raise RuntimeError('Actual postflight failure: ' + '; '.join(issues))
