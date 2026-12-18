"""Synthetic normal-CLI scope residue regression; no SDK/scientific imports."""

import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('frozen_observer', HERE / 'observer_core.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def function(namespace, source, name):
    exec(compile(source, '<synthetic-normal-cli>', 'exec'), namespace)
    return namespace[name]


output = HERE / 'normal-after-fcu'
output.mkdir()
observer = module.Observer(output, [{'ruleId': 'g36.mzvav.fc01', 'caseId': 'current-case'}])
events = []
native = function({'__name__': 'open_building_analytics.engine', 'events': events},
                  "def run():\n    events.append('native-return')\n    return {'raw':[False]}\n", 'run')
compare = function({'__name__': '__main__', 'events': events},
                   "def compare(actual,expected):\n    events.append('compare')\n    return []\n", 'compare')
main = function({'__name__': '__main__', 'run': native, 'compare': compare},
    "def main():\n"
    "    card={'id':'g36.mzvav.fc01','pipeline':{}}\n"
    "    literal={'id':'stale-fcu-case','request':{},'expected':{}}\n"
    "    case={'id':'current-case','expected':{'raw':[False]}}\n"
    "    actual=run()\n"
    "    errors=compare(actual,case['expected'])\n"
    "    return errors\n", 'main')
failure = None
try:
    sys.setprofile(observer.profile)
    main()
except BaseException as error:
    failure = {'type': type(error).__name__, 'message': str(error)}
finally:
    sys.setprofile(None)
    observer.close()
result = {'events': events, 'failure': failure, 'compared': observer.count,
          'opaqueFiles': [str(p.relative_to(output)) for p in output.rglob('*.pickle')],
          'scope': 'Synthetic functions only, no project evaluations'}
(HERE / 'observed.json').write_text(json.dumps(result, indent=2) + '\n')
assert failure is None, result
assert events == ['native-return', 'compare'] and observer.count == 1
assert result['opaqueFiles']
(HERE / 'complete.json').write_text(json.dumps({'controls': 1, 'syntheticOnly': True}) + '\n')
