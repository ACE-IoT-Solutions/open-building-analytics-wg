from pathlib import Path
import hashlib,json,stat
COMMON=Path('/tmp/oba-sensor-fingerprint24-verification-precall-20261218')
OUT=Path('/tmp/oba-sensor-fingerprint24-author-compile-review-20261218')
first=COMMON/'lib-check/first'
def pin(path):
 raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'mode':stat.S_IMODE(path.stat().st_mode)}
messages=[json.loads(line)for line in (first/'stdout').read_bytes().splitlines()if line.strip()]
exit_value=json.loads((first/'exit.json').read_bytes());post=json.loads((first/'post-custody.json').read_bytes())
assert exit_value=={'exitCode':0} and len(post)==7 and all(post.values())
build=[m for m in messages if m.get('reason')=='build-finished']
assert len(build)==1 and build[0]['success'] is True
errors=[m for m in messages if m.get('reason')=='compiler-message' and m['message']['level']=='error']
warnings=[m for m in messages if m.get('reason')=='compiler-message' and m['message']['level']=='warning']
artifacts=[m for m in messages if m.get('reason')=='compiler-artifact']
assert not errors and all(m['profile']['test'] is False and m['executable'] is None for m in artifacts)
emitted=[]
for row in artifacts:
 emitted.append({'packageId':row['package_id'],'target':row['target'],'profile':row['profile'],'fresh':row['fresh'],
                 'outputs':[pin(Path(path))for path in row['filenames']]})
process=json.loads((first/'process.json').read_bytes());launch=json.loads((COMMON/'lib-check/launch-before.json').read_bytes())
assert process['argv']==launch['argv']
value={'scope':'ACTUAL LIB-CHECK ONLY; no tests/list/version/native/Source calls','exitCode':0,'pid':process['pid'],
       'sourceHead':launch['sourceHeadAtFreeze'],'diagnostics':{'warnings':len(warnings),'errors':len(errors)},
       'artifactCount':len(artifacts),'allArtifactsNonTestWithoutExecutable':True,'artifacts':emitted,
       'buildFinished':build,'postCustody':post,'rawFiles':[pin(first/name)for name in ('stdout','stderr','exit.json','process.json','post-custody.json')],
       'testNoRun':'HOLD; not executed','native24':'HOLD; not executed'}
(OUT/'lib-check.json').write_text(json.dumps(value,indent=2)+'\n')
print(json.dumps({k:value[k]for k in ('exitCode','pid','diagnostics','artifactCount','allArtifactsNonTestWithoutExecutable','postCustody')}))
print(json.dumps({'receipt':pin(OUT/'lib-check.json'),'stdout':pin(first/'stdout'),'stderr':pin(first/'stderr')}))
