from pathlib import Path
import json,hashlib
P=Path('/tmp/oba-fcu-first-replay-20261215');O=Path(__file__).parent;L=Path('/tmp/oba-fcu-fixture-projection-v2-proposal-20261215/qualification-ledger.json');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(L)=='ea48d601fb1a7433d61915d15b56ef9f4f752398171dbbbab9ae1133cdc824a3'
for n,h in json.loads((P/'INPUT-FREEZE.json').read_text()).items():assert sha(P/n)==h
r=json.loads((P/'requests.json').read_text());e=json.loads((P/'expectations.json').read_text());rq={x['caseId']:x for x in r};ex={x['caseId']:x for x in e}
for l in json.loads(L.read_text()):
 cid=l['caseId'];q=json.loads(rq[cid]['requestJson']);assert 'returnSensorInstalled' not in q['unitaryBinding'];q['unitaryBinding']['returnSensorInstalled']=True
 nr=dict(rq[cid]);nr.update(caseId=cid+'#qualified-fixture',requestJson=json.dumps(q,separators=(',',':'),allow_nan=False),projectionGaps=[],projectionAuthority='Root approved ledger '+sha(L)+'; one flag only; qualified synthetic station pair and legacy getFalse eligibility')
 ne=dict(ex[cid]);ne.update(caseId=nr['caseId'],detectorComparable=True,gap=[]);r.append(nr);e.append(ne)
 # Retain original detector authority separately; new admission-only control has source-policy expectation.
 ex[cid]['retainedDetectorAuthority']=ex[cid]['literalExpected'];ex[cid]['literalExpected']={'kind':'refusal','code':'invalid_configuration','path':'/unitaryBinding/returnSensorInstalled'};ex[cid]['comparisonFields']=['error.code','error.path'];ex[cid]['authority']='v1 required explicit flag; v2 binding prerequisites; original request preserved';ex[cid]['detectorComparable']=False
assert len(r)==len(e)==228
for n,x in [('requests.json',r),('expectations.json',e)]: (O/n).write_text(json.dumps(x,indent=2)+'\n')
(O/'scope.json').write_text(json.dumps({'requests':228,'original184PreservedBytes':True,'qualifiedVariants':44,'detectorAuthorityCases':107,'missingFlagAdmissionControls':44,'abstractOperationalGaps':155,'hiddenStageGaps':5,'fulltraceConformanceClaim':False,'originalFreezeSha256':sha(P/'INPUT-FREEZE.json'),'ledgerSha256':sha(L)},indent=2)+'\n')
(O/'INPUT-FREEZE.json').write_text(json.dumps({p.name:sha(p) for p in O.iterdir() if p.is_file() and p.name!='INPUT-FREEZE.json'},indent=2)+'\n');print(sha(O/'INPUT-FREEZE.json'))
