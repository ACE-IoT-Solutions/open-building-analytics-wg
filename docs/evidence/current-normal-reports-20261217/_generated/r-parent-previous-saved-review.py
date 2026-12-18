from pathlib import Path
import json, hashlib, struct, math, tarfile
from fractions import Fraction
from datetime import datetime
root=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
base=Path('/tmp/oba-r12-final-default-qualification-20261217/corrected1')
orig=json.loads((base/'original950-inputs-before.json').read_bytes())
for rel,sha in orig['sourceFiles'].items():
 assert hashlib.sha256((root/rel).read_bytes()).hexdigest()==sha,rel
source_hand_rounding=[]
counts={'completeBodies':0,'declaredErrors':0,'binary64Comparisons':0,'negativeZeroComparisons':0}
def unique(pairs):
 d={}
 for k,v in pairs:
  assert k not in d,k
  d[k]=v
 return d
def loads(s):
 return json.loads(s,parse_int=float,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def eq(a,e,where=''):
 if type(e) is float:
  assert type(a) is float and math.isfinite(a) and struct.pack('>d',a)==struct.pack('>d',e),where
  counts['binary64Comparisons']+=1
  if e==0 and math.copysign(1,e)<0:counts['negativeZeroComparisons']+=1
 elif isinstance(e,dict):
  assert isinstance(a,dict) and a.keys()==e.keys(),where
  for k in e:eq(a[k],e[k],where+'/'+k)
 elif isinstance(e,list):
  assert isinstance(a,list) and len(a)==len(e),where
  for i,(x,y) in enumerate(zip(a,e)):eq(x,y,where+'/'+str(i))
 else:assert type(a) is type(e) and a==e,where
# Read the original typed source observations directly; no production decoder import.
pg=root/'docs/evidence/openfdd-schedule-runtime-source-contract-20261215/pg17-qualification'
inv=(root/'conformance/schedule_runtime_authority.json').read_bytes()
assert hashlib.sha256(inv).hexdigest()=='8b7ac80b6180bd2283f142be5d03fb661dbf3ad1fa49b326064b0e23b2f628be'
pins=json.loads(inv);observations={}
for archive in [pg/'first-pg-observations.tar.gz',*sorted((pg/'original28-traces/_generated').glob('*.tar.gz'))]:
 assert hashlib.sha256(archive.read_bytes()).hexdigest()==pins[archive.relative_to(root).as_posix()]
 with tarfile.open(archive) as t:
  for m in t:
   if m.isfile() and m.name.endswith(('first-original.json','first-trace.json','first-trace-lexemes.json')):
    assert m.name not in observations
    observations[m.name]=json.loads(t.extractfile(m).read())
def original_schedule(directory,hand):
 try:req=json.loads((directory/'request.json').read_bytes(),parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
 except ValueError:req={}
 result={'profile':'openfdd-schedule-runtime-pg17.12-source-v1','ruleId':req.get('ruleId')}
 if hand['kind']=='adapter_error':return {**result,'error':hand['error']}
 identity=directory.parents[1].name+'/'+directory.name
 table=observations['observations-v2/cases/'+identity+'/first-original.json']
 assert len(table['rows'])==1 and table['columns'][0]=='equipment_id'
 row=table['rows'][0];assert row[0]==req['equipment']['id']
 summary={k:(v if oid==25 or v is None else float(v)) for k,oid,v in zip(table['columns'][1:],table['typeOids'][1:],row[1:],strict=True)}
 for k,v in hand['summaryExactRationals'].items():
  if v is None:w=None
  else:
   try:w=float(Fraction(v))
   except (ValueError,ZeroDivisionError):w=v
  if type(w) is float:
   actual=summary[k];assert type(actual) is float and math.isfinite(actual)
   # Original hand/source policy frozen before candidates: absolute 1e-9 for summaries.
   assert abs(Fraction.from_float(actual)-Fraction(v))<=Fraction(1,10**9),(identity,k,actual,v)
   if struct.pack('>d',actual)!=struct.pack('>d',w):
    source_hand_rounding.append({'case':identity,'field':k,'sourceText':row[table['columns'].index(k)],'sourceBinary64':actual.hex(),'handRational':v,'handRoundedBinary64':w.hex(),'originalHandSummaryTolerance':'1e-9'})
  else:eq(loads(json.dumps(summary[k])),loads(json.dumps(w)),'hand-summary/'+identity+'/'+k)
 trace=observations.get('observations-v2/cases/'+identity+'/first-trace.json')
 if trace is None:
  trace=observations['observations/cases/'+identity+'/first-trace-lexemes.json'];columns=[r['name'] for r in trace['columns']];oids=[r['typeOid'] for r in trace['columns']]
 else:columns=trace['columns'];oids=trace['typeOids']
 assert columns==['timestamp_utc','raw','confirmed','physical_held','counted'] and oids[:3]==[1184,23,23] and oids[3:] in [[1700,1700],[701,701]]
 rows=trace['rows'];assert len(rows)==len(req['timestampsUtc'])
 assert all(datetime.fromisoformat(r[0])==datetime.fromisoformat(stamp) and str(r[1]) in ['0','1'] and str(r[2]) in ['0','1'] for r,stamp in zip(rows,req['timestampsUtc'],strict=True))
 projected={'timestampUtc':req['timestampsUtc'],'raw':[bool(int(r[1])) for r in rows],'confirmed':[bool(int(r[2])) for r in rows],'heldSeconds':[float(r[3]) for r in rows],'countedSeconds':[float(r[4]) for r in rows]}
 for k,vals in hand.get('traceExactRationals',{}).items():
  w=vals if k in ['raw','confirmed'] else [float(Fraction(x)) for x in vals]
  eq(loads(json.dumps(projected[k])),loads(json.dumps(w)),'hand-trace/'+identity+'/'+k)
 return loads(json.dumps({**result,'equipmentId':row[0],'summary':summary,'trace':projected}))

raw=json.loads((base/'previous-normal97-actuals-first.json').read_bytes())
by={(r['ruleId'],r['caseId']):r for r in raw};assert len(raw)==len(by)==1109
assert len(orig['records'])==950
seen=set()
for r in orig['records']:
 key=(r['ruleId'],r['caseId']);assert key not in seen;seen.add(key)
 directory=root/'rules/openfdd'/r['ruleId'].removeprefix('openfdd.')/'vectors'/r['caseId']
 p=directory/'expected.json'
 if p.is_file():
  doc=loads(p.read_bytes());e=original_schedule(directory,doc['expectation']) if 'expectation' in doc else doc
 else:
  case=loads((directory/'case.json').read_bytes());assert case['case_id']==r['caseId'];e=case['expected']
 # The transport ledger's expected body must equal the original canonical authority.
 eq(loads(json.dumps(r['expected'])),e,'expected-custody/'+str(key))
 body=loads(by[key]['rawJson'])
 if 'error' in e and key[0].startswith('openfdd.econ-'):
  assert set(body)=={'error'}
  assert {'code','path','message'}<=body['error'].keys()<={'code','path','message','sqlstate'}
  for k,v in e['error'].items():eq(body['error'][k],v,'error/'+k)
  counts['declaredErrors']+=1
 else:eq(body,e,str(key));counts['completeBodies']+=1
out=root/'docs/evidence/current-normal-reports-20261217/_generated/r-previous-parent-saved-review.json'
out.write_text(json.dumps({'passed':True,'sourceFilesExact':len(orig['sourceFiles']),'supportedRawCaptured':len(raw),'originalCasesCompared':len(seen),'counts':counts,'actualsSha256':hashlib.sha256((base/'previous-normal97-actuals-first.json').read_bytes()).hexdigest(),'sourceVsHandRounding':source_hand_rounding,'handSummaryToleranceAuthority':'docs/evidence/openfdd-schedule-runtime-source-contract-20261215/pg17-qualification/README.md lines124-125: preexisting frozen absolute1e-9 summary / exacttrace policy; no tolerance changed','initialObserverFailure':'First observer treated schedule hand declaration as already-projected envelope; second imposed an additional hand-vs-source bit equality not required by the original frozen1e-9 summary policy. Both preserved; corrected independent typed-source projection remains bit exact to native, secondary hand comparison uses original1e-9 and records all bit differences. No candidate rerun or data/tolerance changes.','scope':'Independent parent stdlib review against original current canonical expected bytes; JSON kinds/key membership/order and finite binary64 bits including negative zero. ECON declared error fields compared, additional diagnostic message/sqlstate allowed. 159 additional raw and 2296 older regression-only cases are not added to independent950. No candidate imports/calls.'},indent=2)+'\n')
print(out);print(counts)
