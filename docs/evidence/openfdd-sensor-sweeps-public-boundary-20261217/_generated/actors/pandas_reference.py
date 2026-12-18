"""UNEXECUTED original-source reference adapter; no detector mathematics.

Only Root GO may invoke this file after immutable dependency/import preflight.
"""
import argparse
import hashlib
import importlib
import json
import math
import pickle
from pathlib import Path
import struct
import sys
import traceback

IDS = {'openfdd.sv-range':'SV-RANGE','openfdd.sv-flatline':'SV-FLATLINE',
       'openfdd.sv-spike':'SV-SPIKE','openfdd.sv-stale':'SV-STALE'}

def scalar(value):
    if not isinstance(value,dict):return value
    kind=value['kind']
    if kind=='binary64':return struct.unpack('>d',bytes.fromhex(value['bits']))[0]
    if kind=='integer':return int(value['decimal'])
    if kind=='decimal':return float(value['lexeme'])
    raise ValueError('Unknown explicitly tagged scalar')


def frame(pd,np,request_frame,limits_module):
    spec=request_frame['index']
    if spec['kind']=='datetime':
        ticks=[-(1<<63) if t is None else int(t) for t in spec['ticks']]
        a=np.asarray(ticks,dtype='int64').view('datetime64['+spec['unit']+']')
        index=pd.DatetimeIndex(a,tz=spec['timezone'])
    elif spec['kind']=='non_datetime':
        index=pd.Index([scalar(v) for v in spec['values']],dtype=spec['dtype'])
    else:raise ValueError('Unknown declared index kind')
    data={name:pd.Series([scalar(v) for v in col['values']],index=index,dtype=col['dtype'])
          for name,col in request_frame['columns'].items()}
    d=pd.DataFrame(data,index=index)
    attrs=dict(request_frame['attributes'])
    if 'sweep_limits' in attrs:
        attrs['sweep_limits']=limits_module.validate_role_limits(attrs['sweep_limits'])
    d.attrs.update(attrs)
    return d


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--go',required=True,choices=['ORIGINAL_REFERENCE_SOURCE_ONLY'])
    ap.add_argument('--environment',required=True,type=Path)
    ap.add_argument('--manifest',required=True,type=Path)
    ap.add_argument('--out',required=True,type=Path)
    args=ap.parse_args()
    args.out.mkdir(exist_ok=False)
    env=json.loads(args.environment.read_bytes())
    # Environment is independently prepared/pinned before this source actor.
    # No metadata package stubs or monkeypatches; ordinary original imports.
    roots=[Path(env['sourceRoot']),Path(env['dependencyRoot'])]
    for p in roots:assert p.is_absolute() and p.is_dir()
    sys.path[:0]=[str(Path(__file__).resolve().parent)]+[str(p) for p in roots]
    def audit(event,details):
        if event=='import' and details and str(details[0]).split('.')[0] in {
            'open_building_analytics','packages','conformance'}:
            raise RuntimeError('Foreign OBA implementation import refused')
    sys.addaudithook(audit)
    from preflight_imports import verify
    source_before=verify(Path(env['sourceRoot']).resolve(),Path(env['sourceManifest']))
    deps_before=verify(Path(env['dependencyRoot']).resolve(),Path(env['dependencyManifest']))
    preflight=Path(env['preflightReceipt'])
    assert hashlib.sha256(preflight.read_bytes()).hexdigest()==env['preflightSha256']
    from frozen_inputs import authenticate
    manifest,frozen=authenticate(args.manifest)
    originals=args.manifest.parent
    rows=[r for r in manifest['files'] if r['path'].endswith('/pandas-request.json')]
    with (args.out/'actual-first.jsonl').open('x') as ledger:
        try:
            pd=importlib.import_module('pandas')
            np=importlib.import_module('numpy')
            runner=importlib.import_module('open_fdd.rules.runner')
            cb=importlib.import_module('open_fdd.rules.cookbook_catalog')
            limits=importlib.import_module('open_fdd.rules.sensor_sweep_catalog')
            evidence=importlib.import_module('open_fdd.rules.evidence')
            # No site-packages outside the explicitly owned dependency copy.
            for name,module in list(sys.modules.items()):
                filename=getattr(module,'__file__',None)
                if filename and 'site-packages' in Path(filename).parts:
                    assert Path(filename).resolve().is_relative_to(roots[1].resolve()), (name,filename)
            origin=Path(runner.__file__).resolve()
            assert origin.is_relative_to(roots[0].resolve())
            for entry in rows:
                raw=frozen[entry['path']]
                assert len(raw)==entry['bytes'] and hashlib.sha256(raw).hexdigest()==entry['sha256']
                request=json.loads(raw)
                selected=IDS[request['ruleId']]
                case=args.out/Path(entry['path']).parent
                case.mkdir(parents=True)
                (case/'request.json').write_bytes(raw)
                result=[]
                for frame_index,spec in enumerate(request['frames']):
                    d=frame(pd,np,spec,limits)
                    weather=frame(pd,np,spec['weather'],limits) if spec['weather'] is not None else None
                    # The ONLY original rule invocation in this adapter.
                    actual=runner.run_cookbook_rule(cb.RULES_BY_ID[selected],d,
                        equipment_id=spec['equipmentId'],equipment_kind=spec['equipmentKind'],
                        equipment_type=spec['equipmentType'],site_id=spec['siteId'],
                        building_id=spec['buildingId'],poll_seconds=scalar(spec['pollSeconds']),
                        params_by_rule=request['paramsByRule'],weather=weather,**request['context'])
                    # Trusted local original object, saved BEFORE any projection,
                    # debug assertion, dtype assertion or to_dict serialization.
                    # Never load an untrusted pickle.
                    with (case/('frame-'+str(frame_index).zfill(5)+'-RuleResult.pickle')).open('xb') as snapshot:
                        pickle.dump(actual,snapshot,protocol=5)
                        snapshot.flush()
                    body=actual.to_dict()
                    def booleans(s):
                        if s is None:return None
                        values=[]
                        for value in s.tolist():
                            if value is None or value is pd.NA or value is pd.NaT:
                                values.append(None)
                            elif isinstance(value,(bool,np.bool_)):
                                values.append(bool(value))
                            elif isinstance(value,(float,np.floating)) and math.isnan(float(value)):
                                values.append(None)
                            else:
                                raise TypeError('Original mask nonmissing cell is not Boolean')
                        return values
                    plots={k:[evidence.json_safe(v) for v in s.tolist()] for k,s in actual.plot_series.items()}
                    if actual.debug is not None:
                        raise RuntimeError('Unexpected original debug frame; preserve, do not drop')
                    result.append(dict(result=body,index=spec['index'],raw=booleans(actual.raw_fault),
                        confirmed=booleans(actual.confirmed_fault),plotSeries=plots,debug=None))
                envelope=dict(profileId=request['profileId'],policyId='openfdd-sensor-sweeps-16b34032-pandas-product-v1',results=result)
                output=(json.dumps(envelope,ensure_ascii=True,allow_nan=False)+'\n').encode()
                (case/'actual.json').write_bytes(output)
                ledger.write(json.dumps(dict(caseId=case.name,inputSha256=entry['sha256'],actualHex=output.hex()))+'\n')
                ledger.flush()
                # Separate saved-only comparator owns independent complete expected
                # verification. This actor must stop on its first mismatch before
                # further cases; a reviewed comparator hook is required before GO.
                expected_key=(Path(entry['path']).parent/'pandas-expected.json').as_posix()
                expected=json.loads(frozen[expected_key])
                compare=importlib.import_module('saved_compare')
                errors=compare.compare(envelope,expected)
                (case/'comparison.json').write_text(json.dumps(errors,indent=2)+'\n')
                if errors:raise AssertionError('Original/hand mismatch; first native body retained')
        except BaseException:
            (args.out/'first-error.txt').write_text(traceback.format_exc())
            raise
        finally:
            assert verify(Path(env['sourceRoot']).resolve(),Path(env['sourceManifest']))==source_before
            assert verify(Path(env['dependencyRoot']).resolve(),Path(env['dependencyManifest']))==deps_before
            loaded={k:str(Path(v.__file__).resolve()) for k,v in sys.modules.items()
                    if getattr(v,'__file__',None)}
            (args.out/'actual-loaded-files.json').write_text(json.dumps(loaded,indent=2)+'\n')
    return 0

if __name__=='__main__':raise SystemExit(main())
