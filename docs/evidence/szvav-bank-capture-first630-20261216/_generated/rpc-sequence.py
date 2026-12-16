from pathlib import Path
import json
P=Path('/tmp/oba-szvav-bank-capture-first630-profile-20261216');rows=[]
for i in range(2,16):
 rid=f'g36.szvav.fc{i:02}';r=json.loads((P/'first-campaign'/rid/'first-result.json').read_text());calls=r['observed']['calls'];ev=[(n,c) for n,c in enumerate(calls) if c['type']=='evaluate'];ui={c['worker'] for _,c in ev[:20]};worker={c['worker'] for _,c in ev[20:]};assert len(ui)==len(worker)==1 and ui.isdisjoint(worker)
 boot=[(n,c) for n,c in enumerate(calls) if c['type']=='boot'];ex=[(n,c) for n,c in enumerate(calls) if c['type']=='export'];assert len(boot)==1 and len(ex)==2
 assert ev[19][0]<ex[0][0]<boot[0][0]<ev[20][0]<ev[-1][0]<ex[1][0]
 assert boot[0][1]['worker'] in worker and ex[0][1]['worker'] in ui and ex[1][1]['worker'] in worker
 snaps=r['observed']['snapshots'];assert {s['worker'] for s in snaps[:20]}==ui and {s['worker'] for s in snaps[20:]}==worker
 rows.append({'ruleId':rid,'uiThenExportThenSeparateBootReadyWorker':True,'distinctWorkerIDs':True,'snapshotPhaseMatches':True})
print(json.dumps({'rules':rows,'firstMismatch':None},indent=2))
