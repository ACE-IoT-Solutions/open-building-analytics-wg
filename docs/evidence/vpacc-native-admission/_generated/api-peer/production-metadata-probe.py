import pathlib
# Reuse our own control construction without executing prior probes or overwriting first logs.
ns={};src=pathlib.Path('/tmp/oba-vpacc-native-api-independent-peer-20261215/probe.py').read_text();exec(src[:src.index('cases=[]')],ns)
import numpy as np,pandas as pd,json,copy,sys
ROOT=pathlib.Path('/tmp/oba-vpacc-native-api-independent-peer-20261215/production-replay');sys.path.insert(0,'/tmp/oba-vpacc-native-production-20261215/packages/python/src');from open_building_analytics import evaluate_vpacc as evaluate,VPACCError as Refusal
if len(sys.argv)>1:
 sys.path.insert(0,sys.argv[1]);from open_building_analytics.native.vpacc import evaluate_candidate as evaluate
results=[]
for ch in ['vpacc.airflow','vpacc.zone-temperature','vpacc.reheat-differential']:
 b=ns['binding'](ch)
 fields=[(['policyId'],'invalid_configuration'),(['channel'],'invalid_configuration'),(['hardwareId'],'invalid_binding'),(['occupancyEncoding','kind'],'invalid_configuration')]
 fields += [(['roles',r,f],'invalid_binding') for r in b['roles'] for f in ['unit','column']]
 fields += [(['calibration',f],'invalid_calibration') for f in ['hardwareId','channel','errorDefinition','quantity','unit']]
 fields += [(['calibration','provenance',f],'invalid_calibration') for f in ['kind','trainingInterval','estimator']]
 if 'reheat' in ch:fields += [(['temperaturePair',f],'invalid_binding') for f in ['kind','description','servingAhuId']]
 for path,code in fields:
  original=b
  for p in path:original=original[p]
  for kind,v in [('NA',pd.NA),('array-multiple',np.array(['x','y'])),('array-single-matching',np.array([original if isinstance(original,str) else 'label']))]:
   bc=copy.deepcopy(b);target=bc
   for p in path[:-1]:target=target[p]
   target[path[-1]]=v
   f=ns['frame']();df=pd.DataFrame({**f['columns'],'equipment_id':f['equipment_ids']},index=pd.Index(f['timestamps'],dtype=object))
   expected={'code':code,'path':'/vpaccBinding/'+'/'.join(path)}
   try:
    actual=evaluate(ch,df,vpacc_binding=bc);passed=False;actual={'unexpected_success':True}
   except Refusal as exc:actual={'code':exc.code,'path':exc.path};passed=actual==expected
   except Exception as exc:actual={'exception':type(exc).__name__,'message':str(exc)};passed=False
   results.append(dict(channel=ch,path=expected['path'],type=kind,expected=expected,actual=actual,passed=passed))
name='all-metadata-production-results.json'
(ROOT/name).write_text(json.dumps(results,indent=2));print(json.dumps(dict(total=len(results),passed=sum(r['passed'] for r in results),failed=sum(not r['passed'] for r in results),failure_paths=sorted(set(r['path'] for r in results if not r['passed']))),indent=2))
