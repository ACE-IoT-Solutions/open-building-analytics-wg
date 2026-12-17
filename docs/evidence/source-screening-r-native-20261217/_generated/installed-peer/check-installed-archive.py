from pathlib import Path,PurePosixPath
import hashlib,json,tarfile
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');O=Path('/tmp/oba-r-source-screening-independent-review-20261217')
A=Path('/tmp/oba-r-s6-installed-qualification-20261217/installed-r-six-screen-proof.tar.gz');M=R/'docs/evidence/source-screening-r-native-20261217/_generated/installed-proof-MANIFEST.json'
def sha(b):return hashlib.sha256(b).hexdigest()
blob=M.read_bytes();ledger=json.loads(blob);expected={x['path']:x for x in ledger};assert len(expected)==len(ledger)==19168
assert A.stat().st_size==8646654 and sha(A.read_bytes())=='97c9d56e86c751a32dc801eb7704e2403473b039c2b84316679124f5c447ce6c'
seen=set();total=0;manifest_seen=False;context_runtime=0;arms={'current':Path('/tmp/oba-r-s6-installed-current-20261217'),'previous':Path('/tmp/oba-r-s6-installed-previous-20261217')}
with tarfile.open(A,'r|gz')as tar:
 for member in tar:
  path=PurePosixPath(member.name);assert member.isreg()and not path.is_absolute()and '..'not in path.parts and member.name not in seen
  seen.add(member.name);body=tar.extractfile(member).read()
  if member.name=='MANIFEST.json':assert body==blob;manifest_seen=True;continue
  pin=expected[member.name];assert member.size==len(body)==pin['bytes']and sha(body)==pin['sha256'];total+=len(body)
  parts=path.parts
  if parts[0]in arms:
   local=arms[parts[0]]/Path(*parts[1:]);assert local.is_file()and local.read_bytes()==body,member.name
  if member.name.startswith('context/packages/r/R/')or member.name.startswith('context/packages/r/inst/'):
   local=R/Path(*parts[1:]);assert local.is_file()and local.read_bytes()==body,member.name;context_runtime+=1
assert manifest_seen and seen==set(expected)|{'MANIFEST.json'}and total==44252454
current=json.loads((arms['current']/'normal79-current.json').read_bytes());previous=json.loads((arms['previous']/'normal79-previous.json').read_bytes())
assert current['corpusDigest']==previous['corpusDigest']=='40f167bdfae823c800f9eb7a841df697289a165fca7d1330b54dd9337b23de86'
# Current membership already independently derived by check-installed.py; compare exact previous set/order and owned result fields.
a=current['results'];b=previous['results'];assert len(a)==len(b)==2296
for x,y in zip(a,b):
 assert{x['ruleId'],x['caseId']}=={y['ruleId'],y['caseId']}
 assert x['ruleId']==y['ruleId']and x['caseId']==y['caseId']and x['pass']is y['pass']is True and x['level']==y['level']==2 and x['differences']==y['differences']==[]
assert len({(x['ruleId'],x['caseId'])for x in b})==2296 and len({x['ruleId']for x in b})==79
out={'decision':'INSTALLED PORTABLE + PREVIOUS NORMAL SAVED CLEAR','archiveSha256':sha(A.read_bytes()),'manifestSha256':sha(blob),'payloadMembers':19168,'payloadBytes':total,'allSafeUniqueRegularSizeHashExact':True,'embeddedLedgerExact':True,'physicalCurrentPreviousMembersExact':True,'rootContextRuntimeResourceMembersExact':context_runtime,'normalPrevious':{'rules':79,'rows':2296,'digest':previous['corpusDigest'],'membership':'Exact independently derived current79 set/order; allLevel2/pass/differences[]'},'limits':['No R/backend/evaluator/replay or extraction.','Report digest compared against saved current source-bound epoch; independent corpus helper not executed.','Images pinned separately, not embedded; compiled R bodies not re-deparsed by reviewer.','No public/metadata/globalR admission; six new private screens remainNIM.']}
(O/'installed-archive-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
