"""One portability invocation owns both fresh ordinary runs; no duplicate cohort."""
import hashlib,json,os,subprocess
from pathlib import Path
B=Path(__file__).parent;ROOT=B/'root-source';PG=Path('/opt/homebrew/opt/postgresql@17/bin');PY=B/'production-env/bin/python';MAIN=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/bin/python3.13');APAR=Path('/tmp/oba-apar-sql-production-first-20261217/production-env/bin/python')
env=dict(os.environ,PYTHONOPTIMIZE='0',TMPDIR=str(B/'tmp'),OBA_APAR_SQL_PYTHON=str(APAR),OBA_VPACC_SQL_PYTHON=str(PY));env.pop('PYTHONPATH',None)
def save(p,x):
 with p.open('x') as f:json.dump(x,f,indent=2);f.write('\n')
def run(label,args,cwd=B):
 args=list(map(str,args));save(B/'commands'/(label+'.json'),dict(argv=args,cwd=str(cwd),envOverrides={k:env[k] for k in ('OBA_APAR_SQL_PYTHON','OBA_VPACC_SQL_PYTHON')},launcherSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
 with (B/'logs'/(label+'.stdout')).open('xb') as o,(B/'logs'/(label+'.stderr')).open('xb') as e:p=subprocess.run(args,cwd=cwd,env=env,stdout=o,stderr=e)
 save(B/'commands'/(label+'-exit.json'),dict(returncode=p.returncode));print(label,p.returncode,flush=True)
 if p.returncode:raise RuntimeError('FIRST stage failure: '+label)
save(B/'postgres-binaries-before.json',{n:dict(path=str((PG/n).resolve()),sha256=hashlib.sha256((PG/n).read_bytes()).hexdigest()) for n in ('postgres','initdb','pg_ctl','psql')})
run('runtime-before-native',[PY,B/'runtime-first.py']);run('postgres-version-first',[PG/'postgres','--version'])
run('initdb-first',[PG/'initdb','-D',B/'db','--encoding=UTF8','--no-locale','--username=oba_vpacc_sql','--auth-local=trust','--auth-host=reject'])
(B/'socket').mkdir();dsn='host='+str(B/'socket')+' port=55456 user=oba_vpacc_sql dbname=postgres';(B/'owned-dsn.txt').write_text(dsn)
started=False
try:
 run('pg-start-first',[PG/'pg_ctl','-D',B/'db','-l',B/'postgres-first.log','-w','start','-o',"-k "+str(B/'socket')+" -p 55456 -c listen_addresses='' -c max_connections=10 -c shared_buffers=16MB -c timezone=UTC"]);started=True
 run('owned-server-guard-first',[PY,B/'server-guard-first.py'])
 for engine in ('postgres','duckdb'):run(engine+'-input6-first',[PY,B/'calibration-first.py',engine])
 # Preserve copied historical reports before the maintained checker creates current reports.
 old=B/'copied-historical-reports';old.mkdir()
 for engine in ('duckdb','postgres'):
  p=ROOT/'conformance/results'/('sql-'+engine+'.json');body=p.read_bytes();p.rename(old/p.name);save(old/(p.name+'.receipt.json'),dict(originalSourceRelative=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(body).hexdigest(),bytes=len(body),copiedHistoricalReport=True))
 run('sql-portability-and-ordinary-first',[MAIN,ROOT/'scripts/check_sql_portability.py','--dsn',dsn],ROOT)
 save(B/'native-complete.json',dict(source='7a87f8e980053f76b237156dbf359ca56c7bb8a9',engines=['duckdb','postgres'],route='Maintained portability checker invokes ordinary current producer once per backend; installed production VPACC/APAR CLI',noDedicated85or115Replay=True))
 print('NATIVE ORDINARY COMPLETE',flush=True)
finally:
 if started:run('pg-stop-first',[PG/'pg_ctl','-D',B/'db','-m','fast','-w','stop'])
