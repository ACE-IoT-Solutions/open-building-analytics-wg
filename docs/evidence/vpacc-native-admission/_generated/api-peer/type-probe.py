import runpy,json,traceback,numpy as np,pandas as pd
s=runpy.run_path('/tmp/oba-vpacc-native-api-independent-peer-20261215/probe.py')
res=[]
for name,path,value in [('typed-policyId-pandas-NA',['policyId'],pd.NA),('typed-channel-pandas-NA',['channel'],pd.NA),('typed-occupancy-kind-pandas-NA',['occupancyEncoding','kind'],pd.NA),('typed-flow-unit-pandas-NA',['roles','flow','unit'],pd.NA),('typed-flow-column-pandas-NA',['roles','flow','column'],pd.NA),('typed-policyId-numpy-array',['policyId'],np.array(['x','y']))]:
 q=s['request']();target=q['vpaccBinding']
 for p in path[:-1]:target=target[p]
 target[path[-1]]=value
 expected=next(e[1:] for e in json.loads((s['ROOT']/'type-controls.json').read_text())['expectations'] if e[0]==name)
 try:
  v=s['native'](q);res.append(dict(name=name,expected=expected,actual=v,passed=s['check'](v,expected)))
 except Exception as exc:res.append(dict(name=name,expected=expected,exception=type(exc).__name__,message=str(exc),traceback=traceback.format_exc(),passed=False))
(s['ROOT']/'type-first-results.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
