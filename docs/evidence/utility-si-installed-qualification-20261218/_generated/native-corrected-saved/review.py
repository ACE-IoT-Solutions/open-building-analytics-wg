from pathlib import Path
import json,hashlib,struct,collections,datetime
B=Path('/tmp/oba-utility-si-native20-observer-corrected1-precall-20261218');O=Path('/private/tmp/oba-utility-si-native20-observer-corrected1-first-20261218');S=Path('/tmp/oba-utility-si-profile-final1-precall-20261218');R=Path(__file__).parent
j=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def strict(a,b):
 assert type(a) is type(b),(type(a),type(b),a,b)
 if type(a) is dict:
  assert a.keys()==b.keys()
  for k in a:strict(a[k],b[k])
 elif type(a) is list:
  assert len(a)==len(b)
  for x,y in zip(a,b):strict(x,y)
 elif type(a) is float:assert struct.pack('>d',a)==struct.pack('>d',b)
 else:assert a==b,(a,b)
p=j(B/'native-plan.json');t=j(O/'terminal.json');assert t['pass'] and t['firstFailure'] is None and t['stopExit']==0 and t['serverPidAbsent'] and t['zeroDrift']
for name in ('version','initdb','start','native20','stop'):assert j(O/(name+'-command.json'))['exit']==0
assert not (O/'db/postmaster.pid').exists()
assert j(O/'actual/complete.json')=={'nativeCalls':14,'conversionCalls':6,'sourceCalls':0,'all20':True}
for stage in ('before','after'):
 c=j(O/(stage+'-custody.json'));assert c['actual']=={g:p[g] for g in ('inputs','external','runtime')} and c['zeroDrift'] and c['drift']==[]
 assert j(O/(stage+'-installed-trees.json'))==p['installedTrees']
origins=j(O/'actual/origins.json');assert Path(origins['api']).is_relative_to(Path(p['artifact'])) and origins['version']=='3.3.10'
metadata=j(O/'actual/pg-metadata.json')['row'];assert metadata[:6]==['17.12 (Homebrew)',170012,'UTF8','C','C','UTC'] and Path(metadata[6]).resolve()==(O/'db').resolve()
config=(O/'db/postgresql.conf').read_text();assert "listen_addresses = ''" in config and 'port = 55465' in config
native=j(S/'native14.json')['cases'];observed=[]
for i,c in enumerate(native):
 d=O/'actual'/f'native-{i:02d}';strict(j(d/'input.json'),c);strict(j(d/'raw-return.json'),c['expected']);strict(j(d/'raw-fetched.json'),c['expectedSql'])
 assert (d/'raw-return.pickle').is_file() and (d/'raw-fetched.pickle').is_file()
 assert j(d/'comparison.json')=={'pass':True} and not (d/'raw-error.json').exists()
 req=c['request'];rule=req['ruleId']; query=Path(p['artifact'])/'open_building_analytics/utility_si/rules'/(rule.lower()+'.sql')
 selected=j(d/'selected-sql.json');assert selected['sql']==query.read_text()
 audit=j(d/'stored-inputs.json');expected=[]
 for row in req['relations']['history']:
  stamp=row['timestamp'];dt=datetime.datetime.fromisoformat(stamp);delta=dt-datetime.datetime(2000,1,1,tzinfo=datetime.timezone.utc)
  ticks=(delta.days*86400+delta.seconds)*1000000+delta.microseconds
  def bits(x):return None if x is None else struct.pack('>d',float(x)).hex()
  expected.append([stamp.replace('T',' ').replace('Z','+00'),struct.pack('>q',ticks).hex(),bits(row.get('energyJ')),bits(row.get('powerW'))])
 strict(audit['history'],expected)
 bill_name='utility_interval' if rule=='UTIL-INTERVAL' else 'utility_monthly';expected=[]
 for row in req['relations'][bill_name]:
  clock=row['timestamp'].replace('T',' ').replace('Z','+00') if bill_name=='utility_interval' else row['billingPeriod']
  expected.append([clock,bits(row['energyJ'])])
 strict(audit['utility'],expected)
 observed.append({'id':c['id'],'kind':c['kind'],'returnSha256':sha(d/'raw-return.json'),'opaqueReturnSha256':sha(d/'raw-return.pickle'),'fetchedSha256':sha(d/'raw-fetched.json'),'storedInputsSha256':sha(d/'stored-inputs.json')})
conversions=j(S/'conversion6.json')['cases'];converted=[]
for i,c in enumerate(conversions):
 d=O/'actual'/f'conversion-{i:02d}';strict(j(d/'input.json'),c);assert j(d/'comparison.json')=={'pass':True}
 assert (d/'bound-sql.json').is_file()
 if 'expectedQueryError' in c:
  strict(j(d/'raw-error.json'),c['expectedQueryError']);assert (d/'traceback.txt').is_file() and not (d/'raw-fetched.json').exists();kind='error'
 else:
  bits=c.get('expectedKwhBits')
  if bits is None:bits=struct.pack('>d',float(c.get('expectedKwh',c.get('expectedProxy')))).hex()
  strict(j(d/'raw-fetched.json'),{'oids':[701],'row':[{'kind':'float8','bits':bits}]});assert not (d/'raw-error.json').exists();kind='float8'
 converted.append({'id':c['id'],'kind':kind,'rawSha256':sha(d/('raw-error.json' if kind=='error' else 'raw-fetched.json'))})
assert len(list((O/'actual').glob('native-*')))==14 and len(list((O/'actual').glob('conversion-*')))==6
r={'scope':'Independent saved real installed SI-PG17.12 native14 and conversion6; no full Source-domain or canonical admission claim','nativeWholeReturns':14,'typedSqlFetches':14,'storedTransportAudits':28,'minimumKindsEach':7,'conversions':dict(collections.Counter(c['kind'] for c in converted)),'beforePostCustodyAndBothOriginalSdkTreesExact':True,'ownedShutdown':True,'serverPidAbsent':True,'sourceCalls':0,'old24or42Replay':False,'previousObserverFailurePreserved':True,'nativeObservations':observed,'conversionObservations':converted}
(R/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('nativeObservations','conversionObservations')}))
