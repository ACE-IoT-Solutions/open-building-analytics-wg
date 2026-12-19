from pathlib import Path
import hashlib,json
p=Path('/tmp/oba-zone-three-canonical-qualification-actor-20261218-successor3');old=p.with_name(p.name.replace('successor3','successor2'));out=Path('/tmp/oba-zone3-qualification-actor-source-peer-20261218')
load=lambda f:json.loads(f.read_bytes());sha=lambda b:hashlib.sha256(b).hexdigest()
delta=load(p/'SUCCESSOR3-DELTA.json')
for name in delta['unchangedActorModules']:assert (p/name).read_bytes()==(old/name).read_bytes(),name
assert (p/'BINDING-RECIPES.json').read_bytes()==(old/'BINDING-RECIPES.json').read_bytes()
c=load(p/'COMMAND.json');ctx=load(p/'PROCESS-CONTEXT.json');observed=load(p/'CONTEXT-CAPTURE-OBSERVATION.json');cmd=load(p/'CONTEXT-CAPTURE-COMMAND.json');exit=load(p/'CONTEXT-CAPTURE-EXIT.json')
assert cmd['execCommandOptions']==c['execCommandOptions']=={'workdir':c['workingDirectory'],'login':False}
assert cmd['argv'][:4]==c['outerArgv'][:4]
assert ctx['cwd']==observed['cwd']==str(Path(c['workingDirectory']).resolve())
assert observed['executable']==cmd['argv'][0] and observed['resolvedExecutable']==str(Path(cmd['argv'][0]).resolve())
assert observed['environmentKeys']==list(ctx['environment'])
assert observed['scienceImports']==[] and exit['exit']==0 and exit['stdout']==exit['stderr']==''
assert all(observed['requiredEnvironmentPresence'].values())
assert 'isolated=1' in observed['flags'] and 'dont_write_bytecode=1' in observed['flags'] and 'hash_randomization=1' in observed['flags']
assert 'env=dict(os.environ),' in (p/'launch.py').read_text()
result={'scope':'Source/saved stdlib metadata only, no context replay','actorModulesIdenticalToSealed2':len(delta['unchangedActorModules']),'onlyNewContextHelper':'capture_context.py','actualPhysicalCwd':ctx['cwd'],'captureCommandSha256':sha((p/'CONTEXT-CAPTURE-COMMAND.json').read_bytes()),'captureObservationSha256':sha((p/'CONTEXT-CAPTURE-OBSERVATION.json').read_bytes()),'recordedCaptureExit':0,'recordedScientificImports':[],'childEnv':'dict(os.environ), no mutation','fixedHashSeedClaim':False,'outerAndCaptureToolOptionsSame':True}
(out/'context-delta-receipt.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
