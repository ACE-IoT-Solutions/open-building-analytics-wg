"""Strict saved-report verification: no evaluator/package replay."""
from pathlib import Path
import hashlib,json,sys
import jsonschema
root=Path(__file__).parent
expected=json.loads((root/'expected-identities.json').read_bytes())
corpus=json.loads((root/'independent-corpus-before-reports.json').read_bytes())
assert len(expected['identities'])==len({tuple(x) for x in expected['identities']})==1842
assert len(expected['nativeIds'])==len(set(expected['nativeIds']))==62
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(root/'expected-identities.json')==corpus['expectedIdentitiesSha256']
schema=json.loads((root/'source-corrected/conformance/results.schema.json').read_bytes())
results=[]
for arm,version in [('current','4.6.2'),('previous','4.5.3')]:
 p=root/'corrected'/arm/'normal-all-first.json';report=json.loads(p.read_bytes())
 jsonschema.validate(report,schema)
 assert report['language']=='r' and report['corpusDigest']==corpus['corpusDigest']
 rows=report['results'];identities=[[r['ruleId'],r['caseId']] for r in rows]
 assert len(identities)==len({tuple(x) for x in identities})==1842
 assert sorted(identities)==expected['identities']
 assert all(r['level']==2 and r['pass'] is True and r['differences']==[] and r['implementationVersion']=='0.1.0' and r['runtimeVersion'].startswith('R version '+version+' ') for r in rows)
 results.append({'arm':arm,'runtime':version,'reportSha256':sha(p),'passingIdentities':len(rows)})
receipt={'status':'PASS','scope':'Saved schema/runtime/pass/empty-differences; exact independent identities and independently source-derived corpus. No evaluator replay.','source':'4fa9eee5','python':sys.version,'executable':sys.executable,'verifierSha256':sha(Path(__file__)),'corpusDigest':corpus['corpusDigest'],'corpusFiles':corpus['corpusFiles'],'results':results}
with (root/'saved-reports-verification.json').open('x') as out:json.dump(receipt,out,indent=2);out.write('\n')
print(json.dumps(receipt,indent=2))
