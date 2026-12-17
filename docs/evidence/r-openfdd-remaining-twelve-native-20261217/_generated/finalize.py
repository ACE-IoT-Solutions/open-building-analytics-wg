from pathlib import Path
import json,hashlib
p=Path(__file__).parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for v in ['current','previous']:
 for ctx in ['default','positive']:
  post=json.loads((p/(v+'-'+ctx+'-post.json')).read_bytes());assert post['sourceZeroDrift']is True and post['sourceFiles']==16012 and len(post['installed'])==767 and post['functions']==544
  lib=p/(v+'-'+ctx+'-installed');actual={f.relative_to(lib).as_posix():f for f in lib.rglob('*')if f.is_file()};assert actual.keys()==post['installed'].keys()
  for n,f in actual.items():assert f.stat().st_size==post['installed'][n]['size']and sha(f)==post['installed'][n]['sha256'],n
 assert json.loads((p/(v+'-stopped-inspect.stdout')).read_bytes())[0]['State']['Running']is False
 assert 'Status: OK'in(p/(v+'-default.Rcheck/00check.log')).read_text()
 assert '[ FAIL 0 | WARN 0 | SKIP 0 | PASS 2070 ]'in(p/(v+'-default.Rcheck/tests/testthat.Rout')).read_text()
 assert json.loads((p/(v+'-targeted950-saved-review.json')).read_bytes())['firstMismatch']is None
 assert json.loads((p/(v+'-normal97-saved-review.json')).read_bytes())['allLevel2Pass']is True
A=[json.loads(x)for x in(p/'current-targeted950-first.jsonl').read_text().splitlines()];B=[json.loads(x)for x in(p/'previous-targeted950-first.jsonl').read_text().splitlines()];assert A==B
A=json.loads((p/'current-normal97-first.json').read_bytes());B=json.loads((p/'previous-normal97-first.json').read_bytes())
for data in [A,B]:
 for row in data['results']:row.pop('runtimeVersion',None)
assert A==B
assert json.loads((p/'current-normal97-actuals-first.json').read_bytes())==json.loads((p/'previous-normal97-actuals-first.json').read_bytes())
answer={'source':'64284f4a0e5ee040e5bda4160459ae1a81eeeada','sourceParent':'e89244ea','rootR85Baseline':'cdd1f938517d8f54bc35a07148f205abd86bb0a4','status':'QUALIFIED_PRIVATE_R12_BOTH_VERSIONS_PRODUCTION_CARDS_UNCHANGED','runtimes':['R4.6.2','R4.5.3'],'perRuntime':{'targetedOriginalIndependentCases':950,'econFullSuccess':350,'econDeclaredSourceErrors':5,'scheduleFull':525,'resetTrimFull':70,'primitiveAssertions':83,'defaultNIMGuards':36,'positiveStreamingGenericPhysicalPathGuards':48,'extraHandRequestsWithScopedAssertions':7,'extraLocaleKeywordControls':4,'nativeFrameAndOrdinaryDataframeRepetitions':12,'weatherSignedZeroMAXObservations':2,'normalRules':97,'normalCases':3405,'normalSourceRawBodies':1109,'defaultCMDcheckStatus':'OK','defaultCheckAssertions':2070,'sourceFilesPerContextPOSTZeroDrift':16012,'installedFilesPerContext':767,'namespaceFunctions':544},'scientificIndependentCount':950,'crossRuntime':{'targeted950RawRowsExact':True,'normal97ReportExactExceptRuntimeVersion':True,'normal1109RawRowsExact':True,'runtimeSourceAndFunctionManifestsExact':True},'positiveMetadataDeltas':'12 canonical R values+12 packaged mirrors+source manifest only','normalCorpusDigest':'88ea04fb4d0ac5fc4d7c30a1d1055cfea743a30cc1954d231a95cd2ec0185ab5','currentReportSha256':sha(p/'current-normal97-first.json'),'previousReportSha256':sha(p/'previous-normal97-first.json')}
(p/'QUALIFICATION-RECEIPT.json').write_text(json.dumps(answer,indent=2)+'\n');print('FINAL BOTH R97/3405 +target950 +CMDcheck2070 +source/installed custody PASS;privatecaps only')
