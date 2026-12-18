"""UNEXECUTED metadata-only proposal: Python startup environment, no SDK imports."""

import hashlib
import json
import os
import sys


EXPECTED = {
    'PATH': '/usr/bin:/bin',
    'TZ': 'UTC',
    'LC_ALL': 'C',
    'PYTHONHASHSEED': '0',
    'PYTHONNOUSERSITE': '1',
    'PYTHONDONTWRITEBYTECODE': '1',
    'PYTHONTZPATH': '/tmp/oba-sensor-native-source-runtime-prototype-first-20261218/owned-tzif',
    'OPENBLAS_NUM_THREADS': '1',
    'OMP_NUM_THREADS': '1',
    'MKL_NUM_THREADS': '1',
    'NUMEXPR_NUM_THREADS': '1',
    'VECLIB_MAXIMUM_THREADS': '1',
}

assert sys.argv[1:] == ['--go', 'ROOT_REVIEWED_STARTUP_ENVIRONMENT_OBSERVATION']
print(json.dumps({
    'scope': 'STARTUP_ENVIRONMENT_ONLY_NO_DEPENDENCY_IMPORTS',
    'expectedKeysActualValues': {key: os.environ.get(key) for key in EXPECTED},
    'unexpectedKeyNamesOnly': sorted(set(os.environ) - set(EXPECTED)),
    'unexpectedValuesMetadataOnly': {
        key: {'utf8Bytes': len(os.fsencode(os.environ[key])),
              'sha256': hashlib.sha256(os.fsencode(os.environ[key])).hexdigest()}
        for key in sorted(set(os.environ) - set(EXPECTED))
    },
    'flags': repr(sys.flags),
    'executable': sys.executable,
    'initialSysPath': sys.path,
    'knownScientificLibrariesImported': sorted(set(sys.modules) & {
        'numpy', 'pandas', 'dateutil', 'zoneinfo', 'open_building_analytics', 'open_fdd'}),
}, indent=2), flush=True)
