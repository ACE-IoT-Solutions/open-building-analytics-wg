from pathlib import Path
import hashlib,json,stat
p=Path('/tmp/oba-zone3-successor5-preedit-20261218');base=Path('/tmp/oba-zone-three-canonical-native-source-20261218/source-successor4');hands=Path('/tmp/oba-zone-three-canonical-contract-hand-20261218/freeze3/HAND21.json')
N=lambda bits:{'kind':'number','binary64Bits':bits};B=lambda b:{'kind':'boolean','value':b};M={'kind':'semantic-missing','class':'NaN','payloadExpected':False}
half=N('3fe0000000000000');negzero=N('8000000000000000');fifty=N('4049000000000000');fived=N('4014000000000000');point05=N('3fa999999999999a')
controls=[
 {'id':'signal-percent-numeric-half-and-signedzero','carrier':'signal','sourceUnit':'%','unit':'1','inputDtype':'float64','input':[fifty,negzero],'expectedEffective':[half,negzero],'expectedEffectiveDtype':'float64','expectedReasons':['','']},
 {'id':'signal-percent-booleans-identity','carrier':'signal','sourceUnit':'%','unit':'1','inputDtype':'object','input':[B(True),B(False)],'expectedEffective':[B(True),B(False)],'expectedEffectiveDtype':'object','expectedReasons':['','']},
 {'id':'signal-percent-mixed-state-number-null','carrier':'signal','sourceUnit':'%','unit':'1','inputDtype':'object','input':[B(True),fifty,B(False),{'kind':'null','sourceClass':'NoneType'}],'expectedEffective':[B(True),half,B(False),M],'expectedEffectiveDtype':'object','expectedReasons':['','','','NULL']},
 {'id':'signal-percent-numeric-looking-string-invalid','carrier':'signal','sourceUnit':'%','unit':'1','inputDtype':'object','input':[{'kind':'string','codepoints':'50'}],'expectedEffective':[M],'expectedEffectiveDtype':'float64','expectedReasons':['NON_NUMERIC']},
 {'id':'signal-percent-nonfinite-unknown','carrier':'signal','sourceUnit':'%','unit':'1','inputDtype':'float64','input':[{'kind':'nonfinite','value':'+Infinity','binary64Bits':'7ff0000000000000'},{'kind':'nonfinite','value':'NaN','payloadExpected':False}],'expectedEffective':[M,M],'expectedEffectiveDtype':'float64','expectedReasons':['NON_FINITE','NON_FINITE']},
 {'id':'numeric-role-percent-bool-remains-invalid','carrier':'numeric','sourceUnit':'percent-RH','unit':'1','inputDtype':'object','input':[B(True),B(False),fifty],'expectedEffective':[M,M,half],'expectedEffectiveDtype':'float64','expectedReasons':['NON_NUMERIC','NON_NUMERIC','']},
 {'id':'signal-same-unit-existing-identity','carrier':'signal','sourceUnit':'1','unit':'1','inputDtype':'object','input':[B(True),half,negzero],'expectedEffective':[B(True),half,negzero],'expectedEffectiveDtype':'object','expectedReasons':['','',''],'unitWitnessExpected':False},
 {'id':'signal-percent-numpy-bool-object-identity','carrier':'signal','sourceUnit':'%','unit':'1','inputDtype':'object','input':[{'kind':'boolean','value':True,'scalarClass':'numpy.bool_'},{'kind':'boolean','value':False,'scalarClass':'numpy.bool_'}],'expectedEffective':[{'kind':'boolean','value':True,'scalarClass':'numpy.bool_'},{'kind':'boolean','value':False,'scalarClass':'numpy.bool_'}],'expectedEffectiveDtype':'object','expectedReasons':['','']},
 {'id':'signal-percent-five-boundary','carrier':'signal','sourceUnit':'%','unit':'1','inputDtype':'float64','input':[fived],'expectedEffective':[point05],'expectedEffectiveDtype':'float64','expectedReasons':[''],'expectedLaterStrictGtPoint05':[False]}
]
for c in controls:
 c['expectedRawSourceWitness']='exact input Series cells/dtype/index; no rewrite'
 c['expectedUnitWitness']=c.pop('unitWitnessExpected',True)
 c['expectedAfterSemanticPreparation']='same effective values/type; inherited exact reasons, actual indices'
 c['basis']='Independent literal typed dispatch; exact50/100=1/2, signedzero, RN64(5/100)=0x3fa999999999999a. Not candidate/Source observations.'
