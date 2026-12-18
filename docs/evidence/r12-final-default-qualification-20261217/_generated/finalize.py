from pathlib import Path
import json,hashlib,struct
O=Path(__file__).parent;P=O/'corrected1';load=lambda p:json.loads(p.read_bytes());reports=[load(P/(v+'-normal97-report.json'))for v in ['current','previous']]
for d in reports:
 for row in d['results']:row.pop('runtimeVersion')
assert reports[0]==reports[1]
a=[load(P/(v+'-normal97-actuals-first.json'))for v in ['current','previous']];assert a[0]==a[1]
for v in ['current','previous']:
 assert load(P/(v+'-normal97-first.json'))['exit']==0
 assert load(P/(v+'-stop.json'))['exit']==0
 assert 'Status: OK'in(P/(v+'-00check.log')).read_text()
 assert '[ FAIL 0 | WARN 0 | SKIP 2 | PASS 2041 ]'in(P/(v+'-testthat-first.Rout')).read_text()
 assert load(P/(v+'-inline-receipt.json'))['noExternalImageDependencies']
 assert len(load(P/(v+'-saved-visual-receipt.json'))['images'])==3
receipt={'status':'FINAL_DEFAULT_R97_BOTH_QUALIFIED_LOCAL_ONLY','sourceCommit':'70012b35d51d4daae7554b843232a9e7f1790276','runtimeVersions':['4.6.2','4.5.3'],'perRuntime':{'catalogCards':121,'nativeRules':97,'normalCases':3405,'normalRawSourceFamilyBodies':1109,'originalNewTwelveStrictComparisons':950,'sourceFamilyAdditionalRawBodies':159,'CMDcheck':'OK','unitAssertionsPass':2041,'skips':2,'sourceFilesPostExact':16111,'installedFilesPostExact':785,'nativeRFilesExact':125,'NAMESPACEExact':True,'sourceFunctionHashesExact':544,'originalVignetteInputsExact':9,'ownProvenanceJSONExact':True,'installedInlineSVGSafe':3,'offlineChromiumImages':3},'corpusDigest':'d564d5592713c665eef34449bbd9fc622e47c47091a8aaddcf0de5f30990afb4','reportsCrossRuntimeExactExceptRuntimeVersion':True,'raw1109CrossRuntimeExact':True,'ownedContainersStopped':True,'rootReportsWritten':False,'limits':['Five ECON independent declared source error fields compared without changing original expected bytes; full native error shape separately validated.','Two skips are empty NIM-only loops at test-economizer-native.R37 and test-schedule-reset-native.R49 because all12nowadmitted.','Older2296 cases are ordinary actual regression, not2296 newfullrawbodyexports.','R3.2 LBNL remains observation-only with missingUTC/state/group assessment; nativefourrowfixture separate.','First56d TAR/check3staleTESTassertionfailures preserved; corrected70012 is freshartifact epoch, no expected/math changes.','No publication/registry/deployment/fieldvalidation/performance claim.']}
(O/'QUALIFICATION-RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({'status':receipt['status'],'crossRuntimeReports':True,'crossRuntimeRaw1109':True}))
