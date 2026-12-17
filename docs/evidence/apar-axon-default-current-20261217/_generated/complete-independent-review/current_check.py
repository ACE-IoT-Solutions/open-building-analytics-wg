"""Independent current closed source/artifact/digest custody; no native execution."""
from pathlib import Path
import hashlib,json,runpy,sys,subprocess,zipfile
from unittest.mock import patch
P=Path('/tmp/oba-apar-axon-default-current-closed-20261217');S=P/'source';F=Path('/tmp/oba-apar-axon-default-current-first-20261217');R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');O=Path(__file__).parent
sha=lambda b:hashlib.sha256(b).hexdigest();read=lambda p:json.loads(p.read_bytes())
rows=read(P/'closed-inputs.json')['inputs'];assert len(rows)==15045
for rel,row in rows.items():
 body=(S/rel).read_bytes();assert sha(body)==row['sha256']and len(body)==row['bytes']and body==(R/rel).read_bytes()
updates=read(P/'test-context638-updates.json');assert len(updates)==5
for row in updates:
 original=subprocess.check_output(['git','show','140fb2ce8cf627c36282aa4404be119e1e1e76c4:'+row['path']],cwd=R)
 actual=subprocess.check_output(['git','show','63866c6c2ff63b0d22e56032da33b16d98951fde:'+row['path']],cwd=R)
 assert sha(original)==row['beforeSha256']and sha(actual)==row['afterSha256']and (S/row['path']).read_bytes()==actual and row['path']not in rows
art=read(F/'actual-build-artifacts.json')
for rel,row in art.items():
 body=(S/'packages/axon'/rel).read_bytes();assert body==(F/'source/packages/axon'/rel).read_bytes()and sha(body)==row['sha256']and len(body)==row['bytes']
package=S/'packages/axon';w=read(package/'build/library-witness.json');assert len(w['sources'])==128
for path,pin in w['sources'].items():assert sha((package/path).read_bytes())==pin
with zipfile.ZipFile(package/'lib/xeto/aceiot.oba.xetolib')as z:
 assert z.read('funcs.xeto')==(package/'src/xeto/aceiot.oba/funcs.xeto').read_bytes()
cardwitness=read(package/'build/apar-card-witness.json');assert cardwitness['librarySha256']==art['lib/xeto/aceiot.oba.xetolib']['sha256']
for path,pin in cardwitness['cards'].items():assert sha((S/path).read_bytes())==pin
sys.path.insert(0,str(S))
with patch('subprocess.Popen',side_effect=AssertionError('No native/external subprocess in pure fingerprint')):
 ns=runpy.run_path(str(S/'conformance/provenance.py'));a=ns['corpus_digest'](S,'axon');b=ns['corpus_digest'](R,'axon')
report=read(P/'normal59-closed-first.json');assert report['corpusDigest']==a==b=='7e23d835839b0fcc41d83cfcf08aa94e9020ff60e360f93feac9cd8499208dda'
exit=read(P/'normal59-closed-first-exit.json');assert exit['exit']==0 and exit['argv'][-1].endswith('/normal59-closed-first.json')and '--root'in exit['argv']
old=next((F/'source/packages/axon/build').glob('apar-normal-*'));new=next((S/'packages/axon/build').glob('apar-normal-*'));assert old.name!=new.name
newlabels={read(f)['label']for f in new.glob('batch-*.invocation.json')};oldlabels={read(f)['label']for f in old.glob('batch-*.invocation.json')};assert len(newlabels)==18 and not newlabels.intersection(oldlabels)
out={'result':'CURRENT saved source/artifact/digest CLEAR','sourceBase':'140fb2ce8cf627c36282aa4404be119e1e1e76c4','frozenTestContext':'63866c6c2ff63b0d22e56032da33b16d98951fde','rootHeadObserved':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),'fullInputPathsBeforeAfterRootExact':15045,'testOnly5ExactFrozen638':True,'sourceArtifact5Unchanged':True,'librarySourcePins':128,'librarySha256':art['lib/xeto/aceiot.oba.xetolib']['sha256'],'currentRootSourceReportDigest':a,'actualProducerExit':0,'newUUIDRawBatches':18,'oldNewUUIDLabelsDisjoint':True,'reportSha256':sha((P/'normal59-closed-first.json').read_bytes()),'noRestampOrNativePeerReplay':True,'portableArchive':'not yet closed; separate final custody check'}
(O/'current-source-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