(p/'SIGNAL-VARIANT-HAND9.json').write_text(json.dumps({'scope':'Prefrozen independent control expectations; unexecuted','cases':controls},indent=2)+'\n')
allhands=json.loads(hands.read_bytes())['cases'];lookup={c['id']:c for c in allhands}
def ref(id):
 c=lookup[id];b=(json.dumps(c,sort_keys=True,separators=(',',':'),ensure_ascii=True)).encode();return {'authorityPath':str(hands),'authoritySha256':hashlib.sha256(hands.read_bytes()).hexdigest(),'caseId':id,'exactWholeExpected':'unmodified authority expected19','caseCanonicalJSONSha256':hashlib.sha256(b).hexdigest()}
# All binding roles remain in metadata; missing physical roles have no effective observation.
absent=[
 {'id':'absent-required-co2-not-synthesized','case':'openfdd.zone-co2-hi--missing','bindings':['zone_air_co2','occupancy_status'],'effective':['occupancy_status'],'missing':['zone_air_co2'],'quality':'Early SKIPPED_MISSING_ROLES before quality; original whole body/notes/fingerprint retained.'},
 {'id':'absent-required-temp-not-synthesized','case':'openfdd.zone-temp-sp--missing','bindings':['zone_air_temperature','occupancy_status'],'effective':['occupancy_status'],'missing':['zone_air_temperature'],'quality':'Early SKIPPED_MISSING_ROLES before quality; original whole body/notes/fingerprint retained.'},
 {'id':'absent-rh-optional-no-inflated-quality','case':'openfdd.zone-rh--missing','bindings':['zone_air_relative_humidity','return_air_relative_humidity','supply_fan_operating_status','supply_fan_command','occupancy_status'],'effective':['occupancy_status'],'missing':['zone_air_relative_humidity','return_air_relative_humidity','supply_fan_operating_status','supply_fan_command'],'quality':{'valid_sample_count':4,'invalid_sample_count':0,'roles':['occupancy_status'],'resultStatus':'PASS','meaning':'Not comfort proof; unchanged frozen missing hand'}},
 {'id':'absent-rh-fallbacks-no-extra-quality','case':'openfdd.zone-rh--fault','bindings':['zone_air_relative_humidity','return_air_relative_humidity','supply_fan_operating_status','supply_fan_command','occupancy_status'],'effective':['zone_air_relative_humidity','occupancy_status'],'missing':['return_air_relative_humidity','supply_fan_operating_status','supply_fan_command'],'quality':{'valid_sample_count':8,'invalid_sample_count':0,'roles':['zone_air_relative_humidity','occupancy_status'],'resultStatus':'FAULT'}},
 {'id':'present-all-null-required-is-not-absence','case':'openfdd.zone-co2-hi--missing','bindings':['zone_air_co2','occupancy_status'],'effective':['zone_air_co2','occupancy_status'],'missing':[],'physicalFrameAdditions':{'zone_air_co2':[None]},'quality':'Existing all-null required check gives same frozen missing whole body before quality; source column remains present.'}
]
for c in absent:
 c['wholeBodyReference']=ref(c.pop('case'));c['expectedCarrierKeys']=c['bindings'];c['expectedRoleUnitKeys']=c['bindings'];c['expectedBindingMetadata']='exact all commissioned binding entries';c['expectedAbsentConversionWitnessKeys']=[];c['expectedAbsentNumericReasonKeys']=[];c['basis']='Source/hand-derived actual column membership plus existing missing/all-null early skip and quality present-role loop; no candidate-derived expected.'
(p/'ABSENCE-HAND5.json').write_text(json.dumps({'scope':'Prefrozen source/hand controls; no constructors/evaluation; exact whole bodies referenced without regeneration','cases':absent},indent=2)+'\n')
inputs=[]
for f in (base/'source/canonical_zone3/binding.py',base/'source/canonical_zone3/numeric.py',base/'source/canonical_zone3/engine.py',base/'source/canonical_zone3/quality.py',base/'source/pandas_zone3_full/engine.py',hands,Path('/tmp/oba-zone-three-canonical-contract-hand-20261218/freeze3/CONTRACT.md')):
 b=f.read_bytes();inputs.append({'path':str(f),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
(p/'BEFORE-SOURCE.json').write_text(json.dumps({'scope':'CONTROL_AND_ADDENDUM_FROZEN_BEFORE_SOURCE5_EDIT','baseManifestSha256':hashlib.sha256((base/'MANIFEST.json').read_bytes()).hexdigest(),'inputs':inputs,'newControls':14,'calls':0},indent=2)+'\n')
files={}
for f in sorted(p.iterdir()):
 if f.is_file() and f.name!='MANIFEST.json':
  b=f.read_bytes();files[f.name]={'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'mode':stat.S_IMODE(f.stat().st_mode)}
(p/'MANIFEST.json').write_text(json.dumps({'scope':'FROZEN_PRE_EDIT_SOURCE5_ADDENDUM_HAND14','files':files},indent=2)+'\n');print(hashlib.sha256((p/'MANIFEST.json').read_bytes()).hexdigest())
