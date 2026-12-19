"""Additional original-source observer. No native OBA candidate imports/calls."""
import argparse
import hashlib
import importlib
import json
import math
from pathlib import Path
import pickle
import sys
import traceback


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--environment', required=True, type=Path)
    parser.add_argument('--requests', required=True, type=Path)
    parser.add_argument('--manifest-sha256', required=True)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--go', required=True, choices=['ORIGINAL_REFERENCE_ADDITIONAL_SOURCE_ONLY'])
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    env = json.loads(args.environment.read_bytes())
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization == 0 and not sys.flags.ignore_environment
    # Reuse reviewed construction/verification helpers as observer source only.
    actors = Path('/tmp/oba-openfdd-sensor-reference-first-20261217/actors')
    source, deps = Path(env['sourceRoot']).resolve(), Path(env['dependencyRoot']).resolve()
    sys.path[:0] = [str(Path(__file__).resolve().parent), str(actors), str(source), str(deps)]
    from index_records import result_indices
    from preflight_imports import verify
    from pandas_reference import frame, IDS
    before_source = verify(source, Path(env['sourceManifest']))
    before_deps = verify(deps, Path(env['dependencyManifest']))
    manifest_raw = (args.requests / 'MANIFEST.json').read_bytes()
    assert hashlib.sha256(manifest_raw).hexdigest() == args.manifest_sha256
    manifest = json.loads(manifest_raw)
    frozen = {}
    for entry in manifest['cases']:
        raw = (args.requests / entry['path']).read_bytes()
        assert len(raw) == entry['bytes'] and hashlib.sha256(raw).hexdigest() == entry['sha256']
        frozen[entry['id']] = raw
    preflight = Path(env['preflightReceipt'])
    assert hashlib.sha256(preflight.read_bytes()).hexdigest() == env['preflightSha256']
    def audit(event, details):
        if event == 'import' and details and str(details[0]).split('.')[0] in {
            'open_building_analytics', 'conformance', 'packages'}:
            raise RuntimeError('Candidate/foreign OBA import refused')
    sys.addaudithook(audit)
    completed = 0
    errors = 0
    try:
        pd, np = importlib.import_module('pandas'), importlib.import_module('numpy')
        runner = importlib.import_module('open_fdd.rules.runner')
        cb = importlib.import_module('open_fdd.rules.cookbook_catalog')
        limits = importlib.import_module('open_fdd.rules.sensor_sweep_catalog')
        evidence = importlib.import_module('open_fdd.rules.evidence')
        def masks(series):
            if series is None:
                return None
            result = []
            for value in series.tolist():
                if value is None or value is pd.NA or value is pd.NaT:
                    result.append(None)
                elif isinstance(value, (bool, np.bool_)):
                    result.append(bool(value))
                elif isinstance(value, (float, np.floating)) and math.isnan(float(value)):
                    result.append(None)
                else:
                    raise TypeError('Unexpected non-Boolean original mask')
            return result
        with (args.out / 'actual-first.jsonl').open('x') as ledger:
            for entry in manifest['cases']:
                case = args.out / entry['id']
                case.mkdir()
                raw = frozen[entry['id']]
                (case / 'request.json').write_bytes(raw)
                request = json.loads(raw)
                result = []
                original_error = None
                for i, spec in enumerate(request['frames']):
                    d = frame(pd, np, spec, limits)
                    weather = frame(pd, np, spec['weather'], limits) if spec['weather'] is not None else None
                    try:
                        actual = runner.run_cookbook_rule(cb.RULES_BY_ID[IDS[request['ruleId']]], d,
                            equipment_id=spec['equipmentId'], equipment_kind=spec['equipmentKind'],
                            equipment_type=spec['equipmentType'], site_id=spec['siteId'],
                            building_id=spec['buildingId'], poll_seconds=spec['pollSeconds'],
                            params_by_rule=request['paramsByRule'], weather=weather, **request['context'])
                    except Exception as error:
                        original_error = dict(sourceType=type(error).__module__+'.'+type(error).__name__,
                                              phase='original-call', message=str(error))
                        (case / 'original-error.json').write_text(json.dumps(original_error, indent=2)+'\n')
                        (case / 'original-error.traceback').write_text(traceback.format_exc())
                        if type(error).__name__ not in entry['allowedSourceErrors']:
                            raise
                        errors += 1
                        break
                    # Before projection, serialization, mask assertions or any other access.
                    with (case / ('frame-'+str(i)+'.pickle')).open('xb') as stream:
                        pickle.dump(actual, stream, protocol=5)
                        stream.flush()
                    (case / ('frame-'+str(i)+'-actual-indices.json')).write_text(
                        json.dumps(result_indices(actual,pd,np), indent=2)+'\n')
                    try:
                        body = actual.to_dict()
                    except Exception as error:
                        original_error = dict(sourceType=type(error).__module__+'.'+type(error).__name__,
                            phase='original-result-projection', message=str(error))
                        (case / 'original-projection-error.json').write_text(json.dumps(original_error,indent=2)+'\n')
                        (case / 'original-projection-error.traceback').write_text(traceback.format_exc())
                        if type(error).__name__ not in entry['allowedSourceErrors']:
                            raise
                        errors += 1
                        break
                    assert len(body) == 16
                    if actual.debug is not None:
                        raise RuntimeError('Unexpected debug data: original pickle retained')
                    result.append(dict(result=body, index=spec['index'], raw=masks(actual.raw_fault),
                                       confirmed=masks(actual.confirmed_fault), debug=None,
                                       plotSeries={k:[evidence.json_safe(v) for v in s.tolist()]
                                                   for k,s in actual.plot_series.items()}))
                envelope = dict(profileId=request['profileId'],
                    policyId='openfdd-sensor-sweeps-16b34032-pandas-product-v1', results=result)
                if original_error is not None:
                    envelope = dict(sourceRefusal=original_error, disposition='OBSERVED_SOURCE_EXCEPTION_REVIEW_REQUIRED')
                output = (json.dumps(envelope, ensure_ascii=True, allow_nan=False)+'\n').encode()
                (case / 'original-actual.json').write_bytes(output)
                ledger.write(json.dumps(dict(caseId=entry['id'], inputSha256=entry['sha256'],
                    actualSha256=hashlib.sha256(output).hexdigest(), actualHex=output.hex()))+'\n')
                ledger.flush()
                completed += 1
        (args.out / 'complete.json').write_text(json.dumps(dict(cases=completed, originalSourceErrors=errors,
            candidateCalls=0, requestsManifestSha256=args.manifest_sha256), indent=2)+'\n')
    except BaseException:
        (args.out / 'first-error.txt').write_text(traceback.format_exc())
        raise
    finally:
        assert verify(source, Path(env['sourceManifest'])) == before_source
        assert verify(deps, Path(env['dependencyManifest'])) == before_deps
        loaded = {k:str(Path(v.__file__).resolve()) for k,v in sys.modules.items()
                  if getattr(v, '__file__', None)}
        (args.out / 'actual-loaded-files.json').write_text(json.dumps(loaded, indent=2)+'\n')


if __name__ == '__main__':
    main()
