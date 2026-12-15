from pathlib import Path
import json,hashlib,collections,shutil,importlib.util,subprocess
R=Path('/tmp/oba-vpacc-native-production-20261215');O=Path('/tmp/oba-vpacc-r-catalog-proof-20261215');D=R/'docs/evidence/vpacc-r-catalog-20261215';G=D/'_generated';summaries={};outputs={};manifests={}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for name,version in [('current','4.6.2'),('previous','4.5.3')]:
 P=O/name;r=json.loads((P/'results.json').read_text());v=json.loads((P/'observed.json').read_text());c=json.loads((P/'external-catalog.json').read_text())
 assert len(r['results'])==len(v)==1418 and all(x['pass'] and x['level']==2 and not x['differences'] for x in r['results']);assert len({(x['ruleId'],x['caseId']) for x in r['results']})==1418
 counts=collections.Counter('source' if x['ruleId'].startswith('openfdd.') else 'canonical' for x in r['results']);assert counts=={'canonical':1005,'source':413}
 assert r['corpusDigest']==c['corpusDigest']=='eea27526284b1b12fb0c032ded10685a6141de56cd7062201d8a486bf923fc73';assert c['metadataCards']==110 and c['actualNativeRules']==31 and c['installedPackage']=='/external-lib/openbuildinganalytics'
 assert version in (P/'runtime.log').read_text();assert 'PASS 565' in (P/'tests-lint.log').read_text();assert 'No lints found' in (P/'tests-lint.log').read_text();assert 'Status: OK' in (P/'check.log').read_text();assert '8 mismatches rejected' in (P/'provenance-negative.log').read_text()
 assert (P/'source-manifest.json').read_bytes()==(R/'packages/r/inst/source-manifest.json').read_bytes()
 summaries[name]={'runtime':version,'imageId':json.loads((P/'image-inspect.json').read_text())[0]['Id'],'tests':565,'metadataCards':110,'nativeRules':31,'freshLevel2Cases':1418,'canonical':1005,'source':413,'allPass':True,'richOutputs':1418,'corpusDigest':r['corpusDigest'],'sourceManifestSha256':sha(P/'source-manifest.json'),'externalInstalledPackage':c['installedPackage'],'cmdCheck':'Status: OK','RVPACCCapability':'not_implemented','actualReportOutsideCheckout':str(P/'results.json'),'observedSha256':sha(P/'observed.json')}
 outputs[name]=v;manifests[name]=(P/'source-manifest.json').read_bytes();shutil.copytree(P,G/name,dirs_exist_ok=True)
assert outputs['current']==outputs['previous'];assert manifests['current']==manifests['previous']
spec=importlib.util.spec_from_file_location('final_r_provenance',R/'conformance/provenance.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);assert m.corpus_digest(R,'r')==summaries['current']['corpusDigest']
receipt={'scope':'Metadata-only R catalogue synchronization for three VPACC cards. No R native implementation or capability added.','sourceHead':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),'actualSourceSnapshot':'_generated/initial-snapshot.json','currentPrevious':summaries,'crossRuntimeFullObservedOutputsExact':True,'crossRuntimeSourceManifestsByteExact':True,'pythonRCorpusDigestMatch':True,'nativeFunctionManifestUnchanged':json.loads((G/'before/source-manifest.json').read_text())['functions']==json.loads((R/'packages/r/inst/source-manifest.json').read_text())['functions'],'acceptanceFailures':[],'reportAuthority':'Fresh actual installed R native outputs; no old report reused as current evidence. Prior output comparison is regression evidence only.','limitations':'R remains31native rules /1418cases. VPACC executable capability is Python/Rust only; R metadata still refuses.'}
(D/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
for source,name in [('/tmp/oba-vpacc-r-finalize-20261215.py','finalize-proof.py')]:shutil.copyfile(source,G/name)
print(json.dumps(receipt,indent=2))
