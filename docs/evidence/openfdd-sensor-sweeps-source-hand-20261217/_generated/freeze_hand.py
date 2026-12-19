"""Assemble explicitly authored literal hand records; no upstream/candidate imports."""
from pathlib import Path
import json,hashlib
O=Path(__file__).parent
# kind, elapsed offsets, sensor values, published pandas raw/confirmed, fault seconds,
# source SQL covered seconds, pandas generic-preoverride fault_pct (two decimals).
RANGE=[
('healthy',[0,900,1800],[20,21,22],[False,False,False],0,1800,0),
('fault',[0,900,1800],[80,80,80],[True,True,False],1800,1800,100),
('boundary',[0,900,1800],[64,64,64],[False,False,False],0,1800,0),
('missing',[0,900,1800],[80,None,20],[True,False,False],1800,1800,50),
('gap',[0,3601,4501],[80,80,20],[True,True,False],2700,2700,100),
('gate_off',[0,900,1800],[80,80,80],[False,False,False],0,1800,0),
('irregular',[0,300,1200],[80,80,20],[True,True,False],1200,1200,100)]
FLAT=[
('healthy',[0,900,1800],[20,21,22],[False,False,False],0,1800,0),
('fault',[0,900,1800],[20,20,20],[False,True,False],900,1800,50),
('boundary',[0,900,1800],[20,20.0625,20.0625],[False,True,False],900,1800,50),
('missing',[0,900,1800],[20,None,20],[False,False,False],0,1800,0),
('gap',[0,3601,4501,5401],[20,20,20,20],[False,False,True,False],900,3600,50),
('gate_off',[0,900,1800],[20,20,20],[False,False,False],0,1800,0),
('irregular',[0,600,1500,2100],[20,20,20,20],[False,False,True,False],600,2100,28.57)]
SPIKE=[
('healthy',[0,900,1800],[20,21,22],[False,False,False],0,1800,0),
('fault',[0,900,1800],[20,50,50],[False,True,False],900,1800,50),
('boundary',[0,900,1800],[20,40,40],[False,False,False],0,1800,0),
('missing',[0,900,1800],[20,None,50],[False,False,False],0,1800,0),
('gap',[0,3601,4501,5401],[20,50,80,80],[False,False,True,False],900,3600,50),
('gate_off',[0,900,1800],[20,50,50],[False,False,False],0,1800,0),
('irregular',[0,300,1200],[20,50,50],[False,True,False],900,1200,75)]
STALE=[
('healthy',[0,900,1800,2700,3600],[20,20,20,20,20],[False,False,False,False,False],0,3600,0),
('fault',[0,3600],[20,20],[True,False],1800,3600,100),
('boundary',[0,1800,3600],[20,20,20],[False,False,False],0,3600,0),
('missing',[0,900,1800,2700,3600],[20,None,None,None,20],[True,False,False,False,False],1800,3600,25),
('gap',[0,7200],[20,20],[True,False],5400,7200,0),
('gate_off',[0,3600],[20,20],[True,False],1800,3600,100),
('irregular',[0,600,3000,3600],[20,20,20,20],[False,True,False,False],600,3600,66.67)]
records=[]
for rule,rows in [('SV-RANGE',RANGE),('SV-FLATLINE',FLAT),('SV-SPIKE',SPIKE),('SV-STALE',STALE)]:
 for kind,times,values,raw,fault,covered,pct in rows:
  records.append({'id':rule.lower()+'-'+kind,'kind':kind,'sourceRuleId':rule,'fixtureContract':'openfdd-sv-sweeps-hand-science-v1','clock':{'kind':'UTC-text-frame','origin':'2026-01-01T00:00:00Z','elapsedSeconds':times},'equipmentId':'AHU-1','seriesId':'OAT-1','sensorRole':'outdoor_air_intake_temperature','unit':'degC','values':values,'resolvedProof':[0 if kind=='gate_off'else 1]*len(values),'parameters':{'confirm_min':0,'require_run_proof':1,'flatline_hours':0.25,'flatline_tol':0.0625,'max_silence_hours':0.5,'stale_after_hours':0.5,'minimum_active_coverage_pct':5},'explicitRoleLimitControl':{'lo':0,'hi':64,'spike_delta':20},'expectedOwnedScience':{'pandasPublishedRaw':raw,'pandasPublishedConfirmed':raw,'pandasFaultSampleCount':sum(raw),'pandasStatus':'FAULT'if any(raw)else'PASS','pandasGenericFaultPct':pct,'pandasSweepFaultSeconds':fault,'sqlPerSeriesFaultSeconds':fault,'sqlPerSeriesCoveredSeconds':covered,'faultHoursExactRational':f'{fault}/3600','sqlCoveredHoursExactRational':f'{covered}/3600'},'notAsserted':['full RuleResult metrics/quality/error public envelope','SQL per-sample public series (original SQL publishes no such output)']})
assert len(records)==28 and len({r['id']for r in records})==28
body={'status':'PREFROZEN_HAND_SOURCE_SCIENCE_ONLY_UNEXECUTED','sourceCommit':'16b34032255f76fc4ff527c094c1b63f6f7085bd','records':records,'futureComparisonPolicy':{'booleanArraysCountsStatus':'exact','sourceHoursToHandRationalAbsoluteToleranceHours':'0.000000000001','basis':'At most four nonnegative intervals, <=7200s; f64 division/addition error far below1e-12h. This is predeclared hand arithmetic policy, not a change to existing goldens or native/source byte comparisons.'},'limits':'Twenty-eight owned science projections, not complete native/public expected envelopes or accepted independent conformance. Source/policy/hand peer review required before any oracle/native calls.'}
b=(json.dumps(body,indent=2)+'\n').encode();(O/'hand28.json').write_bytes(b);(O/'hand28-sha.json').write_text(json.dumps({'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'nativeCalls':False,'oracleCalls':False},indent=2)+'\n')
