"""Closed source/artifact/metadata and literal preaccess gates; no DB calls."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
B=Path(__file__).parent;ROOT=B/'root-source';PY=B/'production-env/bin/python';DEF=B/'default-env/bin/python';MAIN=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/bin/python3.13');SITE=MAIN.parent.parent/'lib/python3.13/site-packages';env=dict(os.environ,PYTHONOPTIMIZE='0');env.pop('PYTHONPATH',None)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,x):
 with p.open('x') as f:json.dump(x,f,indent=2);f.write('\n')
def run(n,args,code=0,cwd=B):
 args=list(map(str,args));save(B/'commands'/(n+'.json'),dict(argv=args,cwd=str(cwd)))
 with (B/'logs'/(n+'.stdout')).open('xb') as o,(B/'logs'/(n+'.stderr')).open('xb') as e:p=subprocess.run(args,cwd=cwd,env=env,stdout=o,stderr=e)
 save(B/'commands'/(n+'-exit.json'),dict(returncode=p.returncode));print(n,p.returncode,flush=True);assert p.returncode==code,n
 return (B/'logs'/(n+'.stdout')).read_bytes()
# Freeze literal expectations before candidate calls; no scientific values.
save(B/'gate-plan-before.json',dict(source='7a87f8e980053f76b237156dbf359ca56c7bb8a9',apiObservations=27,bridgeObservations=2,cliObservations=6,forgeries=['path','status','notes','extra','policy','source'],apiUnknownCode='unknown_rule',apiInvalidCode='invalid_configuration',defaultException='NotImplementedError',cliDefaultExit=3,cliUnknownAndProfileExit=2,correctedPlanTally='three default + two unknown + one invalid profile = six CLI; no detector calls'))
for label,python in [('production',PY),('extracted',B/'extracted-env/bin/python')]:
 text="from pathlib import Path;import json;from packages.sql.harness.vpacc_artifact import inspect;print(json.dumps(inspect(Path('.').resolve(),"+repr(str(python))+")))"
 run(label+'-artifact-gate-first',[MAIN,'-c',text],cwd=ROOT)
# Existing production APAR installed package must pass CURRENT complete gate, not assumed reused.
apar=Path('/tmp/oba-apar-sql-production-first-20261217/production-env/bin/python')
text="from pathlib import Path;import json;from packages.sql.harness.apar_artifact import inspect;print(json.dumps(inspect(Path('.').resolve(),"+repr(str(apar))+")))"
run('apar-current-artifact-gate-first',[MAIN,'-c',text],cwd=ROOT)
run('production-api-gates-first',[PY,B/'gate-actor-first.py','production']);run('default-api-gates-first',[DEF,B/'gate-actor-first.py','default'])
source=B/'production-source/vpacc';variants=B/'variants';variants.mkdir()
for label in ('path','status','notes','extra','policy','source'):
 dest=variants/label;shutil.copytree(source,dest/'vpacc');card=dest/'vpacc/cards/airflow.json';v=json.loads(card.read_bytes())
 if label=='path':v['implementations']['sql']['path']='wrong.sql'
 elif label=='status':v['implementations']['sql']['status']='not_implemented'
 elif label=='notes':v['implementations']['sql']['notes']='forged'
 elif label=='extra':v['implementations']['sql']['extra']='forged'
 elif label=='policy':v['pipeline']['vpacc']['policyId']='forged'
 if label=='source':
  p=dest/'vpacc/rules/airflow.sql';p.write_bytes(p.read_bytes()+b'\n-- forged\n')
 else:card.write_text(json.dumps(v)+'\n')
 diff=[p.relative_to(dest/'vpacc').as_posix() for p in (dest/'vpacc').rglob('*') if p.is_file() and p.read_bytes()!=(source/p.relative_to(dest/'vpacc')).read_bytes()];assert len(diff)==1
 save(dest/'delta-before.json',dict(paths=diff,artifactLockUnchanged=True,sourceSha256=sha((source/diff[0]).read_bytes()),variantSha256=sha((dest/'vpacc'/diff[0]).read_bytes())))
 run('forgery-'+label+'-first',[PY,B/'gate-actor-first.py',label,dest])
# Artifact-gate negatives: actual installed default label and installed payload byte forgery.
for label,python in [('default',DEF)]:
 text="from pathlib import Path;from packages.sql.harness.vpacc_artifact import inspect;inspect(Path('.').resolve(),"+repr(str(python))+")"
 run('bridge-reject-'+label+'-first',[MAIN,'-c',text],code=1,cwd=ROOT)
# A separate installed copy, not a source namespace patch.
v=B/'forged-env';uv=shutil.which('uv');run('forged-venv-first',[uv,'venv','--offline','--python',MAIN,v]);site=v/'lib/python3.13/site-packages';(site/'owned-readonly-dependencies.pth').write_text(str(SITE)+'\n');wheel,=list((B/'production-source/dist').glob('*.whl'));run('forged-install-first',[uv,'pip','install','--offline','--no-deps','--python',v/'bin/python',wheel]);file=site/'vpacc/rules/airflow.sql';file.write_bytes(file.read_bytes()+b'\n-- forged\n')
text="from pathlib import Path;from packages.sql.harness.vpacc_artifact import inspect;inspect(Path('.').resolve(),"+repr(str(v/'bin/python'))+")"
run('bridge-reject-payload-first',[MAIN,'-c',text],code=1,cwd=ROOT)
for n,r in enumerate(['vpacc.airflow','vpacc.zone-temperature','vpacc.reheat-differential']):run('default-cli-'+str(n)+'-first',[DEF,'-m','vpacc.cli','--rule',r,'--profile','invalid','--csv',B/'missing.csv','--binding',B/'missing-binding','--params',B/'missing-params'],code=3)
for n,profile in enumerate(['oba-vpacc-postgres-v1','oba-vpacc-duckdb-v1']):run('unknown-cli-'+str(n)+'-first',[PY,'-m','vpacc.cli','--rule','vpacc.unknown','--profile',profile,'--json',B/'missing.json'],code=2)
run('profile-cli-first',[PY,'-m','vpacc.cli','--rule','vpacc.airflow','--profile','unknown','--json',B/'missing.json'],code=2)
save(B/'gates-complete.json',dict(apiObservations=27,bridgeObservations=2,cliObservations=6,productionAndExtractedArtifactGates=True,currentAPARRevalidated=True,noScientificCalls=True))
