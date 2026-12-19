import hashlib,json,pathlib,os,stat,collections
base=pathlib.Path('/tmp/oba-zone-three-canonical-qualification-actor-20261218-successor2');out=pathlib.Path('/tmp/oba-zone3-qualification-actor-source-peer-20261218')
sha=lambda b:hashlib.sha256(b).hexdigest();obj=lambda p:json.loads(p.read_bytes())
assert sha((base/'MANIFEST.json').read_bytes())=='32eb4933e5b9aa5fef965cf9948b4e23f88fc68731a0d9f326f3be633011cb0a'
man=obj(base/'MANIFEST.json')
for name,row in man.items():
 assert not pathlib.PurePosixPath(name).is_absolute() and '..' not in pathlib.PurePosixPath(name).parts
 b=(base/name).read_bytes();assert sha(b)==row['sha256'] and len(b)==row['bytes'],name
config=obj(base/'ROOTS.json');command=obj(base/'COMMAND.json');assert command['workingDirectory']=='/tmp/oba-native-profiles-sql-portal-integration-20261216';assert not pathlib.Path(command['outputDirectory']).exists()
assert command['childArgv']==[config['interpreter'],'-I','-B','-c','import sys; sys.path[:0]='+repr(config['importPaths'])+'; from worker import main; main()',command['outputDirectory']]
inv=obj(base/'PRECALL-INVENTORY.json');total=0
for name,row in inv.items():
 p=pathlib.Path(name);s=p.lstat();assert stat.S_IMODE(s.st_mode)==row['mode'] and stat.S_IFMT(s.st_mode)==row['kind'],name
 if p.is_symlink():
  assert os.readlink(p)==row['target'] and str(p.resolve())==row['resolved']
  if 'targetSHA256' in row:assert sha(p.read_bytes())==row['targetSHA256']
 elif p.is_file():
  b=p.read_bytes();assert len(b)==row['bytes'] and sha(b)==row['sha256'],name;total+=len(b)
recipes=obj(base/'BINDING-RECIPES.json');handroot=pathlib.Path(recipes['handRoot']);hands=obj(handroot/'HAND21.json')['cases']+obj(handroot/'WEATHER-AUX-QUALITY-HAND6.json')['cases'];assert len(hands)==27
known=obj(pathlib.Path(config['sourceRoot'])/'source/canonical_zone3/_data/known-quantities.json')['known']
lookup={h['id']:h for h in hands};required={'openfdd.zone-co2-hi':('zone_air_co2','1'),'openfdd.zone-temp-sp':('zone_air_temperature','degC')}
def bindings(units):
 return {r:{'column':r,'unit':'1' if u=='opaque-occupancy' else u,'carrier':'opaque' if u=='opaque-occupancy' else known[r]['carrier']} for r,u in units.items()}
for h in hands:
 want=bindings(h['input']['units'])
 if h['rule'] in required:
  role,unit=required[h['rule']];want.setdefault(role,{'column':role,'unit':unit,'carrier':'numeric'})
 assert recipes['cases'][h['id']]['binding']==want,h['id']
 assert recipes['cases'][h['id']].get('weatherBinding')==(bindings(h['input']['weather']['units']) if 'weather' in h['input'] else None)
absent=obj(pathlib.Path('/tmp/oba-zone3-successor5-preedit-20261218/ABSENCE-HAND5.json'))['cases'];distinct=[]
for c in absent:
 h=lookup[c['wholeBodyReference']['caseId']]
 commissioned={r:{'column':r,'unit':'degC' if r=='zone_air_temperature' else '1','carrier':'opaque' if r=='occupancy_status' else 'signal' if r in ('supply_fan_operating_status','supply_fan_command') else 'numeric'} for r in c['bindings']}
 if c.get('physicalFrameAdditions') or commissioned!=recipes['cases'][h['id']]['binding']:distinct.append(c['id'])
assert len(distinct)==3
selector=obj(pathlib.Path('/tmp/oba-zone-three-weather-parent-saved-review-20261218/receipt.json'))['finiteHumidityInputIds'];raw=obj(pathlib.Path('/tmp/oba-zone-three-weather-oracle-proposal-20261218/actor-freeze2/INPUTS.json'))['cases'];selected=[c for c in raw if c['id'] in selector];assert len(selected)==17 and set(selector)=={c['id'] for c in selected}
r={'scope':'Read-only source/data peer only; no target import, constructor, compiler, test, evaluator or DB calls','actorRoot':str(base),'manifestSha256':sha((base/'MANIFEST.json').read_bytes()),'manifestMembers':len(man),'commandSha256':sha((base/'COMMAND.json').read_bytes()),'physicalInventoryEntries':len(inv),'regularInventoryBytes':total,'wholeHandInputsAndBindings':27,'distinctAdditionalWholeCalls':distinct,'wholeCalls':30,'weatherSelectedRows':17,'outputAbsent':True,'verdict':'BOUNDED_SOURCE_CLEAR_FOR_ROOT_REVIEW_NO_EXECUTION_GO','firstDraftFindingsPreserved':'PRELIMINARY-FINDINGS.md','sourceAndExpectationsNotEdited':True}
(out/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
