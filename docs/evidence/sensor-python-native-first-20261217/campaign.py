"""FIRST private native124, actual project dependency context, no upstream imports."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import pickle
import struct
import sys
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hand_compare import compare as original_hand_compare

EXPECTED_MANIFEST='77cbc5962d24009723bdc48e7418ca8dde7bf6fab188a69b361fd1be39fdce54'


def verify(root,manifest):
    expected=json.loads(manifest.read_bytes())
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    assert actual==set(expected)
    for name,row in expected.items():
        p=root/name
        assert not p.is_symlink()
        raw=p.read_bytes();assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],name
        assert p.stat().st_mode&0o777==row['mode']
    return expected


def compare(actual,expected,path='',hand_hours=False):
    if hand_hours:
        return original_hand_compare(actual, expected, path)
    if type(actual) is not type(expected):return [path+': kind differs']
    if isinstance(expected,float):
        if not math.isfinite(actual) or not math.isfinite(expected):return [path+': nonfinite JSON number']
        bits=struct.pack('>d',actual)==struct.pack('>d',expected)
        key=path.rsplit('/',1)[-1]
        if hand_hours and key in {'fault_hours','covered_hours','silence_hours'}:
            if actual==0.0 and expected==0.0:return [] if bits else [path+': signed zero differs']
            return [] if abs(actual-expected)<=1e-12 else [path+': original hand-hour tolerance exceeded']
        return [] if bits else [path+': binary64 differs']
    if isinstance(expected,dict):
        if actual.keys()!=expected.keys():return [path+': keys differ']
        return [issue for key in expected for issue in compare(actual[key],expected[key],
            path+'/'+key.replace('~','~0').replace('/','~1'),hand_hours)]
    if isinstance(expected,list):
        if len(actual)!=len(expected):return [path+': array length differs']
        return [issue for position,(a,e) in enumerate(zip(actual,expected,strict=True))
                for issue in compare(a,e,path+'/'+str(position),hand_hours)]
    return [] if actual==expected else [path+': value differs']


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--context',type=Path,required=True)
    parser.add_argument('--expected',type=Path,required=True);parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--selection',type=Path)
    parser.add_argument('--selection-sha256')
    parser.add_argument('--reuse-guards',type=Path)
    parser.add_argument('--guards-sha256')
    parser.add_argument('--go',choices=['FIRST_NATIVE_PANDAS124'],required=True)
    args=parser.parse_args();args.out.mkdir(exist_ok=False)
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization==0 and not sys.flags.ignore_environment
    source=args.context/'source';deps=args.context/'dependencies'
    before_source=verify(source,args.context/'source-MANIFEST.json')
    before_deps=verify(deps,args.context/'dependency-MANIFEST.json')
    manifest_raw=(args.expected/'MANIFEST.json').read_bytes()
    assert hashlib.sha256(manifest_raw).hexdigest()==EXPECTED_MANIFEST
    manifest=json.loads(manifest_raw);assert len(manifest['cases'])==124
    frozen=[]
    for row in manifest['cases']:
        values=[]
        for key in ['request','expected']:
            entry=row[key];raw=Path(entry['path']).read_bytes()
            assert len(raw)==entry['bytes'] and hashlib.sha256(raw).hexdigest()==entry['sha256']
            values.append(raw)
        frozen.append((row,*values))
    if args.selection is not None:
        selected_raw=args.selection.read_bytes()
        assert hashlib.sha256(selected_raw).hexdigest()==args.selection_sha256
        selected=json.loads(selected_raw)
        assert selected['parentManifestSha256']==EXPECTED_MANIFEST
        ids=[row['id'] for row in selected['cases']]
        start=selected.get('startOrdinal',1)
        assert type(start) is int and start in [1,21]
        assert len(ids)==124-start and len(set(ids))==len(ids)
        assert ids==[row['id'] for row in manifest['cases'][start:]]
        assert selected['cases']==manifest['cases'][start:]
        frozen=[item for item in frozen if item[0]['id'] in ids]
    sys.path[:0]=[str(source/'packages/python/src'),str(deps)]
    events=[]
    def audit(event,details):
        if event=='import' and details:
            name=str(details[0]);events.append(dict(event=event,name=name))
            if name=='open_fdd' or name.startswith('open_fdd.') or name.startswith('open_building_analytics.legacy'):
                raise RuntimeError('Upstream/foreign detector import forbidden')
        if event in {'subprocess.Popen','os.system','socket.connect'}:
            raise RuntimeError('Native campaign cannot call external runtime/network')
    sys.addaudithook(audit)
    completed=0
    try:
        import numpy as np
        import pandas as pd
        from open_building_analytics.sensor_sweeps import public
        from open_building_analytics.sensor_sweeps.contracts import PROFILES
        assert "open_building_analytics.sensor_sweeps.engine" not in sys.modules
        assert pd.__version__=='2.3.3' and np.__version__=='2.3.4'
        (args.out/'actual-runtime.json').write_text(json.dumps(dict(pandas=pd.__version__,numpy=np.__version__,
            python=sys.version,executable=sys.executable,sysPath=sys.path),indent=2)+'\n')
        if args.reuse_guards is not None:
            guard_raw=args.reuse_guards.read_bytes()
            assert hashlib.sha256(guard_raw).hexdigest()==args.guards_sha256
            guards=json.loads(guard_raw)
            assert len(guards)==4 and all(r['touches']==0 and r['actual']['error']['code']=='not_implemented' for r in guards)
            (args.out/'inherited-default4-NIM.json').write_bytes(guard_raw)
        else:
            guards=[]
            for rule,profile in PROFILES.items():
                counter={'touches':0}
                def touch(*arguments,**keywords):
                    counter['touches']+=1
                    raise AssertionError('Unavailable payload touched')
                class Poison:
                    __bytes__=touch
                    __str__=touch
                    __bool__=touch
                    __len__=touch
                    __iter__=touch
                    __getitem__=touch
                    __call__=touch
                    __getattribute__=touch
                actual=public.evaluate_sensor_sweep_json(rule,profile,Poison())
                guards.append(dict(rule=rule,actual=actual,touches=counter['touches']))
                assert actual['error']['code']=='not_implemented' and counter['touches']==0
                assert 'open_building_analytics.sensor_sweeps.engine' not in sys.modules
            (args.out/'default4-NIM.json').write_text(json.dumps(guards,indent=2)+'\n')
        from open_building_analytics.sensor_sweeps.engine import evaluate_request
        from open_building_analytics.sensor_sweeps.lexical import loads
        with (args.out/'actual-first.jsonl').open('x') as ledger:
            for row,raw,expected_raw in frozen:
                case=args.out/row['id'];case.mkdir(parents=True)
                (case/'request.json').write_bytes(raw);(case/'expected.json').write_bytes(expected_raw)
                request=loads(raw)
                # One native request evaluation. No original/foreign detector called.
                actual=evaluate_request(request['ruleId'],request)
                with (case/'native-return.pickle').open('xb') as stream:pickle.dump(actual,stream,protocol=5)
                encoded=(json.dumps(actual,ensure_ascii=True,allow_nan=False)+'\n').encode()
                (case/'actual.json').write_bytes(encoded)
                ledger.write(json.dumps(dict(caseId=row['id'],requestSha256=row['request']['sha256'],
                    expectedSha256=row['expected']['sha256'],actualSha256=hashlib.sha256(encoded).hexdigest()))+'\n')
                ledger.flush()
                errors=compare(json.loads(encoded),json.loads(expected_raw),hand_hours=row['id'].startswith('original44/'))
                (case/'comparison.json').write_text(json.dumps(errors,indent=2)+'\n')
                if errors:raise AssertionError('FIRST genuine native/source mismatch: '+row['id']+' '+errors[0])
                completed+=1
        (args.out/'complete.json').write_text(json.dumps(dict(requests=completed,allComparisonsPassed=True,
            defaultNIMGuardsNewlyExecuted=0 if args.reuse_guards else 4,
            defaultNIMGuardsInherited=4 if args.reuse_guards else 0,
            installedOrAdmissionClaim=False,upstreamCalls=0),indent=2)+'\n')
    except BaseException:
        (args.out/'first-error.txt').write_text(traceback.format_exc());raise
    finally:
        for row,request_raw,expected_raw in frozen:
            assert Path(row['request']['path']).read_bytes()==request_raw
            assert Path(row['expected']['path']).read_bytes()==expected_raw
        assert verify(source,args.context/'source-MANIFEST.json')==before_source
        assert verify(deps,args.context/'dependency-MANIFEST.json')==before_deps
        loaded={name:str(Path(module.__file__).resolve()) for name,module in sys.modules.items()
                if getattr(module,'__file__',None)}
        (args.out/'loaded-files.json').write_text(json.dumps(loaded,indent=2)+'\n')
        (args.out/'audit-imports.json').write_text(json.dumps(events,indent=2)+'\n')
        (args.out/'partial.json').write_text(json.dumps(dict(completed=completed))+'\n')


if __name__=='__main__':main()
