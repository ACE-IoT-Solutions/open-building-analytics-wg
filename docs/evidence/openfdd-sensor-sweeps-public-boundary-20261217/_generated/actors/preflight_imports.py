"""UNEXECUTED exact context/import witness; no FDD entry points invoked."""
import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import sys
import sysconfig
import traceback


def verify(root,manifest):
    assert root.is_absolute() and root.is_dir()
    expected=json.loads(manifest.read_bytes())['members']
    actual={p.relative_to(root).as_posix() for p in root.rglob('*')
            if (p.is_file() or p.is_symlink()) and '__pycache__' not in p.parts}
    assert actual==set(expected)
    for name,row in expected.items():
        path=root/name
        assert not Path(name).is_absolute() and '..' not in Path(name).parts
        if row['mode']=='120000':
            assert path.is_symlink() and path.readlink().as_posix()==row['target']
            assert path.resolve().is_relative_to(root)
            raw=path.readlink().as_posix().encode()
        else:
            assert not path.is_symlink()
            raw=path.read_bytes()
        assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
    return expected


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--go',required=True,choices=['ORIGINAL_REFERENCE_SOURCE_ONLY'])
    ap.add_argument('--environment',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--manifest',type=Path,required=True)
    args=ap.parse_args();args.out.mkdir(exist_ok=False)
    env=json.loads(args.environment.read_bytes())
    source=Path(env['sourceRoot']).resolve();deps=Path(env['dependencyRoot']).resolve()
    before_source=verify(source,Path(env['sourceManifest']))
    before_deps=verify(deps,Path(env['dependencyManifest']))
    assert os.environ.get('TZ')=='UTC' and os.environ.get('LC_ALL')=='C'
    assert os.environ.get('PYTHONHASHSEED')=='0'
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization==0 and not sys.flags.ignore_environment
    assert 'PYTHONPATH' not in os.environ and 'PYTHONHOME' not in os.environ
    actor=Path(__file__).resolve().parent
    sys.path[:0]=[str(actor),str(source),str(deps)]
    from frozen_inputs import authenticate
    authenticated,frozen_hand=authenticate(args.manifest)
    records=[]
    def audit(event,details):
        if event=='import':
            name=str(details[0]) if details else ''
            records.append(dict(event=event,name=name))
            if name.split('.')[0] in {'open_building_analytics','packages','conformance'}:
                raise RuntimeError('Foreign OBA import refused')
        elif event=='open' and details:
            records.append(dict(event=event,path=str(details[0])))
    sys.addaudithook(audit)
    try:
        for name in ['numpy','pandas','openpyxl','yaml','rdflib',
                     'open_fdd','open_fdd.rules.runner','open_fdd.rules.evidence',
                     'open_fdd.rules.sensor_sweep_catalog','psycopg']:
            importlib.import_module(name)
        stdlib=Path(sysconfig.get_path('stdlib')).resolve()
        loaded={}
        for name,module in list(sys.modules.items()):
            raw=getattr(module,'__file__',None)
            if not raw or not Path(raw).is_absolute():continue
            path=Path(raw).resolve();loaded[name]=str(path)
            own=any(path.is_relative_to(r) for r in [source,deps,actor])
            standard=path.is_relative_to(stdlib) and 'site-packages' not in path.parts
            assert own or standard,(name,str(path))
        assert verify(source,Path(env['sourceManifest']))==before_source
        assert verify(deps,Path(env['dependencyManifest']))==before_deps
        (args.out/'complete.json').write_text(json.dumps(dict(
            scope='original imports only; zero FDD/SQL/evaluator calls',python=sys.version,
            executable=sys.executable,loaded=loaded,sysPath=list(sys.path),
            interpreterFlags=dict(safe_path=sys.flags.safe_path,no_site=sys.flags.no_site,
                dont_write_bytecode=sys.flags.dont_write_bytecode,
                hash_randomization=sys.flags.hash_randomization,
                ignore_environment=sys.flags.ignore_environment),
            hashWitness=hash('openfdd-reference16b'),sourceFiles=len(before_source),
            dependencyFiles=len(before_deps),authenticatedHandFiles=len(frozen_hand),
            authenticatedHandPairs=44),indent=2)+'\n')
    except BaseException:
        (args.out/'first-error.txt').write_text(traceback.format_exc());raise
    finally:
        (args.out/'imports-file-opens.json').write_text(json.dumps(records,indent=2)+'\n')
    return 0

if __name__=='__main__':raise SystemExit(main())
