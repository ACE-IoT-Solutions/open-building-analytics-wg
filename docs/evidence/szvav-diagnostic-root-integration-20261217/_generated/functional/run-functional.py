from pathlib import Path
import os,json,hashlib,subprocess,datetime
root=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');base=Path(__file__).parent
before=json.loads((base/'before.json').read_bytes());fixtures=Path(before['fixtureRoot'])
for rel,r in before['fixturePins'].items():
 p=fixtures/rel;assert p.stat().st_size==r['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],rel
for rel,r in before['pkg'].items():assert hashlib.sha256((base/'pkg'/rel).read_bytes()).hexdigest()==r['sha256']
env=os.environ.copy();env.update(json.loads((fixtures/'playwright-environment.json').read_bytes()));env.update(CI='1',SZVAV_BASE_URL='http://127.0.0.1:4330')
arms=['native','diagnostics','rpc','large','capacity-ui','assets'];records=[]
for arm in arms:
 out=base/('browser-'+arm);out.mkdir(exist_ok=False)
 argv=[str(root/'web/node_modules/.bin/playwright'),'test','-c',f'playwright.unitary-szvav-{arm}.config.ts','--workers=1','--max-failures=1','--reporter=json','--output',str(out/'results')]
 (out/'invocation.json').write_text(json.dumps({'argv':argv,'sourceHead':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'utc':datetime.datetime.now(datetime.UTC).isoformat(),'scope':'Actual non-timing instrumented-worker qualification, all original selected assertions/cohorts retained; stop first failure. Raw full exports compared in original tests; no new per-case raw-stream retention claim. Recorder overflow gets no capture credit; no630timing or private Rust stages.'},indent=2)+'\n')
 with (out/'report.json').open('w') as stdout,(out/'stderr.log').open('w') as stderr:
  result=subprocess.run(argv,cwd=root/'web',env=env,stdout=stdout,stderr=stderr,check=False)
 rec={'arm':arm,'exitCode':result.returncode};(out/'exit.json').write_text(json.dumps(rec)+'\n');records.append(rec);print(json.dumps(rec),flush=True)
 (base/'functional-closed-arms.json').write_text(json.dumps(records,indent=2)+'\n')
 if result.returncode:raise SystemExit(result.returncode)
