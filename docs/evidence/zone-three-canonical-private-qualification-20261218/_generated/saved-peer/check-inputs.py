import hashlib,json,pathlib
p=pathlib.Path('/tmp/oba-zone3-first-saved-peer-20261218');raw=pathlib.Path('/tmp/oba-zone-three-canonical-qualification-source5-first-20261218');actor=pathlib.Path('/tmp/oba-zone-three-canonical-qualification-actor-20261218-successor3');hand=pathlib.Path('/tmp/oba-zone-three-canonical-contract-hand-20261218/freeze3')
load=lambda f:json.loads(f.read_bytes());sha=lambda b:hashlib.sha256(b).hexdigest()
# Canonical serialized input equality keeps integer-v-float and bool distinctions.
def literal(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True)
recipes=load(actor/'BINDING-RECIPES.json')['cases'];hands=load(hand/'HAND21.json')['cases']+load(hand/'WEATHER-AUX-QUALITY-HAND6.json')['cases'];lookup={h['id']:h for h in hands}
for h in hands:
 x=load(raw/(h['id']+'.constructor-arguments.json'));assert literal(x['input'])==literal(h['input']);assert literal(x['bindingRecipe'])==literal(recipes[h['id']]);assert x['rule']==h['rule'] and x['equipmentId']=='ZONE-1'
controls=load(pathlib.Path('/tmp/oba-zone3-successor5-preedit-20261218/ABSENCE-HAND5.json'))['cases']
for c in controls:
 n='absence-whole-api-'+c['id'];f=raw/(n+'.constructor-arguments.json')
 if not f.exists():continue
 x=load(f);h=lookup[c['wholeBodyReference']['caseId']];assert literal(x['primitive']['control'])==literal(c);assert literal(x['primitive']['authorityInput'])==literal(h['input']);assert literal(x['kwargs']['params_by_rule'])==literal({h['rule']:h['input']['parameters']})
assert load(raw/'canonical27.json')=={'result':'PASS','cases':27,'wholeQualification':'PENDING_STAGE_TRANSPORT_WEATHER'}
for f,n in [('stages48.json',48),('signal9.json',9),('absence5.json',5),('transport18.json',18)]:
 x=load(raw/f);assert x['result']=='PASS' and x['cases']==n
assert load(raw/'absence5.json')['additionalWholeAPIcalls']==3
for f in ['weather-dewpoint.comparison.json','weather-wetbulb.comparison.json']:assert load(raw/f)=={'result':'PASS','rows':17}
assert load(raw/'worker-status.json')=={'status':'PASS'}
assert load(raw/'outer-status.json')=={'status':0,'configured':True}
execution=load(p/'execution-first/terminal.json');assert execution['exit']==0
assert load(p/'execution-first/runtime-before.json')==load(p/'execution-first/runtime-after.json')
result={'scope':'Saved JSON/bytes only, no imports or pickle reads in supplement','original27InputsAndBindingsLiteralExact':True,'threeAdditionalInputsLiteralExact':True,'allFinalPhaseMarkersPass':True,'canonical27PendingMarkerPreservedAsPhaseLocal':True,'reviewerFirstExit':0,'reviewerOuterRuntimeUnchanged':True,'reviewSourcePins':{f.name:sha(f.read_bytes()) for f in p.glob('*.py')}}
(p/'input-and-marker-receipt.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
