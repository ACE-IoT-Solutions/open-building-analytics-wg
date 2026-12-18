import hashlib,json,sys
from pathlib import Path
b=Path(__file__).parent;context=b/'context';sys.path.insert(0,str(context))
from conformance.build_matrix import load_reports
from conformance.profiles import validate_report
from conformance.provenance import corpus_digest
root=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');rows=[]
for language in ['python','rust']:
 p=b/(language+'-normal.json');report=json.loads(p.read_bytes());assert len(report['results'])==3405 and all(r['pass'] for r in report['results']);accepted=load_reports([p],root)
 assert report['corpusDigest']==corpus_digest(root,language)
 rows.append({'file':p.name,'language':language,'namespace':'ordinary','cases':3405,'rootDigest':report['corpusDigest'],'schemaAndFreshness':'PASS','reportSha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 for name,count in [('szvav',253),('oa1',101),('chw1',66)]:
  p=b/(name+'-'+language+'.json');report=json.loads(p.read_bytes());validate_report(report,root);captures=json.loads((b/(name+'-'+language+'-captures.json')).read_bytes());assert len(report['results'])==len(captures)==count and all(r['pass'] for r in report['results'])
  rows.append({'file':p.name,'language':language,'namespace':name,'cases':count,'savedCompleteCaptures':len(captures),'rootDigest':report['corpusDigest'],'schemaAndFreshness':'PASS','reportSha256':hashlib.sha256(p.read_bytes()).hexdigest()})
ordinary=json.loads((b/'python-normal-diagnostics.json').read_bytes());assert len(ordinary)==3405,len(ordinary)
used=Path('/tmp/oba-cw3-final-combined-sdk-20261217/used-oba-cli');pins=json.loads(Path('/tmp/oba-cw3-final-combined-sdk-20261217/final-used-artifact-pins.json').read_bytes());expected=next(r['sha256'] for r in pins if r['path']=='used-oba-cli');assert hashlib.sha256(used.read_bytes()).hexdigest()==expected
(b/'saved-current-receipt.json').write_text(json.dumps({'sourceCommit':'da2f9cdfb5e700cfb0b09222ac65a23c8ea08c0c','reports':rows,'ordinaryPythonCompleteDiagnostics':len(ordinary),'sameActualUsedCliSha256':expected,'CW21NotReexecuted':True,'noRootWrites':True,'sourceOracles':0},indent=2)+'\n');print(json.dumps(rows,indent=2))
