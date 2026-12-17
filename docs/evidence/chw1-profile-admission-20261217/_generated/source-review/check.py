from pathlib import Path
import hashlib,json,subprocess
r=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');out=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
head='cc83418b';base='710d51f9'
def git(ref,path):return subprocess.check_output(['git','show',f'{ref}:{path}'],cwd=r)
recut='docs/evidence/chw1-registered-sdk-recut-20261217/_generated';ledger=json.loads(git(head,recut+'/recut-ledger.json'));qualified=[]
pre='docs/evidence/chw1-profile-admission-20261217/_generated/unavailable-preimages'
for row in ledger['hypotheticalQualifiedMetadataOnly']:
 p=row['path'];current=git(head,p);old=git(head,pre+'/'+p);fixed=git(head,recut+'/qualified-postimages/'+p)
 assert sha(current)==row['afterSha256'] and current==fixed==(r/p).read_bytes()
 assert sha(old)==row['beforeSha256'] and old==git(base,p)
 assert current==git('c0283f85',recut+'/qualified-postimages/'+p)
 qualified.append({'path':p,'before':sha(old),'after':sha(current),'matchesC028':True})
core=[]
for stem in ['packages/python/src/open_building_analytics/chilled_water','packages/rust/crates/oba-rules/src/chilled_water']:
 contract=git(head,stem+'/source/_generated/contract.json');index=git(head,stem+'/source/_generated/authority-index.json')
 assert sha(contract)=='cc8382881f8f270c70946750e8664050e45a3321518cf370a1b59003586807f3'
 assert sha(index)=='d216c41bcf164af4676aa23f8000c00359ddc88ba86c8393ed75778d95621ed4'
 records=json.loads(index)['files'];assert len(records)==933 and len({x['path'] for x in records})==933
 for item in records:assert sha((r/item['path']).read_bytes())==item['sha256'],item['path']
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only',head,stem],cwd=r,text=True).splitlines()
 for p in paths:assert git(head,p)==git(base,p)==(r/p).read_bytes(),p
 core.append({'path':stem,'contract':sha(contract),'authorityIndex':sha(index),'authorityFiles':933,'allCurrentSourceMatchesPreAdmission':True})
old=json.loads(git(base,'packages/r/inst/source-manifest.json'));new=json.loads(git(head,'packages/r/inst/source-manifest.json'))
for key in old:
 if key!='files':assert old[key]==new[key],key
assert old['files'].keys()==new['files'].keys()
changes=[k for k in old['files'] if old['files'][k]!=new['files'][k]]
assert set(changes)=={'rules/openfdd/chw-1/card.yaml','packages/r/inst/cards/openfdd.chw-1.json'}
assert git(head,'packages/r/inst/cards/openfdd.chw-1.json')==git(head,'rules/openfdd/chw-1/card.yaml')
viewed={}
for p in ['scripts/chilled_water/admission.py','scripts/chilled_water/prepare_resources.py','packages/python/tests/test_chilled_water_admitted.py','packages/python/tests/test_chilled_water_development.py','packages/python/tests/test_chilled_water_registered_resources.py','conformance/tests/test_chilled_water_metadata.py']:
 assert git(head,p)==(r/p).read_bytes();viewed[p]=sha(git(head,p))
receipt={'decision':'SOURCE_CLEAR','reviewedHead':head,'preAdmissionBase':base,'mode':'Read-only source/bytes inspection; no evaluator/helper execution/build/tests','qualifiedMetadata':qualified,'nativeSourceCustody':core,'rManifestOnlyChangedKeys':changes,'viewedSourcePins':viewed,'approvedPriorArtifactScope':json.loads(Path('/tmp/oba-chw-positive-independent-review-20261217/receipt.json').read_bytes()),'remaining':'Root actual default/normal66 runtime tests not executed or credited by peer'}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'qualifiedPostimages':3,'preservedPreimages':3,'authorityChecks':933*2,'nativeTreesUnchanged':2,'rManifestChangedKeys':changes,'decision':'SOURCE_CLEAR'}))
