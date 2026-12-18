import json,psycopg
from pathlib import Path
b=Path(__file__).parent
with psycopg.connect((b/'owned-dsn.txt').read_text()) as c:r=c.execute("SELECT version(),current_user,current_database(),inet_server_addr()::text,current_setting('data_directory'),current_setting('port'),current_setting('listen_addresses'),current_setting('shared_buffers'),current_setting('max_connections'),current_setting('TimeZone')").fetchone()
with (b/'owned-server-guard-first.json').open('x') as f:json.dump(list(r),f,indent=2)
assert '17.12' in r[0] and r[1:4]==('oba_vpacc_sql','postgres',None)
assert Path(r[4]).resolve()==(b/'db').resolve()
assert r[5:]==('55456','','16MB','10','UTC'),r
print('Owned server guard PASS')
