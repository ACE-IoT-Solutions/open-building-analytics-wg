"""Actual production VPACC binary DOUBLE transport, no detector/primitive calls."""
import hashlib,json,struct,sys
from pathlib import Path
from vpacc.engine import connect,relation,fetch
B=Path(__file__).parent;p=Path('/tmp/oba-apar-sql-first-20261217/authority/docs/evidence/apar-sql-native-20261217/_generated/transport-controls-before.json');raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='cc71e7cfc4338961640e5198008b93581f7fa79a996c593ac0486b3531bad43c';controls=json.loads(raw)['inputBits'];assert len(controls)==6
backend=sys.argv[1];dsn=(B/'owned-dsn.txt').read_text() if backend=='postgres' else None
with connect(backend,dsn) as c:
 relation(c,backend,'transport_control',('id','value'),('TEXT','DOUBLE PRECISION'),[(r['id'],struct.unpack('>d',bytes.fromhex(r['bits']))[0]) for r in controls])
 query="SELECT id,value,pg_typeof(value)::TEXT AS native_type,encode(float8send(value),'hex') AS native_bits FROM transport_control ORDER BY id" if backend=='postgres' else 'SELECT id,value,typeof(value) AS native_type FROM transport_control ORDER BY id'
 rows=fetch(c,backend,query)
 actual=[dict(id=r['id'],fetchedBits=struct.pack('>d',r['value']).hex(),nativeType=r['native_type'],nativeBits=r.get('native_bits')) for r in rows]
with (B/(backend+'-input6-first.json')).open('x') as f:json.dump(dict(controls=controls,sourcePath=str(p),sourceSha256=hashlib.sha256(raw).hexdigest(),query=query,records=actual),f,indent=2)
assert len(actual)==6 and {r['id'] for r in actual}=={r['id'] for r in controls}
expected={r['id']:r['bits'] for r in controls}
for r in actual:
 assert r['fetchedBits']==expected[r['id']]
 assert r['nativeType']==('double precision' if backend=='postgres' else 'DOUBLE')
 if backend=='postgres':assert r['nativeBits']==expected[r['id']]
print('Actual input6 PASS',backend)
