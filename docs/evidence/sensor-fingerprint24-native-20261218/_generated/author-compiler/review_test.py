from pathlib import Path
import hashlib,json,stat,shutil
COMMON=Path('/tmp/oba-sensor-fingerprint24-verification-precall-20261218')
OUT=Path('/tmp/oba-sensor-fingerprint24-author-compile-review-20261218')
NATIVE=Path('/tmp/oba-sensor-fingerprint24-native-tests-precall-20261218')
first=COMMON/'test-no-run/first'
def pin(path):
 raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'mode':stat.S_IMODE(path.stat().st_mode)}
messages=[json.loads(line)for line in (first/'stdout').read_bytes().splitlines()if line.strip()]
post=json.loads((first/'post-custody.json').read_bytes())
assert json.loads((first/'exit.json').read_bytes())=={'exitCode':0} and len(post)==7 and all(post.values())
build=[m for m in messages if m.get('reason')=='build-finished'];assert build==[{'reason':'build-finished','success':True}]
errors=[m for m in messages if m.get('reason')=='compiler-message' and m['message']['level']=='error'];assert not errors
warnings=[m for m in messages if m.get('reason')=='compiler-message' and m['message']['level']=='warning']
artifacts=[m for m in messages if m.get('reason')=='compiler-artifact']
executables=[m for m in artifacts if m.get('executable')];assert len(executables)==1 and executables[0]['profile']['test']
exe=Path(executables[0]['executable']);assert exe.is_file() and not exe.is_symlink()
NATIVE.mkdir(exist_ok=False);(NATIVE/'artifact').mkdir()
copy=NATIVE/'artifact/fingerprint24-test-binary'
with copy.open('xb') as output:output.write(exe.read_bytes())
shutil.copymode(exe,copy)
captured={'emitted':pin(exe),'executionCopy':pin(copy),'scope':'actual Cargo emitted executable; preserved without execution/list/version probes'}
assert captured['emitted']['sha256']==captured['executionCopy']['sha256']
(NATIVE/'binary-capture.json').write_text(json.dumps(captured,indent=2)+'\n')
value={'scope':'ACTUAL TEST-NO-RUN ONLY; no test bodies/list/version/native/Source calls',
       'exitCode':0,'diagnostics':{'warnings':len(warnings),'errors':len(errors)},'artifactCount':len(artifacts),
       'executables':executables,'binaryCapture':captured,'buildFinished':build,'postCustody':post,
       'artifacts':[{'packageId':a['package_id'],'target':a['target'],'profile':a['profile'],'fresh':a['fresh'],
                     'outputs':[pin(Path(path))for path in a['filenames']]}for a in artifacts],
       'rawFiles':[pin(first/name)for name in ('stdout','stderr','process.json','exit.json','post-custody.json')],
       'native24':'HOLD; not executed'}
(OUT/'test-no-run.json').write_text(json.dumps(value,indent=2)+'\n')
print(json.dumps({'exitCode':0,'diagnostics':value['diagnostics'],'artifactCount':len(artifacts),'binary':captured,'post':post}))
print(json.dumps({'receipt':pin(OUT/'test-no-run.json'),'stdout':pin(first/'stdout')}))
