"""UNEXECUTED original PostgreSQL query adapter, no detector mathematics.

An owned PostgreSQL17.12 and independently closed environment are mandatory.
Prospective wire-error hand cases are explicitly not original SQL science calls.
"""
import argparse
from decimal import Decimal
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

IDS={'openfdd.sv-range':'SV-RANGE','openfdd.sv-flatline':'SV-FLATLINE',
     'openfdd.sv-spike':'SV-SPIKE','openfdd.sv-stale':'SV-STALE'}
SCHEMAS={
 'history':[('equipment_id','text'),('timestamp_utc','timestamptz'),('operating_status','double precision')],
 'sensor_history':[('equipment_id','text'),('series_id','text'),('sensor_role','text'),('unit','text'),('timestamp_utc','timestamptz'),('value','double precision')],
 'sweep_series':[('equipment_id','text'),('series_id','text'),('sensor_role','text'),('window_start','timestamptz'),('window_end','timestamptz')],
}

def cell(value,kind):
    if value is None:return None
    if kind=='double precision':
        if type(value) is bool:raise ValueError('Boolean is not a typed DOUBLE cell')
        if isinstance(value,dict):
            assert value['kind']=='binary64'
            return struct.unpack('>d',bytes.fromhex(value['bits']))[0]
        return float(value)
    assert type(value) is str
    return value


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--go',required=True,choices=['ORIGINAL_REFERENCE_SOURCE_ONLY'])
    ap.add_argument('--environment',type=Path,required=True)
    ap.add_argument('--manifest',type=Path,required=True)
    ap.add_argument('--dsn',required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args();args.out.mkdir(exist_ok=False)
    env=json.loads(args.environment.read_bytes())
    source=Path(env['sourceRoot']).resolve()
    dependencies=Path(env['dependencyRoot']).resolve()
    assert source.is_dir() and dependencies.is_dir()
    sys.path[:0]=[str(Path(__file__).resolve().parent),str(source),str(dependencies)]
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
    from frozen_inputs import authenticate,WIRE_ONLY_SQL
    manifest,frozen=authenticate(args.manifest)
    import psycopg
    from psycopg.types.numeric import FloatBinaryDumper
    from saved_compare import compare
    entries=[r for r in manifest['files'] if r['path'].endswith('/sql-request.json')]
    with (args.out/'actual-first.jsonl').open('x') as ledger:
        try:
            # Original renderer executes its ORIGINAL catalog/zone helper loading.
            spec=importlib.util.spec_from_file_location('original_render_rule',source/'sql/fdd/render_rule.py')
            renderer=importlib.util.module_from_spec(spec);spec.loader.exec_module(renderer)
            for entry in entries:
                raw=frozen[entry['path']]
                assert len(raw)==entry['bytes'] and hashlib.sha256(raw).hexdigest()==entry['sha256']
                request=json.loads(raw);selected=IDS[request['ruleId']]
                expected_key=(Path(entry['path']).parent/'sql-expected.json').as_posix()
                expected=json.loads(frozen[expected_key])
                folder=args.out/Path(entry['path']).parent;folder.mkdir(parents=True)
                (folder/'request.json').write_bytes(raw)
                if Path(entry['path']).parent.as_posix() in WIRE_ONLY_SQL:
                    assert 'error' in expected
                    # Prospective wire guard cannot be credited as native upstream
                    # scientific evaluation; no fabricated actual is produced.
                    row=dict(caseId=folder.name,scope='wire-contract-only, not executed by source oracle')
                    ledger.write(json.dumps(row)+'\n');ledger.flush()
                    (folder/'not-executed.json').write_text(json.dumps(row)+'\n')
                    continue
                limits=renderer.sweep_catalog.validate_role_limits(request['roleLimits'])
                query=renderer.render(selected,overrides=request['parameters'],role_limits=limits)
                (folder/'original-rendered.sql').write_text(query)
                with psycopg.connect(args.dsn) as conn:
                    conn.adapters.register_dumper(float,FloatBinaryDumper)
                    with conn.cursor() as cur:
                        cur.execute('SHOW data_directory');data_directory=Path(cur.fetchone()[0]).resolve()
                        assert data_directory==Path(env['ownedPgData']).resolve()
                        cur.execute('SHOW server_version');version=cur.fetchone()[0]
                        assert version.startswith('17.12')
                        cur.execute('SHOW TimeZone');assert cur.fetchone()[0]=='UTC'
                        cur.execute('SELECT datcollate,datctype FROM pg_database WHERE datname=current_database()')
                        assert cur.fetchone()==('C','C')
                        cur.execute((source/'sql/fdd/postgres/postgres_helpers.sql').read_text())
                        for table,columns in SCHEMAS.items():
                            cur.execute('CREATE TEMP TABLE '+table+' ('+','.join(name+' '+kind for name,kind in columns)+')')
                            rows=[]
                            for r in request['relations'][table]:
                                assert set(r)=={name for name,kind in columns}
                                rows.append(tuple(cell(r[name],kind) for name,kind in columns))
                            if rows:
                                placeholders=','.join('%b::'+kind for name,kind in columns)
                                cur.executemany('INSERT INTO '+table+' VALUES ('+placeholders+')',rows)
                    # Exactly ONE original query invocation. Binary result preserves
                    # numeric identity; no JSONB/native float preprocessing helper.
                    with conn.cursor(binary=True) as cur:
                        cur.execute(query)
                        names=[d.name for d in cur.description]
                        assert names==['equipment_id','series_id','sensor_role','fault_hours','covered_hours']
                        original=cur.fetchall()
                        def cell_record(v):
                            if isinstance(v,Decimal):return dict(kind='NUMERIC',decimal=str(v))
                            if isinstance(v,float):return dict(kind='binary64',bits=struct.pack('>d',v).hex())
                            return v
                        native=dict(columns=[dict(name=d.name,oid=d.type_code) for d in cur.description],
                            rows=[[cell_record(v) for v in r] for r in original])
                        # Save all original native values/types BEFORE declared JSON
                        # projection, comparison or raising an assertion.
                        (folder/'original-native-rows.json').write_text(json.dumps(native,indent=2)+'\n')
                        rows=[dict(zip(names,[float(v) if isinstance(v,Decimal) else v for v in r])) for r in original]
                    conn.rollback()
                envelope=dict(profileId=request['profileId'],policyId='openfdd-sensor-sweeps-16b34032-pg17.12-v1',rows=rows)
                output=(json.dumps(envelope,ensure_ascii=True,allow_nan=False)+'\n').encode()
                (folder/'actual.json').write_bytes(output)
                ledger.write(json.dumps(dict(caseId=folder.name,inputSha256=entry['sha256'],actualHex=output.hex(),serverVersion=version))+'\n')
                ledger.flush()
                errors=compare(envelope,expected)
                (folder/'comparison.json').write_text(json.dumps(errors,indent=2)+'\n')
                if errors:raise AssertionError('Original/hand mismatch; native first body retained')
        except BaseException as error:
            diag=getattr(error,'diag',None)
            details={key:getattr(diag,key,None) if diag is not None else None for key in [
                'severity','message_primary','message_detail','message_hint','context',
                'schema_name','table_name','column_name','datatype_name','constraint_name']}
            native_error=dict(exceptionClass=type(error).__module__+'.'+type(error).__name__,
                message=str(error),sqlstate=getattr(error,'sqlstate',None),diagnostic=details)
            (args.out/'first-native-error.json').write_text(json.dumps(native_error,indent=2)+'\n')
            (args.out/'first-error.txt').write_text(traceback.format_exc());raise
        finally:
            assert verify(Path(env['sourceRoot']).resolve(),Path(env['sourceManifest']))==source_before
            assert verify(Path(env['dependencyRoot']).resolve(),Path(env['dependencyManifest']))==deps_before
            loaded={name:str(Path(v.__file__).resolve()) for name,v in sys.modules.items() if getattr(v,'__file__',None)}
            (args.out/'actual-loaded-files.json').write_text(json.dumps(loaded,indent=2)+'\n')
    return 0

if __name__=='__main__':raise SystemExit(main())
