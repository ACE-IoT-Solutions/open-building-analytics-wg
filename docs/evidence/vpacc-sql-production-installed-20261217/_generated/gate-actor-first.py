"""Metadata-only installed API observation; engine presence asserted after every call."""
import json,sys
from pathlib import Path
if len(sys.argv)>2:sys.path.insert(0,sys.argv[2])
from vpacc import api,metadata
class Poison:
 def __getattribute__(self,key):raise AssertionError('payload touched '+key)
 def __iter__(self):raise AssertionError('payload iterated')
 def __str__(self):raise AssertionError('payload stringified')
ids=['vpacc.airflow','vpacc.zone-temperature','vpacc.reheat-differential'];profiles=list(metadata.PROFILES)
mode=sys.argv[1];rows=[]
def observe(identity,call,expected):
 try:actual=call();kind='return'
 except NotImplementedError as e:actual={'exception':'NotImplementedError','message':str(e)};kind='not_implemented'
 assert not any(x in sys.modules for x in ('vpacc.engine','duckdb','psycopg'))
 rows.append(dict(id=identity,actual=actual,kind=kind,engineImported=False,expected=expected))
 print(json.dumps(rows[-1]),flush=True)
 if expected=='success':assert actual in ('postgres','duckdb')
 elif expected=='NIM':assert kind=='not_implemented'
 else:assert actual['error']['code']==expected
p=Poison()
if mode=='production':
 for r in ids:
  for profile in profiles:observe(r+'@'+profile,lambda r=r,profile=profile:metadata.preflight(r,profile),'success')
 for n,r in enumerate(['vpacc.unknown',None,2,[]]):observe('unknown-'+str(n),lambda r=r:api.evaluate_json(r,p,profile=p,dsn=p),'unknown_rule')
 for n,profile in enumerate(['not-a-profile',[]]):observe('profile-'+str(n),lambda profile=profile:api.evaluate_json(ids[0],p,profile=profile,dsn=p),'invalid_configuration')
elif mode=='default':
 for r in ids:
  observe(r+'-typed',lambda r=r:api.evaluate(r,p,p,vpacc_binding=p,profile=p,dsn=p),'NIM')
  observe(r+'-json',lambda r=r:api.evaluate_json(r,p,profile=p,dsn=p),'NIM')
  observe(r+'-csv',lambda r=r:api.evaluate_csv(r,p,p,vpacc_binding=p,profile=p,dsn=p),'NIM')
else:
 expected='NIM' if mode=='status' else 'invalid_configuration'
 observe('forgery-'+mode,lambda:api.evaluate_json(ids[0],p,profile=profiles[0],dsn=p),expected)
